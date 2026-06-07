from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import Optional, List
from app.db.session import get_db
from app.models.user import User
from app.models.profile import UserProfile
from app.models.tracker import DailyLog, BudgetLimit, MonthlySummary, Notification
from app.schemas.tracker import (
    ChatLogRequest, DailyLogResponse, BudgetLimitCreate,
    BudgetLimitResponse, MonthlySummaryResponse, NotificationResponse,
    DashboardResponse,
)
from app.core.security import get_current_user
from app.services.log_service import process_chat_log, get_dashboard_data
from app.services.ai_service import generate_monthly_insight

router = APIRouter(prefix="/api/tracker", tags=["tracker"])


def _get_profile_or_404(user: User, db: Session) -> UserProfile:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not set up. Complete onboarding first.")
    return profile


@router.post("/log", response_model=DailyLogResponse)
def submit_chat_log(
    payload: ChatLogRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _get_profile_or_404(current_user, db)
    log_date = payload.log_date or date.today()
    daily_log = process_chat_log(
        message=payload.message,
        user=current_user,
        profile=profile,
        log_date=log_date,
        db=db,
    )
    return daily_log


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _get_profile_or_404(current_user, db)
    data = get_dashboard_data(current_user, profile, db)
    return data


@router.get("/logs", response_model=List[DailyLogResponse])
def get_logs(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(DailyLog).filter(DailyLog.user_id == current_user.id)
    if start_date:
        query = query.filter(DailyLog.log_date >= start_date)
    if end_date:
        query = query.filter(DailyLog.log_date <= end_date)
    return query.order_by(DailyLog.log_date.desc()).limit(30).all()


@router.get("/logs/{log_date}", response_model=DailyLogResponse)
def get_log_by_date(
    log_date: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    log = db.query(DailyLog).filter(
        and_(DailyLog.user_id == current_user.id, DailyLog.log_date == log_date)
    ).first()
    if not log:
        raise HTTPException(status_code=404, detail="No log found for this date")
    return log


@router.post("/budget", response_model=BudgetLimitResponse)
def set_budget(
    payload: BudgetLimitCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    month_start = date.today().replace(day=1)
    existing = db.query(BudgetLimit).filter(
        and_(BudgetLimit.user_id == current_user.id, BudgetLimit.month_year == month_start)
    ).first()

    if existing:
        for key, value in payload.model_dump(exclude_none=True).items():
            setattr(existing, key, value)
        db.commit()
        db.refresh(existing)
        return existing

    budget = BudgetLimit(
        user_id=current_user.id,
        month_year=month_start,
        **payload.model_dump(),
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.get("/budget", response_model=Optional[BudgetLimitResponse])
def get_budget(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    month_start = date.today().replace(day=1)
    return db.query(BudgetLimit).filter(
        and_(BudgetLimit.user_id == current_user.id, BudgetLimit.month_year == month_start)
    ).first()


@router.get("/summary/monthly", response_model=List[MonthlySummaryResponse])
def get_monthly_summaries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(MonthlySummary).filter(
        MonthlySummary.user_id == current_user.id
    ).order_by(MonthlySummary.month_year.desc()).limit(12).all()


@router.post("/summary/generate", response_model=MonthlySummaryResponse)
def generate_summary(
    month: Optional[date] = Query(None, description="First day of month e.g. 2026-06-01"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _get_profile_or_404(current_user, db)
    month_start = (month or date.today()).replace(day=1)

    logs = db.query(DailyLog).filter(
        and_(
            DailyLog.user_id == current_user.id,
            func.date_trunc("month", DailyLog.log_date) == month_start,
        )
    ).all()

    if not logs:
        raise HTTPException(status_code=404, detail="No logs found for this month")

    from app.models.tracker import LogEntry
    all_entries = db.query(LogEntry).filter(
        LogEntry.log_id.in_([l.id for l in logs])
    ).all()

    def sum_cat(cat, field):
        return sum(float(getattr(e, field)) for e in all_entries if e.category == cat)

    total_co2 = sum(float(l.total_co2_kg) for l in logs)
    total_spend = sum(float(l.total_spend_inr) for l in logs)
    baseline = float(profile.baseline_monthly_co2_kg or 0)
    co2_saved = max(0, baseline - total_co2)

    cat_co2 = {c: sum_cat(c, "co2_kg") for c in ["transport", "food", "energy", "shopping"]}
    cat_spend = {c: sum_cat(c, "spend_inr") for c in ["transport", "food", "energy", "shopping"]}
    top_cat = max(cat_co2, key=cat_co2.get)

    import calendar
    month_label = f"{calendar.month_name[month_start.month]} {month_start.year}"

    insight = generate_monthly_insight({
        "days_logged": len(logs),
        "total_co2_kg": round(total_co2, 2),
        "baseline_co2_kg": round(baseline, 2),
        "co2_saved_vs_baseline": round(co2_saved, 2),
        "total_spend_inr": round(total_spend, 2),
        "top_emission_category": top_cat,
        "month_label": month_label,
    }, {"name": profile.name, "city": profile.city})

    existing = db.query(MonthlySummary).filter(
        and_(MonthlySummary.user_id == current_user.id, MonthlySummary.month_year == month_start)
    ).first()

    if existing:
        existing.days_logged = len(logs)
        existing.total_co2_kg = total_co2
        existing.total_spend_inr = total_spend
        existing.baseline_co2_kg = baseline
        existing.co2_saved_vs_baseline = co2_saved
        existing.transport_co2_kg = cat_co2["transport"]
        existing.food_co2_kg = cat_co2["food"]
        existing.energy_co2_kg = cat_co2["energy"]
        existing.shopping_co2_kg = cat_co2["shopping"]
        existing.transport_spend_inr = cat_spend["transport"]
        existing.food_spend_inr = cat_spend["food"]
        existing.energy_spend_inr = cat_spend["energy"]
        existing.shopping_spend_inr = cat_spend["shopping"]
        existing.top_emission_category = top_cat
        existing.ai_monthly_insight = insight
        existing.generated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(existing)
        return existing

    summary = MonthlySummary(
        user_id=current_user.id,
        month_year=month_start,
        days_logged=len(logs),
        total_co2_kg=total_co2,
        total_spend_inr=total_spend,
        baseline_co2_kg=baseline,
        co2_saved_vs_baseline=co2_saved,
        transport_co2_kg=cat_co2["transport"],
        food_co2_kg=cat_co2["food"],
        energy_co2_kg=cat_co2["energy"],
        shopping_co2_kg=cat_co2["shopping"],
        transport_spend_inr=cat_spend["transport"],
        food_spend_inr=cat_spend["food"],
        energy_spend_inr=cat_spend["energy"],
        shopping_spend_inr=cat_spend["shopping"],
        top_emission_category=top_cat,
        ai_monthly_insight=insight,
    )
    db.add(summary)
    db.commit()
    db.refresh(summary)
    return summary


@router.get("/notifications", response_model=List[NotificationResponse])
def get_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Notification).filter(
        and_(Notification.user_id == current_user.id, Notification.is_read == False)
    ).order_by(Notification.created_at.desc()).limit(20).all()


@router.patch("/notifications/{notif_id}/read")
def mark_read(
    notif_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = db.query(Notification).filter(
        and_(Notification.id == notif_id, Notification.user_id == current_user.id)
    ).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    notif.is_read = True
    db.commit()
    return {"status": "ok"}
