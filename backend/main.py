from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.db.session import engine, Base
from app.models import User, UserProfile, BudgetLimit, DailyLog, LogEntry, MonthlySummary, Notification
from app.routers import auth, profile, tracker
from app.jobs.scheduler import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup
    Base.metadata.create_all(bind=engine)
    scheduler = start_scheduler()
    print("HaritPath backend started ✓")
    yield
    scheduler.shutdown()


app = FastAPI(
    title="HaritPath API",
    description="Personal carbon footprint and expense tracker — India focused",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(tracker.router)


@app.get("/health")
def health():
    return {"status": "ok", "app": "HaritPath", "version": "1.0.0"}
