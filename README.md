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
