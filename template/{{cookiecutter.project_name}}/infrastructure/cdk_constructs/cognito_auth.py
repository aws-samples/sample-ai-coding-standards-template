"""CognitoAuth construct for authentication with native and federated support."""

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

from aws_cdk import Duration, RemovalPolicy
from aws_cdk import aws_cognito as cognito
from aws_cdk import aws_iam as iam
from aws_cdk import aws_lambda as lambda_
from aws_cdk import Stack
from constructs import Construct

if TYPE_CHECKING:
    from infrastructure.cdk_constructs.app_config import AppConfig


class AuthMode(Enum):
    """Authentication mode for Cognito User Pool.

    Attributes:
        NATIVE: Direct authentication using Cognito User Pool with email/password
        FEDERATED: Authentication through external identity providers (OIDC)
    """

    NATIVE = "native"
    FEDERATED = "federated"


@dataclass
class TokenValidityConfig:
    """Configuration for token validity periods.

    Attributes:
        access_token_minutes: Access token validity in minutes (default: 10)
        id_token_minutes: ID token validity in minutes (default: 60)
        refresh_token_minutes: Refresh token validity in minutes (default: 600)
    """

    access_token_minutes: int = 10
    id_token_minutes: int = 60
    refresh_token_minutes: int = 600


@dataclass
class OIDCProviderConfig:
    """Configuration for OIDC identity provider.

    Attributes:
        provider_name: Name of the OIDC provider
        issuer_url: OIDC issuer URL
        client_id: OIDC client ID
        client_secret: OIDC client secret
        authorize_scopes: OAuth scopes to request from the OIDC provider.
                         Defaults to None (uses all OAUTH_SCOPES).
                         Some providers like Amazon Federate only accept ["openid"].

    Note:
        All OIDC claims are automatically passed through to the ID token.
        The frontend can access them directly via Auth.currentSession().getIdToken().payload
        No need to map custom claims to Cognito attributes.

    Security:
        The OIDC client secret is passed via CDK_OIDC_CLIENT_SECRET environment variable
        (set by CI/CD pipeline) and securely transmitted to Secrets Manager using
        CfnParameter with NoEcho=true. See ADR-0003 for details.
    """

    provider_name: str
    issuer_url: str
    client_id: str
    client_secret: str
    authorize_scopes: list[str] | None = None

    def validate(self) -> None:
        """Validate OIDC provider configuration.

        Raises:
            ValueError: If required fields are missing or invalid
        """
        if not self.issuer_url:
            raise ValueError("OIDC issuer URL is required for federated mode")

        if not self.issuer_url.startswith("https://"):
            raise ValueError(
                f"OIDC issuer URL must be a valid HTTPS URL: {self.issuer_url}"
            )

        if not self.client_id:
            raise ValueError("OIDC client ID is required for federated mode")

        if not self.provider_name:
            raise ValueError("OIDC provider name is required for federated mode")


@dataclass
class CognitoAuthConfig:
    """Configuration for CognitoAuth construct.

    Attributes:
        auth_mode: Authentication mode (native or federated)
        oidc_provider: OIDC provider configuration (required for federated mode)
        frontend_url: Frontend URL for callback/logout URLs (required for federated mode)
        custom_claims: List of custom claim names to retrieve from IdP (federated mode only)
    """

    auth_mode: AuthMode
    oidc_provider: OIDCProviderConfig | None = None
    frontend_url: str | None = None
    custom_claims: list[str] | None = None

    def __post_init__(self) -> None:
        """Validate configuration after initialization.

        Raises:
            ValueError: If validation fails
        """

        # Validate federated mode requirements
        if self.auth_mode == AuthMode.FEDERATED:
            if self.oidc_provider is None:
                raise ValueError(
                    "OIDC provider configuration is required for federated mode"
                )

            # Validate OIDC provider config
            self.oidc_provider.validate()

            # Validate callback URLs
            callback_urls = self.get_callback_urls()
            if not callback_urls:
                raise ValueError(
                    "At least one callback URL is required for federated mode"
                )

            # Validate each callback URL
            for url in callback_urls:
                if not self._is_valid_callback_url(url):
                    raise ValueError(
                        f"Callback URLs must be valid HTTPS URLs or localhost: {url}"
                    )

    def get_callback_urls(self) -> list[str]:
        """Generate callback URLs from frontend URL.

        Returns:
            List of callback URLs including localhost for development
            and frontend URL if provided
        """
        urls = ["http://localhost:3000/auth/callback"]

        if self.frontend_url:
            # Ensure frontend URL doesn't have trailing slash
            base_url = self.frontend_url.rstrip("/")
            urls.append(f"{base_url}/auth/callback")

        return urls

    def get_logout_urls(self) -> list[str]:
        """Generate logout URLs from frontend URL.

        Returns:
            List of logout URLs including localhost for development
            and frontend URL if provided
        """
        urls = ["http://localhost:3000/"]

        if self.frontend_url:
            # Ensure frontend URL has trailing slash
            base_url = self.frontend_url.rstrip("/")
            urls.append(f"{base_url}/")

        return urls

    def _is_valid_callback_url(self, url: str) -> bool:
        """Validate callback URL format.

        Args:
            url: URL to validate

        Returns:
            True if URL is valid (HTTPS or localhost), False otherwise
        """
        return url.startswith("https://") or url.startswith("http://localhost")


