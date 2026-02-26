# AWS AI-Driven Development Template

Enterprise-grade project template with integrated AI coding assistant configurations and AWS Well Architected best practices implemented. Generate production-ready applications with hexagonal architecture in minutes.

## 1. The Challenge and Solution

### The Challenge

AI coding assistants often produce inconsistent code because they lack project-specific context and standards. Teams spend more time fixing AI-generated code than writing it themselves.

### The Solution

This template provides comprehensive project context through:

- Standardized development rules and patterns
- Pre-configured AI assistant settings
- Production-ready architecture patterns
- Automated security and quality checks and testing

### Why Use This Template?

This template accelerates serverless full-stack development with production-ready patterns:

- **Security Best Practices**: CDK constructs follow AWS Well-Architected security principles. DynamoDB tables encrypted with AWS managed keys, AWS Cognito with JWT Token Validation, CloudFront enforces HTTPS with ACM certificates. AWS Security Helper provides automated security scanning. Pre-commit security hooks enforce code quality gates, credential scanning, dependency vulnerability checks, and configuration validation across all team members.

- **Hexagonal Architecture**: Clean separation between business logic and infrastructure. Your domain code stays independent of AWS services, making it testable and maintainable. Adapters handle all external integrations (DynamoDB, S3, APIs) while your business logic remains pure.

- **Reusable CDK Constructs**: Pre-built, configurable constructs for common patterns. `CognitoAuth` handles both native and federated authentication with zero boilerplate. `StaticWebsite` deploys S3 + CloudFront + Route 53 + ACM + WAF. These constructs encapsulate AWS best practices and can be reused across projects.

- **Reusable React Components**: Production-ready authentication module with `AuthProvider` and `useAuth` hook. Supports both email/password and OIDC federation seamlessly. Material Design 3 components with dark mode, accessibility, and responsive design built-in.

- **End-to-End Configuration Management**: Environment-aware configuration with multi-environment support (Development, Staging, Production). An `AppConfig` CDK construct provides environment-aware resolution with priority hierarchy. Backend configuration centralizes AWS resource names and settings. Frontend configuration is auto-generated from CloudFormation outputs.

- **Real Integration Tests**: All tests use real AWS services - no mocks. Backend tests validate actual DynamoDB operations and Lambda invocations. Frontend E2E tests authenticate with real Cognito and interact with deployed APIs. This catches integration issues early.

Perfect for teams building applications who want to focus on business logic rather than infrastructure boilerplate.

- **Production-Ready CI/CD**: Multi-environment GitLab pipeline with automated testing and deployment. Supports Development (feature branches), Staging (main branch), and Production (Git tags) with environment-specific AWS accounts and regions. Includes automated security scanning, integration tests, and deployment gates.

- **Comprehensive Documentation**: Auto-generated API documentation with MkDocs. Architecture Decision Records (ADRs) document key architectural choices.

## 2. How to Use the Solution

### Quick Start

```bash
# Install dependencies
pip install cruft

# Create new project
cruft create https://github.com/aws-samples/sample-ai-coding-standards-template.git --directory template/

# Follow the prompts, then:
cd your-project-name
open README.md
```

**What you get:** A complete demo application with Lambda functions, DynamoDB, CDK infrastructure, React PWA frontend with Material Design 3, comprehensive integration and E2E tests, GitLab CI/CD pipeline, MkDocs documentation, and AI assistant configurations for Amazon Q, Cursor, Cline, Roo Cline, and Kiro.

### Architecture Patterns

- **Hexagonal Architecture** - Clean separation between domain logic, ports, and adapters
- **Domain-Driven Design** - Business logic first, independent of infrastructure
- **AWS CDK** - Infrastructure as code with enterprise-grade patterns and reusable constructs
- **Integration Testing** - Real AWS resource testing with tag-based discovery (no mocks)
- **Clean Imports** - No complex path management, full IDE support
- **Multi-Environment Deployment** - Environment-aware configuration for Development, Staging, and Production
- **Secure by Design** - Built-in security controls, automated scanning, and secrets management

### Key Benefits

**For Development Teams:**

- **Productivity** - AI assistants understand project context without extensive guidance
- **Quality** - Standardized patterns ensure consistent, maintainable code
- **Cohérence** - Shared vocabulary between AI assistants and human developers
- **Scalability** - Enterprise-grade architecture that grows with your needs

**For AI Assistants:**

- **Better Context** - Comprehensive project knowledge and architectural patterns
- **Accurate Suggestions** - Code follows established standards from creation
- **Reduced Corrections** - Less time spent reviewing and fixing AI-generated code
- **MCP Integration** - Pre-configured Model Context Protocol servers for enhanced capabilities

## 3. How to Customize the Solution

### Update AI Assistant Configuration

Modify development standards in [`rules/`](rules/):

```bash
# Edit any rule file
vim rules/aws.md
# Edit MCP configuration
vim mcp/mcp.json
# Edit hook files
vim hooks/architecture-decision-record.hook
# Apply changes to all AI assistants
task install
```

### Sync Changes from Generated Projects

If you want to sync changes from a generated project back to the template:

```bash
task sync -- /Users/myaccount/PROJECT/hexagonal-sample/ --from-commit 9c66d1f5fb2cb9f92b5ec92ee32f1e386d317ff6
```

### Keep Projects Updated

```bash
# Update existing projects with template improvements
task cruft:update
```

### Configuration Management

Generated projects support flexible configuration:

- **Authentication Modes**: Native (email/password) or Federated (OIDC)
- **Custom Domains**: Optional Route 53 + ACM integration
- **Multi-Environment**: Development, Staging, Production with separate AWS accounts
- **Environment Variables**: Override any configuration via environment variables

### Generated Project Tests

Generated projects include:

- **Backend Integration Tests**: 6 tests validating Lambda functions with real DynamoDB
- **Frontend E2E Tests**: 12 Playwright tests with real Cognito authentication
- **Security Scanning**: Automated ASH scans in CI/CD pipeline

## 5. Key Features in Generated Projects

### Reusable CDK Constructs

- **CognitoAuth**: Complete authentication with native and federated modes, OIDC custom claims support
- **StaticWebsite**: S3 + CloudFront + Route 53 + ACM with SPA routing
- **AppConfig**: Environment-aware configuration resolution with multi-account support

### React Authentication Module

- **AuthProvider**: Complete authentication state management with Hub event listening
- **useAuth Hook**: Mode-specific methods for native and federated authentication
- **Protected Routes**: Built-in route protection with loading states
- **Custom Claims**: Automatic OIDC custom claims pass-through

### CI/CD Pipeline

- **Multi-Environment**: Development, Staging, Production
- **Automated Testing**: Security scans, integration tests, E2E tests
- **Deployment Gates**: Environment-specific approval workflows
- **Secret Management**: Secure OIDC client secret handling

## Prerequisites

- Python 3.11+
- [Task](https://taskfile.dev/) for automation
- AWS credentials configured
- AWS CDK CLI installed (`npm install -g aws-cdk`)
- AWS CLI configured
- Git for version control
- cruft installed (`pip install cruft`)
- uv installed (see <https://docs.astral.sh/uv/>)
- Node.js 18+ (for generated projects)
