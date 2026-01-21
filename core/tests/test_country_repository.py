import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.models.country import Country, GovernmentType, Alliance
from worldwise_core.services.country_repository import CountryRepository


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        # Seed test data
        countries = [
            CountryDB(
                iso_code="US", name="United States", official_name="United States of America",
                capital="Washington, D.C.", region="Americas", subregion="Northern America",
                population=331000000, area_km2=9833520, government_type="federal_republic",
                languages='["English"]', currency="USD", latitude=38.8951, longitude=-77.0364,
                alliances='["NATO", "UN", "G7", "G20"]'
            ),
            CountryDB(
                iso_code="FR", name="France", official_name="French Republic",
                capital="Paris", region="Europe", subregion="Western Europe",
                population=67390000, area_km2=643801, government_type="federal_republic",
                languages='["French"]', currency="EUR", latitude=48.8566, longitude=2.3522,
                alliances='["NATO", "UN", "EU", "G7", "G20"]'
            ),
            CountryDB(
                iso_code="CN", name="China", official_name="People's Republic of China",
                capital="Beijing", region="Asia", subregion="Eastern Asia",
                population=1400000000, area_km2=9596960, government_type="communist",
                languages='["Mandarin"]', currency="CNY", latitude=39.9042, longitude=116.4074,
                alliances='["UN", "BRICS", "G20"]'
            ),
        ]
        for c in countries:
            session.add(c)
        session.commit()
        yield session


def test_get_all_countries(db_session):
    repo = CountryRepository(db_session)
    countries = repo.get_all()
    assert len(countries) == 3


def test_get_country_by_code(db_session):
    repo = CountryRepository(db_session)
    country = repo.get_by_code("FR")
    assert country is not None
    assert country.name == "France"


def test_get_country_not_found(db_session):
    repo = CountryRepository(db_session)
    country = repo.get_by_code("XX")
    assert country is None


def test_search_by_name(db_session):
    repo = CountryRepository(db_session)
    results = repo.search_by_name("united")
    assert len(results) == 1
    assert results[0].name == "United States"


def test_filter_by_region(db_session):
    repo = CountryRepository(db_session)
    results = repo.filter_by_region("Europe")
    assert len(results) == 1
    assert results[0].name == "France"


def test_filter_by_alliance(db_session):
    repo = CountryRepository(db_session)
    results = repo.filter_by_alliance(Alliance.NATO)
    assert len(results) == 2
    names = [c.name for c in results]
    assert "United States" in names
    assert "France" in names


def test_filter_by_government_type(db_session):
    repo = CountryRepository(db_session)
    results = repo.filter_by_government_type(GovernmentType.COMMUNIST)
    assert len(results) == 1
    assert results[0].name == "China"
