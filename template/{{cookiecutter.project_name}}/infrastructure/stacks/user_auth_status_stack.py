"""
Consolidated stack with Cognito, DynamoDB, Lambda, and Frontend hosting.
"""

import json
from typing import Optional

import aws_cdk as cdk
from aws_cdk import aws_apigateway as apigw
from aws_cdk import aws_dynamodb as dynamodb
from aws_cdk import aws_lambda as lambda_
from cdk_constructs.app_config import AppConfig
from cdk_constructs.cognito_auth import (
    AuthMode,
    CognitoAuth,
    CognitoAuthConfig,
    OIDCProviderConfig,
)
from cdk_constructs.static_website import StaticWebsite, StaticWebsiteConfig
from config_path import PROJECT_ROOT
from constructs import Construct
from lambda_factory import LambdaConfig, LambdaFactory


class UserAuthStatusStack(cdk.Stack):
    """Consolidated stack for user authentication and status management."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Initialize AppConfig for environment-aware configuration
        self._config = AppConfig(self, "Config")

        # Create frontend hosting
        website = self._create_website()

        # Create authentication
        cognito_auth = self._create_cognito_auth(frontend_url=website.website_url)

        # Create backend resources
        user_status_table = self._create_user_status_table()
        update_status_function = self._create_update_status_lambda(user_status_table)
        get_status_function = self._create_get_status_lambda(user_status_table)

        # Create API Gateway
        api = self._create_api_gateway(
            cognito_auth, update_status_function, get_status_function
        )

        # Export stack outputs
        self._create_outputs(
            cognito_auth,
            user_status_table,
            update_status_function,
            get_status_function,
            api,
            website,
        )

    def _create_website(self) -> StaticWebsite:
        """Create static website with S3 + CloudFront + optional custom domain.

        Returns:
            StaticWebsite construct
        """
        return StaticWebsite(
            self,
            "Website",
            config=StaticWebsiteConfig(
                source_path=PROJECT_ROOT / "frontend" / "dist",
                hosted_zone_name=self._config.get("hosted-zone-name"),
                record_name=self._config.get("record-name"),
            ),
        )

    def _create_cognito_auth(self, frontend_url: str) -> CognitoAuth:
        """Create Cognito authentication construct.

        Args:
            frontend_url: Frontend URL for callback/logout URLs

        Returns:
            CognitoAuth construct
        """
        auth_config = self._build_cognito_config(frontend_url=frontend_url)
        return CognitoAuth(self, "CognitoAuth", config=auth_config)

    def _create_user_status_table(self) -> dynamodb.Table:
        """Create DynamoDB table for user status.

        Returns:
            DynamoDB Table
        """
        table = dynamodb.Table(
            self,
            "UserStatusTable",
            partition_key=dynamodb.Attribute(
                name="user_id",
                type=dynamodb.AttributeType.STRING,
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=cdk.RemovalPolicy.DESTROY,
        )

        # Add tag for resource discovery in tests
        cdk.Tags.of(table).add("ResourceId", "UserStatusTable")

        return table

    def _create_update_status_lambda(
        self, user_status_table: dynamodb.Table
    ) -> lambda_.Function:
        """Create Lambda function for updating user status.

        Args:
            user_status_table: DynamoDB table for user status

        Returns:
            Lambda function
        """
        factory = LambdaFactory(self)
        config = LambdaConfig(
            function_name="update_status",
            handler="handler.handler",
            environment={
                "USER_STATUS_TABLE_NAME": user_status_table.table_name,
            },
        )
        function = factory.create_function(config)
        user_status_table.grant_read_write_data(function)

        return function

    def _create_get_status_lambda(
        self, user_status_table: dynamodb.Table
    ) -> lambda_.Function:
        """Create Lambda function for getting user status.

        Args:
            user_status_table: DynamoDB table for user status

        Returns:
            Lambda function
        """
        factory = LambdaFactory(self)
        config = LambdaConfig(
            function_name="get_status",
            handler="handler.handler",
            environment={
                "USER_STATUS_TABLE_NAME": user_status_table.table_name,
            },
        )
        function = factory.create_function(config)
        user_status_table.grant_read_data(function)

        return function

    def _create_api_gateway(
        self,
        cognito_auth: CognitoAuth,
        update_status_function: lambda_.Function,
        get_status_function: lambda_.Function,
    ) -> apigw.RestApi:
        """Create API Gateway with Cognito authorization.

        Args:
            cognito_auth: CognitoAuth construct
            update_status_function: Lambda function for status updates
            get_status_function: Lambda function for getting status

        Returns:
            API Gateway RestApi
        """
        # Create API Gateway
        api = apigw.RestApi(
            self,
            "StatusApi",
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=["GET", "POST", "OPTIONS"],
                allow_headers=["Content-Type", "Authorization"],
            ),
        )

        # Create Cognito authorizer
        authorizer = apigw.CognitoUserPoolsAuthorizer(
            self,
            "CognitoAuthorizer",
            cognito_user_pools=[cognito_auth.user_pool],
        )

        # Create /status endpoint
        status_resource = api.root.add_resource("status")

        # Configure POST Lambda integration (non-proxy)
        # Lambda returns: {statusCode, body}
        # We extract just the body using $input.path('$.body')
        post_integration = apigw.LambdaIntegration(
            update_status_function,
            proxy=False,
            request_templates={
                "application/json": '{"body": "$util.escapeJavaScript($input.json(\'$\'))"}'
            },
            integration_responses=[
                apigw.IntegrationResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
                apigw.IntegrationResponse(
                    status_code="400",
                    selection_pattern="4\\d{2}",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
                apigw.IntegrationResponse(
                    status_code="500",
                    selection_pattern="5\\d{2}",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
            ],
        )

        # Configure GET Lambda integration (non-proxy)
        get_integration = apigw.LambdaIntegration(
            get_status_function,
            proxy=False,
            request_templates={
                "application/json": json.dumps(
                    {"queryStringParameters": {"user_id": "$input.params('user_id')"}}
                )
            },
            integration_responses=[
                apigw.IntegrationResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
                apigw.IntegrationResponse(
                    status_code="404",
                    selection_pattern="404",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
                apigw.IntegrationResponse(
                    status_code="400",
                    selection_pattern="4\\d{2}",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
                apigw.IntegrationResponse(
                    status_code="500",
                    selection_pattern="5\\d{2}",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": "'*'",
                    },
                    response_templates={"application/json": "$input.path('$.body')"},
                ),
            ],
        )

        # Add POST method with Cognito authorization
        status_resource.add_method(
            "POST",
            post_integration,
            authorizer=authorizer,
            authorization_type=apigw.AuthorizationType.COGNITO,
            method_responses=[
                apigw.MethodResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
                apigw.MethodResponse(
                    status_code="400",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
                apigw.MethodResponse(
                    status_code="500",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
            ],
        )

        # Add GET method with Cognito authorization
        status_resource.add_method(
            "GET",
            get_integration,
            authorizer=authorizer,
            authorization_type=apigw.AuthorizationType.COGNITO,
            method_responses=[
                apigw.MethodResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
                apigw.MethodResponse(
                    status_code="404",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
                apigw.MethodResponse(
                    status_code="400",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
                apigw.MethodResponse(
                    status_code="500",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    },
                ),
            ],
        )

        return api

    def _create_outputs(
        self,
        cognito_auth: CognitoAuth,
        user_status_table: dynamodb.Table,
        update_status_function: lambda_.Function,
        get_status_function: lambda_.Function,
        api: apigw.RestApi,
        website: StaticWebsite,
    ) -> None:
        """Create CloudFormation outputs.

        Args:
            cognito_auth: CognitoAuth construct
            user_status_table: DynamoDB table
            update_status_function: Lambda function for updates
            get_status_function: Lambda function for getting status
            api: API Gateway
            website: StaticWebsite construct
        """
        # Cognito outputs (delegated to construct)
        cognito_auth.create_outputs(self)

        # Backend outputs

        cdk.CfnOutput(self, "UserStatusTableName", value=user_status_table.table_name)
        cdk.CfnOutput(
            self, "UpdateStatusFunctionName", value=update_status_function.function_name
        )
        cdk.CfnOutput(
            self, "GetStatusFunctionName", value=get_status_function.function_name
        )
        # Remove trailing slash from API URL to avoid double slashes in paths
        cdk.CfnOutput(self, "ApiUrl", value=api.url.rstrip("/"))

        # Frontend outputs
        cdk.CfnOutput(self, "FrontendUrl", value=website.website_url)
        cdk.CfnOutput(self, "BucketName", value=website.bucket.bucket_name)
        cdk.CfnOutput(
            self, "CloudFrontDistributionId", value=website.distribution.distribution_id
        )

    def _get_cognito_auth_mode(self) -> AuthMode:
        """Get Cognito authentication mode with validation.

        Returns:
            AuthMode enum value (NATIVE or FEDERATED)

        Raises:
            ValueError: If auth mode is not 'native' or 'federated'
        """
        auth_mode_str = self._config.get("cognito-auth-mode", AuthMode.NATIVE.value)

        valid_modes = [AuthMode.NATIVE.value, AuthMode.FEDERATED.value]
        if auth_mode_str not in valid_modes:
            raise ValueError(
                f"Invalid cognito-auth-mode: {auth_mode_str}. "
                f"Must be one of: {', '.join(valid_modes)}"
            )

        return (
            AuthMode.NATIVE
            if auth_mode_str == AuthMode.NATIVE.value
            else AuthMode.FEDERATED
        )

    def _get_oidc_config(self) -> Optional[OIDCProviderConfig]:
        """Get OIDC provider configuration if federated mode is enabled.

        Returns:
            OIDCProviderConfig if all required OIDC settings are present, None otherwise

        Note:
            My OIDC provider only accepts 'openid' scope.
            Other OIDC providers may accept additional scopes like 'email' and 'profile'.
        """
        issuer_url = self._config.get("oidc-issuer-url")
        client_id = self._config.get("oidc-client-id")
        client_secret = self._config.get("oidc-client-secret", "")

        if not issuer_url or not client_id:
            return None

        authorize_scopes = ["openid"]

        return OIDCProviderConfig(
            provider_name="OIDC",
            issuer_url=issuer_url,
            client_id=client_id,
            client_secret=client_secret,
            authorize_scopes=authorize_scopes,
        )

    def _build_cognito_config(self, frontend_url: str) -> CognitoAuthConfig:
        """Build Cognito configuration from AppConfig.

        Reads authentication mode and OIDC provider configuration using typed helper methods
        and constructs a CognitoAuthConfig object.

        Args:
            frontend_url: Frontend URL from StaticWebsite construct

        Returns:
            CognitoAuthConfig with authentication settings
        """
        auth_mode = self._get_cognito_auth_mode()
        oidc_provider = (
            self._get_oidc_config() if auth_mode == AuthMode.FEDERATED else None
        )

        # Define custom claims to retrieve from IdP
        custom_claims = (
            [
                "COUNTRY",
                "MANAGER_INFO",
                "LOCATION",
                "JOB_TITLE",
                "DEPARTMENT_NAME",
                "CITY",
                "DISTINGUISHED_NAME",
            ]
            if auth_mode == AuthMode.FEDERATED
            else None
        )

        return CognitoAuthConfig(
            auth_mode=auth_mode,
            oidc_provider=oidc_provider,
            frontend_url=frontend_url,
            custom_claims=custom_claims,
        )
