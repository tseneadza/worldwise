from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from worldwise_core.models.country import Country, Alliance
from worldwise_core.services.country_repository import CountryRepository

from app.schemas.country import CountryResponse, CountryListResponse

router = APIRouter(prefix="/countries", tags=["countries"])


def get_db() -> Session:
    """Get database session - will be overridden in main.py."""
    raise NotImplementedError("Database session not configured")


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
        alliances=country.alliances,
        bordering_countries=country.bordering_countries,
        head_of_state=country.head_of_state,
        head_of_government=country.head_of_government,
        flag_emoji=country.flag_emoji,
        interesting_facts=country.interesting_facts,
        is_nato_member=country.is_nato_member,
        is_eu_member=country.is_eu_member,
    )


@router.get("", response_model=CountryListResponse)
def list_countries(
    session: Annotated[Session, Depends(get_db)],
    region: Optional[str] = Query(None, description="Filter by region"),
    nato: Optional[bool] = Query(None, description="Filter by NATO membership"),
    eu: Optional[bool] = Query(None, description="Filter by EU membership"),
) -> CountryListResponse:
    """
    List all countries with optional filters.

    - **region**: Filter by geographic region (e.g., "Europe", "Asia")
    - **nato**: Filter by NATO membership (true/false)
    - **eu**: Filter by EU membership (true/false)
    """
    repo = CountryRepository(session)

    # Start with all countries or filtered by region
    if region:
        countries = repo.filter_by_region(region)
    else:
        countries = repo.get_all()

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
