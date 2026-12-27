# MindHarbor — Development Progress

**Current Branch:** `week-2-auth`  
**Last Verified:** 2026-12-27  

## Week 2: Authentication and core platform
- [~] Register endpoint — *`POST /api/v1/auth/register` exists (`routers/auth.py`), but needs HttpOnly refresh cookie wiring, service layer, and HTTP tests (Step 3).*
- [~] Login endpoint — *`POST /api/v1/auth/login` exists (`routers/auth.py`), same gaps as register (Step 3).*
- [~] Refresh-token rotation (HttpOnly cookie, hashed in DB) — *`RefreshToken` model, Alembic migration `bf4fc2147b65` (upgrade/downgrade verified), `security.py` helpers (`JWT_SECRET_KEY` required ≥32 chars, 15-min access token), `token_service.py` with `with_for_update()` row lock & family reuse detection, and 5/5 unit/DB tests passing. Endpoint + HttpOnly cookie + 10s grace window coming in Step 3.*
- [ ] Logout — *No `POST /api/v1/auth/logout` endpoint yet to revoke refresh tokens and clear the cookie (Step 3).*
- [~] GET/PATCH/DELETE /users/me (delete cascades) — *Currently placed under `/api/v1/auth/me` (`GET`/`PATCH`) and `/api/v1/auth/account` (`DELETE`) instead of `/api/v1/users/me` (Step 3).*
- [~] Chat session APIs (create, list, get, delete) with ownership checks — *Endpoints exist in `routers/chat.py` filtering by `current_user.id` (404 on mismatch), plus `PATCH`; DB logic lives in the router rather than `services/` and has no HTTP or cross-user authorization tests.*
- [x] Separate test database (mindharbor_test) — *`conftest.py` validates `TEST_DATABASE_URL`, creates/drops tables per session with savepoint rollback per test; `test_health_check_endpoint` hits `/api/v1/health` against `mindharbor_test`. Verified 17/17 passing and `mindharbor_db` untouched.*
- [ ] HTTP auth tests
- [ ] Authorization tests (user A cannot access user B's data)
- [~] Frontend login and register connected to API — *`LoginPage.tsx` and `RegisterPage.tsx` exist and call `/auth/login` and `/auth/register`, but use `localStorage` tokens rather than the HttpOnly cookie refresh flow.*
- [~] Auth context and protected routes — *`AuthContext.tsx` and `ProtectedRoute.tsx` exist (`week-1-foundation`), need update for in-memory 15-min access token + cookie refresh.*
- [ ] Dashboard layout — *Only `DashboardStub.tsx` placeholder exists; responsive sidebar/bottom nav layout not started.*

**Next up:** Step 3 — Move profile endpoints to `/api/v1/users/me`, wire HttpOnly cookie refresh-token rotation (+ 10s grace window) into `/auth/register`, `/auth/login`, `/auth/refresh`, and add `POST /api/v1/auth/logout`.

---

## Known issues
- `backend/.env.example` lists DB, JWT, Gemini, cookie, and CORS placeholders; ensure production deployments set `COOKIE_SECURE=true` and `COOKIE_SAMESITE=none`.
- Business/DB logic in `routers/auth.py` and `routers/chat.py` sits directly inside route handlers instead of `app/services/`.
- `SafetyEvent` table exists in DB (`327abc6c3072_initial_schema.py`), but `routers/chat.py` does not record `SafetyEvent` rows yet.
- Frontend `src/services/api.ts` stores the access token in `localStorage` (`TOKEN_STORAGE_KEY`) instead of memory + HttpOnly refresh cookie.

## Not started (later weeks)
- **Week 3 (AI companion & safety engine):** Versioned prompt config files, DISTRESS-specific supportive prompt routing, `SafetyEvent` DB logging, Hinglish & false-positive safety patterns, session summary/token trimming, 30+ safety test scenarios, and full chat UI connected to backend. *(Note: initial `app/safety/` and `services/gemini_service.py` scaffolds exist from earlier commits and must NOT be expanded during Week 2.)*
- **Week 4 (Wellness modules):** Full Daily Check-In UI, Mood History calendar heatmap & Recharts insights, Guided Breathing Studio, Private Journal UI, Knowledge Hub (10–15 seeded articles), Support Centre page, and Dashboard visualizations. *(Note: initial backend endpoints exist in `routers/mood.py`, `journal.py`, `checkin.py`, `resources.py`.)*
- **Week 5 (Testing, security & deployment):** Rate limiting on auth/chat, frontend Vitest tests, data privacy review, seed script, Postman collection update, `README.md` / `docs/architecture.md` / `DEMO_SCRIPT.md`, and Render + Vercel deployment.
