from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from worldwise_core.models.country import Country
from worldwise_core.services.ai_service import AIService
from worldwise_core.services.country_repository import CountryRepository

from app.config import Settings, get_settings
from app.schemas.country import AIAskRequest, AIAskResponse

router = APIRouter(prefix="/ai", tags=["ai"])


def _find_or_create_country(
    country_name: str,
    repo: CountryRepository,
    ai_service: AIService,
) -> Optional[Country]:
    """Find a country by name, or create it if it doesn't exist."""
    # First, try to find by exact name match
    existing = repo.search_by_name_exact(country_name)
    if existing:
        return existing

    # Try partial match
    matches = repo.search_by_name(country_name)
    if matches:
        return matches[0]  # Return first match

    # Country not found - generate and save it
    print(f"🌍 Country '{country_name}' not in database. Generating...")
    new_country = ai_service.generate_country_data(country_name)

    if new_country:
        # Check if ISO code already exists (avoid duplicates)
        if not repo.exists(new_country.iso_code):
            saved = repo.create(new_country)
            print(f"✅ Added '{saved.name}' ({saved.iso_code}) to database!")
            return saved
        else:
            # ISO exists, just return it
            return repo.get_by_code(new_country.iso_code)

    return None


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


@router.post("/ask", response_model=AIAskResponse)
def ask_question(
    request: AIAskRequest,
    session: Annotated[Session, Depends(get_db)],
    ai_service: Annotated[Optional[AIService], Depends(get_ai_service)],
) -> AIAskResponse:
    """
    Ask an AI question about countries.

    - **question**: The question to ask
    - **country_codes**: Optional list of ISO codes to provide context

    If countries mentioned in the question are not in the database,
    they will be automatically added.
    """
    if ai_service is None:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured. Please set ANTHROPIC_API_KEY.",
        )

    repo = CountryRepository(session)
    countries: list[Country] = []
    added_countries: list[str] = []

    # If specific codes provided, use those
    if request.country_codes:
        for code in request.country_codes:
            country = repo.get_by_code(code)
            if country:
                countries.append(country)

    # Identify countries mentioned in the question
    mentioned_countries = ai_service.identify_countries(request.question)

    for country_name in mentioned_countries:
        # Try to find or create the country
        country = _find_or_create_country(country_name, repo, ai_service)
        if country and country not in countries:
            # Check if this was a new addition
            if not any(c.iso_code == country.iso_code for c in countries):
                countries.append(country)
                # Track if we just added it
                existing_before = repo.search_by_name(country_name)
                if len(existing_before) == 1 and existing_before[0].iso_code == country.iso_code:
                    # This might be newly added - check by comparing
                    pass

    try:
        response = ai_service.ask(
            question=request.question,
            countries=countries if countries else None,
        )

        # Build source list
        sources = response.sources.copy()
        if added_countries:
            sources.append(f"newly_added: {', '.join(added_countries)}")

        return AIAskResponse(
            answer=response.answer,
            confidence=response.confidence,
            sources=sources,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI service error: {str(e)}",
        )
