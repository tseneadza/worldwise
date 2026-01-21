# WorldWise Phase 1 MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a functional MVP with web app, CLI, and AI assistant that lets users explore country data, view maps, and ask questions.

**Architecture:** Monorepo with shared Python core library consumed by FastAPI backend and CLI. React frontend communicates with backend via REST API. SQLite for development, curated JSON data seeded into database.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy, Pydantic, Typer, Rich, React 18, TypeScript, TailwindCSS, Leaflet, Claude API

---

## Phase 1 Scope

**In Scope:**
- Country explorer (list, search, filter)
- Country detail view with all core data
- Basic interactive map showing country location
- CLI with lookup and list commands
- AI Q&A assistant (basic mode)
- Basic quiz (capitals only)

**Out of Scope (Phase 2+):**
- User accounts/authentication
- Full gamification system
- Electron desktop app
- Advanced map layers
- AI tutor/research modes

---

## Task 1: Initialize Monorepo Structure

**Files:**
- Create: `pyproject.toml` (root workspace)
- Create: `core/pyproject.toml`
- Create: `core/worldwise_core/__init__.py`
- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `cli/pyproject.toml`
- Create: `cli/worldwise_cli/__init__.py`
- Create: `web/package.json`
- Create: `.gitignore`
- Create: `README.md`

**Step 1: Create root pyproject.toml for workspace**

```toml
[project]
name = "worldwise"
version = "0.1.0"
description = "Educational app for learning about countries of the world"
readme = "README.md"
requires-python = ">=3.11"

[tool.uv.workspace]
members = ["core", "backend", "cli"]

[tool.pytest.ini_options]
testpaths = ["tests", "core/tests", "backend/tests", "cli/tests"]
pythonpath = ["core", "backend", "cli"]
```

**Step 2: Create core package structure**

```bash
mkdir -p core/worldwise_core/{models,services,data}
mkdir -p core/tests
touch core/worldwise_core/__init__.py
touch core/worldwise_core/models/__init__.py
touch core/worldwise_core/services/__init__.py
touch core/worldwise_core/data/__init__.py
```

Create `core/pyproject.toml`:
```toml
[project]
name = "worldwise-core"
version = "0.1.0"
description = "Core library for WorldWise"
requires-python = ">=3.11"
dependencies = [
    "pydantic>=2.0",
    "sqlalchemy>=2.0",
    "aiosqlite>=0.19",
    "httpx>=0.25",
    "anthropic>=0.40",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["worldwise_core"]
```

**Step 3: Create backend package structure**

```bash
mkdir -p backend/app/{routes,schemas}
mkdir -p backend/tests
touch backend/app/__init__.py
touch backend/app/routes/__init__.py
touch backend/app/schemas/__init__.py
```

Create `backend/pyproject.toml`:
```toml
[project]
name = "worldwise-backend"
version = "0.1.0"
description = "FastAPI backend for WorldWise"
requires-python = ">=3.11"
dependencies = [
    "worldwise-core",
    "fastapi>=0.109",
    "uvicorn[standard]>=0.27",
    "python-dotenv>=1.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["app"]
```

**Step 4: Create CLI package structure**

```bash
mkdir -p cli/worldwise_cli/commands
mkdir -p cli/tests
touch cli/worldwise_cli/__init__.py
touch cli/worldwise_cli/commands/__init__.py
```

Create `cli/pyproject.toml`:
```toml
[project]
name = "worldwise-cli"
version = "0.1.0"
description = "CLI for WorldWise"
requires-python = ">=3.11"
dependencies = [
    "worldwise-core",
    "typer>=0.9",
    "rich>=13.0",
]

[project.scripts]
worldwise = "worldwise_cli.main:app"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["worldwise_cli"]
```

**Step 5: Create web frontend structure**

```bash
mkdir -p web/src/{components,pages,hooks,lib,types}
mkdir -p web/public
```

Create `web/package.json`:
```json
{
  "name": "worldwise-web",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint src --ext ts,tsx",
    "test": "vitest"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.22.0",
    "@tanstack/react-query": "^5.17.0",
    "leaflet": "^1.9.4",
    "react-leaflet": "^4.2.1",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@types/leaflet": "^1.9.8",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "vitest": "^1.2.0",
    "eslint": "^8.56.0"
  }
}
```

**Step 6: Create .gitignore**

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
.venv/
venv/
.env
*.egg-info/
dist/
build/

# Node
node_modules/
web/dist/

# IDE
.idea/
.vscode/
*.swp
*.swo

# Database
*.db
*.sqlite

# OS
.DS_Store
Thumbs.db

# Testing
.coverage
htmlcov/
.pytest_cache/
```

**Step 7: Create README.md**

```markdown
# WorldWise

An educational platform for learning about countries of the world.

## Project Structure

```
worldwise/
├── core/           # Shared Python library
├── backend/        # FastAPI server
├── cli/            # Command-line interface
├── web/            # React frontend
└── docs/           # Documentation
```

## Development Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- uv (Python package manager)

### Install dependencies

```bash
# Python packages
uv sync

# Web dependencies
cd web && npm install
```

### Run development servers

```bash
# Backend
uv run uvicorn backend.app.main:app --reload

# Frontend
cd web && npm run dev

# CLI
uv run worldwise --help
```
```

**Step 8: Commit initial structure**

```bash
git add -A
git commit -m "chore: initialize monorepo structure

- Set up uv workspace with core, backend, cli packages
- Add React/Vite web frontend scaffolding
- Configure shared tooling (pytest, gitignore)"
```

---

## Task 2: Implement Core Data Models

**Files:**
- Create: `core/worldwise_core/models/country.py`
- Create: `core/worldwise_core/models/database.py`
- Test: `core/tests/test_models.py`

**Step 1: Write failing test for Country model**

Create `core/tests/test_models.py`:
```python
import pytest
from worldwise_core.models.country import Country, GovernmentType, Alliance


def test_country_model_basic_fields():
    country = Country(
        iso_code="US",
        name="United States",
        official_name="United States of America",
        capital="Washington, D.C.",
        region="Americas",
        subregion="Northern America",
        population=331000000,
        area_km2=9833520,
        government_type=GovernmentType.DEMOCRACY,
        languages=["English"],
        currency="USD",
        latitude=38.8951,
        longitude=-77.0364,
    )
    assert country.iso_code == "US"
    assert country.name == "United States"
    assert country.government_type == GovernmentType.DEMOCRACY


def test_country_alliances():
    country = Country(
        iso_code="US",
        name="United States",
        official_name="United States of America",
        capital="Washington, D.C.",
        region="Americas",
        subregion="Northern America",
        population=331000000,
        area_km2=9833520,
        government_type=GovernmentType.DEMOCRACY,
        languages=["English"],
        currency="USD",
        latitude=38.8951,
        longitude=-77.0364,
        alliances=[Alliance.NATO, Alliance.UN],
    )
    assert Alliance.NATO in country.alliances
    assert country.is_nato_member


def test_government_types_exist():
    assert GovernmentType.DEMOCRACY
    assert GovernmentType.MONARCHY
    assert GovernmentType.COMMUNIST
    assert GovernmentType.AUTHORITARIAN
    assert GovernmentType.THEOCRACY
```

**Step 2: Run test to verify it fails**

```bash
cd ~/Codehome/worldwise
uv run pytest core/tests/test_models.py -v
```
Expected: FAIL with "ModuleNotFoundError: No module named 'worldwise_core.models.country'"

**Step 3: Implement Country model**

Create `core/worldwise_core/models/country.py`:
```python
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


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

    class Config:
        use_enum_values = False
```

Update `core/worldwise_core/models/__init__.py`:
```python
from worldwise_core.models.country import Country, GovernmentType, Alliance

__all__ = ["Country", "GovernmentType", "Alliance"]
```

**Step 4: Run test to verify it passes**

```bash
uv run pytest core/tests/test_models.py -v
```
Expected: PASS (3 tests)

**Step 5: Commit**

```bash
git add core/
git commit -m "feat(core): add Country model with government types and alliances"
```

---

## Task 3: Implement Database Layer

**Files:**
- Create: `core/worldwise_core/models/database.py`
- Modify: `core/worldwise_core/models/__init__.py`
- Test: `core/tests/test_database.py`

**Step 1: Write failing test for database operations**

Create `core/tests/test_database.py`:
```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.models.country import Country, GovernmentType, Alliance


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_create_country_in_db(db_session):
    country_db = CountryDB(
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
        alliances='["NATO", "UN", "EU"]',
    )
    db_session.add(country_db)
    db_session.commit()

    result = db_session.query(CountryDB).filter_by(iso_code="FR").first()
    assert result is not None
    assert result.name == "France"


