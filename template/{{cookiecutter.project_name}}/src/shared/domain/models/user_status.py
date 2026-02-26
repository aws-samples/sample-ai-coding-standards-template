"""User status domain model."""

from datetime import UTC, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class StatusType(str, Enum):
    """Valid status types."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"


class UserStatus(BaseModel):
    """User status domain model."""

    model_config = ConfigDict(use_enum_values=True)

    user_id: str = Field(..., min_length=1)
    status: StatusType
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
