import argparse

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.app.config import get_settings
from worldwise_core.models.database import Base, CountryDB
from worldwise_core.services.ai_service import AIService
from worldwise_core.services.dish_repository import DishRepository


def seed_dishes(limit: int | None = None) -> int:
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is required to seed dishes.")

    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    ai_service = AIService(
        api_key=settings.anthropic_api_key,
        model=settings.anthropic_model,
    )

    seeded_count = 0
    with SessionLocal() as session:
        assert isinstance(session, Session)
        dish_repo = DishRepository(session)
        countries = session.query(CountryDB).order_by(CountryDB.name.asc()).all()

        for country in countries:
            if limit is not None and seeded_count >= limit:
                break
            if dish_repo.has_dishes_for_country(country.iso_code):
                continue

            generated = ai_service.generate_country_dishes(country.name)
            if generated is None:
                continue

            payload = [{
                "dish_name": generated.national_dish.name,
                "dish_role": "national",
                "recipe": generated.national_dish.recipe,
            }]
            payload.extend(
                {
                    "dish_name": d.name,
                    "dish_role": "popular",
                    "recipe": d.recipe,
                }
                for d in generated.popular_dishes
            )
            dish_repo.upsert_dishes_for_country(country.iso_code, payload)
            seeded_count += 1
            print(f"Seeded dishes for {country.name} ({country.iso_code})")

    return seeded_count


def main() -> None:
    parser = argparse.ArgumentParser(description="One-time dish seeding for existing countries")
    parser.add_argument("--limit", type=int, default=None, help="Max number of countries to seed")
    args = parser.parse_args()

    count = seed_dishes(limit=args.limit)
    print(f"Done. Seeded dishes for {count} countries.")


if __name__ == "__main__":
    main()
