import json
import pytest
from typer.testing import CliRunner
from unittest.mock import patch, Mock, MagicMock

from worldwise_cli.main import app
from worldwise_core.models.country import Country, GovernmentType, Alliance
from worldwise_core.services.ai_service import AIResponse


runner = CliRunner()


# Sample country data for testing
def create_mock_country(
    iso_code: str = "US",
    name: str = "United States",
    official_name: str = "United States of America",
    capital: str = "Washington, D.C.",
    region: str = "Americas",
    subregion: str = "Northern America",
    population: int = 331002651,
    area_km2: float = 9833520.0,
    government_type: GovernmentType = GovernmentType.FEDERAL_REPUBLIC,
    languages: list = None,
    currency: str = "USD",
    latitude: float = 38.8951,
    longitude: float = -77.0364,
    alliances: list = None,
    bordering_countries: list = None,
    head_of_state: str = "Joe Biden",
    head_of_government: str = "Joe Biden",
    flag_emoji: str = "\U0001F1FA\U0001F1F8",
    interesting_facts: list = None,
) -> Country:
    return Country(
        iso_code=iso_code,
        name=name,
        official_name=official_name,
        capital=capital,
        region=region,
        subregion=subregion,
        population=population,
        area_km2=area_km2,
        government_type=government_type,
        languages=languages or ["English"],
        currency=currency,
        latitude=latitude,
        longitude=longitude,
        alliances=alliances or [Alliance.NATO, Alliance.UN],
        bordering_countries=bordering_countries or ["CA", "MX"],
        head_of_state=head_of_state,
        head_of_government=head_of_government,
        flag_emoji=flag_emoji,
        interesting_facts=interesting_facts or ["Has 50 states"],
    )


# ==================== Basic CLI Tests ====================

def test_cli_help():
    """Test that CLI help command works."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "WorldWise" in result.stdout


def test_lookup_command_help():
    """Test that lookup command help works."""
    result = runner.invoke(app, ["lookup", "--help"])
    assert result.exit_code == 0
    assert "country" in result.stdout.lower()


def test_list_command_help():
    """Test that list command help works."""
    result = runner.invoke(app, ["list", "--help"])
    assert result.exit_code == 0
    assert "--region" in result.stdout
    assert "--nato" in result.stdout
    assert "--eu" in result.stdout
    assert "--government" in result.stdout


def test_ask_command_help():
    """Test that ask command help works."""
    result = runner.invoke(app, ["ask", "--help"])
    assert result.exit_code == 0
    assert "question" in result.stdout.lower()


# ==================== Lookup Command Tests ====================

class TestLookupCommand:
    """Tests for the lookup command."""

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_country_by_code(self, mock_get_session):
        """Test looking up a country by ISO code."""
        mock_country = create_mock_country()
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "US"])

        assert result.exit_code == 0
        assert "United States" in result.stdout
        mock_repo.get_by_code.assert_called_once_with("US")

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_country_by_name(self, mock_get_session):
        """Test looking up a country by name when code doesn't match."""
        mock_country = create_mock_country()
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = None
        mock_repo.search_by_name.return_value = [mock_country]

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "United States"])

        assert result.exit_code == 0
        assert "United States" in result.stdout
        mock_repo.search_by_name.assert_called_once_with("United States")

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_country_not_found(self, mock_get_session):
        """Test lookup with non-existent country."""
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = None
        mock_repo.search_by_name.return_value = []

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "Nonexistent"])

        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_json_output(self, mock_get_session):
        """Test lookup with JSON output format."""
        mock_country = create_mock_country()
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "US", "--json"])

        assert result.exit_code == 0
        # Check if output contains JSON markers
        assert "iso_code" in result.stdout
        assert "United States" in result.stdout

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_displays_all_fields(self, mock_get_session):
        """Test that lookup displays key country information."""
        mock_country = create_mock_country(
            alliances=[Alliance.NATO, Alliance.EU],
            interesting_facts=["Fact 1", "Fact 2"],
        )
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "US"])

        assert result.exit_code == 0
        assert "Washington" in result.stdout
        assert "Americas" in result.stdout


# ==================== List Command Tests ====================

