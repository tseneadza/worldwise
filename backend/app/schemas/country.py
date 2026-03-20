from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from worldwise_core.models.country import GovernmentType, Alliance, TerritoryType


class CountryResponse(BaseModel):
    """Response model for a single country."""

    iso_code: str = Field(..., description="ISO 3166-1 alpha-2 or alpha-3 code")
    name: str = Field(..., description="Common name of the country")
    official_name: str = Field(..., description="Official full name")
    capital: str = Field(..., description="Capital city")
    region: str = Field(..., description="Geographic region")
    subregion: str = Field(..., description="Geographic subregion")
    population: int = Field(..., description="Current population")
    area_km2: float = Field(..., description="Area in square kilometers")
    government_type: GovernmentType = Field(..., description="Type of government")
    languages: list[str] = Field(..., description="Official and spoken languages")
    currency: str = Field(..., description="Currency code")
    latitude: float = Field(..., description="Capital latitude")
    longitude: float = Field(..., description="Capital longitude")
    territory_type: TerritoryType = Field(
        default=TerritoryType.SOVEREIGN_STATE,
        description="Classification: sovereign state, disputed territory, etc."
    )
    parent_country: Optional[str] = Field(
        None, description="ISO code of parent country for territories"
    )
    alliances: list[Alliance] = Field(default_factory=list, description="International alliances")
    bordering_countries: list[str] = Field(default_factory=list, description="ISO codes of bordering countries")
    head_of_state: Optional[str] = Field(None, description="Current head of state")
    head_of_state_image_url: Optional[str] = Field(None, description="URL to head of state portrait")
    head_of_government: Optional[str] = Field(None, description="Current head of government")
    head_of_government_image_url: Optional[str] = Field(None, description="URL to head of government portrait")
    flag_emoji: Optional[str] = Field(None, description="Flag emoji")
    interesting_facts: list[str] = Field(default_factory=list, description="Notable facts")
    is_nato_member: bool = Field(..., description="NATO membership status")
    is_eu_member: bool = Field(..., description="EU membership status")
    is_sovereign: bool = Field(..., description="Is a fully recognized sovereign state")
    is_territory: bool = Field(..., description="Is a territory (not a sovereign state)")

    model_config = ConfigDict(from_attributes=True)


class CountryListResponse(BaseModel):
    """Response model for a list of countries."""

    countries: list[CountryResponse] = Field(..., description="List of countries")
    total: int = Field(..., description="Total number of countries")


class DishResponse(BaseModel):
    """Dish data for a country."""

    dish_name: str = Field(..., description="Dish name")
    dish_role: str = Field(..., description="Role: national or popular")
    recipe: Optional[str] = Field(None, description="Recipe text")


class CountryDishesResponse(BaseModel):
    """Response model for country dish drilldown."""

    iso_code: str = Field(..., description="ISO 3166-1 alpha code")
    national_dish: Optional[DishResponse] = Field(None, description="The national dish")
    popular_dishes: list[DishResponse] = Field(default_factory=list, description="Other popular dishes")


class ConversationMessage(BaseModel):
    """A single message in a conversation."""

    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")


class AIAskRequest(BaseModel):
    """Request model for AI ask endpoint."""

    question: str = Field(..., min_length=1, max_length=1000, description="Question to ask")
    country_codes: Optional[list[str]] = Field(
        None, description="Optional ISO codes to provide context"
    )
    conversation_history: Optional[list[ConversationMessage]] = Field(
        None, description="Previous messages in the conversation for context"
    )


class AIAskResponse(BaseModel):
    """Response model for AI ask endpoint."""

    answer: str = Field(..., description="AI response")
    confidence: float = Field(..., ge=0, le=1, description="Confidence level")
    sources: list[str] = Field(default_factory=list, description="Data sources used")


class ErrorResponse(BaseModel):
    """Standard error response model."""

    detail: str = Field(..., description="Error message")
