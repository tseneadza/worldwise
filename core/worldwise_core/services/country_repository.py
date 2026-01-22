from typing import Optional
from sqlalchemy.orm import Session

from worldwise_core.models.country import Country, GovernmentType, Alliance
from worldwise_core.models.database import CountryDB


class CountryRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[Country]:
        results = self.session.query(CountryDB).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def get_by_code(self, iso_code: str) -> Optional[Country]:
        result = self.session.query(CountryDB).filter(
            CountryDB.iso_code == iso_code.upper()
        ).first()
        return result.to_pydantic() if result else None

    def search_by_name(self, query: str) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.name.ilike(f"%{query}%")
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def filter_by_region(self, region: str) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.region.ilike(f"%{region}%")
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def filter_by_alliance(self, alliance: Alliance) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.alliances.contains(f'"{alliance.value}"')
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def filter_by_government_type(self, gov_type: GovernmentType) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.government_type == gov_type.value
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def get_nato_members(self) -> list[Country]:
        return self.filter_by_alliance(Alliance.NATO)

    def get_eu_members(self) -> list[Country]:
        return self.filter_by_alliance(Alliance.EU)

    def create(self, country: Country) -> Country:
        """Add a new country to the database."""
        db_country = CountryDB.from_pydantic(country)
        self.session.add(db_country)
        self.session.commit()
        self.session.refresh(db_country)
        return db_country.to_pydantic()

    def exists(self, iso_code: str) -> bool:
        """Check if a country exists by ISO code."""
        return self.session.query(CountryDB).filter(
            CountryDB.iso_code == iso_code.upper()
        ).first() is not None

    def search_by_name_exact(self, name: str) -> Optional[Country]:
        """Find country by exact name match (case-insensitive)."""
        result = self.session.query(CountryDB).filter(
            CountryDB.name.ilike(name)
        ).first()
        return result.to_pydantic() if result else None
