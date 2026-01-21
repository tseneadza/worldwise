import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.data.seed import seed_database, get_seed_data


def test_get_seed_data():
    data = get_seed_data()
    assert len(data) >= 10  # At least 10 countries for MVP
    assert any(c["iso_code"] == "US" for c in data)
    assert any(c["iso_code"] == "FR" for c in data)


def test_seed_database():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        count = seed_database(session)
        assert count >= 10

        # Verify data was inserted
        result = session.query(CountryDB).filter_by(iso_code="US").first()
        assert result is not None
        assert result.name == "United States"
