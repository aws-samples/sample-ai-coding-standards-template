"""
Test configuration and fixtures.
"""

import os
from unittest.mock import MagicMock

import pytest

from tests.utils.resource_discovery import get_dynamodb_table_name


@pytest.fixture
def lambda_event():
    """Fixture providing a mock Lambda event for testing."""
    return {
        "queryStringParameters": {"name": "TestUser"},
        "httpMethod": "GET",
        "headers": {"Content-Type": "application/json"},
        "body": None,
        "isBase64Encoded": False,
        "pathParameters": None,
        "requestContext": {
            "requestId": "test-request-id",
            "stage": "test",
            "httpMethod": "GET",
        },
    }


@pytest.fixture
def lambda_context():
    """Fixture providing a mock Lambda context for testing."""
    context = MagicMock()
    context.function_name = "test-function"
    context.function_version = "$LATEST"
    context.invoked_function_arn = (
        "arn:aws:lambda:us-east-1:123456789012:function:test-function"
    )
    context.memory_limit_in_mb = "256"
    context.remaining_time_in_millis = lambda: 30000
    context.aws_request_id = "test-request-id"
    context.log_group_name = "/aws/lambda/test-function"
    context.log_stream_name = "2023/01/01/[$LATEST]test-stream"
    return context


@pytest.fixture(scope="session", autouse=True)
def setup_user_status_table():
    """Discover and set USER_STATUS_TABLE_NAME environment variable with retry logic."""
    import time

    # Retry logic for eventual consistency in CI/CD
    max_attempts = 3
    retry_delay = 2

    for attempt in range(max_attempts):
        table_name = get_dynamodb_table_name("UserStatusTable")

        if table_name:
            os.environ["USER_STATUS_TABLE_NAME"] = table_name
            print(
                f"✅ UserStatusTable discovered: {table_name} (attempt {attempt + 1}/{max_attempts})"
            )
            return

        if attempt < max_attempts - 1:
            print(
                f"⚠️  Attempt {attempt + 1}/{max_attempts}: Table not found, retrying in {retry_delay}s..."
            )
            time.sleep(retry_delay)

    # All attempts failed
    pytest.fail(
        f"Failed to discover UserStatusTable after {max_attempts} attempts. "
        "This suggests either: "
        "1. Table not deployed with correct tags (Project=hexagonal-sample, ResourceId=UserStatusTable), "
        "2. IAM role lacks 'tag:GetResources' permission, "
        "3. AWS region mismatch (expected: eu-west-1)"
    )
