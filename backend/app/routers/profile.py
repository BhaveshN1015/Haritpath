from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.profile import UserProfile
from app.schemas.auth import ProfileResponse, ProfileUpdate
from app.core.security import get_current_user
from app.services.calculator import calc_baseline_monthly_co2

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("", response_model=ProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.put("", response_model=ProfileResponse)
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    update_data = data.model_dump(exclude_none=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    # Recalculate baseline if relevant fields changed
    relevant = {"diet_type", "electricity_range", "primary_transport", "commute_distance_km", "household_size"}
    if relevant.intersection(update_data.keys()):
        profile.baseline_monthly_co2_kg = calc_baseline_monthly_co2(
            diet_type=profile.diet_type,
            electricity_range=profile.electricity_range or "medium",
            primary_transport=profile.primary_transport,
            commute_distance_km=float(profile.commute_distance_km or 15),
            household_size=profile.household_size or 1,
        )

    db.commit()
    db.refresh(profile)
    return profile
