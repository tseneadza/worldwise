# WorldWise TODO - Extended Roadmap

## Currently Implemented (Phase 1 MVP) ✅

- [x] Monorepo structure with core/backend/cli/web
- [x] Country data model with SQLite database (12 countries seeded)
- [x] FastAPI backend with REST endpoints
- [x] React frontend with country explorer, detail pages, and AI chat
- [x] CLI with lookup, list, and ask commands
- [x] Leaflet map integration
- [x] AI-powered Q&A with conversation memory
- [x] Filtering by region, alliance, and territory type
- [x] Unit tests for core library
- [x] API tests for backend
- [x] Integration tests (24 tests covering territory filters, AI, end-to-end workflows)

---

## Phase 2: Enhanced Data & Core Features

### Expand Country Database

- [ ] Add remaining ~180 countries to seed data
- [ ] Add dependent territories (Puerto Rico, Guam, etc.)
- [ ] Add disputed territories (Taiwan, Kosovo, etc.)
- [ ] Add micro-nations (Vatican, Monaco, etc.)
- [ ] Add historical data (independence dates, former names)
- [ ] Add timezone information per country
- [ ] Add calling codes and internet TLDs
- [ ] Add national anthem audio files

### Data Freshness

- [ ] Integrate REST Countries API for population updates
- [ ] Add World Bank API integration for GDP/economic data
- [ ] Implement data staleness indicators (show "last updated" dates)
- [ ] Add automated data refresh scheduler

### Country Detail Enhancements

- [ ] Add country flag images (not just emoji)
- [ ] Add national emblem/coat of arms
- [ ] Add photos of famous landmarks
- [ ] Add climate information
- [ ] Add major cities beyond capital
- [ ] Add ethnic demographics
- [ ] Add religious demographics
- [ ] Add HDI (Human Development Index) scores

---

## Phase 2: User Experience & UI Improvements

### Navigation & Discovery

- [ ] Add breadcrumb navigation
- [ ] Implement "Related Countries" suggestions on detail page
- [ ] Add "Random Country" button for exploration
- [ ] Add country-of-the-day feature on homepage
- [ ] Implement keyboard shortcuts (j/k for navigation)
- [ ] Add dark mode toggle

### Search Improvements

- [ ] Add fuzzy search (find "USA" when searching "America")
- [ ] Add autocomplete suggestions in search bar
- [ ] Add search history
- [ ] Support searching by capital, language, currency

### Map Improvements

- [ ] Add political boundary polygon overlays (GeoJSON)
- [ ] Add alliance overlays (color NATO/EU countries differently)
- [ ] Add population density heatmap layer
- [ ] Add terrain/satellite view toggle
- [ ] Click neighboring countries on map to navigate
- [ ] Add mini world map on homepage showing explored countries
- [ ] Add zoom to region functionality

### Responsive Design

- [ ] Improve mobile layout for country cards
- [ ] Make map touch-friendly on mobile
- [ ] Add swipe gestures for country navigation
- [ ] Bottom navigation bar for mobile

---

## Phase 2: Learning & Gamification

### Quiz System

- [ ] Capital matching quiz (multiple choice)
- [ ] Flag identification quiz
- [ ] Map pinpoint quiz ("Click where France is")
- [ ] Government type classification quiz
- [ ] Language matching quiz
- [ ] Border neighbors quiz ("Name all countries bordering Germany")
- [ ] Alliance membership quiz
- [ ] Timed challenge modes

### Progress Tracking

- [ ] Track countries viewed by user
- [ ] Per-country knowledge score
- [ ] Per-region proficiency percentage
- [ ] Visual world map showing mastery levels
- [ ] Learning streaks (daily/weekly)
- [ ] Time spent learning analytics

### Achievements & Badges

- [ ] Regional mastery badges (e.g., "European Expert")
- [ ] Topic mastery badges (e.g., "Capital Commander")
- [ ] Streak achievements (7-day, 30-day)
- [ ] Quiz high score achievements
- [ ] Exploration achievements (viewed 50 countries)

---

## Phase 2: AI Enhancements

### AI Tutor Mode

- [ ] Adaptive difficulty based on user performance
- [ ] Structured lessons ("Teach me about African capitals")
- [ ] AI-generated practice questions
- [ ] Explanations with context

### AI Improvements

