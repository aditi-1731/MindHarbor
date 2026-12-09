# MindHarbor — Master Engineering Checklist

**Overall Progress:** 20% (10 / 50 items complete, 5 partially done)  
**Current Week:** Week 1 — Foundation & UI  
**Last Verified:** 2026-12-09  

## Next 3 Actions
1. Fix `backend/venv` dependencies (add `email-validator` + all `requirements.txt` packages to `venv`), make `GeminiCompanionService` lazy-initialize so `app.main` & `TestClient` don't hang on `ssl.create_default_context()`, and verify `/api/v1/health`.
2. Repair Alembic initial migration (`28cefada1b18_initial_schema.py` is currently empty `pass`), add `SafetyEvent` model, and generate clean schema migration.
3. Build Week 1 UI (Design system components, Landing page, About/Safety page, Login/Register/Forgot Password UI), verify end-to-end, merge `week-1-foundation` into `main`, and tag `v0.1-week1`.

## Known Issues / Blockers (Verified in Step 1 Audit)
- **Backend venv broken**: `backend/venv` is missing `email-validator`, `argon2-cffi`, `python-jose`, `google-genai`, `pytest`, `httpx`; `uvicorn app.main:app` fails with `ModuleNotFoundError: No module named 'email_validator'`. Global Python has those packages (except `uvicorn`), and `email-validator` is missing from `backend/requirements.txt`.
- **Backend test hang**: `tests/test_wellness_api.py` hangs at `ssl.create_default_context()` because `backend/app/services/gemini_service.py` initializes `genai.Client(...)` at module import time.
- **Safety tests failing (2/7)**: `tests/test_safety.py::test_crisis_classification_and_interception` fails on `"Thinking about overdosing on pills"` (`overdosing` not matched) and `test_clinical_diagnosis_redirection` fails on `"Do I have clinical depression?"`.
- **Empty Alembic migration**: `backend/alembic/versions/28cefada1b18_initial_schema.py` has empty `upgrade()`/`downgrade()` (`pass`) because `Base.metadata.create_all` ran before `alembic revision --autogenerate`.

---

## Week 1 — Foundation & UI
- [x] GitHub repository initialized and remote `origin` configured (`2026-11-07`, `48fc649`)
- [x] React + Vite + TypeScript configured (`2026-11-07`, `48fc649`)
- [x] Tailwind CSS v4 setup, design tokens, dark mode variant, and git hygiene (`2026-12-09`, `week-1-foundation` — removed stray `frontend/index.css`, configured `@theme`, `@custom-variant dark`, `prefers-reduced-motion`, cleaned tracked `.pyc` files)
- [~] FastAPI configured with `/api/v1/health` — *Code exists (`08c2c1c`), `backend/venv` missing `email-validator` so `uvicorn` fails to boot*
- [x] PostgreSQL + SQLAlchemy 2.0 configured and DB connected (`2026-11-21`, verified tables exist in `mindharbor_db`)
- [~] Alembic migrations & initial models — *Models exist (`User`, `MoodEntry`, `JournalEntry`, `ChatSession`, `ChatMessage`, `DailyCheckIn`), but `28cefada1b18_initial_schema.py` is an empty `pass` migration and `SafetyEvent` model is missing*
- [ ] Landing page (hero, 3-step how it works, feature highlights, safety/privacy promise, non-therapy notice, FAQ, footer with helplines, Get Started CTA)
- [ ] About / Safety page (what MindHarbor can/cannot do, safety architecture, data handling)
- [ ] Authentication UI (Login, Register, Forgot-password stub)

## Week 2 — Authentication & Core Platform
- [x] Password hashing with Argon2 (`2026-11-22`, `08c2c1c`, 3/3 unit tests pass in `test_auth_api.py`)
- [x] JWT authentication token generation/decoding (`2026-11-22`, `08c2c1c`)
- [~] Registration & Login APIs (`/api/v1/auth/register`, `/login`, `/me`) — *Implemented in `08c2c1c`, not yet integration-tested with live server/DB; refresh/expiry review pending*
- [ ] User profile management endpoints & Settings UI (edit profile, change password, export my data, delete account & all data)
- [~] Chat session APIs — *Create, list, get, send message exist (`08c2c1c`); rename & delete session endpoints missing*
- [ ] Dashboard layout (responsive desktop sidebar + mobile bottom nav, dark mode toggle, toast notifications)
- [ ] Protected frontend routes & AuthContext / TanStack Query integration

