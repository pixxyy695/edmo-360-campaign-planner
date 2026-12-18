import re
from datetime import date, datetime

from pydantic import BaseModel, Field, field_validator


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value):
            raise ValueError("Enter a valid email address")
        return value


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class CampaignCreate(BaseModel):
    event_type: str = Field(min_length=1, max_length=120)
    program: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=200)
    event_date: date
    event_time: str
    target_audience: str = Field(min_length=1, max_length=1000)
    registration_goal: int = Field(ge=0)
    paid_budget: float = Field(ge=0)

    @field_validator("event_type", "program", "title", "target_audience")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field is required")
        return value

    @field_validator("event_time")
    @classmethod
    def validate_time(cls, value: str) -> str:
        value = value.strip()
        if not re.match(r"^([01]\d|2[0-3]):[0-5]\d$", value):
            raise ValueError("Time must use 24-hour HH:MM")
        return value


class RecommendationUpdateItem(BaseModel):
    id: int
    budget: float = Field(ge=0)
    selected: bool


class RecommendationUpdate(BaseModel):
    recommendations: list[RecommendationUpdateItem]


class RecommendationOut(BaseModel):
    id: int
    channel: str
    channel_label: str
    audience: str
    reason: str
    budget: float
    cost_per_registration: float
    estimated_registrations: int
    selected: bool
    is_paid: bool


class AssetOut(BaseModel):
    id: int
    kind: str
    channel: str | None
    channel_label: str | None
    title: str
    content: dict
    status: str
    variation: int
    validation_errors: list[str]
    updated_at: datetime


class CampaignOut(BaseModel):
    id: int
    event_type: str
    program: str
    title: str
    event_date: str
    event_time: str
    target_audience: str
    registration_goal: int
    paid_budget: float
    status: str
    created_at: datetime
    updated_at: datetime
    launched_at: datetime | None
    launch_summary: dict | None
    recommendations: list[RecommendationOut]
    assets: list[AssetOut]
    selected_paid_budget: float
    selected_owned_budget: float
    estimated_registrations: int
    assumption_note: str


class CampaignSummary(BaseModel):
    id: int
    title: str
    program: str
    event_type: str
    event_date: str
    status: str
    registration_goal: int
    paid_budget: float
    estimated_registrations: int
    updated_at: datetime


class AssetUpdate(BaseModel):
    content: dict


class LaunchRequest(BaseModel):
    confirmed: bool = False


class ValidationResult(BaseModel):
    valid: bool
    errors: list[str]


class AuditLogOut(BaseModel):
    id: int
    user_id: int
    user_email: str
    user_name: str
    campaign_id: int | None
    campaign_title: str | None
    action: str
    details: dict
    created_at: datetime
