from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class TerritoryType(str, Enum):
    """Classification of places - countries vs territories vs regions."""
    SOVEREIGN_STATE = "sovereign_state"          # Fully recognized independent countries
    DISPUTED_TERRITORY = "disputed_territory"    # Tibet, Taiwan, Western Sahara, Kosovo
    DEPENDENT_TERRITORY = "dependent_territory"  # Puerto Rico, Guam, Gibraltar
    AUTONOMOUS_REGION = "autonomous_region"      # Hong Kong, Macau, Catalonia
    SPECIAL_ADMIN = "special_admin"              # Vatican City, etc.


class GovernmentType(str, Enum):
    DEMOCRACY = "democracy"
    MONARCHY = "monarchy"
    CONSTITUTIONAL_MONARCHY = "constitutional_monarchy"
    COMMUNIST = "communist"
    AUTHORITARIAN = "authoritarian"
    THEOCRACY = "theocracy"
    FEDERAL_REPUBLIC = "federal_republic"
    PARLIAMENTARY = "parliamentary"
    OTHER = "other"


class Alliance(str, Enum):
    NATO = "NATO"
    UN = "UN"
    EU = "EU"
    ASEAN = "ASEAN"
    AU = "AU"  # African Union
    BRICS = "BRICS"
    G7 = "G7"
    G20 = "G20"
    COMMONWEALTH = "Commonwealth"


class Country(BaseModel):
    iso_code: str = Field(..., min_length=2, max_length=3, description="ISO 3166-1 alpha-2 or alpha-3 code")
    name: str = Field(..., description="Common name of the country/territory")
    official_name: str = Field(..., description="Official full name")
    capital: str = Field(..., description="Capital city or administrative center")
    region: str = Field(..., description="Geographic region (e.g., Europe, Asia)")
    subregion: str = Field(..., description="Geographic subregion")
    population: int = Field(..., ge=0, description="Current population")
    area_km2: float = Field(..., ge=0, description="Area in square kilometers")
    government_type: GovernmentType = Field(..., description="Type of government")
    languages: list[str] = Field(default_factory=list, description="Official and spoken languages")
    currency: str = Field(..., description="Currency code")
    latitude: float = Field(..., ge=-90, le=90, description="Capital latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Capital longitude")

    # Territory classification
    territory_type: TerritoryType = Field(
        default=TerritoryType.SOVEREIGN_STATE,
        description="Classification: sovereign state, disputed territory, etc."
    )
    parent_country: Optional[str] = Field(
        None,
        description="ISO code of parent country (e.g., CN for Tibet, US for Puerto Rico)"
    )

    # Optional fields
    alliances: list[Alliance] = Field(default_factory=list, description="International alliances")
    bordering_countries: list[str] = Field(default_factory=list, description="ISO codes of bordering countries")
    head_of_state: Optional[str] = Field(None, description="Current head of state")
    head_of_state_image_url: Optional[str] = Field(None, description="URL to head of state portrait image")
    head_of_government: Optional[str] = Field(None, description="Current head of government")
    head_of_government_image_url: Optional[str] = Field(None, description="URL to head of government portrait image")
    flag_emoji: Optional[str] = Field(None, description="Flag emoji")
    interesting_facts: list[str] = Field(default_factory=list, description="Notable facts")

    @property
    def is_nato_member(self) -> bool:
        return Alliance.NATO in self.alliances

    @property
    def is_eu_member(self) -> bool:
        return Alliance.EU in self.alliances

    @property
    def is_sovereign(self) -> bool:
        return self.territory_type == TerritoryType.SOVEREIGN_STATE

    @property
    def is_territory(self) -> bool:
        return self.territory_type != TerritoryType.SOVEREIGN_STATE

    model_config = ConfigDict(use_enum_values=False)