def test_convert_db_to_pydantic(db_session):
    country_db = CountryDB(
        iso_code="DE",
        name="Germany",
        official_name="Federal Republic of Germany",
        capital="Berlin",
        region="Europe",
        subregion="Western Europe",
        population=83240000,
        area_km2=357022,
        government_type="federal_republic",
        languages='["German"]',
        currency="EUR",
        latitude=52.5200,
        longitude=13.4050,
        alliances='["NATO", "UN", "EU"]',
    )
    db_session.add(country_db)
    db_session.commit()

    country = country_db.to_pydantic()
    assert isinstance(country, Country)
    assert country.name == "Germany"
    assert country.is_nato_member
    assert country.is_eu_member
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest core/tests/test_database.py -v
```
Expected: FAIL with "cannot import name 'CountryDB'"

**Step 3: Implement database models**

Create `core/worldwise_core/models/database.py`:
```python
import json
from typing import Optional

from sqlalchemy import String, Integer, Float, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from worldwise_core.models.country import Country, GovernmentType, Alliance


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

    # Optional fields stored as JSON strings
    alliances: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    bordering_countries: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    head_of_state: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    head_of_government: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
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
            alliances=[Alliance(a) for a in json.loads(self.alliances)] if self.alliances else [],
            bordering_countries=json.loads(self.bordering_countries) if self.bordering_countries else [],
            head_of_state=self.head_of_state,
            head_of_government=self.head_of_government,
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
            alliances=json.dumps([a.value for a in country.alliances]) if country.alliances else None,
            bordering_countries=json.dumps(country.bordering_countries) if country.bordering_countries else None,
            head_of_state=country.head_of_state,
            head_of_government=country.head_of_government,
            flag_emoji=country.flag_emoji,
            interesting_facts=json.dumps(country.interesting_facts) if country.interesting_facts else None,
        )
```

Update `core/worldwise_core/models/__init__.py`:
```python
from worldwise_core.models.country import Country, GovernmentType, Alliance
from worldwise_core.models.database import Base, CountryDB

__all__ = ["Country", "GovernmentType", "Alliance", "Base", "CountryDB"]
```

**Step 4: Run test to verify it passes**

```bash
uv run pytest core/tests/test_database.py -v
```
Expected: PASS (2 tests)

**Step 5: Commit**

```bash
git add core/
git commit -m "feat(core): add SQLAlchemy database models with Pydantic conversion"
```

---

## Task 4: Create Country Repository Service

**Files:**
- Create: `core/worldwise_core/services/country_repository.py`
- Test: `core/tests/test_country_repository.py`

**Step 1: Write failing tests for repository**

Create `core/tests/test_country_repository.py`:
```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.models.country import Country, GovernmentType, Alliance
from worldwise_core.services.country_repository import CountryRepository


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        # Seed test data
        countries = [
            CountryDB(
                iso_code="US", name="United States", official_name="United States of America",
                capital="Washington, D.C.", region="Americas", subregion="Northern America",
                population=331000000, area_km2=9833520, government_type="federal_republic",
                languages='["English"]', currency="USD", latitude=38.8951, longitude=-77.0364,
                alliances='["NATO", "UN", "G7", "G20"]'
            ),
            CountryDB(
                iso_code="FR", name="France", official_name="French Republic",
                capital="Paris", region="Europe", subregion="Western Europe",
                population=67390000, area_km2=643801, government_type="federal_republic",
                languages='["French"]', currency="EUR", latitude=48.8566, longitude=2.3522,
                alliances='["NATO", "UN", "EU", "G7", "G20"]'
            ),
            CountryDB(
                iso_code="CN", name="China", official_name="People's Republic of China",
                capital="Beijing", region="Asia", subregion="Eastern Asia",
                population=1400000000, area_km2=9596960, government_type="communist",
                languages='["Mandarin"]', currency="CNY", latitude=39.9042, longitude=116.4074,
                alliances='["UN", "BRICS", "G20"]'
            ),
        ]
        for c in countries:
            session.add(c)
        session.commit()
        yield session


def test_get_all_countries(db_session):
    repo = CountryRepository(db_session)
    countries = repo.get_all()
    assert len(countries) == 3


def test_get_country_by_code(db_session):
    repo = CountryRepository(db_session)
    country = repo.get_by_code("FR")
    assert country is not None
    assert country.name == "France"


def test_get_country_not_found(db_session):
    repo = CountryRepository(db_session)
    country = repo.get_by_code("XX")
    assert country is None


def test_search_by_name(db_session):
    repo = CountryRepository(db_session)
    results = repo.search_by_name("united")
    assert len(results) == 1
    assert results[0].name == "United States"


def test_filter_by_region(db_session):
    repo = CountryRepository(db_session)
    results = repo.filter_by_region("Europe")
    assert len(results) == 1
    assert results[0].name == "France"


def test_filter_by_alliance(db_session):
    repo = CountryRepository(db_session)
    results = repo.filter_by_alliance(Alliance.NATO)
    assert len(results) == 2
    names = [c.name for c in results]
    assert "United States" in names
    assert "France" in names


def test_filter_by_government_type(db_session):
    repo = CountryRepository(db_session)
    results = repo.filter_by_government_type(GovernmentType.COMMUNIST)
    assert len(results) == 1
    assert results[0].name == "China"
```

**Step 2: Run tests to verify they fail**

```bash
uv run pytest core/tests/test_country_repository.py -v
```
Expected: FAIL with "cannot import name 'CountryRepository'"

**Step 3: Implement CountryRepository**

Create `core/worldwise_core/services/country_repository.py`:
```python
from typing import Optional
from sqlalchemy.orm import Session

from worldwise_core.models.country import Country, GovernmentType, Alliance
from worldwise_core.models.database import CountryDB


class CountryRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[Country]:
        results = self.session.query(CountryDB).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def get_by_code(self, iso_code: str) -> Optional[Country]:
        result = self.session.query(CountryDB).filter(
            CountryDB.iso_code == iso_code.upper()
        ).first()
        return result.to_pydantic() if result else None

    def search_by_name(self, query: str) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.name.ilike(f"%{query}%")
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def filter_by_region(self, region: str) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.region.ilike(f"%{region}%")
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def filter_by_alliance(self, alliance: Alliance) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.alliances.contains(f'"{alliance.value}"')
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def filter_by_government_type(self, gov_type: GovernmentType) -> list[Country]:
        results = self.session.query(CountryDB).filter(
            CountryDB.government_type == gov_type.value
        ).order_by(CountryDB.name).all()
        return [r.to_pydantic() for r in results]

    def get_nato_members(self) -> list[Country]:
        return self.filter_by_alliance(Alliance.NATO)

    def get_eu_members(self) -> list[Country]:
        return self.filter_by_alliance(Alliance.EU)
```

Update `core/worldwise_core/services/__init__.py`:
```python
from worldwise_core.services.country_repository import CountryRepository

__all__ = ["CountryRepository"]
```

**Step 4: Run tests to verify they pass**

```bash
uv run pytest core/tests/test_country_repository.py -v
```
Expected: PASS (7 tests)

**Step 5: Commit**

```bash
git add core/
git commit -m "feat(core): add CountryRepository with search and filter operations"
```

---

## Task 5: Create Seed Data

**Files:**
- Create: `core/worldwise_core/data/countries.json`
- Create: `core/worldwise_core/data/seed.py`
- Test: `core/tests/test_seed.py`

**Step 1: Write test for seed functionality**

Create `core/tests/test_seed.py`:
```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB
from worldwise_core.data.seed import seed_database, get_seed_data


def test_get_seed_data():
    data = get_seed_data()
    assert len(data) >= 10  # At least 10 countries for MVP
    assert any(c["iso_code"] == "US" for c in data)
    assert any(c["iso_code"] == "FR" for c in data)


