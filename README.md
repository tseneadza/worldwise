# WorldWise

An educational platform for learning about countries of the world.

## Project Structure

```
worldwise/
├── core/           # Shared Python library
│   ├── models/     # Country data models
│   ├── services/   # Business logic, AI integration
│   └── data/       # Seed data (countries.json)
├── backend/        # FastAPI server
│   ├── app/
│   │   ├── routes/ # API endpoints
│   │   └── schemas/ # Pydantic schemas
│   └── tests/      # API tests
├── cli/            # Command-line interface
│   └── worldwise_cli/
│       └── commands/ # CLI commands
├── web/            # React frontend
│   └── src/
│       ├── components/ # React components
│       ├── pages/      # Page components
│       ├── hooks/      # React hooks
│       └── lib/        # API client
└── docs/           # Documentation
```

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- uv (Python package manager) - Install from [uv.pm](https://github.com/astral-sh/uv)

### 1. Install Dependencies

```bash
# Install Python packages (from project root)
uv sync

# Install web dependencies
cd web && npm install && cd ..
```

### 2. Set Up Environment Variables

Create a `.env` file in the root directory:

```bash
ANTHROPIC_API_KEY=your_api_key_here
```

**Important Notes:**
- The **Anthropic API key is optional** - the app works without it for browsing countries, viewing details, and using the CLI
- The API key is **only required for the AI Assistant feature** (the "Ask AI" page)
- Without the API key, you'll see an error when trying to use the AI assistant, but all other features work normally
- Get your API key from [Anthropic Console](https://console.anthropic.com/)
- The **backend API** (FastAPI server) runs independently and doesn't require the Anthropic key

### 3. Start the Application

**Option A: Start both servers manually**

```bash
# Terminal 1: Start backend (runs on http://localhost:8000)
uv run uvicorn backend.app.main:app --reload

# Terminal 2: Start frontend (runs on http://localhost:5112)
cd web && npm run dev
```

**Option B: Use the start script**

```bash
./start.sh
```

This starts both the backend and frontend with a single command. Press Ctrl+C to stop both servers.

**Option C: Start from Codehome Hub**

If you have the Codehome Hub running (http://localhost:8085), you can start WorldWise directly from the Hub dashboard.

The backend will automatically:
- Create the SQLite database on first run
- Seed it with 12 major countries
- Start the API server with hot-reload

The frontend will:
- Start the Vite dev server
- Proxy API requests to the backend
- Enable hot module replacement

### 4. Access the Application

- **Web App**: http://localhost:5112
- **API Docs**: http://localhost:8000/docs
- **API Alternative Docs**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000/

### Ports

| Service   | Port | Configured in |
| --------- | ---- | -------------- |
| Frontend  | 5112 | `app.json` (Hub), `web/vite.config.ts`, `start.sh` |
| Backend   | 8000 | `start.sh` (and uvicorn default) |

When changing the frontend port, update all three so the Hub, Vite dev server, and start script stay in sync.

## Features

### Web Application
- **Country Explorer**: Browse all countries with search and filters
  - Filter by region (Africa, Americas, Asia, Europe, Oceania)
  - Filter by alliance (NATO, EU)
  - Search by country name
- **Country Details**: Comprehensive country information
  - Basic facts (capital, population, area, government type)
  - Interactive map showing country location
  - Alliances and bordering countries
  - Interesting facts
  - National dish drill-down with popular dishes and recipes
- **AI Assistant**: Ask natural language questions about countries
  - Context-aware answers using country data
  - Confidence scores and source attribution

### CLI Tool

```bash
# List all countries
uv run worldwise list

# Filter by region
uv run worldwise list --region Europe

# Filter by alliance
uv run worldwise list --nato
uv run worldwise list --eu

# Look up a specific country
uv run worldwise lookup US
uv run worldwise lookup France

# Search countries
uv run worldwise list --government federal_republic

# Ask the AI assistant
uv run worldwise ask "What is the capital of Japan?"
uv run worldwise ask "Which countries are members of NATO?" --country US

# JSON output
uv run worldwise lookup US --json
```

### API Endpoints

- `GET /api/countries` - List all countries (with optional filters)
- `GET /api/countries/{code}` - Get country by ISO code
- `GET /api/countries/{code}/dishes` - Get national + popular dishes (with recipes when available)
- `GET /api/countries/search?q={query}` - Search countries
- `POST /api/ai/ask` - Ask AI questions

See full API documentation at http://localhost:8000/docs when the backend is running.

## Development

### Running Tests

```bash
# Run all tests
uv run pytest -v

# Run tests for specific component
uv run pytest core/tests -v
uv run pytest backend/tests -v
uv run pytest cli/tests -v

# Run with coverage
uv run pytest --cov=core --cov=backend --cov=cli
```

### Database

The application uses SQLite for development. The database file is created at:
- `./worldwise.db` (project root) by default
- Or `~/.worldwise/worldwise.db` (for CLI)

**Database Behavior:**
- The database is **automatically created and seeded** with 12 major countries when the backend starts
- Country data is **persistent** - it's stored in the SQLite database and reused across app restarts
- The database is part of the app's core functionality - all country information comes from it
- **AI responses are NOT saved** to the database - they're generated on-demand from the Anthropic API
- The database stores: country facts, capitals, populations, alliances, and dish data

**One-time dishes seed (for existing countries):**
```bash
uv run python scripts/seed_dishes.py
```

Optional:
```bash
uv run python scripts/seed_dishes.py --limit 20
```

Notes:
- Requires `ANTHROPIC_API_KEY` in `.env`
- After this one-time load, new AI-added countries will get dishes during country creation

### Project Architecture

- **Monorepo**: Single repository with shared core library
- **Core Library**: Shared Python code used by backend and CLI
- **Backend**: FastAPI REST API
- **Frontend**: React + TypeScript + TailwindCSS
- **CLI**: Typer-based command-line interface

## Troubleshooting

### Backend won't start
- Ensure Python 3.11+ is installed
- Run `uv sync` to install dependencies
- Check that port 8000 is not in use

### Frontend won't start
- Ensure Node.js 20+ is installed
- Run `cd web && npm install`
- Check that port 5112 is not in use

### AI features not working
- Ensure `ANTHROPIC_API_KEY` is set in `.env`
- Check that the API key is valid
- AI features will show an error if the key is missing

### Database issues
- Delete `worldwise.db` to reset the database
- The database will be recreated and seeded on next backend start

## Contributing

This is a Phase 1 MVP implementation. See `docs/plans/` for the full implementation plan and PRD.

## License

[Add your license here]
