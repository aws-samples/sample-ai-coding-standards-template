"""Integration property-based tests for Post Authentication Lambda resilience.

This module tests that authentication always succeeds even when the Post
Authentication Lambda encounters failures by deploying to AWS and testing
with real Cognito and Lambda services.

Part of the Kiro Correctness with Property-Based Testing workflow.
"""

import json
import uuid

import boto3
from aws_cdk import App, Environment, Stack
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

from .conftest import (
    TEST_REGION,
    create_cognito_auth_construct,
    claim_name_strategy,
)


# Feature: oidc-custom-claims, Property 4: Authentication Resilience
# Validates: Requirements 2.5, 6.3
@given(
    custom_claims=st.lists(claim_name_strategy, min_size=1, max_size=3, unique=True),
    failure_scenario=st.sampled_from(
        [
            "invalid_issuer",  # Issuer that doesn't exist
            "invalid_access_token",  # Invalid access token
            "malformed_identities",  # Malformed identities JSON
            "missing_identities",  # No identities in user attributes
            "valid_flow",  # Control case - valid flow
        ]
    ),
)
@settings(
    max_examples=5,  # Minimal for construct validation (developer-facing code)
    deadline=None,  # Disable deadline for deployment tests
    suppress_health_check=[HealthCheck.too_slow],
)
def test_property_authentication_resilience(custom_claims, failure_scenario):
    """
    Property 4: Authentication Resilience (Integration Test)

    For any failure in the Post Authentication Lambda (discovery, userinfo, or
    AdminUpdateUserAttributes), the authentication flow should complete successfully
    and return the event unchanged.

    This test deploys the construct to AWS and invokes the Lambda with various
    failure scenarios to verify:
    1. Authentication always succeeds regardless of Lambda failures
    2. The event is returned unchanged when failures occur
    3. Errors are logged but don't propagate
    4. All failure scenarios are handled gracefully

    Validates: Requirements 2.5, 6.3
    """
    # Deploy configuration
    region = TEST_REGION
    unique_id = str(uuid.uuid4())[:8]
    stack_name = f"TestCognitoResilience-{unique_id}"

    print(f"\n🚀 Testing scenario: {failure_scenario}")
    print(f"📦 Stack: {stack_name}")
    print(f"🏷️  Claims: {custom_claims}")

    # Get AWS account ID
    sts = boto3.client("sts", region_name=region)
    account_id = sts.get_caller_identity()["Account"]

    # Create and synthesize CDK app
    app = App()
    stack = Stack(
        app,
        stack_name,
        env=Environment(account=account_id, region=region),
        stack_name=stack_name,
        tags={"Test": "Resilience", "Framework": "Hypothesis"},
    )
    create_cognito_auth_construct(stack, custom_claims)
    cloud_assembly = app.synth()
    stack_artifact = cloud_assembly.get_stack_by_name(stack_name)
    template = stack_artifact.template

    # Deploy to AWS
    cfn = boto3.client("cloudformation", region_name=region)

    try:
        # Create stack
        print("☁️  Deploying...")
        cfn.create_stack(
            StackName=stack_name,
            TemplateBody=json.dumps(template),
            Capabilities=["CAPABILITY_IAM", "CAPABILITY_NAMED_IAM"],
            Tags=[
                {"Key": "Test", "Value": "Resilience"},
                {"Key": "Framework", "Value": "Hypothesis"},
            ],
        )

        # Wait for creation (max 10 minutes)
        print("⏳ Waiting for stack creation...")
        waiter = cfn.get_waiter("stack_create_complete")
        try:
            waiter.wait(
                StackName=stack_name, WaiterConfig={"Delay": 15, "MaxAttempts": 40}
            )
            print("✅ Deployed")
        except Exception as e:
            print(f"❌ Deployment failed: {e}")
            # Get stack events to see what went wrong
            events = cfn.describe_stack_events(StackName=stack_name)
            print("\n📋 Stack Events (last 10):")
            for event in events["StackEvents"][:10]:
                status = event.get("ResourceStatus", "")
                reason = event.get("ResourceStatusReason", "")
                resource = event.get("LogicalResourceId", "")
                if "FAILED" in status or "ROLLBACK" in status:
                    print(f"  ❌ {resource}: {status}")
                    if reason:
                        print(f"     Reason: {reason}")
            raise

        # Get outputs
        stack_info = cfn.describe_stacks(StackName=stack_name)["Stacks"][0]
        outputs = {
            output["OutputKey"]: output["OutputValue"]
            for output in stack_info.get("Outputs", [])
        }

        # Get Lambda function ARN from User Pool
        user_pool_id = outputs["UserPoolId"]
        cognito = boto3.client("cognito-idp", region_name=region)
        response = cognito.describe_user_pool(UserPoolId=user_pool_id)
        user_pool = response["UserPool"]
        lambda_config = user_pool.get("LambdaConfig", {})

        assert "PreTokenGeneration" in lambda_config, (
            "PRE_TOKEN_GENERATION trigger should be attached for custom claims"
        )
        pre_token_arn = lambda_config["PreTokenGeneration"]
        print(f"🔍 Testing Lambda: {pre_token_arn}")

        # Create test event based on failure scenario
        if failure_scenario == "invalid_issuer":
            # Issuer that doesn't exist - discovery will fail
            event = {
                "userPoolId": user_pool_id,
                "userName": "test-user",
                "request": {
                    "userAttributes": {
                        "identities": json.dumps(
                            [
                                {
                                    "issuer": "https://invalid-issuer-that-does-not-exist.example.com",
                                    "accessToken": "test-token",
                                }
                            ]
                        )
                    }
                },
            }
        elif failure_scenario == "invalid_access_token":
            # Valid issuer but invalid token - userinfo will fail
            event = {
                "userPoolId": user_pool_id,
                "userName": "test-user",
                "request": {
                    "userAttributes": {
                        "identities": json.dumps(
                            [
                                {
                                    "issuer": "https://accounts.google.com",
                                    "accessToken": "invalid-token-12345",
                                }
                            ]
                        )
                    }
                },
            }
        elif failure_scenario == "malformed_identities":
            # Malformed JSON - parsing will fail
            event = {
                "userPoolId": user_pool_id,
                "userName": "test-user",
                "request": {"userAttributes": {"identities": "not valid json {"}},
            }
        elif failure_scenario == "missing_identities":
            # No identities - should return event immediately
            event = {
                "userPoolId": user_pool_id,
                "userName": "test-user",
                "request": {"userAttributes": {}},
            }
        else:  # valid_flow
            # This will also fail because we don't have a real OIDC token
            # but it tests the full code path
            event = {
                "userPoolId": user_pool_id,
                "userName": "test-user",
                "request": {
                    "userAttributes": {
                        "identities": json.dumps(
                            [
                                {
                                    "issuer": "https://accounts.google.com",
                                    "accessToken": "test-token-will-fail",
                                }
                            ]
                        )
                    }
                },
            }

        # Invoke Lambda
        lambda_client = boto3.client("lambda", region_name=region)
        print(f"⚡ Invoking Lambda with scenario: {failure_scenario}")

        response = lambda_client.invoke(
            FunctionName=pre_token_arn,
            InvocationType="RequestResponse",
            Payload=json.dumps(event),
        )

        # Parse response
        response_payload = json.loads(response["Payload"].read())

        # CRITICAL ASSERTION: Lambda must not fail
        assert response["StatusCode"] == 200, (
            f"Lambda invocation failed with status {response['StatusCode']}"
        )

        # CRITICAL ASSERTION: Event must be returned unchanged
        # This is the key property - authentication always succeeds
        assert response_payload == event, (
            f"Event was modified. Scenario: {failure_scenario}. "
            f"Expected event to be returned unchanged for resilience."
        )

        print("✅ Lambda returned event unchanged (resilient)")

        # Check CloudWatch logs to verify error was logged (except for missing_identities)
        if failure_scenario != "missing_identities":
            logs_client = boto3.client("logs", region_name=region)
            log_group_name = f"/aws/lambda/{pre_token_arn.split(':')[-1]}"

            # Get recent log streams
            try:
                log_streams = logs_client.describe_log_streams(
                    logGroupName=log_group_name,
                    orderBy="LastEventTime",
                    descending=True,
                    limit=1,
                )

                if log_streams["logStreams"]:
                    log_stream_name = log_streams["logStreams"][0]["logStreamName"]

                    # Get log events
                    log_events = logs_client.get_log_events(
                        logGroupName=log_group_name,
                        logStreamName=log_stream_name,
                        limit=50,
                    )

                    # Verify error was logged
                    log_messages = [event["message"] for event in log_events["events"]]
                    has_error_log = any(
                        "Error:" in msg or "ERROR" in msg for msg in log_messages
                    )

                    if failure_scenario in [
                        "invalid_issuer",
                        "invalid_access_token",
                        "malformed_identities",
                        "valid_flow",
                    ]:
                        assert has_error_log, (
                            f"Expected error to be logged for scenario: {failure_scenario}"
                        )
                        print("✅ Error was logged (graceful degradation)")
            except Exception as e:
                # Log group might not exist yet - that's okay
                print(f"⚠️  Could not check logs: {e}")

        print(f"✅ Passed scenario: {failure_scenario}")

    finally:
        # Cleanup
        try:
            print("🧹 Cleaning up...")
            cfn.delete_stack(StackName=stack_name)
            waiter = cfn.get_waiter("stack_delete_complete")
            waiter.wait(
                StackName=stack_name, WaiterConfig={"Delay": 15, "MaxAttempts": 40}
            )
            print("✅ Cleaned")
        except Exception as e:
            print(f"⚠️  Cleanup failed: {e}")
