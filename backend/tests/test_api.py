import pytest
from unittest.mock import Mock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import Session, sessionmaker

from worldwise_core.models.database import Base, CountryDB

from app.main import create_app
from app.routes import countries, ai


# Use a shared in-memory database with StaticPool for testing
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def test_engine():
    """Create an in-memory SQLite engine with StaticPool for testing."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # Ensures all connections use the same in-memory DB
    )
    Base.metadata.create_all(engine)

    # Seed test data
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    test_countries = [
        CountryDB(
            iso_code="US",
            name="United States",
            official_name="United States of America",
            capital="Washington, D.C.",
            region="Americas",
            subregion="Northern America",
            population=331000000,
            area_km2=9833520,
            government_type="federal_republic",
            languages='["English"]',
            currency="USD",
            latitude=38.8951,
            longitude=-77.0364,
            alliances='["NATO", "UN", "G7", "G20"]',
            flag_emoji="US",
        ),
        CountryDB(
            iso_code="FR",
            name="France",
            official_name="French Republic",
            capital="Paris",
            region="Europe",
            subregion="Western Europe",
            population=67390000,
            area_km2=643801,
            government_type="federal_republic",
            languages='["French"]',
            currency="EUR",
            latitude=48.8566,
            longitude=2.3522,
            alliances='["NATO", "UN", "EU", "G7", "G20"]',
            flag_emoji="FR",
        ),
        CountryDB(
            iso_code="CN",
            name="China",
            official_name="People's Republic of China",
            capital="Beijing",
            region="Asia",
            subregion="Eastern Asia",
            population=1400000000,
            area_km2=9596960,
            government_type="communist",
            languages='["Mandarin"]',
            currency="CNY",
            latitude=39.9042,
            longitude=116.4074,
            alliances='["UN", "BRICS", "G20"]',
            flag_emoji="CN",
        ),
    ]
    for country in test_countries:
        session.add(country)
    session.commit()
    session.close()

    yield engine

    # Cleanup
    Base.metadata.drop_all(engine)


@pytest.fixture
def client(test_engine):
    """Create a test client with database session override."""
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    # Create app without running the lifespan (which would try to seed again)
    app = FastAPI(
        title="WorldWise API",
        description="API for learning about countries of the world",
        version="0.1.0",
    )

    # Import settings for prefix
    from app.config import get_settings
    settings = get_settings()

    # Add CORS
    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Override database dependency
    app.dependency_overrides[countries.get_db] = override_get_db
    app.dependency_overrides[ai.get_db] = override_get_db

    # Include routers
    app.include_router(countries.router, prefix=settings.api_prefix)
    app.include_router(ai.router, prefix=settings.api_prefix)

    @app.get("/")
    def root() -> dict:
        """Root endpoint returning API info."""
        return {
            "name": "WorldWise API",
            "version": "0.1.0",
            "description": "API for learning about countries of the world",
        }

    with TestClient(app) as test_client:
        yield test_client


class TestRootEndpoint:
    """Tests for the root endpoint."""

    def test_root_returns_api_info(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "WorldWise API"
        assert data["version"] == "0.1.0"
        assert "description" in data


class TestCountriesEndpoints:
    """Tests for the countries endpoints."""

    def test_list_all_countries(self, client):
        response = client.get("/api/countries")
        assert response.status_code == 200
        data = response.json()
        assert "countries" in data
        assert "total" in data
        assert data["total"] == 3
        assert len(data["countries"]) == 3

    def test_list_countries_filter_by_region(self, client):
        response = client.get("/api/countries?region=Europe")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "France"

    def test_list_countries_filter_by_nato(self, client):
        response = client.get("/api/countries?nato=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        names = [c["name"] for c in data["countries"]]
        assert "United States" in names
        assert "France" in names

    def test_list_countries_filter_by_eu(self, client):
        response = client.get("/api/countries?eu=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "France"

    def test_list_countries_filter_non_nato(self, client):
        response = client.get("/api/countries?nato=false")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "China"

    def test_search_countries(self, client):
        response = client.get("/api/countries/search?q=united")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "United States"

    def test_search_countries_no_results(self, client):
        response = client.get("/api/countries/search?q=xyz")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["countries"] == []

    def test_search_countries_requires_query(self, client):
        response = client.get("/api/countries/search")
        assert response.status_code == 422  # Validation error

    def test_get_country_by_iso_code(self, client):
        response = client.get("/api/countries/FR")
        assert response.status_code == 200
        data = response.json()
        assert data["iso_code"] == "FR"
        assert data["name"] == "France"
        assert data["capital"] == "Paris"
        assert data["is_nato_member"] is True
        assert data["is_eu_member"] is True

    def test_get_country_not_found(self, client):
        response = client.get("/api/countries/XX")
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_get_country_case_insensitive(self, client):
        response = client.get("/api/countries/fr")
        assert response.status_code == 200
        data = response.json()
        assert data["iso_code"] == "FR"

    def test_country_response_has_all_fields(self, client):
        response = client.get("/api/countries/US")
        assert response.status_code == 200
        data = response.json()

        # Check required fields
        required_fields = [
            "iso_code", "name", "official_name", "capital", "region",
            "subregion", "population", "area_km2", "government_type",
            "languages", "currency", "latitude", "longitude",
            "alliances", "bordering_countries", "is_nato_member", "is_eu_member",
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"


class TestAIEndpoint:
    """Tests for the AI ask endpoint."""

    def test_ask_without_api_key(self, client):
        # Clear any previous overrides to ensure no AI service
        from app.routes.ai import get_ai_service as ai_get_service
        client.app.dependency_overrides[ai_get_service] = lambda: None

        response = client.post(
            "/api/ai/ask",
            json={"question": "What is the capital of France?"},
        )
        assert response.status_code == 503
        data = response.json()
        assert "not configured" in data["detail"].lower()

    def test_ask_with_mock_ai_service(self, client, test_engine):
        # Create mock AI service with all required methods
        mock_service = Mock()
        mock_service.is_add_countries_request.return_value = False
        mock_service.is_database_query.return_value = False
        mock_service.identify_countries.return_value = ["France"]
        mock_service.ask.return_value = Mock(
            answer="The capital of France is Paris.",
            confidence=0.9,
            sources=["curated_data"],
        )

        # Override the dependency
        from app.routes.ai import get_ai_service as ai_get_service
        client.app.dependency_overrides[ai_get_service] = lambda: mock_service

        response = client.post(
            "/api/ai/ask",
            json={"question": "What is the capital of France?"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "Paris" in data["answer"]
        assert data["confidence"] == 0.9

    def test_ask_with_country_codes(self, client, test_engine):
        mock_service = Mock()
        mock_service.is_add_countries_request.return_value = False
        mock_service.is_database_query.return_value = False
        mock_service.identify_countries.return_value = []
        mock_service.ask.return_value = Mock(
            answer="France is located in Western Europe.",
            confidence=0.95,
            sources=["curated_data"],
        )

        from app.routes.ai import get_ai_service as ai_get_service
        client.app.dependency_overrides[ai_get_service] = lambda: mock_service

        response = client.post(
            "/api/ai/ask",
            json={
                "question": "Where is France located?",
                "country_codes": ["FR"],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data

    def test_ask_requires_question(self, client):
        response = client.post("/api/ai/ask", json={})
        assert response.status_code == 422

    def test_ask_question_max_length(self, client):
        long_question = "a" * 1001
        response = client.post("/api/ai/ask", json={"question": long_question})
        assert response.status_code == 422


class TestCombinedFilters:
    """Tests for combined filter functionality."""

    def test_region_and_nato_filter(self, client):
        response = client.get("/api/countries?region=Europe&nato=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "France"

    def test_region_and_eu_filter(self, client):
        response = client.get("/api/countries?region=Americas&eu=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0

    def test_nato_and_eu_filter(self, client):
        response = client.get("/api/countries?nato=true&eu=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["countries"][0]["name"] == "France"