def test_seed_database():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        count = seed_database(session)
        assert count >= 10

        # Verify data was inserted
        result = session.query(CountryDB).filter_by(iso_code="US").first()
        assert result is not None
        assert result.name == "United States"
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest core/tests/test_seed.py -v
```
Expected: FAIL with "cannot import name 'seed_database'"

**Step 3: Create seed data JSON**

Create `core/worldwise_core/data/countries.json`:
```json
[
  {
    "iso_code": "US",
    "name": "United States",
    "official_name": "United States of America",
    "capital": "Washington, D.C.",
    "region": "Americas",
    "subregion": "Northern America",
    "population": 331002651,
    "area_km2": 9833520,
    "government_type": "federal_republic",
    "languages": ["English"],
    "currency": "USD",
    "latitude": 38.8951,
    "longitude": -77.0364,
    "alliances": ["NATO", "UN", "G7", "G20"],
    "bordering_countries": ["CA", "MX"],
    "head_of_state": "Joe Biden",
    "head_of_government": "Joe Biden",
    "flag_emoji": "🇺🇸",
    "interesting_facts": ["Has 50 states", "Third most populous country", "Largest economy by GDP"]
  },
  {
    "iso_code": "GB",
    "name": "United Kingdom",
    "official_name": "United Kingdom of Great Britain and Northern Ireland",
    "capital": "London",
    "region": "Europe",
    "subregion": "Northern Europe",
    "population": 67886011,
    "area_km2": 242495,
    "government_type": "constitutional_monarchy",
    "languages": ["English", "Welsh", "Scottish Gaelic"],
    "currency": "GBP",
    "latitude": 51.5074,
    "longitude": -0.1278,
    "alliances": ["NATO", "UN", "G7", "G20", "Commonwealth"],
    "bordering_countries": ["IE"],
    "head_of_state": "King Charles III",
    "head_of_government": "Keir Starmer",
    "flag_emoji": "🇬🇧",
    "interesting_facts": ["Constitutional monarchy since 1688", "Birthplace of parliamentary democracy", "Drove on the left since 1835"]
  },
  {
    "iso_code": "FR",
    "name": "France",
    "official_name": "French Republic",
    "capital": "Paris",
    "region": "Europe",
    "subregion": "Western Europe",
    "population": 67390000,
    "area_km2": 643801,
    "government_type": "federal_republic",
    "languages": ["French"],
    "currency": "EUR",
    "latitude": 48.8566,
    "longitude": 2.3522,
    "alliances": ["NATO", "UN", "EU", "G7", "G20"],
    "bordering_countries": ["BE", "LU", "DE", "CH", "IT", "ES", "AD", "MC"],
    "head_of_state": "Emmanuel Macron",
    "head_of_government": "Gabriel Attal",
    "flag_emoji": "🇫🇷",
    "interesting_facts": ["Most visited country in the world", "Has the most time zones of any country", "Invented the metric system"]
  },
  {
    "iso_code": "DE",
    "name": "Germany",
    "official_name": "Federal Republic of Germany",
    "capital": "Berlin",
    "region": "Europe",
    "subregion": "Western Europe",
    "population": 83240525,
    "area_km2": 357022,
    "government_type": "federal_republic",
    "languages": ["German"],
    "currency": "EUR",
    "latitude": 52.5200,
    "longitude": 13.4050,
    "alliances": ["NATO", "UN", "EU", "G7", "G20"],
    "bordering_countries": ["DK", "PL", "CZ", "AT", "CH", "FR", "LU", "BE", "NL"],
    "head_of_state": "Frank-Walter Steinmeier",
    "head_of_government": "Olaf Scholz",
    "flag_emoji": "🇩🇪",
    "interesting_facts": ["Largest economy in Europe", "Has over 20,000 castles", "Invented the printing press"]
  },
  {
    "iso_code": "JP",
    "name": "Japan",
    "official_name": "Japan",
    "capital": "Tokyo",
    "region": "Asia",
    "subregion": "Eastern Asia",
    "population": 126476461,
    "area_km2": 377975,
    "government_type": "constitutional_monarchy",
    "languages": ["Japanese"],
    "currency": "JPY",
    "latitude": 35.6762,
    "longitude": 139.6503,
    "alliances": ["UN", "G7", "G20"],
    "bordering_countries": [],
    "head_of_state": "Emperor Naruhito",
    "head_of_government": "Fumio Kishida",
    "flag_emoji": "🇯🇵",
    "interesting_facts": ["Has the oldest continuous monarchy", "Made up of 6,852 islands", "Invented emoji"]
  },
  {
    "iso_code": "CN",
    "name": "China",
    "official_name": "People's Republic of China",
    "capital": "Beijing",
    "region": "Asia",
    "subregion": "Eastern Asia",
    "population": 1439323776,
    "area_km2": 9596960,
    "government_type": "communist",
    "languages": ["Mandarin Chinese", "Cantonese", "Wu", "Min"],
    "currency": "CNY",
    "latitude": 39.9042,
    "longitude": 116.4074,
    "alliances": ["UN", "BRICS", "G20"],
    "bordering_countries": ["RU", "MN", "KP", "VN", "LA", "MM", "IN", "BT", "NP", "PK", "AF", "TJ", "KG", "KZ"],
    "head_of_state": "Xi Jinping",
    "head_of_government": "Li Qiang",
    "flag_emoji": "🇨🇳",
    "interesting_facts": ["Most populous country", "Has the longest wall ever built", "Invented paper, gunpowder, and the compass"]
  },
  {
    "iso_code": "IN",
    "name": "India",
    "official_name": "Republic of India",
    "capital": "New Delhi",
    "region": "Asia",
    "subregion": "Southern Asia",
    "population": 1380004385,
    "area_km2": 3287263,
    "government_type": "federal_republic",
    "languages": ["Hindi", "English", "Bengali", "Telugu", "Marathi", "Tamil"],
    "currency": "INR",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "alliances": ["UN", "BRICS", "G20", "Commonwealth"],
    "bordering_countries": ["PK", "CN", "NP", "BT", "BD", "MM"],
    "head_of_state": "Droupadi Murmu",
    "head_of_government": "Narendra Modi",
    "flag_emoji": "🇮🇳",
    "interesting_facts": ["Largest democracy by population", "Has 22 official languages", "Invented the number zero"]
  },
  {
    "iso_code": "BR",
    "name": "Brazil",
    "official_name": "Federative Republic of Brazil",
    "capital": "Brasília",
    "region": "Americas",
    "subregion": "South America",
    "population": 212559417,
    "area_km2": 8515767,
    "government_type": "federal_republic",
    "languages": ["Portuguese"],
    "currency": "BRL",
    "latitude": -15.7975,
    "longitude": -47.8919,
    "alliances": ["UN", "BRICS", "G20"],
    "bordering_countries": ["AR", "BO", "CO", "GY", "PY", "PE", "SR", "UY", "VE", "GF"],
    "head_of_state": "Luiz Inácio Lula da Silva",
    "head_of_government": "Luiz Inácio Lula da Silva",
    "flag_emoji": "🇧🇷",
    "interesting_facts": ["Largest country in South America", "Has the Amazon rainforest", "Only Portuguese-speaking country in the Americas"]
  },
  {
    "iso_code": "AU",
    "name": "Australia",
    "official_name": "Commonwealth of Australia",
    "capital": "Canberra",
    "region": "Oceania",
    "subregion": "Australia and New Zealand",
    "population": 25499884,
    "area_km2": 7692024,
    "government_type": "constitutional_monarchy",
    "languages": ["English"],
    "currency": "AUD",
    "latitude": -35.2809,
    "longitude": 149.1300,
    "alliances": ["UN", "G20", "Commonwealth"],
    "bordering_countries": [],
    "head_of_state": "King Charles III",
    "head_of_government": "Anthony Albanese",
    "flag_emoji": "🇦🇺",
    "interesting_facts": ["Only country that is also a continent", "Has the Great Barrier Reef", "80% of animals are unique to Australia"]
  },
  {
    "iso_code": "RU",
    "name": "Russia",
    "official_name": "Russian Federation",
    "capital": "Moscow",
    "region": "Europe",
    "subregion": "Eastern Europe",
    "population": 145934462,
    "area_km2": 17098242,
    "government_type": "federal_republic",
    "languages": ["Russian"],
    "currency": "RUB",
    "latitude": 55.7558,
    "longitude": 37.6173,
    "alliances": ["UN", "BRICS"],
    "bordering_countries": ["NO", "FI", "EE", "LV", "LT", "PL", "BY", "UA", "GE", "AZ", "KZ", "CN", "MN", "KP"],
    "head_of_state": "Vladimir Putin",
    "head_of_government": "Mikhail Mishustin",
    "flag_emoji": "🇷🇺",
    "interesting_facts": ["Largest country by area", "Spans 11 time zones", "Has the deepest lake (Baikal)"]
  },
  {
    "iso_code": "CA",
    "name": "Canada",
    "official_name": "Canada",
    "capital": "Ottawa",
    "region": "Americas",
    "subregion": "Northern America",
    "population": 37742154,
    "area_km2": 9984670,
    "government_type": "constitutional_monarchy",
    "languages": ["English", "French"],
    "currency": "CAD",
    "latitude": 45.4215,
    "longitude": -75.6972,
    "alliances": ["NATO", "UN", "G7", "G20", "Commonwealth"],
    "bordering_countries": ["US"],
    "head_of_state": "King Charles III",
    "head_of_government": "Justin Trudeau",
    "flag_emoji": "🇨🇦",
    "interesting_facts": ["Second largest country by area", "Has the longest coastline", "Produces 71% of the world's maple syrup"]
  },
  {
    "iso_code": "MX",
    "name": "Mexico",
    "official_name": "United Mexican States",
    "capital": "Mexico City",
    "region": "Americas",
    "subregion": "Central America",
    "population": 128932753,
    "area_km2": 1964375,
    "government_type": "federal_republic",
    "languages": ["Spanish"],
    "currency": "MXN",
    "latitude": 19.4326,
    "longitude": -99.1332,
    "alliances": ["UN", "G20"],
    "bordering_countries": ["US", "GT", "BZ"],
    "head_of_state": "Claudia Sheinbaum",
    "head_of_government": "Claudia Sheinbaum",
    "flag_emoji": "🇲🇽",
    "interesting_facts": ["Introduced chocolate to the world", "Has 35 UNESCO World Heritage Sites", "Mexico City is sinking"]
  }
]
```

**Step 4: Implement seed functionality**

Create `core/worldwise_core/data/seed.py`:
```python
import json
from pathlib import Path
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base, CountryDB


