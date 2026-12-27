# MindHarbor — Authentication & Security Notes

## 1. Why Passwords Use Argon2 While Refresh Tokens Use SHA-256
- **Passwords** are human-chosen and therefore low-entropy (guessable, short, reused). We hash them with **Argon2** (`argon2-cffi`), which is deliberately slow and memory-hard to resist brute-force and GPU cracking even if the database is leaked.
- **Refresh tokens** are generated with `secrets.token_urlsafe(32)` (256 bits of cryptographic entropy). Brute-forcing a 256-bit random value is computationally infeasible, so a fast **SHA-256** digest is both secure and avoids unnecessary CPU/memory load on every `/auth/refresh` call. Only the hash is stored in PostgreSQL; the raw token exists solely in the browser's `HttpOnly` cookie.

## 2. Refresh-Token Rotation & Reuse Detection
- Every call to `POST /api/v1/auth/refresh` runs inside a database row lock (`SELECT ... FOR UPDATE`) to prevent two concurrent requests from both succeeding.
- On a valid refresh, the server issues a **new** opaque refresh token in the same `family_id`, revokes the old row (`revoked_at = now`), and records `replaced_by_id = new_row.id`.
- If an already-revoked token is replayed (outside the grace window or after logout), the server assumes potential theft and **revokes the entire `family_id`**, forcing re-authentication.

## 3. The 10-Second Grace Window & Its Trade-Off
- In real SPAs (especially React StrictMode or multi-tab page loads), two refresh calls can fire at the same moment with the old cookie before the browser finishes applying the first `Set-Cookie`.
- Without a grace window, the second call would trigger reuse detection and log the user out immediately.
- Our server allows a configurable grace window (`REFRESH_GRACE_SECONDS`, default `10s`) **only when all four conditions hold**:
  1. The presented token is revoked.
  2. `replaced_by_id` is not null (it was rotated, not explicitly logged out).
  3. `now - revoked_at <= REFRESH_GRACE_SECONDS`.
  4. The replacement token still exists, is not revoked, and is not expired.
- During grace, the server issues a fresh 15-minute access token and **does not** send `Set-Cookie` (so the winning request's cookie is never overwritten, and no raw refresh token ever needs to be cached or recovered).
- **Trade-off:** A stolen token replayed within 10 seconds of a legitimate rotation—while the new token is still active—would receive a single 15-minute access token without triggering family revocation. Keeping the window short (10s) and requiring the replacement token to remain active bounds that risk tightly while eliminating accidental logouts.

## 4. `SameSite=None` + `Secure` in Production & CSRF Considerations
- In local development, frontend and backend run on `localhost`, so cookies use `COOKIE_SAMESITE=lax` and `COOKIE_SECURE=false`.
- In production, the frontend (Vercel) and backend (Render) live on **different sites**. For the browser to send the `HttpOnly` refresh cookie on `fetch(..., { credentials: "include" })`, production must set `COOKIE_SAMESITE=none` and `COOKIE_SECURE=true` (HTTPS required).
- Scoping the cookie to `path="/api/v1/auth"` ensures the browser only attaches it to auth endpoints—not general API routes.
- **CSRF risk mitigation:**
  - The backend uses an explicit **CORS allow-list** (`FRONTEND_URL`) with `allow_credentials=True` (never `*`).
  - A malicious third-party site cannot read the JSON body of `POST /api/v1/auth/refresh` cross-origin due to the browser's Same-Origin Policy / CORS check.
  - A forced cross-origin `POST /api/v1/auth/logout` is only a nuisance (logs the user out) rather than an account takeover or data leak.
