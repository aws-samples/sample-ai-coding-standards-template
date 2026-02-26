"""Lambda handler for getting user status."""

import json
import logging
from typing import Any

from adapters.user_status_storage import UserStatusStorageAdapter
from domain.services.user_status_service import UserStatusService

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    """
    Lambda handler for GET /status endpoint.

    Args:
        event: API Gateway event with user_id in query parameters
        _context: Lambda context (unused)

    Returns:
        API Gateway response with user status
    """
    logger.info("GET /status request received")
    logger.info(f"Event: {json.dumps(event)}")

    try:
        # Extract user_id from query parameters
        query_params = event.get("queryStringParameters") or {}
        user_id = query_params.get("user_id")

        if not user_id:
            logger.error("Missing user_id in query parameters")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing user_id parameter"}),
            }

        # Initialize service with adapter
        storage_adapter = UserStatusStorageAdapter()
        service = UserStatusService(storage_adapter)

        # Get user status
        logger.info(f"Getting status for user: {user_id}")
        user_status = service.get_status(user_id)

        if not user_status:
            logger.info(f"No status found for user: {user_id}")
            return {
                "statusCode": 404,
                "body": json.dumps({"error": "User status not found"}),
            }

        # Return success response
        response_body = {
            "user_id": user_status.user_id,
            "status": user_status.status,
            "updated_at": user_status.updated_at.isoformat(),
        }

        logger.info(f"Successfully retrieved status: {response_body}")

        return {
            "statusCode": 200,
            "body": json.dumps(response_body),
        }

    except Exception as e:
        logger.error(f"Error getting user status: {str(e)}", exc_info=True)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal server error"}),
        }