def get_seed_data() -> list[dict]:
    data_file = Path(__file__).parent / "countries.json"
    with open(data_file) as f:
        return json.load(f)


def seed_database(session: Session) -> int:
    """Seed the database with country data. Returns count of countries added."""
    data = get_seed_data()
    count = 0

    for country_data in data:
        # Check if country already exists
        existing = session.query(CountryDB).filter_by(
            iso_code=country_data["iso_code"]
        ).first()

        if existing:
            continue

        country_db = CountryDB(
            iso_code=country_data["iso_code"],
            name=country_data["name"],
            official_name=country_data["official_name"],
            capital=country_data["capital"],
            region=country_data["region"],
            subregion=country_data["subregion"],
            population=country_data["population"],
            area_km2=country_data["area_km2"],
            government_type=country_data["government_type"],
            languages=json.dumps(country_data["languages"]),
            currency=country_data["currency"],
            latitude=country_data["latitude"],
            longitude=country_data["longitude"],
            alliances=json.dumps(country_data.get("alliances", [])),
            bordering_countries=json.dumps(country_data.get("bordering_countries", [])),
            head_of_state=country_data.get("head_of_state"),
            head_of_government=country_data.get("head_of_government"),
            flag_emoji=country_data.get("flag_emoji"),
            interesting_facts=json.dumps(country_data.get("interesting_facts", [])),
        )
        session.add(country_db)
        count += 1

    session.commit()
    return count
```

Update `core/worldwise_core/data/__init__.py`:
```python
from worldwise_core.data.seed import seed_database, get_seed_data

__all__ = ["seed_database", "get_seed_data"]
```

**Step 5: Run tests to verify they pass**

```bash
uv run pytest core/tests/test_seed.py -v
```
Expected: PASS (2 tests)

**Step 6: Commit**

```bash
git add core/
git commit -m "feat(core): add seed data for 12 major countries with facts"
```

---

## Task 6: Implement AI Service

**Files:**
- Create: `core/worldwise_core/services/ai_service.py`
- Create: `core/worldwise_core/services/prompts.py`
- Test: `core/tests/test_ai_service.py`

**Step 1: Write tests for AI service**

Create `core/tests/test_ai_service.py`:
```python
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
```

**Step 2: Run tests to verify they fail**

```bash
uv run pytest core/tests/test_ai_service.py -v
```
Expected: FAIL with "cannot import name 'AIService'"

**Step 3: Implement AI prompts**

Create `core/worldwise_core/services/prompts.py`:
```python
SYSTEM_PROMPT = """You are WorldWise, an educational AI assistant specialized in geography and country information.

Your role is to:
1. Answer questions about countries accurately and concisely
2. Use the provided country data as your primary source of truth
3. Be educational and engaging for learners of all ages
4. Clearly distinguish between facts from the database and general knowledge

Guidelines:
- Prefer data from the provided context over general knowledge
- If information is not in the context, you may use general knowledge but indicate this
- Keep answers concise but informative
- Use a friendly, educational tone
- If you don't know something, say so rather than guessing"""

USER_PROMPT_TEMPLATE = """Based on the following country data:

{context}

Please answer this question: {question}

Provide a concise, accurate answer. If the answer requires information not in the data above, you may use your general knowledge but please indicate when doing so."""
```

**Step 4: Implement AI service**

Create `core/worldwise_core/services/ai_service.py`:
```python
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
```

Update `core/worldwise_core/services/__init__.py`:
```python
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.services.ai_service import AIService, AIResponse

__all__ = ["CountryRepository", "AIService", "AIResponse"]
```

**Step 5: Run tests to verify they pass**

```bash
uv run pytest core/tests/test_ai_service.py -v
```
Expected: PASS (3 tests)

**Step 6: Commit**

```bash
git add core/
git commit -m "feat(core): add AI service with Claude integration for Q&A"
```

---

## Task 7: Implement CLI Application

**Files:**
- Create: `cli/worldwise_cli/main.py`
- Create: `cli/worldwise_cli/commands/lookup.py`
- Create: `cli/worldwise_cli/commands/list_countries.py`
- Create: `cli/worldwise_cli/commands/ask.py`
- Create: `cli/worldwise_cli/config.py`
- Test: `cli/tests/test_cli.py`

**Step 1: Write CLI tests**

Create `cli/tests/test_cli.py`:
```python
import pytest
from typer.testing import CliRunner
from unittest.mock import patch, Mock

from worldwise_cli.main import app


runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "WorldWise" in result.stdout


def test_lookup_command_help():
    result = runner.invoke(app, ["lookup", "--help"])
    assert result.exit_code == 0
    assert "country" in result.stdout.lower()


def test_list_command_help():
    result = runner.invoke(app, ["list", "--help"])
    assert result.exit_code == 0


def test_ask_command_help():
    result = runner.invoke(app, ["ask", "--help"])
    assert result.exit_code == 0
    assert "question" in result.stdout.lower()
```

**Step 2: Run tests to verify they fail**

```bash
uv run pytest cli/tests/test_cli.py -v
```
Expected: FAIL with "No module named 'worldwise_cli.main'"

**Step 3: Implement CLI config**

Create `cli/worldwise_cli/config.py`:
```python
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base
from worldwise_core.data.seed import seed_database


def get_database_path() -> Path:
    """Get the path to the SQLite database."""
    data_dir = Path.home() / ".worldwise"
    data_dir.mkdir(exist_ok=True)
    return data_dir / "worldwise.db"


def get_engine():
    """Get SQLAlchemy engine."""
    db_path = get_database_path()
    return create_engine(f"sqlite:///{db_path}")


def init_database():
    """Initialize database and seed if empty."""
    engine = get_engine()
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        from worldwise_core.models.database import CountryDB
        count = session.query(CountryDB).count()
        if count == 0:
            seed_database(session)


