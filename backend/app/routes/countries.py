from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from worldwise_core.models.country import Country, Alliance, TerritoryType
from worldwise_core.services.ai_service import AIService
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.services.dish_repository import DishRepository

from app.config import Settings, get_settings
from app.schemas.country import (
    CountryResponse,
    CountryListResponse,
    DishResponse,
    CountryDishesResponse,
)

router = APIRouter(prefix="/countries", tags=["countries"])


def get_db() -> Session:
    """Get database session - will be overridden in main.py."""
    raise NotImplementedError("Database session not configured")


def get_ai_service(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Optional[AIService]:
    """Get AI service if API key is configured."""
    if not settings.anthropic_api_key:
        return None
    return AIService(
        api_key=settings.anthropic_api_key,
        model=settings.anthropic_model,
    )


def country_to_response(country: Country) -> CountryResponse:
    """Convert a Country model to a CountryResponse."""
    return CountryResponse(
        iso_code=country.iso_code,
        name=country.name,
        official_name=country.official_name,
        capital=country.capital,
        region=country.region,
        subregion=country.subregion,
        population=country.population,
        area_km2=country.area_km2,
        government_type=country.government_type,
        languages=country.languages,
        currency=country.currency,
        latitude=country.latitude,
        longitude=country.longitude,
        territory_type=country.territory_type,
        parent_country=country.parent_country,
        alliances=country.alliances,
        bordering_countries=country.bordering_countries,
        head_of_state=country.head_of_state,
        head_of_state_image_url=country.head_of_state_image_url,
        head_of_government=country.head_of_government,
        head_of_government_image_url=country.head_of_government_image_url,
        flag_emoji=country.flag_emoji,
        interesting_facts=country.interesting_facts,
        is_nato_member=country.is_nato_member,
        is_eu_member=country.is_eu_member,
        is_sovereign=country.is_sovereign,
        is_territory=country.is_territory,
    )


def _to_dishes_response(iso_code: str, rows: list) -> CountryDishesResponse:
    national_row = next((r for r in rows if r.dish_role == "national"), None)
    popular_rows = [r for r in rows if r.dish_role == "popular"]
    return CountryDishesResponse(
        iso_code=iso_code.upper(),
        national_dish=DishResponse(
            dish_name=national_row.dish_name,
            dish_role=national_row.dish_role,
            recipe=national_row.recipe,
        ) if national_row else None,
        popular_dishes=[
            DishResponse(dish_name=r.dish_name, dish_role=r.dish_role, recipe=r.recipe)
            for r in popular_rows
        ],
    )


def ensure_dishes_for_country(
    iso_code: str,
    country_name: str,
    dish_repo: DishRepository,
    ai_service: Optional[AIService],
) -> list:
    """Ensure dish rows exist for a country, generating via AI if needed."""
    if dish_repo.has_dishes_for_country(iso_code):
        return dish_repo.get_dishes_for_country(iso_code)

    if ai_service is None:
        return []

    generated = ai_service.generate_country_dishes(country_name)
    if generated is None:
        return []

    rows_payload = [{
        "dish_name": generated.national_dish.name,
        "dish_role": "national",
        "recipe": generated.national_dish.recipe,
    }]
    rows_payload.extend(
        {
            "dish_name": d.name,
            "dish_role": "popular",
            "recipe": d.recipe,
        }
        for d in generated.popular_dishes
    )
    return dish_repo.upsert_dishes_for_country(iso_code, rows_payload)


@router.get("", response_model=CountryListResponse)
def list_countries(
    session: Annotated[Session, Depends(get_db)],
    region: Optional[str] = Query(None, description="Filter by region"),
    nato: Optional[bool] = Query(None, description="Filter by NATO membership"),
    eu: Optional[bool] = Query(None, description="Filter by EU membership"),
    territory_type: Optional[str] = Query(
        None,
        description="Filter by territory type: sovereign_state, disputed_territory, dependent_territory, autonomous_region, special_admin, or 'territories' for all non-sovereign"
    ),
) -> CountryListResponse:
    """
    List all countries with optional filters.

    - **region**: Filter by geographic region (e.g., "Europe", "Asia")
    - **nato**: Filter by NATO membership (true/false)
    - **eu**: Filter by EU membership (true/false)
    - **territory_type**: Filter by territory type (e.g., "sovereign_state", "disputed_territory", or "territories" for all non-sovereign)
    """
    repo = CountryRepository(session)

    # Start with all countries or filtered by region
    if region:
        countries = repo.filter_by_region(region)
    else:
        countries = repo.get_all()

    # Apply territory type filter
    if territory_type is not None:
        if territory_type.lower() == "territories":
            # Special case: all non-sovereign territories
            countries = [c for c in countries if c.territory_type != TerritoryType.SOVEREIGN_STATE]
        elif territory_type.lower() == "sovereign" or territory_type.lower() == "sovereign_state":
            countries = [c for c in countries if c.territory_type == TerritoryType.SOVEREIGN_STATE]
        else:
            # Try to match specific territory type
            try:
                tt = TerritoryType(territory_type.lower())
                countries = [c for c in countries if c.territory_type == tt]
            except ValueError:
                pass  # Invalid territory type, ignore filter

    # Apply NATO filter
    if nato is not None:
        if nato:
            nato_members = set(c.iso_code for c in repo.get_nato_members())
            countries = [c for c in countries if c.iso_code in nato_members]
        else:
            nato_members = set(c.iso_code for c in repo.get_nato_members())
            countries = [c for c in countries if c.iso_code not in nato_members]

    # Apply EU filter
    if eu is not None:
        if eu:
            eu_members = set(c.iso_code for c in repo.get_eu_members())
            countries = [c for c in countries if c.iso_code in eu_members]
        else:
            eu_members = set(c.iso_code for c in repo.get_eu_members())
            countries = [c for c in countries if c.iso_code not in eu_members]

    return CountryListResponse(
        countries=[country_to_response(c) for c in countries],
        total=len(countries),
    )


@router.get("/search", response_model=CountryListResponse)
def search_countries(
    session: Annotated[Session, Depends(get_db)],
    q: str = Query(..., min_length=1, description="Search query"),
) -> CountryListResponse:
    """
    Search countries by name.

    - **q**: Search query (searches in country name)
    """
    repo = CountryRepository(session)
    countries = repo.search_by_name(q)

    return CountryListResponse(
        countries=[country_to_response(c) for c in countries],
        total=len(countries),
    )


@router.get("/{iso_code}/ensure", response_model=CountryResponse)
def ensure_country(
    iso_code: str,
    session: Annotated[Session, Depends(get_db)],
    ai_service: Annotated[Optional[AIService], Depends(get_ai_service)],
) -> CountryResponse:
    """
    Get a country by ISO code, generating it if it doesn't exist.

    - **iso_code**: ISO 3166-1 alpha-2 or alpha-3 code

    If the country doesn't exist in the database and AI is configured,
    it will be auto-generated and saved before returning.
    """
    repo = CountryRepository(session)
    country = repo.get_by_code(iso_code)

    if country:
        return country_to_response(country)

    # Country not found - try to generate it
    if ai_service is None:
        raise HTTPException(
            status_code=404,
            detail=f"Country '{iso_code}' not found and AI service not configured to generate it.",
        )

    # Use AI to generate country data from ISO code
    # We need to convert ISO code to country name for generation
    iso_to_name = {
        "AF": "Afghanistan", "AL": "Albania", "DZ": "Algeria", "AD": "Andorra",
        "AO": "Angola", "AR": "Argentina", "AM": "Armenia", "AT": "Austria",
        "AZ": "Azerbaijan", "BS": "Bahamas", "BH": "Bahrain", "BD": "Bangladesh",
        "BY": "Belarus", "BE": "Belgium", "BZ": "Belize", "BJ": "Benin",
        "BT": "Bhutan", "BO": "Bolivia", "BA": "Bosnia and Herzegovina",
        "BW": "Botswana", "BR": "Brazil", "BN": "Brunei", "BG": "Bulgaria",
        "BF": "Burkina Faso", "BI": "Burundi", "KH": "Cambodia", "CM": "Cameroon",
        "CA": "Canada", "CV": "Cape Verde", "CF": "Central African Republic",
        "TD": "Chad", "CL": "Chile", "CN": "China", "CO": "Colombia",
        "KM": "Comoros", "CG": "Congo", "CD": "DR Congo", "CR": "Costa Rica",
        "CI": "Ivory Coast", "HR": "Croatia", "CU": "Cuba", "CY": "Cyprus",
        "CZ": "Czech Republic", "DK": "Denmark", "DJ": "Djibouti", "DM": "Dominica",
        "DO": "Dominican Republic", "EC": "Ecuador", "EG": "Egypt",
        "SV": "El Salvador", "GQ": "Equatorial Guinea", "ER": "Eritrea",
        "EE": "Estonia", "SZ": "Eswatini", "ET": "Ethiopia", "FJ": "Fiji",
        "FI": "Finland", "FR": "France", "GA": "Gabon", "GM": "Gambia",
        "GE": "Georgia", "DE": "Germany", "GH": "Ghana", "GR": "Greece",
        "GD": "Grenada", "GT": "Guatemala", "GN": "Guinea", "GW": "Guinea-Bissau",
        "GY": "Guyana", "HT": "Haiti", "HN": "Honduras", "HU": "Hungary",
        "IS": "Iceland", "IN": "India", "ID": "Indonesia", "IR": "Iran",
        "IQ": "Iraq", "IE": "Ireland", "IL": "Israel", "IT": "Italy",
        "JM": "Jamaica", "JP": "Japan", "JO": "Jordan", "KZ": "Kazakhstan",
        "KE": "Kenya", "KI": "Kiribati", "KP": "North Korea", "KR": "South Korea",
        "KW": "Kuwait", "KG": "Kyrgyzstan", "LA": "Laos", "LV": "Latvia",
        "LB": "Lebanon", "LS": "Lesotho", "LR": "Liberia", "LY": "Libya",
        "LI": "Liechtenstein", "LT": "Lithuania", "LU": "Luxembourg",
        "MG": "Madagascar", "MW": "Malawi", "MY": "Malaysia", "MV": "Maldives",
        "ML": "Mali", "MT": "Malta", "MH": "Marshall Islands", "MR": "Mauritania",
        "MU": "Mauritius", "MX": "Mexico", "FM": "Micronesia", "MD": "Moldova",
        "MC": "Monaco", "MN": "Mongolia", "ME": "Montenegro", "MA": "Morocco",
        "MZ": "Mozambique", "MM": "Myanmar", "NA": "Namibia", "NR": "Nauru",
        "NP": "Nepal", "NL": "Netherlands", "NZ": "New Zealand", "NI": "Nicaragua",
        "NE": "Niger", "NG": "Nigeria", "MK": "North Macedonia", "NO": "Norway",
        "OM": "Oman", "PK": "Pakistan", "PW": "Palau", "PS": "Palestine",
        "PA": "Panama", "PG": "Papua New Guinea", "PY": "Paraguay", "PE": "Peru",
        "PH": "Philippines", "PL": "Poland", "PT": "Portugal", "QA": "Qatar",
        "RO": "Romania", "RU": "Russia", "RW": "Rwanda", "KN": "Saint Kitts and Nevis",
        "LC": "Saint Lucia", "VC": "Saint Vincent and the Grenadines", "WS": "Samoa",
        "SM": "San Marino", "ST": "Sao Tome and Principe", "SA": "Saudi Arabia",
        "SN": "Senegal", "RS": "Serbia", "SC": "Seychelles", "SL": "Sierra Leone",
        "SG": "Singapore", "SK": "Slovakia", "SI": "Slovenia", "SB": "Solomon Islands",
        "SO": "Somalia", "ZA": "South Africa", "SS": "South Sudan", "ES": "Spain",
        "LK": "Sri Lanka", "SD": "Sudan", "SR": "Suriname", "SE": "Sweden",
        "CH": "Switzerland", "SY": "Syria", "TW": "Taiwan", "TJ": "Tajikistan",
        "TZ": "Tanzania", "TH": "Thailand", "TL": "Timor-Leste", "TG": "Togo",
        "TO": "Tonga", "TT": "Trinidad and Tobago", "TN": "Tunisia", "TR": "Turkey",
        "TM": "Turkmenistan", "TV": "Tuvalu", "UG": "Uganda", "UA": "Ukraine",
        "AE": "United Arab Emirates", "GB": "United Kingdom", "US": "United States",
        "UY": "Uruguay", "UZ": "Uzbekistan", "VU": "Vanuatu", "VA": "Vatican City",
        "VE": "Venezuela", "VN": "Vietnam", "YE": "Yemen", "ZM": "Zambia",
        "ZW": "Zimbabwe",
    }

    country_name = iso_to_name.get(iso_code.upper())
    if not country_name:
        # If ISO code not in our map, try to generate anyway using the code
        country_name = iso_code.upper()

    print(f"🌍 Country '{iso_code}' not in database. Generating '{country_name}'...")
    new_country = ai_service.generate_country_data(country_name)

    if new_country is None:
        raise HTTPException(
            status_code=404,
            detail=f"Country '{iso_code}' not found and could not be generated.",
        )

    # Ensure the ISO code matches what was requested
    if new_country.iso_code.upper() != iso_code.upper():
        # Update the ISO code to match the request
        new_country = Country(
            **{**new_country.model_dump(), "iso_code": iso_code.upper()}
        )

    # Save to database
    saved_country = repo.create(new_country)
    dish_repo = DishRepository(session)
    ensure_dishes_for_country(
        iso_code=saved_country.iso_code,
        country_name=saved_country.name,
        dish_repo=dish_repo,
        ai_service=ai_service,
    )
    print(f"✅ Added '{saved_country.name}' ({saved_country.iso_code}) to database!")

    return country_to_response(saved_country)


@router.get("/{iso_code}", response_model=CountryResponse)
def get_country(
    iso_code: str,
    session: Annotated[Session, Depends(get_db)],
) -> CountryResponse:
    """
    Get a single country by ISO code.

    - **iso_code**: ISO 3166-1 alpha-2 or alpha-3 code
    """
    repo = CountryRepository(session)
    country = repo.get_by_code(iso_code)

    if not country:
        raise HTTPException(status_code=404, detail=f"Country '{iso_code}' not found")

    return country_to_response(country)


@router.get("/{iso_code}/dishes", response_model=CountryDishesResponse)
def get_country_dishes(
    iso_code: str,
    session: Annotated[Session, Depends(get_db)],
    ai_service: Annotated[Optional[AIService], Depends(get_ai_service)],
) -> CountryDishesResponse:
    """Get national and popular dishes for a country."""
    country_repo = CountryRepository(session)
    dish_repo = DishRepository(session)

    country = country_repo.get_by_code(iso_code)
    if not country:
        raise HTTPException(status_code=404, detail=f"Country '{iso_code}' not found")

    rows = ensure_dishes_for_country(
        iso_code=country.iso_code,
        country_name=country.name,
        dish_repo=dish_repo,
        ai_service=ai_service,
    )
    if not rows and ai_service is None:
        raise HTTPException(
            status_code=404,
            detail=f"Dishes for '{country.name}' not found and AI service not configured.",
        )

    return _to_dishes_response(country.iso_code, rows)
