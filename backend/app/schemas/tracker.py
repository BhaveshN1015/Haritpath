from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
from datetime import datetime, date


class BudgetLimitCreate(BaseModel):
    overall_limit: Optional[float] = None
    transport_limit: Optional[float] = None
    food_limit: Optional[float] = None
    energy_limit: Optional[float] = None
    shopping_limit: Optional[float] = None


class BudgetLimitResponse(BudgetLimitCreate):
    id: uuid.UUID
    user_id: uuid.UUID
    month_year: date
    created_at: datetime

    model_config = {"from_attributes": True}


class LogEntryResponse(BaseModel):
    id: uuid.UUID
    category: str
    activity_label: Optional[str]
    quantity: Optional[float]
    quantity_unit: Optional[str]
    spend_inr: float
    co2_kg: float

    model_config = {"from_attributes": True}


class ChatLogRequest(BaseModel):
    message: str
    log_date: Optional[date] = None


class DailyLogResponse(BaseModel):
    id: uuid.UUID
    log_date: date
    raw_chat_text: Optional[str]
    ai_response_text: Optional[str]
    ai_tip: Optional[str]
    total_spend_inr: float
    total_co2_kg: float
    potential_saving_inr: Optional[float]
    entries: List[LogEntryResponse] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class MonthlySummaryResponse(BaseModel):
    id: uuid.UUID
    month_year: date
    days_logged: int
    total_spend_inr: float
    total_co2_kg: float
    baseline_co2_kg: float
    co2_saved_vs_baseline: float
    transport_co2_kg: float
    food_co2_kg: float
    energy_co2_kg: float
    shopping_co2_kg: float
    transport_spend_inr: float
    food_spend_inr: float
    energy_spend_inr: float
    shopping_spend_inr: float
    top_emission_category: Optional[str]
    ai_monthly_insight: Optional[str]
    generated_at: datetime

    model_config = {"from_attributes": True}


class NotificationResponse(BaseModel):
    id: uuid.UUID
    type: str
    message: str
    is_read: bool
    related_category: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardResponse(BaseModel):
    today_spend_inr: float
    today_co2_kg: float
    month_spend_inr: float
    month_co2_kg: float
    month_co2_saved_kg: float
    potential_monthly_saving_inr: float
    budget_usage: Dict[str, Any]
    top_tip: Optional[str]
    streak_days: int
    recent_logs: List[DailyLogResponse]
