# MindHarbor — Master Engineering Checklist

**Overall Progress:** 26% (13 / 50 items complete, 3 partially done)  
**Current Week:** Week 1 — Foundation & UI  
**Last Verified:** 2026-12-09  

## Next 3 Actions
1. Build Week 1 Frontend Foundation & Design System (Button, Card, Input, Modal/Crisis Dialog, Toast notifications, Dark Mode context, Public Navbar & Footer with helplines).
2. Build Landing page, About / Safety page, and Authentication UI (Login, Register, Forgot-password stub) connected to `/api/v1/auth`.
3. Verify full Week 1 deliverable end-to-end (frontend + backend + DB), merge `week-1-foundation` into `main`, tag `v0.1-week1`, and start `week-2-auth`.

## Known Issues / Blockers
- **Windows sandbox loopback note**: `TestClient` / `asyncio.socketpair()` and local PostgreSQL (`127.0.0.1:5432`) require running outside the terminal sandbox (`BypassSandbox: true` or user terminal) on Windows.
- Remaining work items tracked below across Weeks 1–5.

---

## Week 1 — Foundation & UI
- [x] GitHub repository initialized and remote `origin` configured (`2026-11-07`, `48fc649`)
- [x] React + Vite + TypeScript configured (`2026-11-07`, `48fc649`)
- [x] Tailwind CSS v4 setup, design tokens, dark mode variant, and git hygiene (`2026-12-09`, `e536126`)
- [x] FastAPI configured with `/api/v1/health` and `backend/venv` dependencies fixed (`2026-12-09`, `week-1-foundation` — added `email-validator`, verified `200 OK` + DB connected)
- [x] PostgreSQL + SQLAlchemy 2.0 configured and DB connected (`2026-11-21`, verified `2026-12-09`)
- [x] Alembic migrations & initial models (`2026-12-09`, `week-1-foundation` — regenerated `327abc6c3072_initial_schema.py` & ran `alembic upgrade head` for all 8 models: `User`, `ChatSession`, `ChatMessage`, `DailyCheckIn`, `MoodEntry`, `JournalEntry`, `SafetyEvent`, `Article`)
- [ ] Landing page (hero, 3-step how it works, feature highlights, safety/privacy promise, non-therapy notice, FAQ, footer with helplines, Get Started CTA)
- [ ] About / Safety page (what MindHarbor can/cannot do, safety architecture, data handling)
- [ ] Authentication UI (Login, Register, Forgot-password stub)

## Week 2 — Authentication & Core Platform
- [x] Password hashing with Argon2 (`2026-11-22`, `08c2c1c`, verified in `test_auth_api.py`)
- [x] JWT authentication token generation/decoding (`2026-11-22`, `08c2c1c`, verified in `test_auth_api.py`)
- [~] Registration & Login APIs (`/api/v1/auth/register`, `/login`, `/me`) — *Implemented in `08c2c1c`, integration tests with live DB pending*
- [ ] User profile management endpoints & Settings UI (edit profile, change password, export my data, delete account & all data)
- [~] Chat session APIs — *Create, list, get, send message exist (`08c2c1c`); rename & delete session endpoints missing*
- [ ] Dashboard layout (responsive desktop sidebar + mobile bottom nav, dark mode toggle, toast notifications)
- [ ] Protected frontend routes & AuthContext / TanStack Query integration

## Week 3 — AI Companion & Safety Engine (Most Important)
- [x] Gemini API integration (`google-genai` backend-only, lazy-initialized) (`2026-12-09`, `week-1-foundation` — fixed import-time SSL block)
- [~] Prompt management — *System prompt hardcoded in `policy_engine.py`; needs versioned config file & separate DISTRESS prompt*
- [~] Context management — *Sends last 8 messages; needs session summary, token trimming, and explicit PII stripping*
- [~] Input safety checks (rule-based English + Hinglish -> NORMAL, DISTRESS, CRISIS, OUT_OF_SCOPE) — *7/7 existing safety tests pass; Hinglish, abuse/harm-to-others, & 30+ scenario suite pending*
- [~] Policy routing (`policy_engine.py`) — *Implemented (`08c2c1c`), needs DISTRESS supportive prompt path and `SafetyEvent` DB logging*
- [x] Output validation (`output_validator.py`) — *Implemented (`08c2c1c`), needs expansion for self-harm method/professional-claim checks*
- [~] Crisis-support handling (`escalation.py`) — *Tele-MANAS 14416, 1-800-891-4416, 112 implemented; needs helpline verification date & UI Crisis Card*
- [ ] Chat companion UI connected to backend (typing indicator, multi-session rename/delete, persistent disclaimer, urgent help button, starter prompts)

## Week 4 — Wellness Modules
- [~] Daily check-ins — *Model/schema/router updated with `mood_score`, `energy_level`, `sleep_quality`, `stress_level`, `tags` (`week-1-foundation`); frontend UI pending*
- [~] Mood history — *Backend `/mood/history` & `/mood/stats` exist (`08c2c1c`); needs frontend calendar heatmap, line chart, and gentle non-diagnostic insights*
- [~] Guided breathing studio — *Static exercise JSON endpoint exists (`08c2c1c`); needs animated Box 4-4-4-4 / 4-7-8 / Calm studio respecting `prefers-reduced-motion`*
- [~] Journaling prompts — *Backend CRUD & prompts exist (`08c2c1c`); needs frontend private journal UI with search, categories, edit/delete*
- [~] Knowledge hub — *`Article` model created in `327abc6c3072`; needs 12-15 original articles seeded, search/filter API, and frontend UI*
- [~] Support centre — *Crisis JSON endpoint exists; needs verified helpline audit dates, "when to seek professional help" guide, "talking to someone you trust" section, and frontend UI*
- [ ] Dashboard home & visualizations (greeting, today's check-in prompt, mood streak, weekly mood chart, quick actions, daily tip)

## Week 5 — Testing, Security, Documentation & Deployment
- [ ] Backend unit & API integration tests (auth, authorization ownership checks, CRUD, health, mocked Gemini)
- [ ] Safety scenario test suite (30+ scenarios: crisis, Hinglish, sarcasm/false positives, medication, diagnosis, normal chat)
- [ ] Frontend unit/component tests (Vitest + React Testing Library)
- [ ] API rate limiting (auth & chat endpoints)
- [ ] Data privacy review & security audit (no sensitive info in logs, CORS env config)
- [ ] Seed script for demo user, mood/journal data, and 12-15 knowledge hub articles
- [ ] Postman collection updated for all `/api/v1` endpoints
- [ ] `README.md`, `docs/architecture.md`, and `DEMO_SCRIPT.md` written
- [ ] Production deployment (Render backend + PostgreSQL, Vercel frontend) & end-to-end live verification

## Polish & Extras
- [ ] Accessibility audit (keyboard navigation, ARIA labels, contrast ratios, focus states)
- [ ] Performance audit (route-based `React.lazy` code splitting, loading skeletons, empty states)
- [ ] Dark mode theme persistence across all pages & charts
