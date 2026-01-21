import pytest
from unittest.mock import Mock, patch

from worldwise_core.services.ai_service import AIService, AIResponse
from worldwise_core.models.country import Country, GovernmentType


@pytest.fixture
def sample_countries():
    return [
        Country(
            iso_code="FR", name="France", official_name="French Republic",
            capital="Paris", region="Europe", subregion="Western Europe",
            population=67390000, area_km2=643801, government_type=GovernmentType.FEDERAL_REPUBLIC,
            languages=["French"], currency="EUR", latitude=48.8566, longitude=2.3522,
        ),
        Country(
            iso_code="DE", name="Germany", official_name="Federal Republic of Germany",
            capital="Berlin", region="Europe", subregion="Western Europe",
            population=83240000, area_km2=357022, government_type=GovernmentType.FEDERAL_REPUBLIC,
            languages=["German"], currency="EUR", latitude=52.5200, longitude=13.4050,
        ),
    ]


def test_ai_response_model():
    response = AIResponse(
        answer="Paris is the capital of France.",
        confidence=0.95,
        sources=["curated_data"],
    )
    assert response.answer == "Paris is the capital of France."
    assert response.confidence == 0.95


def test_build_context_from_countries(sample_countries):
    service = AIService(api_key="test")
    context = service._build_country_context(sample_countries)
    assert "France" in context
    assert "Germany" in context
    assert "Paris" in context
    assert "Berlin" in context


@patch("worldwise_core.services.ai_service.Anthropic")
def test_ask_question_calls_api(mock_anthropic, sample_countries):
    mock_client = Mock()
    mock_anthropic.return_value = mock_client
    mock_client.messages.create.return_value = Mock(
        content=[Mock(text="Paris is the capital of France.")]
    )

    service = AIService(api_key="test")
    response = service.ask(
        question="What is the capital of France?",
        countries=sample_countries,
    )

    assert response.answer == "Paris is the capital of France."
    mock_client.messages.create.assert_called_once()
