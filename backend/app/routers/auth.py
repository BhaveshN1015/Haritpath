from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.profile import UserProfile
from app.schemas.auth import UserRegister, TokenResponse, UserResponse
from app.core.security import verify_password, get_password_hash, create_access_token, get_current_user
from app.services.calculator import calc_baseline_monthly_co2

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
    )
    db.add(user)
    db.flush()

    baseline = calc_baseline_monthly_co2(
        diet_type=data.diet_type,
        electricity_range=data.electricity_range or "medium",
        primary_transport=data.primary_transport,
        commute_distance_km=data.commute_distance_km or 15.0,
        household_size=data.household_size or 1,
    )

    profile = UserProfile(
        user_id=user.id,
        name=data.name,
        city=data.city,
        home_area=data.home_area,
        work_area=data.work_area,
        commute_distance_km=data.commute_distance_km,
        primary_transport=data.primary_transport,
        diet_type=data.diet_type,
        electricity_range=data.electricity_range,
        household_size=data.household_size or 1,
        baseline_monthly_co2_kg=baseline,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user_id=str(user.id),
        name=data.name,
        has_profile=True,
    )


@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    token = create_access_token({"sub": str(user.id)})
    has_profile = user.profile is not None
    name = user.profile.name if user.profile else user.email.split("@")[0]
    return TokenResponse(
        access_token=token,
        user_id=str(user.id),
        name=name,
        has_profile=has_profile,
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
