"""Port interface for user status operations."""

from abc import ABC, abstractmethod

from domain.models.user_status import UserStatus


class UserStatusPort(ABC):
    """Interface for user status storage operations."""

    @abstractmethod
    def save_status(self, user_status: UserStatus) -> None:
        """Save user status."""

    @abstractmethod
    def get_status(self, user_id: str) -> UserStatus | None:
        """Get user status by ID."""