def get_session() -> Session:
    """Get a database session."""
    init_database()
    engine = get_engine()
    return Session(engine)


def get_api_key() -> str:
    """Get Claude API key from environment."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")
    return key
```

**Step 4: Implement lookup command**

Create `cli/worldwise_cli/commands/lookup.py`:
```python
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from worldwise_cli.config import get_session
from worldwise_core.services.country_repository import CountryRepository

console = Console()


def lookup(
    country: str = typer.Argument(..., help="Country name or ISO code to look up"),
    json_output: bool = typer.Option(False, "--json", "-j", help="Output as JSON"),
):
    """Look up information about a specific country."""
    with get_session() as session:
        repo = CountryRepository(session)

        # Try by ISO code first
        result = repo.get_by_code(country)

        # If not found, search by name
        if not result:
            results = repo.search_by_name(country)
            if results:
                result = results[0]

        if not result:
            console.print(f"[red]Country not found: {country}[/red]")
            raise typer.Exit(1)

        if json_output:
            console.print_json(result.model_dump_json())
            return

        # Rich formatted output
        table = Table(title=f"{result.flag_emoji or ''} {result.name}", show_header=False)
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="white")

        table.add_row("Official Name", result.official_name)
        table.add_row("Capital", result.capital)
        table.add_row("Region", f"{result.region} / {result.subregion}")
        table.add_row("Population", f"{result.population:,}")
        table.add_row("Area", f"{result.area_km2:,.0f} km²")
        table.add_row("Government", result.government_type.value.replace("_", " ").title())
        table.add_row("Languages", ", ".join(result.languages))
        table.add_row("Currency", result.currency)

        if result.alliances:
            table.add_row("Alliances", ", ".join(a.value for a in result.alliances))

        if result.head_of_state:
            table.add_row("Head of State", result.head_of_state)

        if result.head_of_government and result.head_of_government != result.head_of_state:
            table.add_row("Head of Government", result.head_of_government)

        if result.bordering_countries:
            table.add_row("Borders", ", ".join(result.bordering_countries))

        console.print(table)

        if result.interesting_facts:
            facts_text = "\n".join(f"• {fact}" for fact in result.interesting_facts)
            console.print(Panel(facts_text, title="Interesting Facts", border_style="green"))
```

**Step 5: Implement list command**

Create `cli/worldwise_cli/commands/list_countries.py`:
```python
import typer
from rich.console import Console
from rich.table import Table

from worldwise_cli.config import get_session
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.models.country import Alliance, GovernmentType

console = Console()


def list_countries(
    region: str = typer.Option(None, "--region", "-r", help="Filter by region"),
    nato: bool = typer.Option(False, "--nato", help="Show only NATO members"),
    eu: bool = typer.Option(False, "--eu", help="Show only EU members"),
    government: str = typer.Option(None, "--government", "-g", help="Filter by government type"),
    json_output: bool = typer.Option(False, "--json", "-j", help="Output as JSON"),
):
    """List all countries with optional filters."""
    with get_session() as session:
        repo = CountryRepository(session)

        if nato:
            countries = repo.filter_by_alliance(Alliance.NATO)
        elif eu:
            countries = repo.filter_by_alliance(Alliance.EU)
        elif region:
            countries = repo.filter_by_region(region)
        elif government:
            try:
                gov_type = GovernmentType(government.lower().replace(" ", "_"))
                countries = repo.filter_by_government_type(gov_type)
            except ValueError:
                console.print(f"[red]Unknown government type: {government}[/red]")
                console.print(f"Valid types: {', '.join(g.value for g in GovernmentType)}")
                raise typer.Exit(1)
        else:
            countries = repo.get_all()

        if not countries:
            console.print("[yellow]No countries found matching criteria.[/yellow]")
            return

        if json_output:
            import json
            data = [c.model_dump() for c in countries]
            console.print_json(json.dumps(data, default=str))
            return

        table = Table(title=f"Countries ({len(countries)} results)")
        table.add_column("Code", style="cyan", width=4)
        table.add_column("Name", style="white")
        table.add_column("Capital", style="green")
        table.add_column("Region", style="yellow")
        table.add_column("Population", style="magenta", justify="right")
        table.add_column("Government", style="blue")

        for country in countries:
            table.add_row(
                country.iso_code,
                f"{country.flag_emoji or ''} {country.name}",
                country.capital,
                country.region,
                f"{country.population:,}",
                country.government_type.value.replace("_", " ").title(),
            )

        console.print(table)
```

**Step 6: Implement ask command**

Create `cli/worldwise_cli/commands/ask.py`:
```python
import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from worldwise_cli.config import get_session, get_api_key
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.services.ai_service import AIService

console = Console()


def ask(
    question: str = typer.Argument(..., help="Question to ask about countries"),
    country: str = typer.Option(None, "--country", "-c", help="Specific country context"),
):
    """Ask the AI assistant a question about countries."""
    try:
        api_key = get_api_key()
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        console.print("Set your API key: export ANTHROPIC_API_KEY=your_key")
        raise typer.Exit(1)

    with get_session() as session:
        repo = CountryRepository(session)

        # Get relevant country data for context
        if country:
            result = repo.get_by_code(country) or None
            if not result:
                results = repo.search_by_name(country)
                result = results[0] if results else None
            countries = [result] if result else []
        else:
            # Provide all countries as context for general questions
            countries = repo.get_all()

        console.print(f"[dim]Thinking...[/dim]")

        ai_service = AIService(api_key=api_key)
        response = ai_service.ask(question=question, countries=countries)

        # Clear the "Thinking..." line
        console.print("\033[F\033[K", end="")

        console.print(Panel(
            Markdown(response.answer),
            title="WorldWise AI",
            border_style="blue",
        ))

        console.print(f"[dim]Confidence: {response.confidence:.0%} | Sources: {', '.join(response.sources)}[/dim]")
```

**Step 7: Implement main CLI app**

Create `cli/worldwise_cli/main.py`:
```python
import typer

from worldwise_cli.commands.lookup import lookup
from worldwise_cli.commands.list_countries import list_countries
from worldwise_cli.commands.ask import ask

app = typer.Typer(
    name="worldwise",
    help="WorldWise - Learn about countries of the world",
    add_completion=False,
)

app.command("lookup")(lookup)
app.command("list")(list_countries)
app.command("ask")(ask)


@app.callback()
def main():
    """
    WorldWise CLI - Your guide to countries of the world.

    Use 'worldwise lookup <country>' to get country information.
    Use 'worldwise list' to see all countries.
    Use 'worldwise ask "<question>"' to ask the AI assistant.
    """
    pass


if __name__ == "__main__":
    app()
```

Update `cli/worldwise_cli/__init__.py`:
```python
from worldwise_cli.main import app

__all__ = ["app"]
```

**Step 8: Run tests to verify they pass**

```bash
uv run pytest cli/tests/test_cli.py -v
```
Expected: PASS (4 tests)

**Step 9: Commit**

```bash
git add cli/
git commit -m "feat(cli): implement lookup, list, and ask commands with rich output"
```

---

## Task 8: Implement FastAPI Backend

**Files:**
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/app/routes/countries.py`
- Create: `backend/app/routes/ai.py`
- Create: `backend/app/schemas/country.py`
- Test: `backend/tests/test_api.py`

**Step 1: Write API tests**

Create `backend/tests/test_api.py`:
```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.main import app, get_db
from worldwise_core.models.database import Base
from worldwise_core.data.seed import seed_database


@pytest.fixture
def test_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed_database(session)
        yield session


@pytest.fixture
def client(test_db):
    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "WorldWise" in response.json()["message"]


def test_get_all_countries(client):
    response = client.get("/api/countries")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 10


def test_get_country_by_code(client):
    response = client.get("/api/countries/US")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "United States"
    assert data["capital"] == "Washington, D.C."


def test_get_country_not_found(client):
    response = client.get("/api/countries/XX")
    assert response.status_code == 404


def test_search_countries(client):
    response = client.get("/api/countries/search?q=united")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    names = [c["name"] for c in data]
    assert "United States" in names or "United Kingdom" in names


def test_filter_by_region(client):
    response = client.get("/api/countries?region=Europe")
    assert response.status_code == 200
    data = response.json()
    assert all(c["region"] == "Europe" for c in data)


def test_filter_by_nato(client):
    response = client.get("/api/countries?nato=true")
    assert response.status_code == 200
    data = response.json()
    assert all("NATO" in c["alliances"] for c in data)
```

**Step 2: Run tests to verify they fail**

```bash
uv run pytest backend/tests/test_api.py -v
```
Expected: FAIL with "No module named 'backend.app.main'"

**Step 3: Implement backend config**

Create `backend/app/config.py`:
```python
import os
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "WorldWise API"
    debug: bool = False
    database_url: str = ""
    anthropic_api_key: str = ""

    class Config:
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.database_url:
            data_dir = Path.home() / ".worldwise"
            data_dir.mkdir(exist_ok=True)
            self.database_url = f"sqlite:///{data_dir}/worldwise.db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

**Step 4: Implement country schemas**

Create `backend/app/schemas/country.py`:
```python
from pydantic import BaseModel
from typing import Optional


class CountryResponse(BaseModel):
    iso_code: str
    name: str
    official_name: str
    capital: str
    region: str
    subregion: str
    population: int
    area_km2: float
    government_type: str
    languages: list[str]
    currency: str
    latitude: float
    longitude: float
    alliances: list[str]
    bordering_countries: list[str]
    head_of_state: Optional[str]
    head_of_government: Optional[str]
    flag_emoji: Optional[str]
    interesting_facts: list[str]

    class Config:
        from_attributes = True


class AIQuestionRequest(BaseModel):
    question: str
    country_code: Optional[str] = None


class AIResponse(BaseModel):
    answer: str
    confidence: float
    sources: list[str]
```

Update `backend/app/schemas/__init__.py`:
```python
from backend.app.schemas.country import CountryResponse, AIQuestionRequest, AIResponse

__all__ = ["CountryResponse", "AIQuestionRequest", "AIResponse"]
```

**Step 5: Implement countries routes**

Create `backend/app/routes/countries.py`:
```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.models.country import Alliance
from backend.app.schemas.country import CountryResponse

router = APIRouter(prefix="/api/countries", tags=["countries"])


def country_to_response(country) -> CountryResponse:
    return CountryResponse(
        iso_code=country.iso_code,
        name=country.name,
        official_name=country.official_name,
        capital=country.capital,
        region=country.region,
        subregion=country.subregion,
        population=country.population,
        area_km2=country.area_km2,
        government_type=country.government_type.value,
        languages=country.languages,
        currency=country.currency,
        latitude=country.latitude,
        longitude=country.longitude,
        alliances=[a.value for a in country.alliances],
        bordering_countries=country.bordering_countries,
        head_of_state=country.head_of_state,
        head_of_government=country.head_of_government,
        flag_emoji=country.flag_emoji,
        interesting_facts=country.interesting_facts,
    )


@router.get("", response_model=list[CountryResponse])
def get_countries(
    region: Optional[str] = Query(None, description="Filter by region"),
    nato: Optional[bool] = Query(None, description="Filter NATO members"),
    eu: Optional[bool] = Query(None, description="Filter EU members"),
    db: Session = Depends(lambda: None),  # Injected by main.py
):
    repo = CountryRepository(db)

    if nato:
        countries = repo.filter_by_alliance(Alliance.NATO)
    elif eu:
        countries = repo.filter_by_alliance(Alliance.EU)
    elif region:
        countries = repo.filter_by_region(region)
    else:
        countries = repo.get_all()

    return [country_to_response(c) for c in countries]


@router.get("/search", response_model=list[CountryResponse])
def search_countries(
    q: str = Query(..., min_length=1, description="Search query"),
    db: Session = Depends(lambda: None),
):
    repo = CountryRepository(db)
    countries = repo.search_by_name(q)
    return [country_to_response(c) for c in countries]


@router.get("/{iso_code}", response_model=CountryResponse)
def get_country(
    iso_code: str,
    db: Session = Depends(lambda: None),
):
    repo = CountryRepository(db)
    country = repo.get_by_code(iso_code)

    if not country:
        raise HTTPException(status_code=404, detail="Country not found")

    return country_to_response(country)
```

**Step 6: Implement AI routes**

Create `backend/app/routes/ai.py`:
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.services.ai_service import AIService
from backend.app.schemas.country import AIQuestionRequest, AIResponse
from backend.app.config import get_settings

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/ask", response_model=AIResponse)
def ask_question(
    request: AIQuestionRequest,
    db: Session = Depends(lambda: None),
):
    settings = get_settings()

    if not settings.anthropic_api_key:
        raise HTTPException(
            status_code=503,
            detail="AI service not configured. Set ANTHROPIC_API_KEY."
        )

    repo = CountryRepository(db)

    if request.country_code:
        country = repo.get_by_code(request.country_code)
        countries = [country] if country else []
    else:
        countries = repo.get_all()

    ai_service = AIService(api_key=settings.anthropic_api_key)
    response = ai_service.ask(question=request.question, countries=countries)

    return AIResponse(
        answer=response.answer,
        confidence=response.confidence,
        sources=response.sources,
    )
```

Update `backend/app/routes/__init__.py`:
```python
from backend.app.routes.countries import router as countries_router
from backend.app.routes.ai import router as ai_router

__all__ = ["countries_router", "ai_router"]
```

**Step 7: Implement main FastAPI app**

Create `backend/app/main.py`:
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.routes.countries import router as countries_router
from backend.app.routes.ai import router as ai_router
from worldwise_core.models.database import Base
from worldwise_core.data.seed import seed_database


settings = get_settings()
engine = create_engine(settings.database_url)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database on startup
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        from worldwise_core.models.database import CountryDB
        if session.query(CountryDB).count() == 0:
            seed_database(session)
    yield


app = FastAPI(
    title="WorldWise API",
    description="Educational API for learning about countries of the world",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    with Session(engine) as session:
        yield session


# Override the placeholder dependency in routers
countries_router.dependencies = [Depends(get_db)]
for route in countries_router.routes:
    if hasattr(route, "dependant"):
        for dep in route.dependant.dependencies:
            if dep.name == "db":
                dep.call = get_db

ai_router.dependencies = [Depends(get_db)]
for route in ai_router.routes:
    if hasattr(route, "dependant"):
        for dep in route.dependant.dependencies:
            if dep.name == "db":
                dep.call = get_db


app.include_router(countries_router)
app.include_router(ai_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to WorldWise API",
        "docs": "/docs",
        "version": "0.1.0",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
```

Update `backend/app/__init__.py`:
```python
from backend.app.main import app

__all__ = ["app"]
```

**Step 8: Run tests to verify they pass**

```bash
uv run pytest backend/tests/test_api.py -v
```
Expected: PASS (7 tests)

**Step 9: Commit**

```bash
git add backend/
git commit -m "feat(backend): implement FastAPI with countries and AI endpoints"
```

---

## Task 9: Set Up React Frontend

**Files:**
- Create: `web/vite.config.ts`
- Create: `web/tsconfig.json`
- Create: `web/tailwind.config.js`
- Create: `web/postcss.config.js`
- Create: `web/index.html`
- Create: `web/src/main.tsx`
- Create: `web/src/App.tsx`
- Create: `web/src/index.css`

**Step 1: Create Vite config**

Create `web/vite.config.ts`:
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

**Step 2: Create TypeScript config**

Create `web/tsconfig.json`:
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

Create `web/tsconfig.node.json`:
```json
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
```

**Step 3: Create Tailwind config**

Create `web/tailwind.config.js`:
```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
        },
      },
    },
  },
  plugins: [],
}
```

Create `web/postcss.config.js`:
```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

**Step 4: Create index.html**

Create `web/index.html`:
```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>WorldWise - Learn About Countries</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

**Step 5: Create CSS**

Create `web/src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  @apply bg-gray-50 text-gray-900;
}

.leaflet-container {
  @apply h-full w-full rounded-lg;
}
```

**Step 6: Create main entry point**

Create `web/src/main.tsx`:
```typescript
import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'
import App from './App'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      retry: 1,
    },
  },
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>,
)
```

**Step 7: Create App component**

Create `web/src/App.tsx`:
```typescript
import { Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout'
import { HomePage } from './pages/HomePage'
import { CountryPage } from './pages/CountryPage'
import { AskPage } from './pages/AskPage'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/country/:code" element={<CountryPage />} />
        <Route path="/ask" element={<AskPage />} />
      </Routes>
    </Layout>
  )
}

export default App
```

**Step 8: Commit frontend scaffolding**

```bash
git add web/
git commit -m "feat(web): scaffold React frontend with Vite, Tailwind, and routing"
```

---

## Task 10: Implement Frontend Components

**Files:**
- Create: `web/src/types/country.ts`
- Create: `web/src/lib/api.ts`
- Create: `web/src/hooks/useCountries.ts`
- Create: `web/src/components/Layout.tsx`
- Create: `web/src/components/CountryCard.tsx`
- Create: `web/src/components/CountryMap.tsx`
- Create: `web/src/components/SearchBar.tsx`
- Create: `web/src/pages/HomePage.tsx`
- Create: `web/src/pages/CountryPage.tsx`
- Create: `web/src/pages/AskPage.tsx`

**Step 1: Create types**

Create `web/src/types/country.ts`:
```typescript
export interface Country {
  iso_code: string
  name: string
  official_name: string
  capital: string
  region: string
  subregion: string
  population: number
  area_km2: number
  government_type: string
  languages: string[]
  currency: string
  latitude: number
  longitude: number
  alliances: string[]
  bordering_countries: string[]
  head_of_state: string | null
  head_of_government: string | null
  flag_emoji: string | null
  interesting_facts: string[]
}

export interface AIResponse {
  answer: string
  confidence: number
  sources: string[]
}
```

**Step 2: Create API client**

Create `web/src/lib/api.ts`:
```typescript
import axios from 'axios'
import type { Country, AIResponse } from '../types/country'

const api = axios.create({
  baseURL: '/api',
})

export async function getCountries(params?: {
  region?: string
  nato?: boolean
  eu?: boolean
}): Promise<Country[]> {
  const { data } = await api.get('/countries', { params })
  return data
}

export async function getCountry(code: string): Promise<Country> {
  const { data } = await api.get(`/countries/${code}`)
  return data
}

export async function searchCountries(query: string): Promise<Country[]> {
  const { data } = await api.get('/countries/search', { params: { q: query } })
  return data
}

export async function askQuestion(question: string, countryCode?: string): Promise<AIResponse> {
  const { data } = await api.post('/ai/ask', {
    question,
    country_code: countryCode,
  })
  return data
}
```

**Step 3: Create hooks**

Create `web/src/hooks/useCountries.ts`:
```typescript
import { useQuery, useMutation } from '@tanstack/react-query'
import { getCountries, getCountry, searchCountries, askQuestion } from '../lib/api'

export function useCountries(params?: { region?: string; nato?: boolean; eu?: boolean }) {
  return useQuery({
    queryKey: ['countries', params],
    queryFn: () => getCountries(params),
  })
}

export function useCountry(code: string) {
  return useQuery({
    queryKey: ['country', code],
    queryFn: () => getCountry(code),
    enabled: !!code,
  })
}

export function useCountrySearch(query: string) {
  return useQuery({
    queryKey: ['countries', 'search', query],
    queryFn: () => searchCountries(query),
    enabled: query.length >= 2,
  })
}

export function useAskQuestion() {
  return useMutation({
    mutationFn: ({ question, countryCode }: { question: string; countryCode?: string }) =>
      askQuestion(question, countryCode),
  })
}
```

**Step 4: Create Layout component**

Create `web/src/components/Layout.tsx`:
```typescript
import { Link } from 'react-router-dom'
import type { ReactNode } from 'react'

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-primary-600 text-white shadow-md">
        <nav className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link to="/" className="text-2xl font-bold">
            WorldWise
          </Link>
          <div className="flex gap-6">
            <Link to="/" className="hover:text-primary-50 transition-colors">
              Explore
            </Link>
            <Link to="/ask" className="hover:text-primary-50 transition-colors">
              Ask AI
            </Link>
          </div>
        </nav>
      </header>
      <main className="flex-1 container mx-auto px-4 py-8">
        {children}
      </main>
      <footer className="bg-gray-100 border-t">
        <div className="container mx-auto px-4 py-4 text-center text-gray-600">
          WorldWise - Learn about countries of the world
        </div>
      </footer>
    </div>
  )
}
```

**Step 5: Create CountryCard component**

Create `web/src/components/CountryCard.tsx`:
```typescript
import { Link } from 'react-router-dom'
import type { Country } from '../types/country'

interface CountryCardProps {
  country: Country
}

export function CountryCard({ country }: CountryCardProps) {
  return (
    <Link
      to={`/country/${country.iso_code}`}
      className="block bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-4"
    >
      <div className="flex items-start gap-3">
        <span className="text-4xl">{country.flag_emoji}</span>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-lg truncate">{country.name}</h3>
          <p className="text-gray-600 text-sm">{country.capital}</p>
          <div className="flex flex-wrap gap-1 mt-2">
            <span className="px-2 py-0.5 bg-blue-100 text-blue-800 text-xs rounded">
              {country.region}
            </span>
            <span className="px-2 py-0.5 bg-green-100 text-green-800 text-xs rounded">
              {country.government_type.replace(/_/g, ' ')}
            </span>
          </div>
        </div>
      </div>
      <div className="mt-3 text-sm text-gray-500">
        Population: {country.population.toLocaleString()}
      </div>
    </Link>
  )
}
```

**Step 6: Create CountryMap component**

Create `web/src/components/CountryMap.tsx`:
```typescript
import { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import type { Country } from '../types/country'

interface CountryMapProps {
  country: Country
  className?: string
}

export function CountryMap({ country, className = 'h-64' }: CountryMapProps) {
  const mapRef = useRef<HTMLDivElement>(null)
  const mapInstanceRef = useRef<L.Map | null>(null)

  useEffect(() => {
    if (!mapRef.current) return

    // Clean up previous map instance
    if (mapInstanceRef.current) {
      mapInstanceRef.current.remove()
    }

    const map = L.map(mapRef.current).setView(
      [country.latitude, country.longitude],
      5
    )

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
    }).addTo(map)

    L.marker([country.latitude, country.longitude])
      .addTo(map)
      .bindPopup(`<b>${country.name}</b><br>${country.capital}`)
      .openPopup()

    mapInstanceRef.current = map

    return () => {
      map.remove()
    }
  }, [country])

  return <div ref={mapRef} className={className} />
}
```

**Step 7: Create SearchBar component**

Create `web/src/components/SearchBar.tsx`:
```typescript
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useCountrySearch } from '../hooks/useCountries'

export function SearchBar() {
  const [query, setQuery] = useState('')
  const [isOpen, setIsOpen] = useState(false)
  const navigate = useNavigate()
  const { data: results } = useCountrySearch(query)

  useEffect(() => {
    setIsOpen(query.length >= 2 && (results?.length ?? 0) > 0)
  }, [query, results])

  return (
    <div className="relative w-full max-w-md">
      <input
        type="text"
        placeholder="Search countries..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
      />
      {isOpen && results && (
        <div className="absolute z-10 w-full mt-1 bg-white border rounded-lg shadow-lg max-h-60 overflow-y-auto">
          {results.map((country) => (
            <button
              key={country.iso_code}
              onClick={() => {
                navigate(`/country/${country.iso_code}`)
                setQuery('')
                setIsOpen(false)
              }}
              className="w-full px-4 py-2 text-left hover:bg-gray-100 flex items-center gap-2"
            >
              <span>{country.flag_emoji}</span>
              <span>{country.name}</span>
              <span className="text-gray-500 text-sm ml-auto">{country.capital}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
```

**Step 8: Create HomePage**

Create `web/src/pages/HomePage.tsx`:
```typescript
import { useState } from 'react'
import { useCountries } from '../hooks/useCountries'
import { CountryCard } from '../components/CountryCard'
import { SearchBar } from '../components/SearchBar'

export function HomePage() {
  const [filter, setFilter] = useState<{ region?: string; nato?: boolean; eu?: boolean }>({})
  const { data: countries, isLoading } = useCountries(filter)

  const regions = ['All', 'Africa', 'Americas', 'Asia', 'Europe', 'Oceania']

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-4">Explore Countries</h1>
        <div className="flex flex-col md:flex-row gap-4 items-start md:items-center">
          <SearchBar />
          <div className="flex gap-2 flex-wrap">
            {regions.map((region) => (
              <button
                key={region}
                onClick={() => setFilter(region === 'All' ? {} : { region })}
                className={`px-3 py-1 rounded-full text-sm transition-colors ${
                  (region === 'All' && !filter.region) || filter.region === region
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 hover:bg-gray-300'
                }`}
              >
                {region}
              </button>
            ))}
            <button
              onClick={() => setFilter({ nato: true })}
              className={`px-3 py-1 rounded-full text-sm transition-colors ${
                filter.nato ? 'bg-blue-600 text-white' : 'bg-gray-200 hover:bg-gray-300'
              }`}
            >
              NATO
            </button>
            <button
              onClick={() => setFilter({ eu: true })}
              className={`px-3 py-1 rounded-full text-sm transition-colors ${
                filter.eu ? 'bg-yellow-600 text-white' : 'bg-gray-200 hover:bg-gray-300'
              }`}
            >
              EU
            </button>
          </div>
        </div>
      </div>

      {isLoading ? (
        <div className="text-center py-8">Loading countries...</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {countries?.map((country) => (
            <CountryCard key={country.iso_code} country={country} />
          ))}
        </div>
      )}
    </div>
  )
}
```

**Step 9: Create CountryPage**

Create `web/src/pages/CountryPage.tsx`:
```typescript
import { useParams, Link } from 'react-router-dom'
import { useCountry } from '../hooks/useCountries'
import { CountryMap } from '../components/CountryMap'

export function CountryPage() {
  const { code } = useParams<{ code: string }>()
  const { data: country, isLoading, error } = useCountry(code!)

  if (isLoading) {
    return <div className="text-center py-8">Loading...</div>
  }

  if (error || !country) {
    return (
      <div className="text-center py-8">
        <p className="text-red-600">Country not found</p>
        <Link to="/" className="text-primary-600 hover:underline">
          Back to home
        </Link>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <Link to="/" className="text-primary-600 hover:underline mb-4 inline-block">
        &larr; Back to countries
      </Link>

      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="p-6 border-b">
          <div className="flex items-center gap-4">
            <span className="text-6xl">{country.flag_emoji}</span>
            <div>
              <h1 className="text-3xl font-bold">{country.name}</h1>
              <p className="text-gray-600">{country.official_name}</p>
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-6 p-6">
          <div>
            <h2 className="text-xl font-semibold mb-4">Information</h2>
            <dl className="space-y-2">
              <div className="flex justify-between">
                <dt className="text-gray-600">Capital</dt>
                <dd className="font-medium">{country.capital}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Region</dt>
                <dd className="font-medium">{country.region} / {country.subregion}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Population</dt>
                <dd className="font-medium">{country.population.toLocaleString()}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Area</dt>
                <dd className="font-medium">{country.area_km2.toLocaleString()} km²</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Government</dt>
                <dd className="font-medium capitalize">{country.government_type.replace(/_/g, ' ')}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Languages</dt>
                <dd className="font-medium">{country.languages.join(', ')}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Currency</dt>
                <dd className="font-medium">{country.currency}</dd>
              </div>
              {country.head_of_state && (
                <div className="flex justify-between">
                  <dt className="text-gray-600">Head of State</dt>
                  <dd className="font-medium">{country.head_of_state}</dd>
                </div>
              )}
              {country.head_of_government && country.head_of_government !== country.head_of_state && (
                <div className="flex justify-between">
                  <dt className="text-gray-600">Head of Government</dt>
                  <dd className="font-medium">{country.head_of_government}</dd>
                </div>
              )}
            </dl>

            {country.alliances.length > 0 && (
              <div className="mt-4">
                <h3 className="font-semibold mb-2">Alliances</h3>
                <div className="flex flex-wrap gap-2">
                  {country.alliances.map((alliance) => (
                    <span
                      key={alliance}
                      className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm"
                    >
                      {alliance}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div>
            <h2 className="text-xl font-semibold mb-4">Location</h2>
            <CountryMap country={country} className="h-64 rounded-lg" />

            {country.bordering_countries.length > 0 && (
              <div className="mt-4">
                <h3 className="font-semibold mb-2">Bordering Countries</h3>
                <p className="text-gray-600">{country.bordering_countries.join(', ')}</p>
              </div>
            )}
          </div>
        </div>

        {country.interesting_facts.length > 0 && (
          <div className="p-6 bg-green-50 border-t">
            <h2 className="text-xl font-semibold mb-4">Interesting Facts</h2>
            <ul className="space-y-2">
              {country.interesting_facts.map((fact, index) => (
                <li key={index} className="flex items-start gap-2">
                  <span className="text-green-600">•</span>
                  <span>{fact}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  )
}
```

**Step 10: Create AskPage**

Create `web/src/pages/AskPage.tsx`:
```typescript
import { useState } from 'react'
import { useAskQuestion } from '../hooks/useCountries'

export function AskPage() {
  const [question, setQuestion] = useState('')
  const { mutate: ask, data: response, isPending, error } = useAskQuestion()

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (question.trim()) {
      ask({ question })
    }
  }

  const exampleQuestions = [
    "What is the capital of Japan?",
    "Which countries are members of NATO?",
    "What languages are spoken in India?",
    "Which European countries have a monarchy?",
  ]

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold mb-4">Ask WorldWise AI</h1>
      <p className="text-gray-600 mb-6">
        Ask any question about countries and I'll help you find the answer.
      </p>

      <form onSubmit={handleSubmit} className="mb-6">
        <div className="flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about countries..."
            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
          <button
            type="submit"
            disabled={isPending || !question.trim()}
            className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isPending ? 'Thinking...' : 'Ask'}
          </button>
        </div>
      </form>

      {response && (
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="prose max-w-none">
            <p>{response.answer}</p>
          </div>
          <div className="mt-4 flex items-center gap-4 text-sm text-gray-500">
            <span>Confidence: {Math.round(response.confidence * 100)}%</span>
            <span>Sources: {response.sources.join(', ')}</span>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 text-red-700 rounded-lg p-4 mb-6">
          Failed to get answer. Please make sure the API is running and configured.
        </div>
      )}

      <div className="bg-gray-50 rounded-lg p-4">
        <h3 className="font-semibold mb-3">Try these questions:</h3>
        <div className="flex flex-wrap gap-2">
          {exampleQuestions.map((q) => (
            <button
              key={q}
              onClick={() => setQuestion(q)}
              className="px-3 py-1 bg-white border rounded-full text-sm hover:bg-gray-100"
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
```

**Step 11: Commit frontend components**

```bash
git add web/
git commit -m "feat(web): implement country explorer, detail view, map, and AI ask page"
```

---

## Task 11: Final Integration and Documentation

**Step 1: Update README with setup instructions**

Edit `README.md` to include complete setup instructions.

**Step 2: Create .env.example**

Create `.env.example`:
```bash
ANTHROPIC_API_KEY=your_api_key_here
```

**Step 3: Run all tests**

```bash
uv run pytest -v
```
Expected: All tests pass

**Step 4: Test manually**

```bash
# Terminal 1: Start backend
uv run uvicorn backend.app.main:app --reload

# Terminal 2: Start frontend
cd web && npm install && npm run dev

# Terminal 3: Test CLI
uv run worldwise list
uv run worldwise lookup US
uv run worldwise ask "What is the capital of France?"
```

**Step 5: Final commit**

```bash
git add -A
git commit -m "docs: complete Phase 1 MVP setup with all components integrated"
```

---

## Summary

This plan implements WorldWise Phase 1 MVP with:

1. **Core library** - Country models, database, repository, AI service
2. **CLI** - lookup, list, ask commands with rich terminal output
3. **Backend** - FastAPI with countries and AI endpoints
4. **Frontend** - React app with country explorer, detail view, map, and AI chat

Total tasks: 11
Estimated commits: 12
Test coverage: Models, repository, API endpoints, CLI commands
