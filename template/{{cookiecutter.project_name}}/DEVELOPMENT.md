# Development Guide

This guide covers the reusable components and patterns in this template, including CDK constructs, React components, and configuration management.

## Table of Contents

- [Development Guide](#development-guide)
  - [Table of Contents](#table-of-contents)
  - [CDK Constructs](#cdk-constructs)
    - [CognitoAuth Construct](#cognitoauth-construct)
    - [StaticWebsite Construct](#staticwebsite-construct)
    - [AppConfig Construct](#appconfig-construct)
  - [React Components](#react-components)
    - [Authentication Module](#authentication-module)
      - [Module Structure](#module-structure)
      - [AuthProvider Component](#authprovider-component)
    - [Using the Auth Hook](#using-the-auth-hook)
      - [Basic Usage](#basic-usage)
      - [Native Mode Methods](#native-mode-methods)
      - [Federated Mode Methods](#federated-mode-methods)
      - [Accessing User Information](#accessing-user-information)
      - [Protected Routes](#protected-routes)
  - [Configuration Management](#configuration-management)
    - [Backend Configuration](#backend-configuration)
    - [Frontend Configuration](#frontend-configuration)
    - [CDK Configuration](#cdk-configuration)

## CDK Constructs

### CognitoAuth Construct

**Location**: `infrastructure/cdk_constructs/cognito_auth.py`

The `CognitoAuth` construct provides a complete authentication solution with support for both native (email/password) and federated (OIDC) authentication modes.

**Key Features**:

- User Pool with security best practices
- Support for native and federated authentication
- Identity Pool for AWS credentials
- IAM roles for authenticated users
- Hosted UI for federated mode
- Secure OIDC client secret management

**Usage Example**:

```python
from infrastructure.cdk_constructs.cognito_auth import (
    CognitoAuth,
    CognitoAuthConfig,
    AuthMode,
)

cognito_auth = CognitoAuth(
    self,
    "Auth",
    config=CognitoAuthConfig(
        auth_mode=AuthMode.NATIVE,  # or AuthMode.FEDERATED
    ),
)

# Grant permissions to authenticated users
table.grant_read_write_data(cognito_auth.authenticated_role)
```

**OIDC Custom Claims**: All custom claims from your OIDC provider are automatically passed through to the ID token. See [ADR-0006](docs/adr/0006-cognito-oidc-custom-claims-retrieval.md) for the architecture decision.

**OIDC Secret Management**: For secure OIDC client secret handling in CI/CD, see [ADR-0003](docs/adr/0003-secure-oidc-secret-management-cicd.md).

**OIDC Provider Configuration**: When using federated mode, you must configure your external OIDC provider with the Cognito callback URL. After deployment, get the Hosted UI domain from CloudFormation outputs and configure your OIDC provider with:

- **Redirect URI**: `https://<hosted-ui-domain>/oauth2/idpresponse`
- **Example**: `https://auth-757d3330616e.auth.eu-west-1.amazoncognito.com/oauth2/idpresponse`

You can find the Hosted UI domain in the CloudFormation stack outputs under `HostedUIDomain`.

### StaticWebsite Construct

**Location**: `infrastructure/cdk_constructs/static_website.py`

The `StaticWebsite` construct deploys a static website using S3 and CloudFront with optional custom domain support.

**Key Features**:

- S3 bucket with security best practices
- CloudFront distribution with Origin Access Identity
- Optional custom domain with ACM certificate
- Automatic SPA routing support (404/403 → index.html)
- HTTPS enforcement and security headers

**Usage Example**:

```python
website = StaticWebsite(
    self,
    "Website",
    config=StaticWebsiteConfig(
        source_path=Path("frontend/dist"),
        hosted_zone_name="example.com",
        record_name="app"  # Creates app.example.com
    )
)
```

### AppConfig Construct

**Location**: `infrastructure/cdk_constructs/app_config.py`

The `AppConfig` construct provides environment-aware configuration resolution for CDK stacks, enabling multi-environment deployments across different AWS accounts and regions.

**Quick Start**:

```python
from infrastructure.cdk_constructs.app_config import AppConfig

class MyStack(Stack):
    def __init__(self, scope, construct_id, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        config = AppConfig(self, "Config")
        hosted_zone = config.get("hosted-zone-name")
        auth_mode = config.get("cognito-auth-mode", "native")
```

**Configuration Priority** (highest to lowest):

1. Environment variables: `CDK_HOSTED_ZONE_NAME`
2. Account-region context: `hosted-zone-name:account=123:region=us-east-1`
3. Global context: `hosted-zone-name`
4. Default value in code

**Architecture Details**: See [ADR-0001: Environment-Aware CDK Configuration](docs/adr/0001-environment-aware-cdk-configuration.md) for:

- Configuration resolution strategy and hierarchy
- GitLab CI/CD integration patterns
- CDK context structure and examples
- Environment variable override mechanisms
- Multi-account deployment strategies

## React Components

### Authentication Module

**Location**: `frontend/src/modules/auth/`

The authentication module provides a complete authentication solution with support for both native and federated modes.

**Module Structure**:

```text
frontend/src/modules/auth/
├── providers/AuthProvider.tsx
├── hooks/useAuth.ts
├── utils/amplify-config.ts
├── types/auth-types.ts
└── errors/auth-errors.ts
```

#### Module Structure

```text
frontend/src/modules/auth/
├── providers/
│   ├── AuthProvider.tsx      # Main authentication provider
│   └── AuthErrorBoundary.tsx # Error boundary for auth errors
├── hooks/
│   └── useAuth.ts            # Authentication hook
├── utils/
│   ├── amplify-config.ts     # Amplify configuration
│   └── auth-logger.ts        # Authentication logging
├── types/
│   └── auth-types.ts         # TypeScript types
├── constants/
│   └── auth-constants.ts     # Authentication constants
├── errors/
│   └── auth-errors.ts        # Custom error classes
└── index.ts                  # Public exports
```

#### AuthProvider Component

The `AuthProvider` wraps your application and provides authentication state and methods.

**Features**:

- Automatic authentication state management
- Hub event listening for auth state changes
- Token refresh handling (automatic via Amplify)
- Mode-specific methods (native vs federated)
- Error boundary integration

**Usage**:

```tsx
import { AuthProvider } from "./modules/auth";

function App() {
  return (
    <AuthProvider>
      <YourApp />
    </AuthProvider>
  );
}
```

### Using the Auth Hook

The `useAuth` hook provides access to authentication state and methods.

#### Basic Usage

```tsx
import { useAuth } from "./modules/auth";

function MyComponent() {
  const { user, isAuthenticated, isLoading, signOut } = useAuth();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!isAuthenticated) {
    return <div>Please sign in</div>;
  }

  return (
    <div>
      <p>Welcome, {user.username}!</p>
      <button onClick={signOut}>Sign Out</button>
    </div>
  );
}
```

#### Native Mode Methods

```tsx
import { useAuth } from "./modules/auth";

function SignInForm() {
  const { signIn, signUp, resetPassword } = useAuth();

  const handleSignIn = async () => {
    try {
      await signIn("user@example.com", "password");
    } catch (error) {
      console.error("Sign in failed:", error);
    }
  };

  const handleSignUp = async () => {
    try {
      await signUp("user@example.com", "password");
      // User needs to confirm email
    } catch (error) {
      console.error("Sign up failed:", error);
    }
  };

  const handleResetPassword = async () => {
    try {
      await resetPassword("user@example.com");
      // User receives reset code via email
    } catch (error) {
      console.error("Reset password failed:", error);
    }
  };

  return (
    <div>
      <button onClick={handleSignIn}>Sign In</button>
      <button onClick={handleSignUp}>Sign Up</button>
      <button onClick={handleResetPassword}>Reset Password</button>
    </div>
  );
}
```

#### Federated Mode Methods

```tsx
import { useAuth } from "./modules/auth";

function SignInButton() {
  const { signInWithRedirect, authMode } = useAuth();

  if (authMode !== "federated") {
    return null;
  }

  const handleSignIn = async () => {
    try {
      await signInWithRedirect();
      // User is redirected to OIDC provider
    } catch (error) {
      console.error("Sign in failed:", error);
    }
  };

  return <button onClick={handleSignIn}>Sign In with SSO</button>;
}
```

#### Accessing User Information

```tsx
import { useAuth } from "./modules/auth";

function UserProfile() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div>
      <p>Username: {user.username}</p>
      <p>User ID: {user.userId}</p>

      {/* Access custom OIDC claims (federated mode) */}
      <p>Department: {user.department}</p>
      <p>Employee ID: {user.employee_id}</p>
    </div>
  );
}
```

#### Protected Routes

```tsx
import { useAuth } from "./modules/auth";
import { Navigate } from "react-router-dom";

function ProtectedRoute({ children }) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!isAuthenticated) {
    return <Navigate to="/signin" replace />;
  }

  return children;
}

// Usage
<Route
  path="/dashboard"
  element={
    <ProtectedRoute>
      <Dashboard />
    </ProtectedRoute>
  }
/>
```

## Configuration Management

### Backend Configuration

**Location**: `src/shared/config/config.py`

Centralized configuration for backend services.

**Usage in Services**:

```python
from shared.config.config import TAG_KEY, TAG_VALUE

# Use in boto3 clients
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])

# Tag resources
table.meta.client.tag_resource(
    ResourceArn=table.table_arn,
    Tags=[{"Key": TAG_KEY, "Value": TAG_VALUE}]
)
```

### Frontend Configuration

**Location**: `frontend/src/config/`

Frontend configuration is generated automatically from CloudFormation outputs.

**Build Process**:

1. Deploy CDK stack → CloudFormation outputs created
2. Run `task frontend:build` → Reads outputs and generates `.env`
3. Vite builds frontend with environment variables

**Generated `.env` Example**:

```env
VITE_AWS_REGION=us-east-1
VITE_USER_POOL_ID=us-east-1_xxxxx
VITE_USER_POOL_CLIENT_ID=xxxxx
VITE_IDENTITY_POOL_ID=us-east-1:xxxxx
VITE_AUTH_MODE=native
VITE_API_ENDPOINT=https://xxxxx.execute-api.us-east-1.amazonaws.com/prod
```

**Accessing in Code**:

```typescript
// Vite automatically exposes VITE_* variables
const apiEndpoint = import.meta.env.VITE_API_ENDPOINT;
const region = import.meta.env.VITE_AWS_REGION;
```

### CDK Configuration

For detailed CDK context configuration, environment-specific setup, and configuration flow, see [ADR-0001: Environment-Aware CDK Configuration](docs/adr/0001-environment-aware-cdk-configuration.md).
