from typing import Optional
from pydantic import BaseModel, Field
from anthropic import Anthropic

from worldwise_core.models.country import Country
from worldwise_core.services.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


class AIResponse(BaseModel):
    answer: str = Field(..., description="The AI's response")
    confidence: float = Field(default=0.8, ge=0, le=1, description="Confidence level")
    sources: list[str] = Field(default_factory=list, description="Data sources used")


class AIService:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self.api_key = api_key
        self.model = model
        self._client: Optional[Anthropic] = None

    @property
    def client(self) -> Anthropic:
        if self._client is None:
            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def _build_country_context(self, countries: list[Country]) -> str:
        """Build context string from country data."""
        if not countries:
            return "No specific country data provided."

        context_parts = []
        for country in countries:
            parts = [
                f"**{country.name}** ({country.official_name})",
                f"  - Capital: {country.capital}",
                f"  - Region: {country.region}, {country.subregion}",
                f"  - Population: {country.population:,}",
                f"  - Area: {country.area_km2:,.0f} km²",
                f"  - Government: {country.government_type.value}",
                f"  - Languages: {', '.join(country.languages)}",
                f"  - Currency: {country.currency}",
            ]
            if country.alliances:
                parts.append(f"  - Alliances: {', '.join(a.value for a in country.alliances)}")
            if country.head_of_state:
                parts.append(f"  - Head of State: {country.head_of_state}")
            if country.head_of_government:
                parts.append(f"  - Head of Government: {country.head_of_government}")
            if country.interesting_facts:
                parts.append(f"  - Facts: {'; '.join(country.interesting_facts)}")

            context_parts.append("\n".join(parts))

        return "\n\n".join(context_parts)

    def ask(
        self,
        question: str,
        countries: Optional[list[Country]] = None,
    ) -> AIResponse:
        """Ask a question about countries."""
        context = self._build_country_context(countries or [])
        user_message = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question,
        )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        answer = response.content[0].text
        sources = ["curated_data"] if countries else ["general_knowledge"]

        return AIResponse(
            answer=answer,
            confidence=0.9 if countries else 0.7,
            sources=sources,
        )
