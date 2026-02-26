"""Integration tests for UserStatusStorageAdapter."""

from adapters.user_status_storage import UserStatusStorageAdapter
from domain.models.user_status import StatusType, UserStatus


def test_save_and_get_status():
    """Test saving and retrieving user status."""
    adapter = UserStatusStorageAdapter()
    user_status = UserStatus(user_id="test-user-123", status=StatusType.ACTIVE)

    adapter.save_status(user_status)
    retrieved = adapter.get_status("test-user-123")

    assert retrieved is not None
    assert retrieved.user_id == "test-user-123"
    assert retrieved.status == "active"


def test_get_nonexistent_status():
    """Test getting non-existent status."""
    adapter = UserStatusStorageAdapter()
    result = adapter.get_status("nonexistent")
    assert result is None
