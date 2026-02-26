"""Deployment property-based tests for CognitoAuth custom claims functionality.

This module tests CognitoAuth constructs by deploying them to AWS and verifying
their behavior against real cloud resources.

Part of the Kiro Correctness with Property-Based Testing workflow.
"""

import boto3
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

from .conftest import TEST_REGION, claim_name_strategy, create_cognito_auth_construct


# Feature: oidc-custom-claims, Property 1: Custom Attributes Creation
# Validates: Requirements 1.2
@given(custom_claims=st.lists(claim_name_strategy, min_size=1, max_size=5, unique=True))
@settings(
    max_examples=5,  # Minimal for construct validation (developer-facing code)
    deadline=None,  # Disable deadline for deployment tests
    suppress_health_check=[HealthCheck.too_slow],  # Suppress slow test warnings
)
def test_property_custom_attributes_created_in_deployed_user_pool(custom_claims):
    """
    Property 1: Custom Attributes Creation (Deployment Test)

    For any list of custom claim names provided in CognitoAuthConfig,
    the CognitoAuth construct should create a corresponding Cognito
    custom attribute for each claim name in the deployed User Pool.

    This test deploys the construct to AWS and verifies the property
    against real Cognito resources. Uses inline deployment logic
    (compatible with Hypothesis) following the deployment testing framework pattern.

    Validates: Requirements 1.2
    """
    import uuid
    from aws_cdk import App, Environment, Stack
    import json

    # Deploy configuration
    region = TEST_REGION
    unique_id = str(uuid.uuid4())[:8]
    stack_name = f"TestCognitoCustomAttrs-{unique_id}"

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
        tags={"Test": "CustomAttributes", "Framework": "Hypothesis"},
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
                {"Key": "Test", "Value": "CustomAttributes"},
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

        # Verify custom attributes
        schema = user_pool.get("SchemaAttributes", [])
        custom_attrs = [attr for attr in schema if attr["Name"].startswith("custom:")]

        expected_attr_names = {f"custom:{claim.lower()}" for claim in custom_claims}
        actual_attr_names = {attr["Name"] for attr in custom_attrs}

        print(f"✓ Expected: {expected_attr_names}")
        print(f"✓ Actual: {actual_attr_names}")

        assert expected_attr_names.issubset(actual_attr_names), (
            f"Expected {expected_attr_names}, got {actual_attr_names}"
        )

        # Verify properties
        for attr in custom_attrs:
            if attr["Name"] in expected_attr_names:
                assert attr["Mutable"] is True
                assert attr["AttributeDataType"] == "String"
                if "StringAttributeConstraints" in attr:
                    assert attr["StringAttributeConstraints"].get("MaxLength") == "2048"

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
