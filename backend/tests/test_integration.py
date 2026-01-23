"""
Integration tests for WorldWise API.

These tests verify the full stack integration between:
- API endpoints
- Database operations
- Country repository
- AI service interactions (mocked)
"""
import pytest
from unittest.mock import Mock, patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.models.country import Country, GovernmentType, Alliance, TerritoryType

from app.routes import countries, ai


# Test database URL
TEST_DATABASE_URL = "sqlite:///:memory:"


def create_test_country_db(
    iso_code: str,
    name: str,
    region: str = "Test Region",
    subregion: str = "Test Subregion",
    population: int = 1000000,
    alliances: str = '[]',
    territory_type: str = "sovereign_state",
    parent_country: str | None = None,
) -> CountryDB:
    """Helper to create test CountryDB instances."""
    return CountryDB(
        iso_code=iso_code,
        name=name,
        official_name=f"{name} Official",
        capital=f"{name} City",
        region=region,
        subregion=subregion,
        population=population,
        area_km2=100000,
        government_type="federal_republic",
        languages='["English"]',
        currency="USD",
        latitude=0.0,
        longitude=0.0,
        alliances=alliances,
        flag_emoji=iso_code,
        territory_type=territory_type,
        parent_country=parent_country,
    )


@pytest.fixture(scope="function")
def test_engine():
    """Create an in-memory SQLite engine for testing."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)


@pytest.fixture
def seeded_engine(test_engine):
    """Engine with pre-seeded test data including territories."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = SessionLocal()
    
    test_data = [
        # Sovereign states
        create_test_country_db(
            "US", "United States", "Americas", "Northern America",
            331000000, '["NATO", "UN", "G7", "G20"]'
        ),
        create_test_country_db(
            "FR", "France", "Europe", "Western Europe",
            67390000, '["NATO", "UN", "EU", "G7", "G20"]'
        ),
        create_test_country_db(
            "CN", "China", "Asia", "Eastern Asia",
            1400000000, '["UN", "BRICS", "G20"]'
        ),
        create_test_country_db(
            "GB", "United Kingdom", "Europe", "Northern Europe",
            67000000, '["NATO", "UN", "G7", "G20"]'
        ),
        # Territories
        create_test_country_db(
            "TIB", "Tibet", "Asia", "Eastern Asia",
            3500000, '[]', "autonomous_region", "CN"
        ),
        create_test_country_db(
            "HK", "Hong Kong", "Asia", "Eastern Asia",
            7500000, '[]', "special_admin", "CN"
        ),
        create_test_country_db(
            "PR", "Puerto Rico", "Americas", "Caribbean",
            3200000, '[]', "dependent_territory", "US"
        ),
    ]
    
    for country in test_data:
        session.add(country)
    session.commit()
    session.close()
    
    return test_engine


@pytest.fixture
def client(seeded_engine):
    """Create a test client with database session override."""
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=seeded_engine
    )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI(title="WorldWise API Test")
    
    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    app.dependency_overrides[countries.get_db] = override_get_db
    app.dependency_overrides[ai.get_db] = override_get_db
    
    app.include_router(countries.router, prefix="/api")
    app.include_router(ai.router, prefix="/api")

    with TestClient(app) as test_client:
        yield test_client


class TestTerritoryTypeFiltering:
    """Integration tests for territory type filtering."""

    def test_list_all_places(self, client):
        """Should return all countries and territories."""
        response = client.get("/api/countries")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 7  # 4 sovereign + 3 territories

    def test_filter_sovereign_states_only(self, client):
        """Should return only sovereign states."""
        response = client.get("/api/countries?territory_type=sovereign_state")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 4
        for country in data["countries"]:
            assert country["territory_type"] == "sovereign_state"

    def test_filter_autonomous_regions(self, client):
        """Should return only autonomous regions."""
        response = client.get("/api/countries?territory_type=autonomous_region")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "Tibet"
        assert data["countries"][0]["parent_country"] == "CN"

    def test_filter_special_admin(self, client):
        """Should return only special administrative regions."""
        response = client.get("/api/countries?territory_type=special_admin")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "Hong Kong"

    def test_filter_dependent_territories(self, client):
        """Should return only dependent territories."""
        response = client.get("/api/countries?territory_type=dependent_territory")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "Puerto Rico"

    def test_combine_region_and_territory_type(self, client):
        """Should filter by both region and territory type."""
        response = client.get("/api/countries?region=Asia&territory_type=sovereign_state")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "China"

    def test_territory_has_parent_country(self, client):
        """Territories should have parent_country field populated."""
        response = client.get("/api/countries/TIB")
        assert response.status_code == 200
        data = response.json()
        assert data["territory_type"] == "autonomous_region"
        assert data["parent_country"] == "CN"


