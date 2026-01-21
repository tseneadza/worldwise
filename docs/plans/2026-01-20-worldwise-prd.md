# WorldWise - Product Requirements Document

**Version**: 1.0
**Date**: 2026-01-20
**Status**: Draft

---

## 1. Product Vision & Overview

### Product Name
WorldWise (working title)

### Vision
An educational platform that makes learning about the world's countries engaging, accessible, and comprehensive - serving as both a quick reference tool and a structured learning environment for users of all ages.

### Core Value Propositions
- **Instant answers**: Look up any country fact in seconds
- **Deep learning**: Progress from basics to expert-level geopolitical knowledge
- **Multi-modal access**: Use via web browser, command line, or desktop app - your choice
- **AI-powered**: Ask natural questions, get intelligent tutoring, explore connections between countries

### Target Audience
- K-12 students learning geography and civics
- College students studying international relations, political science
- Trivia enthusiasts and geography hobbyists
- Researchers needing quick country data
- Anyone curious about the world

### Platform Strategy
| Platform | Description |
|----------|-------------|
| **Web App** | Primary visual experience with interactive maps, rich UI, gamification |
| **Console App** | Fast lookups, scriptable queries, power-user workflows |
| **Desktop App** | Electron wrapper, offline-capable |
| **Mobile App** | Future phase |

---

## 2. Country Data Model

### Core Country Entity

| Category | Data Points |
|----------|-------------|
| **Identity** | Official name, common name, ISO codes, flag, national anthem |
| **Geography** | Continent, region, coordinates, area (km²), bordering countries, coastline, terrain type |
| **Map Data** | GeoJSON boundaries, capital coordinates, major cities |
| **Demographics** | Population (current + historical), population density, urban/rural split |
| **Languages** | Official language(s), recognized languages, commonly spoken languages, literacy rate |
| **Government** | Government type (democracy/monarchy/communist/etc.), current head of state, head of government, ruling party/coalition |
| **Alliances** | NATO membership, UN membership, EU membership, other major alliances/treaties |
| **Economy** | GDP, currency, major industries (overview only) |
| **Relations** | Formal allies, neighboring relationships, historical context |

### Data Sources

| Source Type | Use Case | Update Frequency |
|-------------|----------|------------------|
| **Curated core** | Country identity, geography, government type, alliances | Quarterly |
| **Live APIs** | Population, current leaders, GDP (REST Countries, World Bank) | Real-time |
| **AI-generated** | Historical context, interesting facts, relationship explanations | On-demand |

---

## 3. Core Features

### 3.1 Country Explorer
- Browse all 195 countries via list, grid, or map view
- Filter by continent, region, government type, alliance membership, language
- Sort by name, population, area, alphabetical
- Quick search with autocomplete

### 3.2 Country Detail View
- All data points from the data model displayed in organized sections
- Interactive map showing location, borders, neighbors (click to navigate)
- "Did you know?" facts rotated on each visit
- Related countries suggestions (neighbors, same alliance, similar government)

### 3.3 Comparison Tool
- Side-by-side comparison of 2-4 countries
- Visual charts for numeric data (population, area, GDP)
- Highlight similarities and differences

### 3.4 AI Assistant
- Natural language Q&A ("Which European monarchies are in NATO?")
- Tutoring mode with adaptive difficulty
- Research mode for complex queries ("Compare the governments of Scandinavian countries")
- Generates new feature ideas from user questions (logged for review)

### 3.5 Learning System
- Quizzes: capitals, flags, locations, government types
- Progress tracking per topic and region
- Achievements and badges
- Suggested learning path based on difficulty

---

## 4. Platform-Specific Features

### 4.1 Web App
- Rich interactive map (Mapbox or Leaflet) with toggleable layers:
  - Political boundaries
  - Terrain/topography
  - Population density heatmap
  - Alliance overlays (NATO countries highlighted, etc.)
- Visual dashboard with charts and infographics
- Drag-and-drop country comparisons
- Animated quiz experiences with visual feedback
- User accounts for progress sync across devices

