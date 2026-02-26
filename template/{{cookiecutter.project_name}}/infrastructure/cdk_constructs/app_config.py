"""AppConfig construct for environment-aware configuration resolution."""

import os
from typing import Any

from aws_cdk import Stack
from constructs import Construct


class AppConfig(Construct):
    """Generic environment-aware configuration resolver for CDK stacks.

    This construct provides hierarchical configuration resolution with the following priority:
    1. Environment variables (CDK_<KEY_UPPER_SNAKE_CASE>)
    2. Account-region specific context (key:account=<account>:region=<region>)
    3. Global context (<key>)
    4. Default value

    The construct automatically determines the account and region from the parent stack,
    enabling environment-specific configuration without explicit environment names.

    Example:
        Basic usage in a CDK stack:
        ```python
        class MyStack(Stack):
            def __init__(self, scope: Construct, construct_id: str, **kwargs):
                super().__init__(scope, construct_id, **kwargs)

                # Initialize AppConfig
                config = AppConfig(self, "Config")

                # Get configuration values
                hosted_zone = config.get("hosted-zone-name")
                auth_mode = config.get("cognito-auth-mode", "native")
        ```

        Configuration sources (in priority order):
        ```bash
        # 1. Environment variable (highest priority)
        export CDK_HOSTED_ZONE_NAME="dev.example.com"

        # 2. Account-region context in cdk.json
        {
          "context": {
            "hosted-zone-name:account=123456789012:region=us-east-1": "dev.example.com"
          }
        }

        # 3. Global context in cdk.json
        {
          "context": {
            "hosted-zone-name": "example.com"
          }
        }

        # 4. Default value in code
        config.get("hosted-zone-name", "default.example.com")
        ```

    Key Naming Convention:
        - Configuration keys use kebab-case (e.g., "hosted-zone-name")
        - Environment variables use UPPER_SNAKE_CASE with CDK_ prefix (e.g., "CDK_HOSTED_ZONE_NAME")
        - Context keys support account-region qualification (e.g., "key:account=123:region=us-east-1")

    Benefits:
        - Environment-specific configuration without explicit environment names
        - Override any configuration via environment variables (useful for CI/CD)
        - Sensible defaults with progressive specificity
        - Works with any configuration key without predefined schemas
        - Automatic account/region detection from deployment target
    """

    def __init__(self, scope: Construct, construct_id: str) -> None:
        """Initialize AppConfig construct.

        Args:
            scope: CDK scope (typically a Stack)
            construct_id: Unique identifier for this construct
        """
        super().__init__(scope, construct_id)

        # Get parent stack for account and region access
        self._stack = Stack.of(self)

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value with hierarchical resolution.

        Resolution order:
        1. Environment variable: CDK_<KEY_UPPER_SNAKE_CASE>
        2. Account-region context: <key>:account=<account>:region=<region>
        3. Global context: <key>
        4. Default value

        Args:
            key: Configuration key in kebab-case (e.g., "hosted-zone-name")
            default: Default value if not found in any source

        Returns:
            Configuration value from highest priority source, or default if not found

        Example:
            ```python
            # Get with default
            zone_name = config.get("hosted-zone-name", "example.com")

            # Get without default (returns None if not found)
            record_name = config.get("record-name")

            # Get with type conversion
            port = int(config.get("api-port", "8080"))
            ```
        """
        # 1. Check environment variable (highest priority)
        env_var_name = self._to_env_var_name(key)
        env_value = os.getenv(env_var_name)
        if env_value is not None:
            return env_value

        # 2. Check account-region specific context
        account_region_key = self._to_account_region_key(key)
        account_region_value = self._stack.node.try_get_context(account_region_key)
        if account_region_value is not None:
            return account_region_value

        # 3. Check global context
        global_value = self._stack.node.try_get_context(key)
        if global_value is not None:
            return global_value

        # 4. Return default value
        return default

    def _to_env_var_name(self, key: str) -> str:
        """Convert kebab-case key to environment variable name.

        Converts kebab-case configuration keys to UPPER_SNAKE_CASE format
        with CDK_ prefix for environment variable lookups.

        Args:
            key: Configuration key in kebab-case (e.g., "hosted-zone-name")

        Returns:
            Environment variable name in UPPER_SNAKE_CASE with CDK_ prefix
            (e.g., "CDK_HOSTED_ZONE_NAME")

        Example:
            ```python
            _to_env_var_name("hosted-zone-name")  # Returns "CDK_HOSTED_ZONE_NAME"
            _to_env_var_name("cognito-auth-mode")  # Returns "CDK_COGNITO_AUTH_MODE"
            _to_env_var_name("oidc-issuer-url")  # Returns "CDK_OIDC_ISSUER_URL"
            ```
        """
        # Replace hyphens with underscores and convert to uppercase
        snake_case = key.replace("-", "_").upper()
        return f"CDK_{snake_case}"

    def _to_account_region_key(self, key: str) -> str:
        """Construct account-region specific context key.

        Creates a context key that includes the AWS account ID and region
        from the parent stack, enabling environment-specific configuration
        without explicit environment names.

        Args:
            key: Configuration key in kebab-case (e.g., "hosted-zone-name")

        Returns:
            Context key with account and region qualification
            (e.g., "hosted-zone-name:account=123456789012:region=us-east-1")

        Example:
            ```python
            # If stack is deployed to account 123456789012 in us-east-1:
            _to_account_region_key("hosted-zone-name")
            # Returns "hosted-zone-name:account=123456789012:region=us-east-1"
            ```

        Note:
            Uses Stack.of(self) to access the parent stack's account and region,
            which are resolved during CDK synthesis based on the deployment target.
        """
        account = self._stack.account
        region = self._stack.region
        return f"{key}:account={account}:region={region}"
