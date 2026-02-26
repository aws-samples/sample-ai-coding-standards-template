"""User status domain service."""

from domain.models.user_status import UserStatus
from ports.user_status_port import UserStatusPort


class UserStatusService:
    """Service for user status operations."""

    def __init__(self, user_status_port: UserStatusPort):
        self.user_status_port = user_status_port

    def update_status(self, user_status: UserStatus) -> None:
        """Update user status."""
        self.user_status_port.save_status(user_status)

    def get_status(self, user_id: str) -> UserStatus | None:
        """Get user status."""
        return self.user_status_port.get_status(user_id)
