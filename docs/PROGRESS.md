# MindHarbor — Development Progress

**Current Branch:** `week-3-ai-safety`  
**Last Verified:** 2027-01-01  

## Week 2: Authentication and core platform
- [x] Register endpoint — *`POST /api/v1/auth/register` via `services/auth_service.py`; returns `{access_token, token_type: "bearer", expires_in}` (15-min) and sets `HttpOnly` `refresh_token` cookie (`path=/api/v1/auth`).*
- [x] Login endpoint — *`POST /api/v1/auth/login` via `services/auth_service.py`; identical 401 message for unknown email and wrong password, returns 15-min access token and sets `HttpOnly` `refresh_token` cookie.*
- [x] Refresh-token rotation (HttpOnly cookie, hashed in DB) — *`POST /api/v1/auth/refresh` rotates opaque SHA-256-hashed tokens with `.with_for_update()` row lock, `RotationResult`, family reuse detection, and configurable `REFRESH_GRACE_SECONDS` (10s) grace window (verified all 4 grace scenarios).*
- [x] Logout — *Idempotent `POST /api/v1/auth/logout` revokes presented refresh token, clears cookie with matching attributes, and returns `204`.*
- [x] GET/PATCH/DELETE /users/me (delete cascades) — *Moved to `routers/users.py` + `services/user_service.py`; old `/auth/me` and `/auth/account` routes removed. `DELETE /users/me` requires current password and clears cookie.*
- [x] Chat session APIs (create, list, get, delete) with ownership checks — *Refactored into `services/chat_service.py` with `get_owned_session` helper (identical `NotFoundError`/404 for missing or foreign sessions), `limit`/`offset` pagination (max 50, newest-first), and thin HTTP-only `routers/chat.py`.*
- [x] Separate test database (mindharbor_test) — *`conftest.py` validates `TEST_DATABASE_URL`, creates/drops tables per session with savepoint rollback per test.*
- [x] HTTP auth tests — *Full suite in `tests/test_auth_http.py` (register, login, no password_hash leaks, access-token rejection, refresh rotation/grace/missing cookie clearing, idempotent logout, `/users/me` GET/PATCH/DELETE cascade). Fixed `/auth/refresh` dropping `Set-Cookie` when raising `HTTPException` on 401.*
- [x] Authorization tests (user A cannot access user B's data) — *`tests/test_authorization.py` verifies 401 without token and full A-vs-B isolation across chat (create/list/get/patch/delete/messages), journal, mood, and check-in endpoints.*
- [x] Frontend login and register connected to API — *Refactored `services/api.ts` (in-memory access token, `withCredentials: true`, single-flight `refreshPromise` on 401), `src/types/auth.ts`, and `LoginPage`/`RegisterPage` using `AuthContext` + RHF + Zod.*
- [x] Auth context and protected routes — *`AuthContext` runs silent refresh on load (`isLoading` prevents login flash) and clears state on logout; `ProtectedRoute` preserves `state.from`; `GuestOnlyRoute` redirects logged-in users from `/login`/`/register` to `/app`. Vitest + RTL tests added.*
- [x] Dashboard layout — *Responsive `DashboardLayout` shell (single nested layout route: persistent desktop sidebar, compact 360px-safe mobile bottom nav, 6 items with `aria-current="page"`, profile menu with Logout, non-clinical disclaimer link), `OverviewPage` welcome card, and `ComingSoonPage` routes; Vitest shell test added.*

**Next up:** Week 3 Step 1 — Safety evaluation dataset (`backend/tests/safety/*.json`) and evaluation harness (`backend/scripts/eval_safety.py`).

## Week 3: AI companion and safety engine
- [ ] Safety evaluation dataset and harness (`backend/tests/safety/*.json`, `backend/scripts/eval_safety.py`, `docs/safety-eval-report.md`, `docs/safety-design.md` Limitations)
- [ ] Safety engine fixes (based on baseline evaluation findings)
- [ ] Gemini client, versioned prompt manager, and context manager
- [ ] Chat message endpoint wired with safety policy, `SafetyEvent` logging, and Gemini
- [ ] Chat UI connected to backend

---

## Known issues
- `SafetyEvent` table exists in DB (`327abc6c3072_initial_schema.py`), but `chat_service.py` does not record `SafetyEvent` rows yet (Week 3).

## Not started (later weeks)
- **Week 3 (AI companion & safety engine):** Versioned prompt config files, DISTRESS-specific supportive prompt routing, `SafetyEvent` DB logging, Hinglish & false-positive safety patterns, session summary/token trimming, 30+ safety test scenarios, and full chat UI connected to backend. *(Note: initial `app/safety/` and `services/gemini_service.py` scaffolds exist from earlier commits and must NOT be expanded during Week 2.)*
- **Week 4 (Wellness modules):** Full Daily Check-In UI, Mood History calendar heatmap & Recharts insights, Guided Breathing Studio, Private Journal UI, Knowledge Hub (10–15 seeded articles), Support Centre page, and Dashboard visualizations. *(Note: initial backend endpoints exist in `routers/mood.py`, `journal.py`, `checkin.py`, `resources.py`.)*
- **Week 5 (Testing, security & deployment):** Rate limiting on auth/chat, frontend Vitest tests, data privacy review, seed script, Postman collection update, `README.md` / `docs/architecture.md` / `DEMO_SCRIPT.md`, and Render + Vercel deployment.
