from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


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
    name: str = Field(..., description="Common name of the country")
    official_name: str = Field(..., description="Official full name")
    capital: str = Field(..., description="Capital city")
    region: str = Field(..., description="Geographic region (e.g., Europe, Asia)")
    subregion: str = Field(..., description="Geographic subregion")
    population: int = Field(..., ge=0, description="Current population")
    area_km2: float = Field(..., ge=0, description="Area in square kilometers")
    government_type: GovernmentType = Field(..., description="Type of government")
    languages: list[str] = Field(default_factory=list, description="Official and spoken languages")
    currency: str = Field(..., description="Currency code")
    latitude: float = Field(..., ge=-90, le=90, description="Capital latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Capital longitude")

    # Optional fields
    alliances: list[Alliance] = Field(default_factory=list, description="International alliances")
    bordering_countries: list[str] = Field(default_factory=list, description="ISO codes of bordering countries")
    head_of_state: Optional[str] = Field(None, description="Current head of state")
    head_of_government: Optional[str] = Field(None, description="Current head of government")
    flag_emoji: Optional[str] = Field(None, description="Flag emoji")
    interesting_facts: list[str] = Field(default_factory=list, description="Notable facts about the country")

    @property
    def is_nato_member(self) -> bool:
        return Alliance.NATO in self.alliances

    @property
    def is_eu_member(self) -> bool:
        return Alliance.EU in self.alliances

    model_config = ConfigDict(use_enum_values=False)
