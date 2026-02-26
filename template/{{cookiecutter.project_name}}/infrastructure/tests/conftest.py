"""Pytest configuration for infrastructure tests."""

import sys
from pathlib import Path

from hypothesis import strategies as st

# Add infrastructure root to Python path
infrastructure_root = Path(__file__).parent.parent
sys.path.insert(0, str(infrastructure_root))

# Test constants
TEST_REGION = "eu-west-1"
TEST_FRONTEND_URL = "https://example.com"
TEST_OIDC_PROVIDER_NAME = "TestOIDC"
TEST_OIDC_ISSUER_URL = "https://accounts.google.com"
TEST_OIDC_CLIENT_ID = "test-client-id-12345"
TEST_OIDC_CLIENT_SECRET = "test-secret"  # nosec B105  # pragma: allowlist secret

# Standard Cognito attributes that should not be used as custom claim names
STANDARD_COGNITO_ATTRS = {
    "sub",
    "email",
    "email_verified",
    "phone_number",
    "phone_number_verified",
    "name",
    "given_name",
    "family_name",
    "middle_name",
    "nickname",
    "preferred_username",
    "profile",
    "picture",
    "website",
    "gender",
    "birthdate",
    "zoneinfo",
    "locale",
    "updated_at",
    "address",
}

# Hypothesis strategy for generating valid Cognito custom claim names
# This is a module-level constant that can be imported and used in @given decorators
# Cognito custom attributes must be ASCII alphanumeric, start with a letter,
# and not conflict with standard Cognito attributes
claim_name_strategy = st.text(
    alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    min_size=1,
    max_size=20,
).filter(lambda x: x and x[0].isalpha() and x.lower() not in STANDARD_COGNITO_ATTRS)


def create_oidc_config():
    """Create a test OIDC provider configuration.

    This is a helper function (not a fixture) to be compatible with Hypothesis
    property-based tests that generate multiple test cases.

    Returns:
        OIDCProviderConfig: Test OIDC configuration
    """
    from cdk_constructs.cognito_auth import OIDCProviderConfig

    return OIDCProviderConfig(
        provider_name=TEST_OIDC_PROVIDER_NAME,
        issuer_url=TEST_OIDC_ISSUER_URL,
        client_id=TEST_OIDC_CLIENT_ID,
        client_secret=TEST_OIDC_CLIENT_SECRET,
    )


def create_cognito_auth_construct(stack, custom_claims):
    """Helper function to create CognitoAuth construct with custom claims.

    This is a pure function (not a fixture) to be compatible with Hypothesis
    property-based tests that need to create multiple constructs with different
    generated inputs.

    Args:
        stack: CDK Stack
        custom_claims: List of custom claim names (can be None or empty list)

    Returns:
        CognitoAuth: Configured CognitoAuth construct with outputs
    """
    from cdk_constructs.cognito_auth import AuthMode, CognitoAuth, CognitoAuthConfig

    oidc_config = create_oidc_config()
    config = CognitoAuthConfig(
        auth_mode=AuthMode.FEDERATED,
        oidc_provider=oidc_config,
        frontend_url=TEST_FRONTEND_URL,
        custom_claims=custom_claims if custom_claims else None,
    )
    cognito_auth = CognitoAuth(stack, "CognitoAuth", config=config)
    cognito_auth.create_outputs(stack)
    return cognito_auth
