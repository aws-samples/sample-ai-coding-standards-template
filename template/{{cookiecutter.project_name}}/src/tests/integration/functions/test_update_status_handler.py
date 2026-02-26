"""Integration tests for update_status Lambda handler."""

import json

import pytest
from utils.lambda_utils import invoke_lambda_by_name


def test_update_status_handler():
    """Test update_status Lambda handler."""
    event = {"body": json.dumps({"user_id": "lambda-test-456", "status": "inactive"})}

    result = invoke_lambda_by_name("update_status", event)

    if "errorMessage" in result:
        pytest.fail(
            f"Lambda execution failed: {result.get('errorMessage')}\n"
            f"{result.get('errorType')}\n{result.get('stackTrace')}",
        )

    assert "statusCode" in result, f"Response missing statusCode: {result}"
    assert result["statusCode"] == 200, (
        f"Expected 200, got {result['statusCode']}: {result.get('body')}"
    )

    body = json.loads(result["body"])
    assert body["message"] == "Status updated successfully"


def test_update_status_handler_missing_user_id():
    """Test update_status Lambda handler with missing user_id."""
    event = {"body": json.dumps({"status": "inactive"})}  # Missing user_id

    result = invoke_lambda_by_name("update_status", event)

    if "errorMessage" in result:
        pytest.fail(
            f"Lambda execution failed: {result.get('errorMessage')}\n"
            f"{result.get('errorType')}\n{result.get('stackTrace')}",
        )

    assert "statusCode" in result, f"Response missing statusCode: {result}"
    assert result["statusCode"] == 400, (
        f"Expected 400, got {result['statusCode']}: {result.get('body')}"
    )

    body = json.loads(result["body"])
    assert "error" in body
    assert "user_id" in body["error"]


def test_update_status_handler_missing_status():
    """Test update_status Lambda handler with missing status."""
    event = {"body": json.dumps({"user_id": "lambda-test-456"})}  # Missing status

    result = invoke_lambda_by_name("update_status", event)

    if "errorMessage" in result:
        pytest.fail(
            f"Lambda execution failed: {result.get('errorMessage')}\n"
            f"{result.get('errorType')}\n{result.get('stackTrace')}",
        )

    assert "statusCode" in result, f"Response missing statusCode: {result}"
    assert result["statusCode"] == 400, (
        f"Expected 400, got {result['statusCode']}: {result.get('body')}"
    )

    body = json.loads(result["body"])
    assert "error" in body
    assert "status" in body["error"]