## Week 3 — AI Companion & Safety Engine (Most Important)
- [~] Gemini API integration (`google-genai` backend-only) — *Implemented in `gemini_service.py` (`08c2c1c`), blocks on import due to eager `genai.Client` SSL init*
- [~] Prompt management — *System prompt hardcoded in `policy_engine.py`; needs versioned config file & separate DISTRESS prompt*
- [~] Context management — *Sends last 8 messages; needs session summary, token trimming, and explicit PII stripping*
- [~] Input safety checks (rule-based English + Hinglish -> NORMAL, DISTRESS, CRISIS, OUT_OF_SCOPE) — *Implemented in `safety_classifier.py`, 2 tests failing, Hinglish & abuse/harm-to-others patterns missing*
- [~] Policy routing (`policy_engine.py`) — *Implemented (`08c2c1c`), needs DISTRESS supportive prompt path and `SafetyEvent` DB logging*
- [x] Output validation (`output_validator.py`) — *Implemented (`08c2c1c`), needs expansion for self-harm method/professional-claim checks*
- [~] Crisis-support handling (`escalation.py`) — *Tele-MANAS 14416, 112, etc. implemented; needs 1-800-891-4416 verified & UI Crisis Card*
- [ ] Chat companion UI connected to backend (typing indicator, multi-session rename/delete, persistent disclaimer, urgent help button, starter prompts)

## Week 4 — Wellness Modules
- [~] Daily check-ins — *Backend API exists (`08c2c1c`); needs sleep quality, tags (`study`, `family`, `friends`, `health`), and frontend UI*
- [~] Mood history — *Backend `/mood/history` & `/mood/stats` exist (`08c2c1c`); needs frontend calendar heatmap, line chart, and gentle non-diagnostic insights*
- [~] Guided breathing studio — *Static exercise JSON endpoint exists (`08c2c1c`); needs animated Box 4-4-4-4 / 4-7-8 / Calm studio respecting `prefers-reduced-motion`*
- [~] Journaling prompts — *Backend CRUD & prompts exist (`08c2c1c`); needs frontend private journal UI with search, categories, edit/delete*
- [~] Knowledge hub — *4 articles exist in `resources.py`; needs 10-15 original articles, DB/seed support, search & topic filters, and frontend UI*
- [~] Support centre — *Crisis JSON endpoint exists; needs verified helpline audit dates, "when to seek professional help" guide, "talking to someone you trust" section, and frontend UI*
- [ ] Dashboard home & visualizations (greeting, today's check-in prompt, mood streak, weekly mood chart, quick actions, daily tip)

## Week 5 — Testing, Security, Documentation & Deployment
- [ ] Backend unit & API integration tests (auth, authorization ownership checks, CRUD, health, lazy Gemini mock)
- [ ] Safety scenario test suite (30+ scenarios: crisis, Hinglish, sarcasm/false positives, medication, diagnosis, normal chat)
- [ ] Frontend unit/component tests (Vitest + React Testing Library)
- [ ] API rate limiting (auth & chat endpoints)
- [ ] Data privacy review & security audit (no sensitive info in logs, `.gitignore` cleanup, CORS env config)
- [ ] Seed script for demo user, mood/journal data, and 10-15 knowledge hub articles
- [ ] Postman collection updated for all `/api/v1` endpoints
- [ ] `README.md`, `docs/architecture.md`, and `DEMO_SCRIPT.md` written
- [ ] Production deployment (Render backend + PostgreSQL, Vercel frontend) & end-to-end live verification

## Polish & Extras
- [ ] Accessibility audit (keyboard navigation, ARIA labels, contrast ratios, focus states)
- [ ] Performance audit (route-based `React.lazy` code splitting, loading skeletons, empty states)
- [ ] Dark mode theme persistence across all pages & charts
