from datetime import datetime, timezone, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import and_
from app.db.session import SessionLocal
from app.models.tracker import DailyLog


def cleanup_old_logs():
    """Delete daily logs older than 30 days. Monthly summaries are kept forever."""
    db = SessionLocal()
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        deleted = db.query(DailyLog).filter(DailyLog.created_at < cutoff).delete()
        db.commit()
        print(f"[Cleanup] Deleted {deleted} old daily logs")
    except Exception as e:
        print(f"[Cleanup] Error: {e}")
        db.rollback()
    finally:
        db.close()


def start_scheduler():
    scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
    # Run cleanup every day at 2 AM IST
    scheduler.add_job(cleanup_old_logs, "cron", hour=2, minute=0)
    scheduler.start()
    return scheduler