- [ ] Add voice input for questions
- [ ] Add text-to-speech for answers
- [ ] Support follow-up context ("What about its neighbor?")
- [ ] AI-suggested related questions
- [ ] Comparison queries ("Compare Japan and China")
- [ ] Multi-country queries with tables

### AI Research Mode

- [ ] Complex multi-step queries
- [ ] Generate country comparison reports
- [ ] Historical analysis mode
- [ ] Export AI research to PDF/Markdown

---

## Phase 2: Comparison & Analytics

### Country Comparison Tool

- [ ] Side-by-side comparison of 2-4 countries
- [ ] Visual bar charts for numeric data
- [ ] Difference highlighting
- [ ] Export comparison as image/PDF
- [ ] Share comparison via link

### Statistics Dashboard

- [ ] Global statistics overview page
- [ ] Regional statistics aggregation
- [ ] Charts: population distribution, government types, etc.
- [ ] Alliance membership Venn diagrams

---

## Phase 3: User System & Social

### Authentication

- [ ] User registration/login (email/password)
- [ ] OAuth integration (Google, GitHub)
- [ ] User profile page
- [ ] Progress sync across devices

### Social Features

- [ ] Share country facts to social media
- [ ] Leaderboards for quizzes (opt-in)
- [ ] Challenge friends to quizzes
- [ ] User-generated country fact submissions

---

## Phase 3: Platform Expansion

### Desktop App (Electron)

- [ ] Electron wrapper for web app
- [ ] Offline capability with local SQLite cache
- [ ] System tray quick lookup
- [ ] Global keyboard shortcuts
- [ ] Auto-update mechanism

### CLI Enhancements

- [ ] Interactive REPL mode
- [ ] ASCII map representation
- [ ] Quiz mode in terminal
- [ ] Export to CSV/JSON
- [ ] Pipe-friendly output formatting

### API Expansion

- [ ] GraphQL endpoint
- [ ] WebSocket for real-time AI chat
- [ ] Public API with rate limiting
- [ ] API key management
- [ ] OpenAPI documentation improvements

---

## Phase 4: Future Considerations

### Mobile App

- [ ] React Native app
- [ ] Offline mode with synced database
- [ ] Push notifications for daily learning
- [ ] Widget for country-of-the-day

### Accessibility

- [ ] WCAG 2.1 AA compliance audit
- [ ] Screen reader optimization
- [ ] Keyboard navigation improvements
- [ ] High contrast theme
- [ ] Reduce motion option

### Internationalization

- [ ] Support multiple UI languages
- [ ] Country names in local languages
- [ ] RTL language support

### Performance

- [ ] Add Redis caching for API
- [ ] Implement API response caching
- [ ] Lazy load country images
- [ ] Optimize bundle size
- [ ] Add service worker for offline web support

---

## Technical Debt & Maintenance

### Testing

- [ ] Add frontend unit tests (Vitest)
- [ ] Add end-to-end tests (Playwright)
- [ ] Increase test coverage to 80%+
- [ ] Add visual regression tests

### Code Quality

- [ ] Add Prettier for consistent formatting
- [ ] Stricter TypeScript config (no-any)
- [ ] Add pre-commit hooks (Husky)
- [ ] Set up GitHub Actions CI/CD

### Documentation

- [ ] API usage examples
- [ ] Contributing guide
- [ ] Architecture decision records
- [ ] Component storybook

---

## Quick Wins (Low Effort, High Value)

- [ ] Add loading skeletons instead of "Loading..." text
- [ ] Add error boundaries for graceful failures
- [ ] Add favicon and meta tags for SEO
- [ ] Add "Copy to clipboard" for country facts
- [ ] Add print-friendly country detail view
- [ ] Show population in millions (e.g., "331M" not "331,002,651")
- [ ] Add country code (ISO) display on cards
- [ ] Add page title updates per route
- [ ] Add 404 page for unknown routes
- [ ] Add loading state for AI responses with elapsed time (✅ already done)

---

## Known Issues & Bugs

- [ ] (Add bugs as they are discovered)

---

## Ideas Backlog

_Capture feature ideas here for future consideration:_

- [ ] Virtual globe view (3D)
- [ ] Country news feed integration
- [ ] Currency converter widget
- [ ] Travel information (visa requirements)
- [ ] Historical timeline view
- [ ] Country music/playlist integration
- [ ] Recipe/cuisine section per country
- [ ] Famous people from each country
- [ ] National holidays calendar
- [ ] Sports achievements (Olympics, World Cup)
