"""Integration tests for UserStatusService."""

from adapters.user_status_storage import UserStatusStorageAdapter
from domain.models.user_status import StatusType, UserStatus
from domain.services.user_status_service import UserStatusService


def test_update_status():
    """Test updating user status through service."""
    service = UserStatusService(UserStatusStorageAdapter())
    user_status = UserStatus(user_id="service-test-123", status=StatusType.PENDING)
    service.update_status(user_status)
    retrieved = service.get_status("service-test-123")

    assert retrieved is not None
    assert retrieved.status == "pending"
