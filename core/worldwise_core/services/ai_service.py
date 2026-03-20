import json
from typing import Optional
from pydantic import BaseModel, Field
from anthropic import Anthropic

from worldwise_core.models.country import Country, GovernmentType, Alliance, TerritoryType
from worldwise_core.services.prompts import (
    SYSTEM_PROMPT,
    USER_PROMPT_TEMPLATE,
    IDENTIFY_COUNTRIES_PROMPT,
    GENERATE_COUNTRY_DATA_PROMPT,
    IS_DATABASE_QUERY_PROMPT,
    DATABASE_CONTEXT_TEMPLATE,
    IS_ADD_COUNTRIES_REQUEST_PROMPT,
    EXTRACT_COUNTRIES_TO_ADD_PROMPT,
    GENERATE_DISHES_PROMPT,
)


class AIResponse(BaseModel):
    answer: str = Field(..., description="The AI's response")
    confidence: float = Field(default=0.8, ge=0, le=1, description="Confidence level")
    sources: list[str] = Field(default_factory=list, description="Data sources used")


class DishAIData(BaseModel):
    name: str = Field(..., description="Dish name")
    recipe: Optional[str] = Field(None, description="Recipe text")


class CountryDishesAIResponse(BaseModel):
    national_dish: DishAIData
    popular_dishes: list[DishAIData] = Field(default_factory=list)


