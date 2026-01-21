import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.models.country import Country, GovernmentType, Alliance


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_create_country_in_db(db_session):
    country_db = CountryDB(
        iso_code="FR",
        name="France",
        official_name="French Republic",
        capital="Paris",
        region="Europe",
        subregion="Western Europe",
        population=67390000,
        area_km2=643801,
        government_type="federal_republic",
        languages='["French"]',
        currency="EUR",
        latitude=48.8566,
        longitude=2.3522,
        alliances='["NATO", "UN", "EU"]',
    )
    db_session.add(country_db)
    db_session.commit()

    result = db_session.query(CountryDB).filter_by(iso_code="FR").first()
    assert result is not None
    assert result.name == "France"


def test_convert_db_to_pydantic(db_session):
    country_db = CountryDB(
        iso_code="DE",
        name="Germany",
        official_name="Federal Republic of Germany",
        capital="Berlin",
        region="Europe",
        subregion="Western Europe",
        population=83240000,
        area_km2=357022,
        government_type="federal_republic",
        languages='["German"]',
        currency="EUR",
        latitude=52.5200,
        longitude=13.4050,
        alliances='["NATO", "UN", "EU"]',
    )
    db_session.add(country_db)
    db_session.commit()

    country = country_db.to_pydantic()
    assert isinstance(country, Country)
    assert country.name == "Germany"
    assert country.is_nato_member
    assert country.is_eu_member
