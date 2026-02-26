"""Lambda handler for updating user status."""

import json
import logging

from adapters.user_status_storage import UserStatusStorageAdapter
from domain.models.user_status import UserStatus
from domain.services.user_status_service import UserStatusService

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, _context):
    """Update user status in DynamoDB."""
    try:
        logger.info(f"Received event: {json.dumps(event)}")

        # Parse request body
        body_str = event.get("body", "{}")
        logger.info(f"Raw body: {body_str}")

        body = json.loads(body_str)
        logger.info(f"Parsed body: {body}")

        # Validate required fields
        if "user_id" not in body:
            logger.error("Missing required field: user_id")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required field: user_id"}),
            }
        if "status" not in body:
            logger.error("Missing required field: status")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required field: status"}),
            }

        user_status = UserStatus(user_id=body["user_id"], status=body["status"])
        logger.info(f"Created user status model: {user_status}")

        service = UserStatusService(UserStatusStorageAdapter())
        service.update_status(user_status)

        logger.info("Status updated successfully")

        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Status updated successfully"}),
        }
    except Exception as e:
        logger.error(f"Error updating status: {str(e)}", exc_info=True)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
