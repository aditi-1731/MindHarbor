from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.safety.constants import NON_CLINICAL_DISCLAIMER
from app.api.v1.routers import auth, chat, checkin, journal, mood, resources, users

app = FastAPI(
    title=settings.APP_NAME,
    description="MindHarbor: Non-clinical mental wellness awareness and self-reflection web platform.",
    version="1.0.0",
)

# CORS Middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register modular API routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(mood.router, prefix="/api/v1")
app.include_router(journal.router, prefix="/api/v1")
app.include_router(checkin.router, prefix="/api/v1")
app.include_router(resources.router, prefix="/api/v1")


@app.get("/api/v1/health")
def health_check(db: Session = Depends(get_db)):
    """Health check verifying database connection and service readiness."""
    db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "database": "connected",
        "disclaimer": NON_CLINICAL_DISCLAIMER,
    }
