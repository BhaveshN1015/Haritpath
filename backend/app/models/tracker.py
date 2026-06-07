import uuid
from datetime import datetime, timezone, date
from typing import Optional, List
from sqlalchemy import String, Numeric, DateTime, ForeignKey, Date, Text, Boolean, SmallInteger, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.db.session import Base


class BudgetLimit(Base):
    __tablename__ = "budget_limits"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    month_year: Mapped[date] = mapped_column(Date, nullable=False)
    overall_limit: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    transport_limit: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    food_limit: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    energy_limit: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    shopping_limit: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship("User", back_populates="budget_limits")


class DailyLog(Base):
    __tablename__ = "daily_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    log_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    raw_chat_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_response_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_tip: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    total_spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    total_co2_kg: Mapped[float] = mapped_column(Numeric(8, 3), default=0)
    potential_saving_inr: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship("User", back_populates="daily_logs")
    entries: Mapped[List["LogEntry"]] = relationship(
        "LogEntry", back_populates="log", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("user_id", "log_date", name="uq_user_log_date"),
    )


class LogEntry(Base):
    __tablename__ = "log_entries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    log_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("daily_logs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    activity_label: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    quantity: Mapped[Optional[float]] = mapped_column(Numeric(10, 3), nullable=True)
    quantity_unit: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    co2_kg: Mapped[float] = mapped_column(Numeric(8, 3), default=0)
    emission_factor_used: Mapped[Optional[float]] = mapped_column(Numeric(8, 4), nullable=True)

    log: Mapped["DailyLog"] = relationship("DailyLog", back_populates="entries")


class MonthlySummary(Base):
    __tablename__ = "monthly_summaries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    month_year: Mapped[date] = mapped_column(Date, nullable=False)
    days_logged: Mapped[int] = mapped_column(SmallInteger, default=0)
    total_spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    total_co2_kg: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    baseline_co2_kg: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    co2_saved_vs_baseline: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    transport_co2_kg: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    food_co2_kg: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    energy_co2_kg: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    shopping_co2_kg: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    transport_spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    food_spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    energy_spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    shopping_spend_inr: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    top_emission_category: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    ai_monthly_insight: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship("User", back_populates="monthly_summaries")

    __table_args__ = (
        UniqueConstraint("user_id", "month_year", name="uq_user_month"),
    )


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[str] = mapped_column(String(30), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    related_category: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="notifications")
