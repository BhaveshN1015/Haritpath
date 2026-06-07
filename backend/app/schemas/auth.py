from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
import uuid
from datetime import datetime


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    city: str
    home_area: Optional[str] = None
    work_area: Optional[str] = None
    commute_distance_km: Optional[float] = None
    primary_transport: str
    diet_type: str
    electricity_range: Optional[str] = None
    household_size: Optional[int] = 1

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @field_validator("primary_transport")
    @classmethod
    def valid_transport(cls, v):
        valid = ["metro", "bus", "auto_cng", "bike_petrol", "car_petrol", "car_diesel",
                 "car_cng", "cab_petrol", "cab_cng", "wfh", "cycling", "walking"]
        if v not in valid:
            raise ValueError(f"Transport must be one of: {', '.join(valid)}")
        return v

    @field_validator("diet_type")
    @classmethod
    def valid_diet(cls, v):
        valid = ["veg", "eggetarian", "nonveg_occasional", "nonveg_daily"]
        if v not in valid:
            raise ValueError(f"Diet must be one of: {', '.join(valid)}")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    name: str
    has_profile: bool


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    home_area: Optional[str] = None
    work_area: Optional[str] = None
    commute_distance_km: Optional[float] = None
    primary_transport: Optional[str] = None
    diet_type: Optional[str] = None
    electricity_range: Optional[str] = None
    household_size: Optional[int] = None


class ProfileResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    city: str
    home_area: Optional[str]
    work_area: Optional[str]
    commute_distance_km: Optional[float]
    primary_transport: str
    diet_type: str
    electricity_range: Optional[str]
    household_size: Optional[int]
    baseline_monthly_co2_kg: Optional[float]
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    is_active: bool
    created_at: datetime
    profile: Optional[ProfileResponse] = None

    model_config = {"from_attributes": True}
