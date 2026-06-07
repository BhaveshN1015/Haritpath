import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Numeric, DateTime, ForeignKey, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.db.session import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    city: Mapped[str] = mapped_column(String(50), nullable=False)
    home_area: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    work_area: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    commute_distance_km: Mapped[Optional[float]] = mapped_column(Numeric(6, 2), nullable=True)
    primary_transport: Mapped[str] = mapped_column(String(30), nullable=False)
    diet_type: Mapped[str] = mapped_column(String(20), nullable=False)
    electricity_range: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    household_size: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True, default=1)
    baseline_monthly_co2_kg: Mapped[Optional[float]] = mapped_column(Numeric(8, 2), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user: Mapped["User"] = relationship("User", back_populates="profile")