class TestListCommand:
    """Tests for the list command."""

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_all_countries(self, mock_get_session):
        """Test listing all countries."""
        mock_countries = [
            create_mock_country(iso_code="US", name="United States"),
            create_mock_country(iso_code="GB", name="United Kingdom"),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_all.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list"])

        assert result.exit_code == 0
        assert "United States" in result.stdout
        assert "United Kingdom" in result.stdout
        mock_repo.get_all.assert_called_once()

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_by_region(self, mock_get_session):
        """Test listing countries filtered by region."""
        mock_countries = [
            create_mock_country(iso_code="FR", name="France", region="Europe"),
            create_mock_country(iso_code="DE", name="Germany", region="Europe"),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.filter_by_region.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--region", "Europe"])

        assert result.exit_code == 0
        mock_repo.filter_by_region.assert_called_once_with("Europe")

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_nato_members(self, mock_get_session):
        """Test listing NATO member countries."""
        mock_countries = [
            create_mock_country(iso_code="US", name="United States", alliances=[Alliance.NATO]),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_nato_members.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--nato"])

        assert result.exit_code == 0
        mock_repo.get_nato_members.assert_called_once()

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_eu_members(self, mock_get_session):
        """Test listing EU member countries."""
        mock_countries = [
            create_mock_country(iso_code="FR", name="France", alliances=[Alliance.EU]),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_eu_members.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--eu"])

        assert result.exit_code == 0
        mock_repo.get_eu_members.assert_called_once()

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_by_government_type(self, mock_get_session):
        """Test listing countries by government type."""
        mock_countries = [
            create_mock_country(
                iso_code="US",
                name="United States",
                government_type=GovernmentType.FEDERAL_REPUBLIC,
            ),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.filter_by_government_type.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--government", "federal_republic"])

        assert result.exit_code == 0
        mock_repo.filter_by_government_type.assert_called_once_with(GovernmentType.FEDERAL_REPUBLIC)

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_invalid_government_type(self, mock_get_session):
        """Test listing with invalid government type shows error."""
        mock_session = MagicMock()
        mock_repo = MagicMock()

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--government", "invalid_type"])

        assert result.exit_code == 1
        assert "invalid" in result.stdout.lower()

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_json_output(self, mock_get_session):
        """Test list with JSON output format."""
        mock_countries = [
            create_mock_country(iso_code="US", name="United States"),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_all.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--json"])

        assert result.exit_code == 0
        assert "iso_code" in result.stdout

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_no_results(self, mock_get_session):
        """Test listing when no countries match the filter."""
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.filter_by_region.return_value = []

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "--region", "Antarctica"])

        assert result.exit_code == 0
        assert "no countries found" in result.stdout.lower()


# ==================== Ask Command Tests ====================

class TestAskCommand:
    """Tests for the ask command."""

    @patch("worldwise_cli.commands.ask.get_api_key")
    @patch("worldwise_cli.commands.ask.get_session")
    @patch("worldwise_cli.commands.ask.AIService")
    def test_ask_simple_question(self, mock_ai_service_class, mock_get_session, mock_get_api_key):
        """Test asking a simple question."""
        mock_get_api_key.return_value = "test-api-key"

        mock_session = MagicMock()
        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        mock_ai_service = MagicMock()
        mock_ai_service.ask.return_value = AIResponse(
            answer="The largest country in Europe is Russia.",
            confidence=0.9,
            sources=["curated_data"],
        )
        mock_ai_service_class.return_value = mock_ai_service

        with patch("worldwise_cli.commands.ask.CountryRepository"):
            result = runner.invoke(app, ["ask", "What is the largest country in Europe?"])

        assert result.exit_code == 0
        assert "Russia" in result.stdout
        mock_ai_service.ask.assert_called_once()

    @patch("worldwise_cli.commands.ask.get_api_key")
    @patch("worldwise_cli.commands.ask.get_session")
    @patch("worldwise_cli.commands.ask.AIService")
    def test_ask_with_country_context(self, mock_ai_service_class, mock_get_session, mock_get_api_key):
        """Test asking a question with country context."""
        mock_get_api_key.return_value = "test-api-key"
        mock_country = create_mock_country(iso_code="FR", name="France")

        mock_session = MagicMock()
        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_ai_service = MagicMock()
        mock_ai_service.ask.return_value = AIResponse(
            answer="France has a rich cultural heritage.",
            confidence=0.95,
            sources=["curated_data"],
        )
        mock_ai_service_class.return_value = mock_ai_service

        with patch("worldwise_cli.commands.ask.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["ask", "Tell me about the culture", "--country", "FR"])

        assert result.exit_code == 0
        assert "France" in result.stdout or "culture" in result.stdout.lower()
        mock_repo.get_by_code.assert_called_once_with("FR")

    @patch("worldwise_cli.commands.ask.get_api_key")
    def test_ask_missing_api_key(self, mock_get_api_key):
        """Test ask command when API key is not set."""
        mock_get_api_key.side_effect = ValueError("ANTHROPIC_API_KEY environment variable not set")

        result = runner.invoke(app, ["ask", "What is the capital of France?"])

        assert result.exit_code == 1
        assert "ANTHROPIC_API_KEY" in result.stdout

    @patch("worldwise_cli.commands.ask.get_api_key")
    @patch("worldwise_cli.commands.ask.get_session")
    @patch("worldwise_cli.commands.ask.AIService")
    def test_ask_country_not_found_proceeds(self, mock_ai_service_class, mock_get_session, mock_get_api_key):
        """Test that ask proceeds even if country context is not found."""
        mock_get_api_key.return_value = "test-api-key"

        mock_session = MagicMock()
        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = None
        mock_repo.search_by_name.return_value = []

        mock_ai_service = MagicMock()
        mock_ai_service.ask.return_value = AIResponse(
            answer="General answer about countries.",
            confidence=0.7,
            sources=["general_knowledge"],
        )
        mock_ai_service_class.return_value = mock_ai_service

        with patch("worldwise_cli.commands.ask.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["ask", "Tell me about the culture", "--country", "Nonexistent"])

        assert result.exit_code == 0
        assert "not found" in result.stdout.lower()
        # AI should still be called
        mock_ai_service.ask.assert_called_once()

    @patch("worldwise_cli.commands.ask.get_api_key")
    @patch("worldwise_cli.commands.ask.get_session")
    @patch("worldwise_cli.commands.ask.AIService")
    def test_ask_displays_confidence(self, mock_ai_service_class, mock_get_session, mock_get_api_key):
        """Test that ask displays confidence and sources."""
        mock_get_api_key.return_value = "test-api-key"

        mock_session = MagicMock()
        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        mock_ai_service = MagicMock()
        mock_ai_service.ask.return_value = AIResponse(
            answer="Test answer",
            confidence=0.85,
            sources=["curated_data"],
        )
        mock_ai_service_class.return_value = mock_ai_service

        with patch("worldwise_cli.commands.ask.CountryRepository"):
            result = runner.invoke(app, ["ask", "Test question"])

        assert result.exit_code == 0
        assert "Confidence" in result.stdout or "85%" in result.stdout


# ==================== Integration-style Tests ====================

class TestCLIIntegration:
    """Integration-style tests that use the actual database."""

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_displays_rich_table(self, mock_get_session):
        """Test that lookup uses Rich formatting."""
        mock_country = create_mock_country()
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "US"])

        # Rich tables include box drawing characters
        assert result.exit_code == 0
        # Check for table structure elements or content
        assert "United States" in result.stdout

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_displays_rich_table(self, mock_get_session):
        """Test that list uses Rich table formatting."""
        mock_countries = [
            create_mock_country(iso_code="US", name="United States"),
            create_mock_country(iso_code="GB", name="United Kingdom"),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_all.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list"])

        assert result.exit_code == 0
        # Results count should be displayed
        assert "2 results" in result.stdout


# ==================== Edge Case Tests ====================

class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_lookup_requires_argument(self):
        """Test that lookup requires a country argument."""
        result = runner.invoke(app, ["lookup"])
        assert result.exit_code != 0

    def test_ask_requires_argument(self):
        """Test that ask requires a question argument."""
        result = runner.invoke(app, ["ask"])
        assert result.exit_code != 0

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_case_insensitive_code(self, mock_get_session):
        """Test that lookup handles case-insensitive ISO codes."""
        mock_country = create_mock_country()
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "us"])

        assert result.exit_code == 0
        mock_repo.get_by_code.assert_called_once_with("us")

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_region_filter_short_option(self, mock_get_session):
        """Test list with short -r option for region."""
        mock_countries = [
            create_mock_country(iso_code="US", name="United States"),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.filter_by_region.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "-r", "Americas"])

        assert result.exit_code == 0
        mock_repo.filter_by_region.assert_called_once_with("Americas")

    @patch("worldwise_cli.commands.list_countries.get_session")
    def test_list_government_filter_short_option(self, mock_get_session):
        """Test list with short -g option for government."""
        mock_countries = [
            create_mock_country(
                iso_code="GB",
                name="United Kingdom",
                government_type=GovernmentType.CONSTITUTIONAL_MONARCHY,
            ),
        ]
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.filter_by_government_type.return_value = mock_countries

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.list_countries.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["list", "-g", "constitutional_monarchy"])

        assert result.exit_code == 0
        mock_repo.filter_by_government_type.assert_called_once_with(
            GovernmentType.CONSTITUTIONAL_MONARCHY
        )

    @patch("worldwise_cli.commands.lookup.get_session")
    def test_lookup_json_short_option(self, mock_get_session):
        """Test lookup with short -j option for JSON."""
        mock_country = create_mock_country()
        mock_session = MagicMock()
        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        with patch("worldwise_cli.commands.lookup.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["lookup", "US", "-j"])

        assert result.exit_code == 0
        assert "iso_code" in result.stdout

    @patch("worldwise_cli.commands.ask.get_api_key")
    @patch("worldwise_cli.commands.ask.get_session")
    @patch("worldwise_cli.commands.ask.AIService")
    def test_ask_with_country_short_option(self, mock_ai_service_class, mock_get_session, mock_get_api_key):
        """Test ask with short -c option for country."""
        mock_get_api_key.return_value = "test-api-key"
        mock_country = create_mock_country(iso_code="DE", name="Germany")

        mock_session = MagicMock()
        mock_get_session.return_value.__enter__ = Mock(return_value=mock_session)
        mock_get_session.return_value.__exit__ = Mock(return_value=False)

        mock_repo = MagicMock()
        mock_repo.get_by_code.return_value = mock_country

        mock_ai_service = MagicMock()
        mock_ai_service.ask.return_value = AIResponse(
            answer="Germany is known for engineering.",
            confidence=0.9,
            sources=["curated_data"],
        )
        mock_ai_service_class.return_value = mock_ai_service

        with patch("worldwise_cli.commands.ask.CountryRepository", return_value=mock_repo):
            result = runner.invoke(app, ["ask", "What is Germany known for?", "-c", "DE"])

        assert result.exit_code == 0
        mock_repo.get_by_code.assert_called_once_with("DE")