class CognitoAuth(Construct):
    """CDK construct for Cognito authentication with native and federated support.

    This construct creates all necessary Cognito resources based on the authentication mode:
    - User Pool with security settings
    - User Pool Client with appropriate auth flows
    - Identity Pool for AWS credentials
    - IAM roles for authenticated users
    - [Federated] Hosted UI domain
    - [Federated] OIDC identity provider
    """

    # OAuth scopes for federated authentication
    OAUTH_SCOPES = [
        cognito.OAuthScope.OPENID,
        cognito.OAuthScope.EMAIL,
        cognito.OAuthScope.PROFILE,
    ]

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        config: CognitoAuthConfig,
        app_config: "AppConfig | None" = None,
    ) -> None:
        """Initialize CognitoAuth construct.

        Args:
            scope: CDK scope
            construct_id: Construct identifier
            config: Authentication configuration
            app_config: Optional AppConfig instance for configuration resolution.
                       If not provided, creates a new instance.
        """
        super().__init__(scope, construct_id)

        self._config = config
        self._token_validity = TokenValidityConfig()
        self._hosted_ui_domain = None
        self._oidc_provider = None
        self._pre_token_function = None

        # Initialize or use provided AppConfig
        from cdk_constructs.app_config import AppConfig

        self._app_config = app_config or AppConfig(self, "Config")

        # Create Pre Token Generation Lambda for federated mode with custom claims
        # (before User Pool to avoid circular dependency)
        if self._config.auth_mode == AuthMode.FEDERATED and self._config.custom_claims:
            self._pre_token_function = self._create_pre_token_generation_lambda()

        # Create User Pool
        self._user_pool = self._create_user_pool()

        # Grant Cognito permission to invoke Pre Token Lambda
        if self._pre_token_function:
            self._pre_token_function.add_permission(
                "CognitoInvokePermission",
                principal=iam.ServicePrincipal("cognito-idp.amazonaws.com"),
                source_arn=self._user_pool.user_pool_arn,
            )

        # Create Hosted UI domain for federated mode
        if self._config.auth_mode == AuthMode.FEDERATED:
            self._hosted_ui_domain = self._create_hosted_ui_domain()

        # Create OIDC provider for federated mode
        if self._config.auth_mode == AuthMode.FEDERATED:
            self._oidc_provider = self._create_oidc_provider()

        # Create User Pool Client
        self._user_pool_client = self._create_user_pool_client()

        # Create Identity Pool
        self._identity_pool = self._create_identity_pool()

        # Create IAM roles
        self._authenticated_role = self._create_authenticated_role()

        # Attach roles to Identity Pool
        self._attach_identity_pool_roles()

    def _create_user_pool(self) -> cognito.UserPool:
        """Create Cognito User Pool with security best practices.

        Configuration:
        - Email sign-in and auto-verification
        - Standard password policy (min 8 chars, uppercase, lowercase, digits, symbols)
        - Email-only account recovery
        - Self-signup enabled
        - Custom attributes for OIDC claims (federated mode only)
        - RemovalPolicy.DESTROY for development

        Returns:
            Configured Cognito User Pool
        """
        # Create custom attributes for OIDC claims (federated mode only)
        custom_attributes = {}
        if self._config.auth_mode == AuthMode.FEDERATED and self._config.custom_claims:
            for claim_name in self._config.custom_claims:
                # Cognito custom attribute names must be lowercase
                attr_name = claim_name.lower()
                custom_attributes[attr_name] = cognito.StringAttribute(
                    mutable=True,
                    min_len=0,
                    max_len=2048,  # Max length for custom attributes
                )

        # Create User Pool without Lambda triggers
        user_pool = cognito.UserPool(
            self,
            "UserPool",
            # Sign-in configuration
            sign_in_aliases=cognito.SignInAliases(
                email=True,
                username=False,
            ),
            sign_in_case_sensitive=False,
            # Auto-verification
            auto_verify=cognito.AutoVerifiedAttrs(email=True),
            # Self-signup
            self_sign_up_enabled=True,
            # Password policy
            password_policy=cognito.PasswordPolicy(
                min_length=8,
                require_lowercase=True,
                require_uppercase=True,
                require_digits=True,
                require_symbols=True,
            ),
            # Account recovery
            account_recovery=cognito.AccountRecovery.EMAIL_ONLY,
            # Custom attributes for OIDC claims
            custom_attributes=custom_attributes if custom_attributes else None,
            # Removal policy
            removal_policy=RemovalPolicy.DESTROY,
        )

        # Add Pre Token Generation Lambda trigger with V2_0 version
        # V2_0 allows customization of both ID and Access tokens
        # and prevents duplicate claims (no "custom:" prefix in token)
        if self._pre_token_function:
            user_pool.add_trigger(
                cognito.UserPoolOperation.PRE_TOKEN_GENERATION_CONFIG,
                self._pre_token_function,
                cognito.LambdaVersion.V2_0,
            )

        return user_pool

    def _create_pre_token_generation_lambda(self) -> lambda_.Function:
        """Create Pre Token Generation Lambda V2_0 trigger (federated mode only).

        This Lambda is triggered before ID and Access token generation to:
        1. Extract custom attributes from Cognito user pool
        2. Remove 'custom:' prefix from attribute names
        3. Inject claims into both ID and Access tokens (V2_0)

        Configuration:
        - No additional IAM permissions needed (read-only)
        - V2_0 trigger version for ID and Access token support
        - CloudWatch log group with retention policy

        Returns:
            Lambda function for Pre Token Generation V2_0 trigger
        """
        # Inline Lambda code for Pre Token Generation V2_0
        PRE_TOKEN_CODE = (  # nosec B105
            """
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def handler(event, context):
    try:
        # Extract custom attributes from user attributes
        user_attributes = event['request']['userAttributes']
        claims_to_add = {}
        claims_to_suppress = []

        # Extract all custom attributes
        for key, value in user_attributes.items():
            if key.startswith('custom:'):
                # Remove 'custom:' prefix for cleaner claim names
                claim_name = key.replace('custom:', '')
                claims_to_add[claim_name] = value
                # Suppress the original claim with 'custom:' prefix
                claims_to_suppress.append(key)

        # Inject claims into both ID and Access tokens (V2_0)
        if claims_to_add:
            event['response']['claimsOverrideDetails'] = {
                'claimsToAddOrOverride': claims_to_add,
                'claimsToSuppress': claims_to_suppress
            }
            logger.info(f'Injected {len(claims_to_add)} claims, suppressed {len(claims_to_suppress)} original claims')

        return event

    except Exception as e:
        logger.error(f'Error in Pre Token Generation: {e}', exc_info=True)
        # Return event without custom claims - don't block authentication
        return event
"""
        )

        # Create IAM role with basic Lambda execution permissions
        role = iam.Role(
            self,
            "PreTokenGenerationRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                ),
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AWSXRayDaemonWriteAccess"
                ),
            ],
        )

        # Create Lambda function with inline code
        function = lambda_.Function(
            self,
            "PreTokenGenerationFunction",
            runtime=lambda_.Runtime.PYTHON_3_11,
            handler="index.handler",
            code=lambda_.Code.from_inline(PRE_TOKEN_CODE),
            memory_size=128,
            timeout=Duration.seconds(10),
            role=role,
            tracing=lambda_.Tracing.ACTIVE,
            description="Pre Token Generation V2_0 trigger for injecting custom claims into ID and Access tokens",
        )

        return function

    def _create_hosted_ui_domain(self) -> cognito.UserPoolDomain:
        """Create Cognito Hosted UI domain (federated mode only).

        Generates a unique domain prefix using a hash of the construct path to ensure:
        - Uniqueness across stacks and accounts
        - Deterministic generation (same stack = same domain)
        - Valid Cognito domain format (lowercase alphanumeric, max 63 chars)
        - Starts with a letter (required by Cognito)

        The domain will be: {prefix}.auth.{region}.amazoncognito.com

        Returns:
            Cognito User Pool Domain
        """
        from aws_cdk import Names, Stack
        import hashlib

        # Generate deterministic unique domain prefix
        # Include account ID to ensure uniqueness across AWS accounts
        unique_id = Names.unique_id(self._user_pool)
        account_id = Stack.of(self).account

        # Combine construct path and account ID for true uniqueness
        unique_string = f"{unique_id}-{account_id}"

        hash_suffix = hashlib.sha256(unique_string.encode()).hexdigest()[:12]

        # Cognito domain prefix requirements:
        # - 1-63 characters
        # - Lowercase letters, numbers, and hyphens only
        # - Must start with a lowercase letter
        domain_prefix = f"auth-{hash_suffix}".lower()

        return cognito.UserPoolDomain(
            self,
            "HostedUIDomain",
            user_pool=self._user_pool,
            cognito_domain=cognito.CognitoDomainOptions(
                domain_prefix=domain_prefix,
            ),
        )

    def _create_oidc_provider(self) -> cognito.UserPoolIdentityProviderOidc:
        """Create OIDC identity provider with attribute mapping (federated mode only).

        Configures OIDC provider with:
        - Issuer URL, client ID, and client secret from config
        - Standard attribute mapping for Cognito User Pool requirements
        - Custom attribute mapping for OIDC claims (if custom_claims configured)

        Standard attribute mappings (required by Cognito):
        - EMAIL → email
        - GIVEN_NAME → given_name
        - FAMILY_NAME → family_name
        - sub → username (preferred_username)

        Custom attribute mappings (if custom_claims configured):
        - Maps IdP claim names to User Pool custom attributes
        - Cognito automatically calls IdP's userinfo endpoint
        - Claims are stored in custom attributes with "custom:" prefix

        Workaround for CDK Bug:
        - CDK L2 AttributeMapping.custom does NOT add "custom:" prefix automatically
        - See: https://github.com/aws/aws-cdk/issues/26820
        - Solution: Manually add "custom:" prefix in the dictionary key

        Returns:
            Configured OIDC identity provider
        """
        if not self._config.oidc_provider:
            raise ValueError("OIDC provider configuration is required")

        # Build custom attribute mapping with "custom:" prefix
        # Workaround for CDK bug: https://github.com/aws/aws-cdk/issues/26820
        custom_mapping = {}
        if self._config.custom_claims:
            for claim_name in self._config.custom_claims:
                # Add "custom:" prefix manually (CDK bug workaround)
                attr_name = f"custom:{claim_name.lower()}"
                custom_mapping[attr_name] = cognito.ProviderAttribute.other(claim_name)

        # Standard attribute mapping for Cognito User Pool requirements
        attribute_mapping = cognito.AttributeMapping(
            email=cognito.ProviderAttribute.other("EMAIL"),
            given_name=cognito.ProviderAttribute.other("GIVEN_NAME"),
            family_name=cognito.ProviderAttribute.other("FAMILY_NAME"),
            preferred_username=cognito.ProviderAttribute.other("sub"),
            custom=custom_mapping if custom_mapping else None,
        )

        # Determine scopes for OIDC provider
        # Use custom scopes if provided, otherwise use all OAUTH_SCOPES
        # Note: Some providers like Amazon Federate only accept ["openid"]
        provider_scopes = (
            self._config.oidc_provider.authorize_scopes
            if self._config.oidc_provider.authorize_scopes is not None
            else [scope.scope_name for scope in self.OAUTH_SCOPES]
        )

        # Create OIDC provider with OAuth scopes and attribute mapping
        # Use placeholder secret that will be replaced after deployment
        # The actual secret is updated via populate_oidc_secret.py script
        provider = cognito.UserPoolIdentityProviderOidc(
            self,
            "OIDCProvider",
            user_pool=self._user_pool,
            name=self._config.oidc_provider.provider_name,
            client_id=self._config.oidc_provider.client_id,
            client_secret="<TO-REPLACE>",  # nosec B106 - Placeholder replaced post-deployment
            issuer_url=self._config.oidc_provider.issuer_url,
            scopes=provider_scopes,
            attribute_mapping=attribute_mapping,
        )

        # Ensure Hosted UI domain is created before OIDC provider
        if self._hosted_ui_domain:
            provider.node.add_dependency(self._hosted_ui_domain)

        return provider

    def _create_user_pool_client(self) -> cognito.UserPoolClient:
        """Create User Pool Client with appropriate auth flows.

        Native mode configuration:
        - USER_PASSWORD_AUTH flow for email/password authentication
        - USER_SRP_AUTH flow for Secure Remote Password protocol
        - REFRESH_TOKEN_AUTH flow for token refresh
        - Token validity from TokenValidityConfig
        - Token revocation enabled
        - Prevent user existence errors

        Federated mode configuration:
        - OAuth authorization code grant flow
        - Callback URLs from frontend URL + localhost
        - Logout URLs from frontend URL + localhost
        - Supported identity providers (OIDC)

        Returns:
            Configured User Pool Client
        """
        # Base configuration common to both modes
        client_props = {
            "user_pool": self._user_pool,
            "generate_secret": False,
            # Token validity configuration
            "access_token_validity": Duration.minutes(
                self._token_validity.access_token_minutes
            ),
            "id_token_validity": Duration.minutes(
                self._token_validity.id_token_minutes
            ),
            "refresh_token_validity": Duration.minutes(
                self._token_validity.refresh_token_minutes
            ),
            # Security settings
            "enable_token_revocation": True,
            "prevent_user_existence_errors": True,
        }

        # Mode-specific configuration
        if self._config.auth_mode == AuthMode.NATIVE:
            # Native mode: direct authentication flows
            client_props["auth_flows"] = cognito.AuthFlow(
                user_password=True,  # USER_PASSWORD_AUTH
                user_srp=True,  # USER_SRP_AUTH
                custom=False,
                admin_user_password=False,
            )
        else:
            # Federated mode: OAuth configuration
            client_props["o_auth"] = cognito.OAuthSettings(
                flows=cognito.OAuthFlows(
                    authorization_code_grant=True,
                ),
                scopes=self.OAUTH_SCOPES,
                callback_urls=self._config.get_callback_urls(),
                logout_urls=self._config.get_logout_urls(),
            )

            # Configure supported identity providers
            # Must wait for OIDC provider to be created
            if self._oidc_provider:
                client_props["supported_identity_providers"] = [
                    cognito.UserPoolClientIdentityProvider.custom(
                        self._config.oidc_provider.provider_name
                    )
                ]

        client = cognito.UserPoolClient(
            self,
            "UserPoolClient",
            **client_props,
        )

        # Ensure OIDC provider is created before UserPoolClient in federated mode
        if self._oidc_provider:
            client.node.add_dependency(self._oidc_provider)

        return client

    @property
    def user_pool(self) -> cognito.UserPool:
        """Get the Cognito User Pool.

        Returns:
            Cognito User Pool
        """
        return self._user_pool

    @property
    def user_pool_id(self) -> str:
        """Get the User Pool ID.

        Returns:
            User Pool ID
        """
        return self._user_pool.user_pool_id

    @property
    def user_pool_arn(self) -> str:
        """Get the User Pool ARN.

        Returns:
            User Pool ARN
        """
        return self._user_pool.user_pool_arn

    @property
    def auth_mode(self) -> AuthMode:
        """Get the authentication mode.

        Returns:
            Authentication mode
        """
        return self._config.auth_mode

    @property
    def user_pool_client(self) -> cognito.UserPoolClient:
        """Get the User Pool Client.

        Returns:
            User Pool Client
        """
        return self._user_pool_client

    @property
    def user_pool_client_id(self) -> str:
        """Get the User Pool Client ID.

        Returns:
            User Pool Client ID
        """
        return self._user_pool_client.user_pool_client_id

    def _create_identity_pool(self) -> cognito.CfnIdentityPool:
        """Create Cognito Identity Pool for AWS credentials.

        Allows frontend to:
        - Get temporary AWS credentials
        - Access AWS services directly (S3, DynamoDB, etc.)
        - Use IAM Authorizer with API Gateway

        Configuration:
        - User Pool as identity provider
        - Unauthenticated identities disabled

        Returns:
            Configured Cognito Identity Pool
        """
        return cognito.CfnIdentityPool(
            self,
            "IdentityPool",
            allow_unauthenticated_identities=False,
            cognito_identity_providers=[
                cognito.CfnIdentityPool.CognitoIdentityProviderProperty(
                    client_id=self._user_pool_client.user_pool_client_id,
                    provider_name=self._user_pool.user_pool_provider_name,
                )
            ],
        )

    def _create_authenticated_role(self) -> iam.Role:
        """Create IAM role for authenticated users.

        Defines permissions for authenticated users accessing AWS services.
        Can be extended to grant specific permissions (S3, DynamoDB, API Gateway, etc.)

        Configuration:
        - Trust policy for Cognito Identity Pool
        - Condition: authenticated users only

        Returns:
            IAM role for authenticated users
        """
        return iam.Role(
            self,
            "AuthenticatedRole",
            assumed_by=iam.FederatedPrincipal(
                "cognito-identity.amazonaws.com",
                conditions={
                    "StringEquals": {
                        "cognito-identity.amazonaws.com:aud": self._identity_pool.ref
                    },
                    "ForAnyValue:StringLike": {
                        "cognito-identity.amazonaws.com:amr": "authenticated"
                    },
                },
                assume_role_action="sts:AssumeRoleWithWebIdentity",
            ),
            description="IAM role for authenticated Cognito users",
        )

    def _attach_identity_pool_roles(self) -> None:
        """Attach IAM roles to Identity Pool.

        Links the authenticated role to the Identity Pool so that
        authenticated users receive the appropriate permissions.
        """
        cognito.CfnIdentityPoolRoleAttachment(
            self,
            "IdentityPoolRoleAttachment",
            identity_pool_id=self._identity_pool.ref,
            roles={
                "authenticated": self._authenticated_role.role_arn,
            },
        )

    @property
    def identity_pool(self) -> cognito.CfnIdentityPool:
        """Get the Identity Pool.

        Returns:
            Cognito Identity Pool
        """
        return self._identity_pool

    @property
    def identity_pool_id(self) -> str:
        """Get the Identity Pool ID.

        Returns:
            Identity Pool ID
        """
        return self._identity_pool.ref

    @property
    def authenticated_role(self) -> iam.Role:
        """Get the authenticated IAM role.

        Returns:
            IAM role for authenticated users
        """
        return self._authenticated_role

    @property
    def hosted_ui_domain(self) -> str | None:
        """Get the Cognito Hosted UI domain URL (federated mode only).

        Returns the full Hosted UI domain URL in the format:
        https://{prefix}.auth.{region}.amazoncognito.com

        Returns None for native mode.

        Returns:
            Hosted UI domain URL or None
        """
        if self._hosted_ui_domain is None:
            return None

        return self._hosted_ui_domain.base_url()

    @property
    def oauth_domain(self) -> str | None:
        """Get the OAuth domain without protocol (federated mode only).

        Returns the domain in the format expected by Amplify:
        {prefix}.auth.{region}.amazoncognito.com

        Returns None for native mode.

        Returns:
            OAuth domain without protocol or None
        """
        if self._hosted_ui_domain is None:
            return None

        base_url = self._hosted_ui_domain.base_url()
        return base_url.replace("https://", "").replace("http://", "")

    @property
    def oauth_scopes(self) -> list[str] | None:
        """Get OAuth scopes for User Pool Client (federated mode only).

        These are the scopes the User Pool Client requests.

        Returns:
            List of OAuth scope names as strings or None for native mode
        """
        if self._config.auth_mode == AuthMode.FEDERATED:
            return [scope.scope_name for scope in self.OAUTH_SCOPES]
        return None

    @property
    def oidc_provider_scopes(self) -> list[str] | None:
        """Get OAuth scopes for OIDC provider (federated mode only).

        These are the scopes sent to the OIDC provider during authorization.

        Returns:
            List of OIDC provider scope names or None for native mode
        """
        if self._config.auth_mode == AuthMode.FEDERATED and self._config.oidc_provider:
            # Return custom scopes if provided, otherwise use all OAuth scopes
            if self._config.oidc_provider.authorize_scopes is not None:
                return self._config.oidc_provider.authorize_scopes
            return [scope.scope_name for scope in self.OAUTH_SCOPES]
        return None

    @property
    def callback_urls(self) -> list[str] | None:
        """Get OAuth callback URLs (federated mode only).

        Returns:
            List of callback URLs or None for native mode
        """
        if self._config.auth_mode == AuthMode.FEDERATED:
            return self._config.get_callback_urls()
        return None

    @property
    def logout_urls(self) -> list[str] | None:
        """Get OAuth logout URLs (federated mode only).

        Returns:
            List of logout URLs or None for native mode
        """
        if self._config.auth_mode == AuthMode.FEDERATED:
            return self._config.get_logout_urls()
        return None

    @property
    def pre_token_generation_function(self) -> lambda_.Function | None:
        """Get the Pre Token Generation V2_0 Lambda function (federated mode only).

        Returns:
            Lambda function or None for native mode
        """
        return self._pre_token_function

    def create_outputs(self, scope: Construct) -> None:
        """Create CloudFormation outputs for Cognito resources.

        This method creates all necessary CloudFormation outputs for the frontend
        to configure authentication. It automatically includes OAuth-specific outputs
        when in federated mode.

        Args:
            scope: CDK scope (typically the Stack) where outputs will be created
        """
        from aws_cdk import CfnOutput

        # Core Cognito outputs (both modes)
        CfnOutput(scope, "UserPoolId", value=self.user_pool_id)
        CfnOutput(scope, "UserPoolClientId", value=self.user_pool_client_id)
        CfnOutput(scope, "IdentityPoolId", value=self.identity_pool_id)
        CfnOutput(scope, "AuthMode", value=self.auth_mode.value)
        CfnOutput(scope, "Region", value=Stack.of(self).region)

        # Federated mode outputs
        if self.auth_mode == AuthMode.FEDERATED:
            # Hosted UI domain (full URL)
            if self.hosted_ui_domain:
                CfnOutput(scope, "HostedUIDomain", value=self.hosted_ui_domain)

            # OAuth domain (without protocol, for Amplify)
            if self.oauth_domain:
                CfnOutput(scope, "OAuthDomain", value=self.oauth_domain)

            # OAuth scopes for User Pool Client
            if self.oauth_scopes:
                CfnOutput(scope, "OAuthScopes", value=",".join(self.oauth_scopes))

            # OIDC provider scopes (for frontend OAuth flow)
            # These are the scopes sent to the OIDC provider during authorization
            if self.oidc_provider_scopes:
                CfnOutput(
                    scope,
                    "OIDCProviderScopes",
                    value=",".join(self.oidc_provider_scopes),
                    description="OAuth scopes for OIDC provider authorization (use this in frontend)",
                )

            # OAuth callback URLs
            if self.callback_urls:
                CfnOutput(
                    scope, "OAuthCallbackUrls", value=",".join(self.callback_urls)
                )

            # OAuth logout URLs
            if self.logout_urls:
                CfnOutput(scope, "OAuthLogoutUrls", value=",".join(self.logout_urls))

            # OIDC provider name
            if self._config.oidc_provider:
                CfnOutput(
                    scope,
                    "OIDCProviderName",
                    value=self._config.oidc_provider.provider_name,
                    description="Name of the OIDC identity provider",
                )