### 4.2 Console App (CLI)
- Fast single-command lookups: `worldwise lookup France --capital`
- Query syntax for filtering: `worldwise list --nato --continent=europe`
- Tabular output, JSON export for scripting
- Interactive REPL mode for exploration
- ASCII map representation (simplified)
- Quiz mode in terminal with keyboard input
- AI chat via `worldwise ask "Which countries border Germany?"`
- Pipe-friendly for integration with other tools

### 4.3 Desktop App (Electron)
- Wraps web app for offline capability
- Local data cache updated on connect
- System tray quick lookup
- Keyboard shortcuts for power users
- Offline quiz mode

### 4.4 Shared Across All Platforms
- Same underlying data and logic (core library)
- Feature flags to enable/disable platform-specific features
- Consistent AI responses regardless of platform

---

## 5. AI Agent Architecture

### 5.1 Capabilities

| Mode | Description | Example |
|------|-------------|---------|
| **Q&A** | Direct factual answers from data | "What's the population of Japan?" |
| **Comparative** | Analyze and compare multiple countries | "How do Nordic countries differ in government?" |
| **Tutor** | Guide learning, explain concepts, quiz | "Teach me about Southeast Asian capitals" |
| **Explorer** | Suggest interesting connections and facts | "Tell me something surprising about landlocked countries" |
| **Research** | Complex multi-step queries | "List all democracies that were monarchies 100 years ago" |

### 5.2 Implementation
- Powered by LLM (Claude API or similar)
- Grounded in app's curated data - AI queries the database first, then augments
- Conversation context maintained per session
- Confidence levels shown for AI-generated vs. curated facts

### 5.3 Feature Discovery Loop
- AI logs questions it cannot fully answer from existing data
- Monthly review of question patterns identifies new feature/data candidates
- Example: Many users ask about "national dishes" → add cuisine data field

### 5.4 Safety & Accuracy
- Political/sensitive topics handled factually, not editorially
- Clear labeling when data is AI-generated vs. verified
- User feedback mechanism to flag incorrect information

---

## 6. Learning & Gamification System

### 6.1 Learning Paths

| Level | Content |
|-------|---------|
| **Beginner** | Major countries (G20), capitals, continents, basic government types |
| **Intermediate** | All countries, languages, alliances, regional geography |
| **Advanced** | Historical context, complex relationships, lesser-known facts |

Users can follow suggested path or jump freely.

### 6.2 Quiz Types

| Quiz | Format | Difficulty Range |
|------|--------|------------------|
| Capital Match | Country → Capital (multiple choice or type) | Easy → Hard |
| Flag Identifier | Flag image → Country name | Easy → Hard |
| Map Pinpoint | "Click where [Country] is located" | Medium → Hard |
| Government Type | Classify countries by system | Medium |
| Alliance Check | "Is [Country] a member of [Alliance]?" | Easy → Medium |
| Border Neighbors | Name all countries bordering X | Medium → Hard |
| Language Match | Official languages of a country | Medium |
| Leader ID | Current head of state/government | Hard (changes often) |

### 6.3 Achievements

- Regional mastery badges (e.g., "European Expert")
- Topic mastery (e.g., "Capital Commander", "Alliance Ace")
- Streaks for daily practice
- Leaderboards (optional, opt-in)

### 6.4 Progress Tracking

- Per-country knowledge score
- Per-topic proficiency percentage
- Visual world map showing "mastered" vs "learning" vs "unexplored"

---

## 7. Technical Architecture

### 7.1 Monorepo Structure

