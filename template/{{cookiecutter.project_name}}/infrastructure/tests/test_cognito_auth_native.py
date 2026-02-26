"""Tests for CognitoAuth construct in native mode."""

import aws_cdk as cdk
import pytest
from aws_cdk.assertions import Template

from cdk_constructs.cognito_auth import AuthMode, CognitoAuth, CognitoAuthConfig


@pytest.fixture
def native_stack():
    """Create a test stack with CognitoAuth in native mode."""
    app = cdk.App()
    stack = cdk.Stack(app, "TestStack")

    config = CognitoAuthConfig(
        auth_mode=AuthMode.NATIVE,
    )

    cognito_auth = CognitoAuth(stack, "CognitoAuth", config=config)
    cognito_auth.create_outputs(stack)

    return stack


def test_native_mode_outputs_exist(native_stack):
    """Test that native mode creates the expected CloudFormation outputs."""
    template = Template.from_stack(native_stack)

    # Check that core outputs exist
    template.has_output("UserPoolId", {})
    template.has_output("UserPoolClientId", {})
    template.has_output("IdentityPoolId", {})
    template.has_output("AuthMode", {"Value": "native"})
    template.has_output("Region", {})


def test_native_mode_no_federated_outputs(native_stack):
    """Test that native mode does NOT create federated-specific outputs."""
    template = Template.from_stack(native_stack)

    # Get all outputs
    outputs = template.to_json().get("Outputs", {})

    # Verify federated outputs are NOT present
    assert "HostedUIDomain" not in outputs
    assert "OIDCProviderName" not in outputs
    assert "OIDCSecretName" not in outputs
    assert "OAuthDomain" not in outputs
    assert "OAuthScopes" not in outputs


def test_native_mode_user_pool_created(native_stack):
    """Test that User Pool is created with correct configuration."""
    template = Template.from_stack(native_stack)

    # Check User Pool exists
    template.resource_count_is("AWS::Cognito::UserPool", 1)

    # Check User Pool configuration
    template.has_resource_properties(
        "AWS::Cognito::UserPool",
        {
            "AutoVerifiedAttributes": ["email"],
            "UsernameAttributes": ["email"],
        },
    )


def test_native_mode_user_pool_client_auth_flows(native_stack):
    """Test that User Pool Client has correct auth flows for native mode."""
    template = Template.from_stack(native_stack)

    # Check User Pool Client exists
    template.resource_count_is("AWS::Cognito::UserPoolClient", 1)

    # Check auth flows for native mode
    template.has_resource_properties(
        "AWS::Cognito::UserPoolClient",
        {
            "ExplicitAuthFlows": cdk.assertions.Match.array_with(
                ["ALLOW_USER_PASSWORD_AUTH", "ALLOW_USER_SRP_AUTH"]
            ),
        },
    )


def test_native_mode_identity_pool_created(native_stack):
    """Test that Identity Pool is created."""
    template = Template.from_stack(native_stack)

    # Check Identity Pool exists
    template.resource_count_is("AWS::Cognito::IdentityPool", 1)

    # Check Identity Pool configuration
    template.has_resource_properties(
        "AWS::Cognito::IdentityPool",
        {"AllowUnauthenticatedIdentities": False},
    )
