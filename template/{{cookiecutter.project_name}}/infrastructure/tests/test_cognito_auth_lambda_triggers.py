"""Deployment property-based tests for CognitoAuth Lambda trigger configuration.

This module tests that Lambda triggers are correctly configured when custom claims
are provided in federated mode.

Part of the Kiro Correctness with Property-Based Testing workflow.
"""

import boto3
import pytest
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

from .conftest import TEST_REGION, create_cognito_auth_construct, claim_name_strategy


# Feature: oidc-custom-claims, Property 2: Lambda Trigger Configuration
# Validates: Requirements 1.3
@given(
    custom_claims=st.one_of(
        st.just([]),  # Empty list
        st.lists(
            claim_name_strategy, min_size=1, max_size=1, unique=True
        ),  # Single claim
        st.lists(
            claim_name_strategy, min_size=2, max_size=5, unique=True
        ),  # Multiple claims
    )
)
@settings(
    max_examples=5,  # Minimal for construct validation (developer-facing code)
    deadline=None,  # Disable deadline for deployment tests
    suppress_health_check=[
        HealthCheck.too_slow,
    ],  # Suppress health check warnings
)
def test_property_lambda_triggers_configured_when_custom_claims_provided(custom_claims):
    """
    Property 2: Lambda Trigger Configuration (Deployment Test)



    This test deploys the construct to AWS and verifies:
    1. POST_AUTHENTICATION trigger is NOT attached (per Requirements 7.1, 7.2)
    2. PRE_TOKEN_GENERATION trigger is attached when custom_claims provided
    3. Lambda function exists and is invokable
    4. No triggers when custom_claims is empty

    """
    import uuid
    from aws_cdk import App, Environment, Stack
    import json

    # Deploy configuration
    region = TEST_REGION
    unique_id = str(uuid.uuid4())[:8]
    stack_name = f"TestCognitoLambdaTriggers-{unique_id}"

    print(f"\n🚀 Testing claims: {custom_claims}")
    print(f"📦 Stack: {stack_name}")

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
        tags={"Test": "LambdaTriggers", "Framework": "Hypothesis"},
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
                {"Key": "Test", "Value": "LambdaTriggers"},
                {"Key": "Framework", "Value": "Hypothesis"},
            ],
        )

        # Wait for creation (max 10 minutes)
        waiter = cfn.get_waiter("stack_create_complete")
        waiter.wait(StackName=stack_name, WaiterConfig={"Delay": 15, "MaxAttempts": 40})
        print("✅ Deployed")

        # Get outputs
        stack_info = cfn.describe_stacks(StackName=stack_name)["Stacks"][0]
        outputs = {
            output["OutputKey"]: output["OutputValue"]
            for output in stack_info.get("Outputs", [])
        }

        # Query User Pool
        user_pool_id = outputs["UserPoolId"]
        print(f"🔍 Querying: {user_pool_id}")

        cognito = boto3.client("cognito-idp", region_name=region)
        response = cognito.describe_user_pool(UserPoolId=user_pool_id)
        user_pool = response["UserPool"]

        # Get Lambda configuration
        lambda_config = user_pool.get("LambdaConfig", {})

        if custom_claims:
            # When custom_claims provided, only PRE_TOKEN_GENERATION trigger should be attached
            # POST_AUTHENTICATION should NOT be attached per Requirements 7.1, 7.2
            print("✓ Custom claims provided, verifying triggers...")

            # Verify POST_AUTHENTICATION trigger is NOT attached (Requirements 7.1, 7.2)
            assert "PostAuthentication" not in lambda_config, (
                "POST_AUTHENTICATION trigger should NOT be attached per Requirements 7.1, 7.2 "
                "(we use native attribute mapping instead)"
            )
            print(
                "✓ POST_AUTHENTICATION: Not attached (as expected per Requirements 7.1, 7.2)"
            )

            # Verify PRE_TOKEN_GENERATION trigger IS attached
            assert "PreTokenGeneration" in lambda_config, (
                "PRE_TOKEN_GENERATION trigger should be attached when custom_claims provided"
            )
            pre_token_arn = lambda_config["PreTokenGeneration"]
            print(f"✓ PRE_TOKEN_GENERATION: {pre_token_arn}")

            # Verify Pre Token Generation Lambda exists and is invokable
            lambda_client = boto3.client("lambda", region_name=region)

            try:
                pre_token_config = lambda_client.get_function(
                    FunctionName=pre_token_arn
                )
                assert pre_token_config["Configuration"]["State"] == "Active", (
                    "Pre Token Generation Lambda should be active"
                )
                print("✓ Pre Token Lambda is active")
            except Exception as e:
                pytest.fail(f"Pre Token Generation Lambda not accessible: {e}")

        else:
            # When custom_claims is empty, no triggers should be attached
            print("✓ No custom claims, verifying no triggers...")
            assert "PostAuthentication" not in lambda_config, (
                "POST_AUTHENTICATION trigger should NOT be attached when custom_claims is empty"
            )
            assert "PreTokenGeneration" not in lambda_config, (
                "PRE_TOKEN_GENERATION trigger should NOT be attached when custom_claims is empty"
            )
            print("✓ No triggers attached (as expected)")

        print("✅ Passed")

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
