"""Property-based tests for CognitoAuth OIDC attribute mapping functionality.

This module tests that CognitoAuth correctly configures attribute mapping
from IdP claims to User Pool custom attributes.

Part of the Kiro Correctness with Property-Based Testing workflow.
"""

import boto3
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

from .conftest import TEST_REGION, claim_name_strategy, create_cognito_auth_construct


# Feature: oidc-attribute-mapping, Property 2: Attribute Mapping Configuration
# Validates: Requirements 1.3, 1.4
@given(custom_claims=st.lists(claim_name_strategy, min_size=1, max_size=2, unique=True))
@settings(
    max_examples=1,  # Single example for faster validation
    deadline=None,  # Disable deadline for deployment tests
    suppress_health_check=[HealthCheck.too_slow],  # Suppress slow test warnings
)
def test_property_attribute_mapping_configured_in_oidc_provider(custom_claims):
    """
    Property 2: Attribute Mapping Configuration (Deployment Test)

    For any list of custom claim names, the CognitoAuth construct should
    configure attribute mapping from IdP claim names to User Pool custom
    attributes in the OIDC identity provider.

    This test deploys the construct to AWS and verifies that:
    1. The OIDC provider is created with attribute mapping
    2. Each custom claim is mapped to the corresponding custom attribute
    3. The mapping follows the pattern: IdP_CLAIM -> custom:claim_lowercase

    Validates: Requirements 1.3, 1.4
    """
    import uuid
    from aws_cdk import App, Environment, Stack
    import json

    # Deploy configuration
    region = TEST_REGION
    unique_id = str(uuid.uuid4())[:8]
    stack_name = f"TestAttrMapping-{unique_id}"

    print(f"\n🚀 Testing attribute mapping for claims: {custom_claims}")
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
        tags={"Test": "AttributeMapping", "Framework": "Hypothesis"},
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
                {"Key": "Test", "Value": "AttributeMapping"},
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
        print(f"🔍 Querying User Pool: {user_pool_id}")

        cognito = boto3.client("cognito-idp", region_name=region)

        # Get identity providers for the user pool
        providers_response = cognito.list_identity_providers(
            UserPoolId=user_pool_id, MaxResults=10
        )

        assert len(providers_response["Providers"]) > 0, "No identity providers found"

        # Get the OIDC provider details
        provider_name = providers_response["Providers"][0]["ProviderName"]
        print(f"🔍 Querying OIDC Provider: {provider_name}")

        provider_response = cognito.describe_identity_provider(
            UserPoolId=user_pool_id, ProviderName=provider_name
        )

        provider_details = provider_response["IdentityProvider"]
        attribute_mapping = provider_details.get("AttributeMapping", {})

        print(f"✓ Attribute Mapping: {attribute_mapping}")

        # Verify attribute mapping for custom claims
        for claim_name in custom_claims:
            # Expected mapping: custom:claim_lowercase -> IdP_CLAIM
            expected_custom_attr = f"custom:{claim_name.lower()}"

            # Check if the custom attribute is mapped
            assert expected_custom_attr in attribute_mapping, (
                f"Custom attribute {expected_custom_attr} not found in attribute mapping"
            )

            # Verify it maps to the correct IdP claim
            mapped_claim = attribute_mapping[expected_custom_attr]
            assert mapped_claim == claim_name, (
                f"Expected {expected_custom_attr} to map to {claim_name}, "
                f"but got {mapped_claim}"
            )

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
