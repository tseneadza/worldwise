import json
from pathlib import Path
from sqlalchemy.orm import Session

from worldwise_core.models.database import CountryDB


def get_seed_data() -> list[dict]:
    """Load seed data from countries.json file."""
    data_file = Path(__file__).parent / "countries.json"
    with open(data_file) as f:
        return json.load(f)


def seed_database(session: Session) -> int:
    """Seed the database with country data. Returns count of countries added."""
    data = get_seed_data()
    count = 0

    for country_data in data:
        # Check if country already exists
        existing = session.query(CountryDB).filter_by(
            iso_code=country_data["iso_code"]
        ).first()

        if existing:
            continue

        country_db = CountryDB(
            iso_code=country_data["iso_code"],
            name=country_data["name"],
            official_name=country_data["official_name"],
            capital=country_data["capital"],
            region=country_data["region"],
            subregion=country_data["subregion"],
            population=country_data["population"],
            area_km2=country_data["area_km2"],
            government_type=country_data["government_type"],
            languages=json.dumps(country_data["languages"]),
            currency=country_data["currency"],
            latitude=country_data["latitude"],
            longitude=country_data["longitude"],
            alliances=json.dumps(country_data.get("alliances", [])),
            bordering_countries=json.dumps(country_data.get("bordering_countries", [])),
            head_of_state=country_data.get("head_of_state"),
            head_of_government=country_data.get("head_of_government"),
            flag_emoji=country_data.get("flag_emoji"),
            interesting_facts=json.dumps(country_data.get("interesting_facts", [])),
        )
        session.add(country_db)
        count += 1

    session.commit()
    return count
