import json
from typing import Optional

from sqlalchemy import String, Integer, Float, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from worldwise_core.models.country import Country, GovernmentType, Alliance, TerritoryType


class Base(DeclarativeBase):
    pass


class CountryDB(Base):
    __tablename__ = "countries"

    iso_code: Mapped[str] = mapped_column(String(3), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    official_name: Mapped[str] = mapped_column(String(200), nullable=False)
    capital: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    subregion: Mapped[str] = mapped_column(String(50), nullable=False)
    population: Mapped[int] = mapped_column(Integer, nullable=False)
    area_km2: Mapped[float] = mapped_column(Float, nullable=False)
    government_type: Mapped[str] = mapped_column(String(50), nullable=False)
    languages: Mapped[str] = mapped_column(Text, nullable=False)  # JSON array
    currency: Mapped[str] = mapped_column(String(10), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    # Territory classification
    territory_type: Mapped[str] = mapped_column(
        String(30), nullable=False, default="sovereign_state", index=True
    )
    parent_country: Mapped[Optional[str]] = mapped_column(String(3), nullable=True)

    # Optional fields stored as JSON strings
    alliances: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    bordering_countries: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    head_of_state: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    head_of_state_image_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    head_of_government: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    head_of_government_image_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    flag_emoji: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    interesting_facts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def to_pydantic(self) -> Country:
        return Country(
            iso_code=self.iso_code,
            name=self.name,
            official_name=self.official_name,
            capital=self.capital,
            region=self.region,
            subregion=self.subregion,
            population=self.population,
            area_km2=self.area_km2,
            government_type=GovernmentType(self.government_type),
            languages=json.loads(self.languages) if self.languages else [],
            currency=self.currency,
            latitude=self.latitude,
            longitude=self.longitude,
            territory_type=TerritoryType(self.territory_type) if self.territory_type else TerritoryType.SOVEREIGN_STATE,
            parent_country=self.parent_country,
            alliances=[Alliance(a) for a in json.loads(self.alliances)] if self.alliances else [],
            bordering_countries=json.loads(self.bordering_countries) if self.bordering_countries else [],
            head_of_state=self.head_of_state,
            head_of_state_image_url=self.head_of_state_image_url,
            head_of_government=self.head_of_government,
            head_of_government_image_url=self.head_of_government_image_url,
            flag_emoji=self.flag_emoji,
            interesting_facts=json.loads(self.interesting_facts) if self.interesting_facts else [],
        )

    @classmethod
    def from_pydantic(cls, country: Country) -> "CountryDB":
        return cls(
            iso_code=country.iso_code,
            name=country.name,
            official_name=country.official_name,
            capital=country.capital,
            region=country.region,
            subregion=country.subregion,
            population=country.population,
            area_km2=country.area_km2,
            government_type=country.government_type.value,
            languages=json.dumps(country.languages),
            currency=country.currency,
            latitude=country.latitude,
            longitude=country.longitude,
            territory_type=country.territory_type.value,
            parent_country=country.parent_country,
            alliances=json.dumps([a.value for a in country.alliances]) if country.alliances else None,
            bordering_countries=json.dumps(country.bordering_countries) if country.bordering_countries else None,
            head_of_state=country.head_of_state,
            head_of_state_image_url=country.head_of_state_image_url,
            head_of_government=country.head_of_government,
            head_of_government_image_url=country.head_of_government_image_url,
            flag_emoji=country.flag_emoji,
            interesting_facts=json.dumps(country.interesting_facts) if country.interesting_facts else None,
        )


class DishDB(Base):
    __tablename__ = "country_dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso_code: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    dish_name: Mapped[str] = mapped_column(String(200), nullable=False)
    dish_role: Mapped[str] = mapped_column(String(20), nullable=False, index=True)  # national|popular
    recipe: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
