from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services import profile_service


router = APIRouter(
    prefix="/api/profile",
    tags=["Personalization"],
)


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(
        default=None, max_length=100
    )
    date_of_birth: date | None = None

    last_menstrual_period: date | None = None
    pregnancy_number: int | None = Field(
        default=None, ge=1, le=20
    )
    pregnancy_type: Literal[
        "singleton", "twins", "multiple", "unknown"
    ] = "unknown"

    dietary_pattern: str | None = Field(
        default=None, max_length=100
    )
    preferred_foods: list[str] = Field(default_factory=list)
    avoided_foods: list[str] = Field(default_factory=list)
    food_allergies: list[str] = Field(default_factory=list)

    language: Literal["en"] = "en"
    notifications_enabled: bool = True


@router.get("")
def get_user_profile():
    return profile_service.get_profile()


@router.put("")
def save_user_profile(payload: ProfileUpdate):
    try:
        return profile_service.update_profile(
            payload.model_dump(mode="json")
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )
