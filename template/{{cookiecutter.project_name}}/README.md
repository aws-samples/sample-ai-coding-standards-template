# {{cookiecutter.project_name}}

Full-stack serverless application with AWS Cognito authentication, React frontend, and Python Lambda backend using hexagonal architecture.

## Why Use This Template?

Accelerate serverless development with production-ready patterns:

- **Hexagonal Architecture** - Clean separation between business logic and infrastructure
- **Reusable CDK Constructs** - `CognitoAuth` (native + federated) and `StaticWebsite` (S3 + CloudFront)
- **Reusable React Components** - Authentication module with `AuthProvider` and `useAuth` hook
- **End-to-End Configuration** - Automatic flow from CDK → CloudFormation -> Backend and Frontend
- **Real Integration Tests** - No mocks, tests with actual AWS services
- **Security by Design** - Built-in security controls and automated vulnerability scanning
- **Production-Ready CI/CD** - Multi-environment (Development, staging, production) GitLab pipeline with automated testing and deployment

## Security Features

This template implements security best practices from day one:

### 🛡️ CDK Constructs Security

- **Secure Defaults** - CDK constructs follow AWS Well-Architected security principles
- **Least Privilege IAM** - Minimal permissions for Lambda functions and services
- **Encryption at Rest** - DynamoDB tables encrypted with AWS managed keys
- **HTTPS Only** - CloudFront enforces HTTPS with security headers

### 🔍 AWS Security Helper Integration

- **Automated Security Scanning** - Pre-configured with AWS Automated Security Helper (ASH)
- **Multi-Tool Analysis** - Combines Bandit, Semgrep, Checkov, and TruffleHog
- **Infrastructure Security** - Scans CDK code for security misconfigurations
- **Secrets Detection** - Prevents accidental commit of credentials and API keys
- **Compliance Checks** - Validates against AWS security best practices

### ⚡ Pre-commit Security Hooks

- **Code Quality Gates** - Automated security checks before every commit
- **Credential Scanning** - Detects AWS credentials and private keys
- **Dependency Scanning** - Checks for known vulnerabilities in dependencies
- **Configuration Validation** - Ensures secure configuration patterns
- **Consistent Security** - Same security standards across all team members

### 🔐 Runtime Security

- **AWS Cognito** - Enterprise-grade authentication and authorization
- **JWT Token Validation** - Secure API access with proper token verification
- **CORS Configuration** - Properly configured cross-origin resource sharing
- **Input Validation** - Pydantic models validate all data at system boundaries

### 🔑 Secrets Management

- **Two-Phase Approach** - Infrastructure deployment separate from secret population
- **Zero Template Exposure** - Secrets never stored in CloudFormation templates
- **Secure CI/CD Integration** - Automated secret population from masked GitLab variables
- **KMS Encryption** - All secrets encrypted at rest with AWS KMS
- **Audit Trail** - CloudTrail logs secret access without exposing values
- **Flexible Provisioning** - Supports both automated (CI/CD) and manual secret population

See [ADR-0003](docs/adr/0003-secure-oidc-secret-management-cicd.md) for secure OIDC secret management architecture.

## Features

- 🔐 **AWS Cognito Authentication** - Secure user authentication and authorization
- ⚛️ **React Frontend** - Modern PWA with Material Design 3
- 🐍 **Python Lambda Backend** - Serverless API with hexagonal architecture
- 💾 **DynamoDB** - User status storage
- 🌐 **CloudFront + S3** - Global content delivery
- ✅ **Comprehensive Testing**
- 🛡️ **Security by Design** - Built-in security scanning and best practices

## Quick Start

### Prerequisites