class TestCountryEnsureEndpoint:
    """Integration tests for the /ensure endpoint."""

    def test_ensure_existing_country(self, client):
        """Ensure returns existing country without calling AI."""
        response = client.get("/api/countries/FR/ensure")
        assert response.status_code == 200
        data = response.json()
        assert data["iso_code"] == "FR"
        assert data["name"] == "France"

    def test_ensure_case_insensitive(self, client):
        """Ensure works with lowercase ISO codes."""
        response = client.get("/api/countries/us/ensure")
        assert response.status_code == 200
        data = response.json()
        assert data["iso_code"] == "US"

    def test_ensure_nonexistent_without_ai(self, client):
        """Ensure for non-existent country without AI returns 404 or generates it."""
        # Clear any previous AI service overrides
        from app.routes.countries import get_ai_service
        client.app.dependency_overrides[get_ai_service] = lambda: None
        
        response = client.get("/api/countries/XX/ensure")
        # Without AI service, should return 404
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()


class TestAIIntegration:
    """Integration tests for AI functionality."""

    def test_ai_ask_with_conversation_history(self, client):
        """AI should accept conversation history."""
        mock_service = Mock()
        mock_service.is_add_countries_request.return_value = False
        mock_service.is_database_query.return_value = False
        mock_service.identify_countries.return_value = ["France"]
        mock_service.ask.return_value = Mock(
            answer="France's capital is Paris, as I mentioned.",
            confidence=0.95,
            sources=["curated_data"],
        )

        from app.routes.ai import get_ai_service
        client.app.dependency_overrides[get_ai_service] = lambda: mock_service

        response = client.post(
            "/api/ai/ask",
            json={
                "question": "Tell me more about it",
                "conversation_history": [
                    {"role": "user", "content": "What is the capital of France?"},
                    {"role": "assistant", "content": "The capital of France is Paris."},
                ],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        
        # Verify conversation history was passed
        mock_service.ask.assert_called_once()
        call_args = mock_service.ask.call_args
        assert call_args.kwargs.get("conversation_history") is not None

    def test_ai_database_query_detection(self, client):
        """AI should detect database-wide queries."""
        mock_service = Mock()
        mock_service.is_add_countries_request.return_value = False
        mock_service.is_database_query.return_value = True
        mock_service.ask_with_database_context.return_value = Mock(
            answer="There are 7 places in the database.",
            confidence=0.95,
            sources=["database_query", "7_countries"],
        )

        from app.routes.ai import get_ai_service
        client.app.dependency_overrides[get_ai_service] = lambda: mock_service

        response = client.post(
            "/api/ai/ask",
            json={"question": "How many countries are in the database?"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "7" in data["answer"]
        mock_service.ask_with_database_context.assert_called_once()

    def test_ai_bulk_add_countries(self, client):
        """AI should handle bulk country add requests."""
        mock_service = Mock()
        mock_service.is_add_countries_request.return_value = True
        mock_service.extract_countries_to_add.return_value = ["Germany", "Italy"]
        
        # Mock generate_country_data for each country
        def mock_generate(name):
            code = {"Germany": "DE", "Italy": "IT"}.get(name, "XX")
            return Country(
                iso_code=code,
                name=name,
                official_name=f"{name} Republic",
                capital=f"{name} City",
                region="Europe",
                subregion="Western Europe",
                population=80000000,
                area_km2=350000,
                government_type=GovernmentType.FEDERAL_REPUBLIC,
                languages=["German" if name == "Germany" else "Italian"],
                currency="EUR",
                latitude=50.0,
                longitude=10.0,
                territory_type=TerritoryType.SOVEREIGN_STATE,
                alliances=[],
                bordering_countries=[],
                interesting_facts=[],
                flag_emoji="🇩🇪" if name == "Germany" else "🇮🇹",
            )
        
        mock_service.generate_country_data.side_effect = mock_generate

        from app.routes.ai import get_ai_service
        client.app.dependency_overrides[get_ai_service] = lambda: mock_service

        response = client.post(
            "/api/ai/ask",
            json={"question": "Add Germany and Italy to the database"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "Successfully added" in data["answer"]
        assert "bulk_add" in data["sources"]


class TestSearchIntegration:
    """Integration tests for search functionality."""

    def test_search_finds_territories(self, client):
        """Search should find territories by name."""
        response = client.get("/api/countries/search?q=Tibet")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "Tibet"

    def test_search_partial_match(self, client):
        """Search should match partial names."""
        response = client.get("/api/countries/search?q=Hong")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "Hong Kong"

    def test_search_case_insensitive(self, client):
        """Search should be case-insensitive."""
        response = client.get("/api/countries/search?q=FRANCE")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "France"


class TestAllianceFiltering:
    """Integration tests for alliance filtering with territories."""

    def test_nato_filter_excludes_territories(self, client):
        """NATO filter should only return sovereign members."""
        response = client.get("/api/countries?nato=true")
        assert response.status_code == 200
        data = response.json()
        # Only US, FR, GB are NATO members
        assert data["total"] == 3
        names = [c["name"] for c in data["countries"]]
        assert "United States" in names
        assert "France" in names
        assert "United Kingdom" in names

    def test_eu_filter(self, client):
        """EU filter should return only EU members."""
        response = client.get("/api/countries?eu=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "France"


class TestResponseFieldValidation:
    """Integration tests for response field validation."""

    def test_country_response_includes_territory_fields(self, client):
        """Country response should include territory_type and parent_country."""
        response = client.get("/api/countries/TIB")
        assert response.status_code == 200
        data = response.json()
        
        assert "territory_type" in data
        assert "parent_country" in data
        assert data["territory_type"] == "autonomous_region"
        assert data["parent_country"] == "CN"

    def test_sovereign_state_has_null_parent(self, client):
        """Sovereign states should have null parent_country."""
        response = client.get("/api/countries/US")
        assert response.status_code == 200
        data = response.json()
        
        assert data["territory_type"] == "sovereign_state"
        assert data["parent_country"] is None

    def test_list_response_includes_territory_fields(self, client):
        """List response should include territory fields for all items."""
        response = client.get("/api/countries")
        assert response.status_code == 200
        data = response.json()
        
        for country in data["countries"]:
            assert "territory_type" in country
            assert "parent_country" in country


class TestEndToEndWorkflow:
    """End-to-end workflow tests."""

    def test_browse_countries_then_filter_territories(self, client):
        """User browses all, then filters to territories only."""
        # Step 1: Get all
        response = client.get("/api/countries")
        assert response.status_code == 200
        all_data = response.json()
        assert all_data["total"] == 7

        # Step 2: Filter to territories (non-sovereign)
        response = client.get("/api/countries?territory_type=autonomous_region")
        auto_data = response.json()
        assert auto_data["total"] == 1
        
        response = client.get("/api/countries?territory_type=special_admin")
        special_data = response.json()
        assert special_data["total"] == 1
        
        response = client.get("/api/countries?territory_type=dependent_territory")
        dep_data = response.json()
        assert dep_data["total"] == 1

    def test_search_and_view_detail(self, client):
        """User searches for a country and views its details."""
        # Search
        response = client.get("/api/countries/search?q=united")
        assert response.status_code == 200
        search_data = response.json()
        assert search_data["total"] >= 1
        
        iso_code = search_data["countries"][0]["iso_code"]
        
        # View detail
        response = client.get(f"/api/countries/{iso_code}")
        assert response.status_code == 200
        detail_data = response.json()
        assert detail_data["iso_code"] == iso_code
        assert "population" in detail_data
        assert "capital" in detail_data

    def test_filter_by_region_then_alliance(self, client):
        """User filters by region, then by alliance."""
        # Filter Europe
        response = client.get("/api/countries?region=Europe")
        assert response.status_code == 200
        europe_data = response.json()
        assert europe_data["total"] == 2  # France, UK
        
        # Then NATO in Europe
        response = client.get("/api/countries?region=Europe&nato=true")
        nato_europe = response.json()
        assert nato_europe["total"] == 2