class AIService:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6"):
        self.api_key = api_key
        self.model = model
        self._client: Optional[Anthropic] = None

    @property
    def client(self) -> Anthropic:
        if self._client is None:
            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def _messages_create(self, *, method_name: str, hypothesis_id: str, **kwargs):
        """
        Wrapper for Anthropic calls.

        If the configured model isn't available for the user's API key
        (e.g. 404 not_found_error), automatically fall back to the first
        model that is available in `client.models.list()`.
        """
        requested_model = kwargs.get("model", self.model)
        try:
            return self.client.messages.create(**kwargs)
        except Exception as e:
            # If the configured model isn't available for the provided API key,
            # try the first available model from the account.
            if "not_found_error" in str(e) and requested_model:
                try:
                    models = self.client.models.list()
                    candidates = getattr(models, "data", []) or []
                    fallback_model = None
                    for m in candidates:
                        m_id = getattr(m, "id", None)
                        if m_id:
                            fallback_model = m_id
                            break

                    if fallback_model and fallback_model != requested_model:
                        kwargs["model"] = fallback_model
                        return self.client.messages.create(**kwargs)
                except Exception:
                    pass

            raise

    def _build_country_context(self, countries: list[Country]) -> str:
        """Build context string from country data."""
        if not countries:
            return "No specific country data provided."

        context_parts = []
        for country in countries:
            # Territory type label
            type_label = ""
            if country.territory_type != TerritoryType.SOVEREIGN_STATE:
                type_label = f" [{country.territory_type.value.replace('_', ' ').title()}]"
            
            parts = [
                f"**{country.name}**{type_label} ({country.official_name})",
                f"  - Capital: {country.capital}",
                f"  - Region: {country.region}, {country.subregion}",
                f"  - Population: {country.population:,}",
                f"  - Area: {country.area_km2:,.0f} km²",
                f"  - Government: {country.government_type.value}",
                f"  - Languages: {', '.join(country.languages)}",
                f"  - Currency: {country.currency}",
            ]
            if country.parent_country:
                parts.append(f"  - Parent Country: {country.parent_country}")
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

    def _build_database_summary(self, countries: list[Country]) -> str:
        """Build a concise summary of all countries for database queries."""
        if not countries:
            return "The database is currently empty."
        
        # Separate sovereign states from territories
        sovereign = [c for c in countries if c.territory_type == TerritoryType.SOVEREIGN_STATE]
        territories = [c for c in countries if c.territory_type != TerritoryType.SOVEREIGN_STATE]
        
        summary_parts = []
        
        if sovereign:
            summary_parts.append(f"**Sovereign States ({len(sovereign)}):**")
            for country in sovereign:
                alliances_str = ", ".join(a.value for a in country.alliances) if country.alliances else "None"
                summary_parts.append(
                    f"• {country.flag_emoji or '🏳️'} {country.name} ({country.iso_code}) - "
                    f"{country.region}, Pop: {country.population:,}, "
                    f"Gov: {country.government_type.value}, Alliances: {alliances_str}"
                )
        
        if territories:
            summary_parts.append(f"\n**Territories & Regions ({len(territories)}):**")
            for country in territories:
                type_label = country.territory_type.value.replace('_', ' ').title()
                parent_str = f" (of {country.parent_country})" if country.parent_country else ""
                summary_parts.append(
                    f"• {country.flag_emoji or '🏳️'} {country.name} ({country.iso_code}) - "
                    f"{type_label}{parent_str}, {country.region}, Pop: {country.population:,}"
                )
        
        return "\n".join(summary_parts)

    def is_database_query(self, question: str) -> bool:
        """Check if a question requires database-wide context."""
        prompt = IS_DATABASE_QUERY_PROMPT.format(question=question)
        
        response = self._messages_create(
            method_name="is_database_query",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}],
        )
        
        result = response.content[0].text.strip().lower()
        return result == "true"

    def is_add_countries_request(self, question: str) -> bool:
        """Check if this is a request to add countries to the database."""
        prompt = IS_ADD_COUNTRIES_REQUEST_PROMPT.format(question=question)
        
        response = self._messages_create(
            method_name="is_add_countries_request",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}],
        )
        
        result = response.content[0].text.strip().lower()
        return result == "true"

    def extract_countries_to_add(self, question: str) -> list[str]:
        """Extract country names from an add request."""
        prompt = EXTRACT_COUNTRIES_TO_ADD_PROMPT.format(question=question)
        
        response = self._messages_create(
            method_name="extract_countries_to_add",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )
        
        try:
            text = response.content[0].text.strip()
            # Handle potential markdown code blocks
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            countries = json.loads(text)
            return countries if isinstance(countries, list) else []
        except (json.JSONDecodeError, IndexError):
            return []

    def ask_with_database_context(
        self,
        question: str,
        all_countries: list[Country],
    ) -> AIResponse:
        """Answer a question with full database context."""
        summary = self._build_database_summary(all_countries)
        user_message = DATABASE_CONTEXT_TEMPLATE.format(
            count=len(all_countries),
            summary=summary,
            question=question,
        )
        
        response = self._messages_create(
            method_name="ask_with_database_context",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        
        answer = response.content[0].text
        return AIResponse(
            answer=answer,
            confidence=0.95,
            sources=["database_query", f"{len(all_countries)}_countries"],
        )

    def ask(
        self,
        question: str,
        countries: Optional[list[Country]] = None,
        conversation_history: Optional[list[dict]] = None,
    ) -> AIResponse:
        """Ask a question about countries with optional conversation history."""
        context = self._build_country_context(countries or [])
        user_message = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question,
        )

        # Build messages list with conversation history
        messages = []
        
        # Include conversation history if provided
        if conversation_history:
            for msg in conversation_history:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"],
                })
        
        # Add the current question
        messages.append({"role": "user", "content": user_message})

        response = self._messages_create(
            method_name="ask",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=messages,
        )

        answer = response.content[0].text
        sources = ["curated_data"] if countries else ["general_knowledge"]
        if conversation_history:
            sources.append("conversation_context")

        return AIResponse(
            answer=answer,
            confidence=0.9 if countries else 0.7,
            sources=sources,
        )

    def identify_countries(self, question: str) -> list[str]:
        """Identify country names mentioned in a question."""
        prompt = IDENTIFY_COUNTRIES_PROMPT.format(question=question)

        response = self._messages_create(
            method_name="identify_countries",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            text = response.content[0].text.strip()
            # Handle potential markdown code blocks
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            countries = json.loads(text)
            return countries if isinstance(countries, list) else []
        except (json.JSONDecodeError, IndexError):
            return []

    def generate_country_data(self, country_name: str) -> Optional[Country]:
        """Generate comprehensive country data using AI."""
        prompt = GENERATE_COUNTRY_DATA_PROMPT.format(country_name=country_name)

        response = self._messages_create(
            method_name="generate_country_data",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            text = response.content[0].text.strip()
            # Handle potential markdown code blocks
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()

            data = json.loads(text)

            # Parse government type
            gov_type_str = data.get("government_type", "other").lower().replace(" ", "_")
            try:
                gov_type = GovernmentType(gov_type_str)
            except ValueError:
                gov_type = GovernmentType.OTHER

            # Parse territory type
            territory_type_str = data.get("territory_type", "sovereign_state").lower().replace(" ", "_")
            try:
                territory_type = TerritoryType(territory_type_str)
            except ValueError:
                territory_type = TerritoryType.SOVEREIGN_STATE

            # Parse alliances - only keep valid ones
            valid_alliances = []
            for alliance_str in data.get("alliances", []):
                try:
                    valid_alliances.append(Alliance(alliance_str))
                except ValueError:
                    pass  # Skip invalid alliances

            return Country(
                iso_code=data["iso_code"].upper(),
                name=data["name"],
                official_name=data["official_name"],
                capital=data["capital"],
                region=data["region"],
                subregion=data["subregion"],
                population=int(data["population"]),
                area_km2=float(data["area_km2"]),
                government_type=gov_type,
                languages=data.get("languages", []),
                currency=data["currency"],
                latitude=float(data["latitude"]),
                longitude=float(data["longitude"]),
                territory_type=territory_type,
                parent_country=data.get("parent_country"),
                alliances=valid_alliances,
                bordering_countries=data.get("bordering_countries", []),
                head_of_state=data.get("head_of_state"),
                head_of_state_image_url=data.get("head_of_state_image_url"),
                head_of_government=data.get("head_of_government"),
                head_of_government_image_url=data.get("head_of_government_image_url"),
                flag_emoji=data.get("flag_emoji"),
                interesting_facts=data.get("interesting_facts", []),
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            # Log error in production; for now return None
            print(f"Failed to generate country data for {country_name}: {e}")
            return None

    def generate_country_dishes(self, country_name: str) -> Optional[CountryDishesAIResponse]:
        """Generate a country's national and popular dishes with recipes."""
        prompt = GENERATE_DISHES_PROMPT.format(country_name=country_name)

        response = self._messages_create(
            method_name="generate_country_dishes",
            hypothesis_id="H1",
            model=self.model,
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            text = response.content[0].text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()

            data = json.loads(text)
            parsed = CountryDishesAIResponse(**data)

            # Ensure popular list doesn't duplicate national dish by name.
            national_name = parsed.national_dish.name.strip().lower()
            unique_popular = []
            seen = {national_name}
            for dish in parsed.popular_dishes:
                name_key = dish.name.strip().lower()
                if name_key and name_key not in seen:
                    seen.add(name_key)
                    unique_popular.append(dish)

            parsed.popular_dishes = unique_popular
            return parsed
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Failed to generate dishes for {country_name}: {e}")
            return None
