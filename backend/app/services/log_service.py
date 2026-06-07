from datetime import date, datetime, timezone, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models.tracker import DailyLog, LogEntry, BudgetLimit, Notification, MonthlySummary
from app.models.user import User
from app.models.profile import UserProfile
from app.services.calculator import (
    calc_transport_co2, calc_transport_cost,
    calc_food_co2, calc_electricity_co2, calc_electricity_cost,
    calc_shopping_co2, FACTORS
)
from app.services.ai_service import parse_chat_message, generate_daily_tip


def process_chat_log(
    message: str,
    user: User,
    profile: UserProfile,
    log_date: date,
    db: Session,
) -> DailyLog:
    city = profile.city
    profile_dict = {
        "city": city,
        "primary_transport": profile.primary_transport,
        "diet_type": profile.diet_type,
        "commute_distance_km": float(profile.commute_distance_km or 15),
        "name": profile.name,
    }
    activities = parse_chat_message(message, profile_dict)

    computed_entries = []
    for act in activities:
        category = act.get("category", "other")
        label = act.get("raw_description", "")
        spend = float(act.get("spend_inr", 0) or 0)
        co2 = 0.0
        quantity = float(act.get("quantity", 1) or 1)
        quantity_unit = act.get("quantity_unit", "")
        emission_factor = None
        mode = None
        distance_km = None

        if category == "transport":
            mode = act.get("mode", "cab_petrol")
            dist = float(act.get("distance_km", 0) or 0)
            distance_km = dist
            if dist > 0:
                co2 = calc_transport_co2(mode, dist)
                emission_factor = FACTORS["transport"].get(mode, 0.192)
                if spend == 0:
                    spend = calc_transport_cost(mode, dist, city)
                quantity = dist
                quantity_unit = "km"

        elif category == "food":
            meal_type = act.get("meal_type", "veg")
            meal_count = float(act.get("meal_count", 1) or 1)
            co2 = calc_food_co2(meal_type, meal_count)
            emission_factor = FACTORS["food_per_meal"].get(meal_type, 0.35)
            quantity = meal_count
            quantity_unit = "meal"

        elif category == "energy":
            kwh = float(act.get("kwh", 0) or 0)
            bill_inr = float(act.get("electricity_bill_inr", 0) or 0)
            if bill_inr > 0 and kwh == 0:
                kwh = bill_inr / 5.5
            if kwh > 0:
                co2 = calc_electricity_co2(kwh)
                emission_factor = FACTORS["electricity"]["grid_factor_kg_per_kwh"]
                if spend == 0:
                    spend = calc_electricity_cost(kwh, city)
                quantity = kwh
                quantity_unit = "kwh"

        elif category == "shopping":
            item_type = act.get("item_type", "general_per_1000_inr")
            if item_type == "general_per_1000_inr" and spend > 0:
                co2 = calc_shopping_co2(item_type, spend / 1000)
                emission_factor = FACTORS["shopping"]["general_per_1000_inr"]
            else:
                co2 = calc_shopping_co2(item_type, quantity)
                emission_factor = FACTORS["shopping"].get(item_type, 1.8)

        computed_entries.append({
            "category": category,
            "activity_label": label[:200],
            "mode": mode,
            "distance_km": distance_km,
            "spend_inr": round(spend, 2),
            "co2_kg": round(co2, 3),
            "quantity": round(quantity, 3),
            "quantity_unit": quantity_unit,
            "emission_factor_used": emission_factor,
        })

    total_spend = sum(e["spend_inr"] for e in computed_entries)
    total_co2 = sum(e["co2_kg"] for e in computed_entries)

    tip, monthly_saving = generate_daily_tip(
        computed_entries, profile_dict, total_co2, total_spend
    )

    cat_icons = {"transport": "🚗", "food": "🍽️", "energy": "⚡", "shopping": "🛍️", "other": "📦"}
    lines = [f"**{log_date.strftime('%d %b %Y')} — Daily Log**\n"]
    for e in computed_entries:
        icon = cat_icons.get(e["category"], "📦")
        lines.append(f"{icon} {e['activity_label']} — ₹{e['spend_inr']} · {e['co2_kg']} kg CO₂")
    lines.append(f"\n**Today total: ₹{total_spend:.0f} · {total_co2:.2f} kg CO₂**")
    lines.append(f"\n💡 **Tip:** {tip}")
    ai_response = "\n".join(lines)

    existing_log = db.query(DailyLog).filter(
        and_(DailyLog.user_id == user.id, DailyLog.log_date == log_date)
    ).first()

    if existing_log:
        existing_log.raw_chat_text = (existing_log.raw_chat_text or "") + "\n" + message
        existing_log.ai_response_text = ai_response
        existing_log.ai_tip = tip
        existing_log.total_spend_inr = float(existing_log.total_spend_inr) + total_spend
        existing_log.total_co2_kg = float(existing_log.total_co2_kg) + total_co2
        existing_log.potential_saving_inr = monthly_saving or existing_log.potential_saving_inr
        daily_log = existing_log
    else:
        daily_log = DailyLog(
            user_id=user.id,
            log_date=log_date,
            raw_chat_text=message,
            ai_response_text=ai_response,
            ai_tip=tip,
            total_spend_inr=total_spend,
            total_co2_kg=total_co2,
            potential_saving_inr=monthly_saving,
        )
        db.add(daily_log)
        db.flush()

    for e in computed_entries:
        entry = LogEntry(
            log_id=daily_log.id,
            user_id=user.id,
            category=e["category"],
            activity_label=e["activity_label"],
            quantity=e["quantity"],
            quantity_unit=e["quantity_unit"],
            spend_inr=e["spend_inr"],
            co2_kg=e["co2_kg"],
            emission_factor_used=e["emission_factor_used"],
        )
        db.add(entry)

    db.commit()
    db.refresh(daily_log)
    _check_budget_alerts(user, log_date, db)
    return daily_log


