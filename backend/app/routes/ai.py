from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from worldwise_core.models.country import Country
from worldwise_core.services.ai_service import AIService
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.services.dish_repository import DishRepository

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
            dish_repo = DishRepository(repo.session)
            if not dish_repo.has_dishes_for_country(saved.iso_code):
                dishes = ai_service.generate_country_dishes(saved.name)
                if dishes:
                    payload = [{
                        "dish_name": dishes.national_dish.name,
                        "dish_role": "national",
                        "recipe": dishes.national_dish.recipe,
                    }]
                    payload.extend(
                        {
                            "dish_name": d.name,
                            "dish_role": "popular",
                            "recipe": d.recipe,
                        }
                        for d in dishes.popular_dishes
                    )
                    dish_repo.upsert_dishes_for_country(saved.iso_code, payload)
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

    Features:
    - Countries mentioned in questions are automatically added if not in DB
    - Database-wide queries (e.g., "What countries do you have?") get full context
    - You can request to add countries: "Add Spain, Italy, Portugal to the database"
    """
    if ai_service is None:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured. Please set ANTHROPIC_API_KEY.",
        )

    repo = CountryRepository(session)

    try:
        # Check if this is a request to add countries
        if ai_service.is_add_countries_request(request.question):
            print(f"➕ Add countries request detected: {request.question[:50]}...")
            countries_to_add = ai_service.extract_countries_to_add(request.question)
            
            added = []
            already_exists = []
            failed = []
            
            for country_name in countries_to_add:
                # Check if already exists
                existing = repo.search_by_name(country_name)
                if existing:
                    already_exists.append(f"{existing[0].flag_emoji or '🏳️'} {existing[0].name}")
                    continue
                
                # Try to generate and add
                print(f"  🌍 Generating {country_name}...")
                new_country = ai_service.generate_country_data(country_name)
                if new_country:
                    # Check ISO code doesn't already exist
                    if not repo.exists(new_country.iso_code):
                        saved = repo.create(new_country)
                        dish_repo = DishRepository(repo.session)
                        if not dish_repo.has_dishes_for_country(saved.iso_code):
                            dishes = ai_service.generate_country_dishes(saved.name)
                            if dishes:
                                payload = [{
                                    "dish_name": dishes.national_dish.name,
                                    "dish_role": "national",
                                    "recipe": dishes.national_dish.recipe,
                                }]
                                payload.extend(
                                    {
                                        "dish_name": d.name,
                                        "dish_role": "popular",
                                        "recipe": d.recipe,
                                    }
                                    for d in dishes.popular_dishes
                                )
                                dish_repo.upsert_dishes_for_country(saved.iso_code, payload)
                        added.append(f"{saved.flag_emoji or '🏳️'} {saved.name}")
                        print(f"  ✅ Added {saved.name} ({saved.iso_code})")
                    else:
                        already_exists.append(f"{new_country.flag_emoji or '🏳️'} {new_country.name}")
                else:
                    failed.append(country_name)
                    print(f"  ❌ Failed to generate {country_name}")
            
            # Build response message
            parts = []
            if added:
                parts.append(f"**Successfully added {len(added)} countries:**\n" + ", ".join(added))
            if already_exists:
                parts.append(f"**Already in database ({len(already_exists)}):**\n" + ", ".join(already_exists))
            if failed:
                parts.append(f"**Could not add ({len(failed)}):**\n" + ", ".join(failed))
            
            answer = "\n\n".join(parts) if parts else "No countries were specified to add."
            
            return AIAskResponse(
                answer=answer,
                confidence=1.0,
                sources=["bulk_add", f"added_{len(added)}", f"exists_{len(already_exists)}"],
            )

        # Check if this is a database-wide query
        if ai_service.is_database_query(request.question):
            print(f"📊 Database query detected: {request.question[:50]}...")
            all_countries = repo.get_all()
            response = ai_service.ask_with_database_context(
                question=request.question,
                all_countries=all_countries,
            )
            return AIAskResponse(
                answer=response.answer,
                confidence=response.confidence,
                sources=response.sources,
            )

        # Standard query - find/create specific countries
        countries: list[Country] = []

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
                if not any(c.iso_code == country.iso_code for c in countries):
                    countries.append(country)

        # Convert conversation history to format for AI service
        history = None
        if request.conversation_history:
            history = [
                {"role": msg.role, "content": msg.content}
                for msg in request.conversation_history
            ]

        response = ai_service.ask(
            question=request.question,
            countries=countries if countries else None,
            conversation_history=history,
        )

        return AIAskResponse(
            answer=response.answer,
            confidence=response.confidence,
            sources=response.sources,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI service error: {str(e)}",
        )
