# MindHarbor — Master Engineering Checklist

**Overall Progress:** 33% (16 / 49 items complete, 13 partially done)  
**Current Week:** Week 2 — Authentication & Core Platform  
**Last Verified:** 2026-12-09  

## Next 3 Actions
1. Create `week-2-auth` branch and implement user profile management & privacy endpoints (`PATCH /auth/me`, `POST /auth/change-password`, `GET /auth/export`, `DELETE /auth/account`) plus chat session rename (`PATCH /chat/sessions/{id}`) and delete (`DELETE /chat/sessions/{id}`) endpoints.
2. Build responsive Dashboard layout (`AppLayout` with desktop sidebar + mobile bottom nav, dark mode toggle, urgent help button) and protected sub-routes.
3. Verify auth flow, profile updates, and session CRUD end-to-end against PostgreSQL, merge `week-2-auth`, and tag `v0.2-week2`.

## Known Issues / Blockers
- **Windows sandbox loopback note**: `TestClient` / `asyncio.socketpair()` and local PostgreSQL (`127.0.0.1:5432`) require running outside the terminal sandbox (`BypassSandbox: true` or user terminal) on Windows.

---

## Week 1 — Foundation & UI (DONE — `v0.1-week1`)
- [x] GitHub repository initialized and remote `origin` configured (`2026-11-07`, `48fc649`)
- [x] React + Vite + TypeScript configured (`2026-11-07`, `48fc649`)
- [x] Tailwind CSS v4 setup, design tokens, dark mode variant, and git hygiene (`2026-12-09`, `e536126`)
- [x] FastAPI configured with `/api/v1/health` and `backend/venv` dependencies fixed (`2026-12-09`, `dce16c1`)
- [x] PostgreSQL + SQLAlchemy 2.0 configured and DB connected (`2026-11-21`, verified `2026-12-09`)
- [x] Alembic migrations & initial models (`2026-12-09`, `dce16c1` — `327abc6c3072_initial_schema.py` applied for all 8 models)
- [x] Landing page (`2026-12-09`, `week-1-foundation` — hero, 3-step how it works, feature highlights, safety/privacy promise, non-therapy notice, FAQ, helpline footer, Get Started CTA)
- [x] About / Safety page (`2026-12-09`, `week-1-foundation` — capabilities vs boundaries, 4-layer safety pipeline, data handling)
- [x] Authentication UI (`2026-12-09`, `week-1-foundation` — Login, Register with non-clinical acknowledgement, Forgot-password stub with Zod + React Hook Form)

## Week 2 — Authentication & Core Platform
- [x] Password hashing with Argon2 (`2026-11-22`, `08c2c1c`, verified in `test_auth_api.py`)
- [x] JWT authentication token generation/decoding (`2026-11-22`, `08c2c1c`, verified in `test_auth_api.py`)
- [~] Registration & Login APIs (`/api/v1/auth/register`, `/login`, `/me`) — *Implemented in `08c2c1c`, integration tests with live DB & token refresh/expiry verification pending*
- [ ] User profile management endpoints & Settings UI (edit profile, change password, export my data, delete account & all data)
- [~] Chat session APIs — *Create, list, get, send message exist (`08c2c1c`); rename & delete session endpoints missing*
- [ ] Dashboard layout (responsive desktop sidebar + mobile bottom nav, dark mode toggle, toast notifications)
- [x] Protected frontend routes & AuthContext / TanStack Query integration (`2026-12-09`, `week-1-foundation`)

## Week 3 — AI Companion & Safety Engine (Most Important)
- [x] Gemini API integration (`google-genai` backend-only, lazy-initialized) (`2026-12-09`, `dce16c1`)
- [~] Prompt management — *System prompt hardcoded in `policy_engine.py`; needs versioned config file & separate DISTRESS prompt*
- [~] Context management — *Sends last 8 messages; needs session summary, token trimming, and explicit PII stripping*
- [~] Input safety checks (rule-based English + Hinglish -> NORMAL, DISTRESS, CRISIS, OUT_OF_SCOPE) — *7/7 existing safety tests pass; Hinglish, abuse/harm-to-others, & 30+ scenario suite pending*
- [~] Policy routing (`policy_engine.py`) — *Implemented (`08c2c1c`), needs DISTRESS supportive prompt path and `SafetyEvent` DB logging*
- [x] Output validation (`output_validator.py`) — *Implemented (`08c2c1c`), needs expansion for self-harm method/professional-claim checks*
- [~] Crisis-support handling (`escalation.py`) — *Tele-MANAS 14416, 1-800-891-4416, 112 implemented & `CrisisModal` UI built; helpline verification date & chat Crisis Card pending*
- [ ] Chat companion UI connected to backend (typing indicator, multi-session rename/delete, persistent disclaimer, urgent help button, starter prompts)

## Week 4 — Wellness Modules
- [~] Daily check-ins — *Backend API updated with `mood_score`, `energy_level`, `sleep_quality`, `stress_level`, `tags` (`dce16c1`); frontend UI pending*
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
