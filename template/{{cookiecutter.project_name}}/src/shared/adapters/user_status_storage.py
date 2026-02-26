"""DynamoDB adapter for user status storage."""

import os

import boto3
from domain.models.user_status import UserStatus
from ports.user_status_port import UserStatusPort


class UserStatusStorageAdapter(UserStatusPort):
    """DynamoDB implementation of user status storage."""

    def __init__(self):
        self.table_name = os.environ["USER_STATUS_TABLE_NAME"]
        self.table = boto3.resource("dynamodb").Table(self.table_name)

    def save_status(self, user_status: UserStatus) -> None:
        """Save user status to DynamoDB."""
        self.table.put_item(
            Item={
                "user_id": user_status.user_id,
                "status": user_status.status,
                "updated_at": user_status.updated_at.isoformat(),
            },
        )

    def get_status(self, user_id: str) -> UserStatus | None:
        """Get user status from DynamoDB."""
        response = self.table.get_item(Key={"user_id": user_id})
        if "Item" not in response:
            return None
        item = response["Item"]
        return UserStatus(
            user_id=item["user_id"],
            status=item["status"],
            updated_at=item["updated_at"],
        )
