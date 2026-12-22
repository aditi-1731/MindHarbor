# MindHarbor — Development Progress

**Current Branch:** `week-2-auth`  
**Last Verified:** 2026-12-22  

## Week 2: Authentication and core platform
- [~] Register endpoint — *`POST /api/v1/auth/register` exists (`routers/auth.py`), but issues a 7-day token without HttpOnly refresh cookie, keeps DB logic in the router instead of `services/`, and has no HTTP tests.*
- [~] Login endpoint — *`POST /api/v1/auth/login` exists (`routers/auth.py`), same gaps as register (no HttpOnly refresh cookie, no service layer, no HTTP tests).*
- [ ] Refresh-token rotation (HttpOnly cookie, hashed in DB) — *Current `POST /api/v1/auth/refresh` only re-issues a Bearer token; no `refresh_tokens` DB model, no token hashing, no HttpOnly cookie, and no rotation/revocation.*
- [ ] Logout — *No `POST /api/v1/auth/logout` endpoint yet to revoke refresh tokens and clear the cookie.*
- [~] GET/PATCH/DELETE /users/me (delete cascades) — *Currently placed under `/api/v1/auth/me` (`GET`/`PATCH`) and `/api/v1/auth/account` (`DELETE`) instead of `/api/v1/users/me`; `User` relationships configure `cascade="all, delete-orphan"`, not yet HTTP-tested.*
- [~] Chat session APIs (create, list, get, delete) with ownership checks — *Endpoints exist in `routers/chat.py` filtering by `current_user.id` (404 on mismatch), plus `PATCH`; DB logic lives in the router rather than `services/` and has no HTTP or cross-user authorization tests.*
- [ ] Separate test database (mindharbor_test)
- [ ] HTTP auth tests
- [ ] Authorization tests (user A cannot access user B's data)
- [~] Frontend login and register connected to API — *`LoginPage.tsx` and `RegisterPage.tsx` exist and call `/auth/login` and `/auth/register`, but use `localStorage` tokens rather than the HttpOnly cookie refresh flow.*
- [~] Auth context and protected routes — *`AuthContext.tsx` and `ProtectedRoute.tsx` exist (`week-1-foundation`), need update for in-memory 15-min access token + cookie refresh.*
- [ ] Dashboard layout — *Only `DashboardStub.tsx` placeholder exists; responsive sidebar/bottom nav layout not started.*

**Next up:** Step 1 — Add `TEST_DATABASE_URL` (`mindharbor_test`) and `conftest.py` test session setup, or tighten `core/config.py` & `core/security.py` (15-min access token + refresh token hashing + `RefreshToken` model & Alembic migration).

---

## Known issues
- `ACCESS_TOKEN_EXPIRE_MINUTES` in `backend/app/core/config.py` is set to `60 * 24 * 7` (7 days) instead of 15 minutes, and `JWT_SECRET_KEY` has a hardcoded fallback string.
- `backend/.env.example` only lists `DATABASE_URL` (missing `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `FRONTEND_URL`, `TEST_DATABASE_URL`).
- `backend/tests/test_wellness_api.py::test_health_check_endpoint` mistakenly calls `/api/v1/resources/crisis` instead of `/api/v1/health`.
- Business/DB logic in `routers/auth.py` and `routers/chat.py` sits directly inside route handlers instead of `app/services/`.
- `SafetyEvent` table exists in DB (`327abc6c3072_initial_schema.py`), but `routers/chat.py` does not record `SafetyEvent` rows yet.
- Frontend `src/services/api.ts` stores the access token in `localStorage` (`TOKEN_STORAGE_KEY`) instead of memory + HttpOnly refresh cookie.

## Not started (later weeks)
- **Week 3 (AI companion & safety engine):** Versioned prompt config files, DISTRESS-specific supportive prompt routing, `SafetyEvent` DB logging, Hinglish & false-positive safety patterns, session summary/token trimming, 30+ safety test scenarios, and full chat UI connected to backend. *(Note: initial `app/safety/` and `services/gemini_service.py` scaffolds exist from earlier commits and must NOT be expanded during Week 2.)*
- **Week 4 (Wellness modules):** Full Daily Check-In UI, Mood History calendar heatmap & Recharts insights, Guided Breathing Studio, Private Journal UI, Knowledge Hub (10–15 seeded articles), Support Centre page, and Dashboard visualizations. *(Note: initial backend endpoints exist in `routers/mood.py`, `journal.py`, `checkin.py`, `resources.py`.)*
- **Week 5 (Testing, security & deployment):** Rate limiting on auth/chat, frontend Vitest tests, data privacy review, seed script, Postman collection update, `README.md` / `docs/architecture.md` / `DEMO_SCRIPT.md`, and Render + Vercel deployment.