- [Taskfile](https://taskfile.dev/)
- [uv](https://docs.astral.sh/uv/)
- AWS CLI configured
- Node.js 18+

### Setup & Deploy

```bash
# 1. Backend
task setup              # Python environment
task cdk:setup          # CDK dependencies
task cdk:build          # Build Lambda functions
task cdk:deploy         # Deploy backend to AWS

# 2. Frontend
task frontend:setup:local   # Install dependencies + Playwright browsers
task frontend:build         # Generate .env + build for production
task cdk:deploy             # Deploy frontend to AWS

# 3. Run Tests
task backend:test:all   # Backend integration tests
task frontend:test:e2e  # Frontend E2E tests
```

## Architecture

### Hexagonal Architecture (Ports & Adapters)

Clean separation of concerns with testability as a priority.

```text
┌─────────────────────────────────────────┐
│           Lambda Handler                │  ← Entry point
├─────────────────────────────────────────┤
│         Domain Services                 │  ← Business logic
├─────────────────────────────────────────┤
│    Ports (Interfaces)                   │  ← Contracts
├─────────────────────────────────────────┤
│    Adapters (DynamoDB, etc)             │  ← AWS integrations
└─────────────────────────────────────────┘
```

### Code Examples

**Model** (`src/shared/domain/models/user_status.py`):

```python
class UserStatus(BaseModel):
    model_config = ConfigDict(use_enum_values=True)
    user_id: str = Field(..., min_length=1)
    status: StatusType
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
```

**Port** (`src/shared/ports/user_status_port.py`):

```python
class UserStatusPort(ABC):
    @abstractmethod
    def save_status(self, user_status: UserStatus) -> None: pass
```

**Adapter** (`src/shared/adapters/user_status_storage.py`):

```python
class UserStatusStorageAdapter(UserStatusPort):
    def save_status(self, user_status: UserStatus) -> None:
        self.table.put_item(Item={...})
```

**Service** (`src/shared/domain/services/user_status_service.py`):

```python
class UserStatusService:
    def update_status(self, user_status: UserStatus) -> None:
        self.user_status_port.save_status(user_status)
```

## Project Structure

```text
{{cookiecutter.project_name}}/
├── src/
│   ├── shared/
│   │   ├── domain/
│   │   │   ├── models/          # Pydantic models
│   │   │   └── services/        # Business logic
│   │   ├── ports/               # Interfaces
│   │   ├── adapters/            # AWS implementations
│   │   └── config/              # Configuration
│   ├── functions/
│   │   └── update_status/       # Lambda handler
│   └── tests/integration/       # 6 integration tests
├── frontend/
│   ├── src/                     # React app
│   └── tests/e2e/               # 12 Playwright tests
├── infrastructure/
│   ├── stacks/
│   │   ├── user_status_stack.py # DynamoDB + Lambda
│   │   └── frontend_stack.py    # S3 + CloudFront
│   └── scripts/lambda_build.py  # Build automation
└── docs/                        # MkDocs documentation
```

### Configuration

The application supports two authentication modes (native email/password or federated OIDC) and optional custom domains.

For detailed configuration guides, see [DEVELOPMENT.md](DEVELOPMENT.md#configuration-management)

## CI/CD Pipeline

Production-ready GitLab CI/CD pipeline with multi-environment support:

### 🚀 Pipeline Features

- **Multi-Environment Deployment** - Automated deployment to Development, Staging, and Production
- **Environment-Specific Configuration** - Separate AWS accounts and regions per environment
  - **Development** (`development` branches)
  - **Staging** (`main` branch)
  - **Production** (Git tags)

## Development

For detailed development guides including CDK constructs, React components, and CI/CD pipeline usage, see [DEVELOPMENT.md](DEVELOPMENT.md).

### AI Assistant Integration

Pre-configured for Amazon Q, Cursor, Cline, Roo Cline, and Kiro AI with:

- Development rules
- MCP servers
- Project context

Configuration files in: `.amazonq/`, `.cursor/`, `.cline/`, `.roocode/`, `.kiro/`

## Documentation

Auto-generated API docs with MkDocs:

```bash
task docs:setup      # Install dependencies
task docs:build      # Build static site
task docs:serve      # Serve at http://127.0.0.1:8000
```

### Architecture Decision Records (ADRs)

Key architectural decisions are documented in `docs/adr/`:

- [ADR-0001: Environment-Aware CDK Configuration](docs/adr/0001-environment-aware-cdk-configuration.md) - Multi-environment deployment strategy with GitLab CI/CD integration
- [ADR-0002: ASH ignore_paths Workaround](docs/adr/0002-ash-ignore-paths-workaround.md) - Security scanning configuration workaround
- [ADR-0003: Secure OIDC Secret Management in CI/CD](docs/adr/0003-secure-oidc-secret-management-cicd.md) - Two-phase secret management architecture
- [ADR-0004: Chrome Native Messaging with Remote Debugging](docs/adr/0004-chrome-native-messaging-remote-debugging.md) - Browser automation setup for enterprise environments
- [ADR-0006: Cognito OIDC Custom Claims Retrieval](docs/adr/0006-cognito-oidc-custom-claims-retrieval.md) - Native attribute mapping strategy for OIDC claims

## Author

{{ cookiecutter.author_name }} <{{ cookiecutter.author_email }}>