def _check_budget_alerts(user: User, log_date: date, db: Session):
    month_start = log_date.replace(day=1)
    budget = db.query(BudgetLimit).filter(
        and_(BudgetLimit.user_id == user.id, BudgetLimit.month_year == month_start)
    ).first()
    if not budget:
        return

    month_log_ids = [
        row.id for row in db.query(DailyLog.id).filter(
            and_(
                DailyLog.user_id == user.id,
                DailyLog.log_date >= month_start,
                DailyLog.log_date <= log_date,
            )
        ).all()
    ]
    if not month_log_ids:
        return

    month_entries = db.query(LogEntry).filter(
        LogEntry.log_id.in_(month_log_ids)
    ).all()

    category_totals: Dict[str, float] = {}
    for entry in month_entries:
        category_totals[entry.category] = category_totals.get(entry.category, 0) + float(entry.spend_inr)

    limit_map = {
        "transport": budget.transport_limit,
        "food": budget.food_limit,
        "energy": budget.energy_limit,
        "shopping": budget.shopping_limit,
    }
    for cat, limit in limit_map.items():
        if not limit:
            continue
        spent = category_totals.get(cat, 0)
        pct = spent / float(limit)
        if 0.8 <= pct < 1.0:
            msg = f"You've used {pct*100:.0f}% of your {cat} budget (₹{spent:.0f} of ₹{limit:.0f}) this month."
            _create_notification(user.id, "budget_warning", msg, cat, db)
        elif pct >= 1.0:
            msg = f"You've exceeded your {cat} budget! Spent ₹{spent:.0f} vs limit ₹{limit:.0f}."
            _create_notification(user.id, "budget_warning", msg, cat, db)


def _create_notification(user_id, notif_type: str, message: str, category: Optional[str], db: Session):
    notif = Notification(
        user_id=user_id,
        type=notif_type,
        message=message,
        related_category=category,
    )
    db.add(notif)
    db.commit()


def get_dashboard_data(user: User, profile: UserProfile, db: Session) -> Dict[str, Any]:
    today = date.today()
    month_start = today.replace(day=1)

    today_log = db.query(DailyLog).filter(
        and_(DailyLog.user_id == user.id, DailyLog.log_date == today)
    ).first()

    month_logs = db.query(DailyLog).filter(
        and_(
            DailyLog.user_id == user.id,
            DailyLog.log_date >= month_start,
            DailyLog.log_date <= today,
        )
    ).order_by(DailyLog.log_date.desc()).all()

    month_spend = sum(float(l.total_spend_inr) for l in month_logs)
    month_co2 = sum(float(l.total_co2_kg) for l in month_logs)
    baseline = float(profile.baseline_monthly_co2_kg or 0)
    days_in_month = today.day
    prorated_baseline = (baseline / 30) * days_in_month
    co2_saved = max(0, prorated_baseline - month_co2)

    budget = db.query(BudgetLimit).filter(
        and_(BudgetLimit.user_id == user.id, BudgetLimit.month_year == month_start)
    ).first()

    budget_usage: Dict[str, Any] = {}
    if budget and month_logs:
        month_entries = db.query(LogEntry).filter(
            LogEntry.log_id.in_([l.id for l in month_logs])
        ).all()
        cat_totals: Dict[str, float] = {}
        for e in month_entries:
            cat_totals[e.category] = cat_totals.get(e.category, 0) + float(e.spend_inr)
        for cat in ["transport", "food", "energy", "shopping"]:
            limit = getattr(budget, f"{cat}_limit")
            if limit:
                budget_usage[cat] = {
                    "spent": round(cat_totals.get(cat, 0), 2),
                    "limit": float(limit),
                    "pct": round(cat_totals.get(cat, 0) / float(limit) * 100, 1),
                }

    streak = _calc_streak(user.id, today, db)
    top_tip = today_log.ai_tip if today_log else None
    if not top_tip and month_logs:
        top_tip = month_logs[0].ai_tip

    monthly_saving = max(
        [float(l.potential_saving_inr or 0) for l in month_logs],
        default=0.0
    )

    return {
        "today_spend_inr": float(today_log.total_spend_inr) if today_log else 0.0,
        "today_co2_kg": float(today_log.total_co2_kg) if today_log else 0.0,
        "month_spend_inr": round(month_spend, 2),
        "month_co2_kg": round(month_co2, 2),
        "month_co2_saved_kg": round(co2_saved, 2),
        "potential_monthly_saving_inr": round(monthly_saving, 2),
        "budget_usage": budget_usage,
        "top_tip": top_tip,
        "streak_days": streak,
        "recent_logs": month_logs[:7],
    }


def _calc_streak(user_id, today: date, db: Session) -> int:
    streak = 0
    check_date = today
    while streak <= 365:
        log = db.query(DailyLog).filter(
            and_(DailyLog.user_id == user_id, DailyLog.log_date == check_date)
        ).first()
        if not log:
            break
        streak += 1
        check_date = check_date - timedelta(days=1)
    return streak