```
worldwise/
├── core/                 # Python shared library
│   ├── models/           # Country data models
│   ├── services/         # Business logic, AI integration
│   ├── data/             # Curated datasets (JSON/SQLite)
│   └── api_clients/      # External API wrappers
├── backend/              # FastAPI server
│   ├── routes/           # REST endpoints
│   ├── graphql/          # Optional GraphQL layer
│   └── websocket/        # Real-time AI chat
├── web/                  # React frontend
│   ├── components/       # UI components
│   ├── pages/            # Routes
│   └── maps/             # Map integration (Mapbox/Leaflet)
├── cli/                  # Python CLI (uses core)
│   └── commands/         # Click/Typer commands
├── electron/             # Desktop wrapper
├── shared/               # Cross-platform types, constants
├── tests/                # Unified test suite
└── docs/                 # Documentation, PRD, plans
```

### 7.2 Key Technologies

| Component | Technology |
|-----------|------------|
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy, Pydantic |
| **Frontend** | React 18, TypeScript, TailwindCSS, React Query |
| **Maps** | Mapbox GL JS or Leaflet with OpenStreetMap |
| **CLI** | Typer (modern Click alternative), Rich (terminal formatting) |
| **AI** | Claude API (or configurable LLM provider) |
| **Database** | PostgreSQL (production), SQLite (dev/offline) |
| **Desktop** | Electron with local SQLite cache |

### 7.3 Architecture Approach

**Monorepo with Shared Core Library**
- Single repository with `/core` (Python), `/web` (React), `/cli` (Python), `/electron` (wrapper)
- Core library handles all data, business logic, AI integration
- Web and CLI import the core as a dependency
- Maximum code reuse, guaranteed feature parity, easier to maintain

---

## 8. Roadmap

### Phase 1 - MVP
- Web app with core features (explorer, detail view, basic maps)
- CLI with lookup and query commands
- AI assistant (Q&A mode)
- Basic quiz system (capitals, flags)

### Phase 2 - Enhanced Learning
- Full gamification (achievements, streaks, leaderboards)
- All quiz types implemented
- Rich interactive map layers
- AI tutor mode
- User accounts and progress sync

### Phase 3 - Desktop & Polish
- Electron app with offline support
- Comparison tool
- AI research mode
- Community features (share scores, challenge friends)

### Phase 4 - Mobile (Future)
- **Recommended approach**: React Native for consistency with web team skills
- Mobile-optimized UI but same core data/logic via API
- Offline mode with synced local database
- Push notifications for daily learning reminders

### Feature Discovery Pipeline
- AI-logged unanswered questions reviewed monthly
- Top requests prioritized for next release
- Examples: cuisine, national holidays, historical events, economic indicators

---

## 9. Success Metrics

| Metric | Target |
|--------|--------|
| Daily Active Users | Track growth month-over-month |
| Quiz completion rate | > 70% of started quizzes completed |
| Learning path progression | > 50% of users advance past beginner |
| AI query satisfaction | > 85% of queries answered without escalation |
| Cross-platform usage | > 20% of users try multiple platforms |

---

## 10. Open Questions

- [ ] Specific map provider selection (Mapbox vs Leaflet/OSM) - cost vs features
- [ ] User authentication strategy (OAuth providers, email/password, or both)
- [ ] Monetization model (free, freemium, educational licensing)
- [ ] Content moderation approach for community features
- [ ] Accessibility requirements (WCAG compliance level)

---

## Appendix A: Example User Stories

**As a student**, I want to quickly look up the capital of any country so I can complete my homework.

**As a geography enthusiast**, I want to quiz myself on country locations so I can improve my map knowledge.

**As a researcher**, I want to compare multiple countries' government types so I can write my political science paper.

**As a casual user**, I want to ask the AI interesting questions about countries so I can learn fun facts.

**As a power user**, I want to query country data from the command line so I can script reports.

---

## Appendix B: Competitive Landscape

| Competitor | Strengths | WorldWise Differentiator |
|------------|-----------|--------------------------|
| Sporcle | Large quiz library | AI-powered learning, not just quizzes |
| World Factbook | Comprehensive data | Modern UX, interactive maps, gamification |
| Seterra | Great map quizzes | Full data platform + AI assistant |
| Google Maps | Best maps | Education-focused, structured learning |

---

*Document created through collaborative brainstorming session.*
