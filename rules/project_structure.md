# Project Structure Standards

## Directory Organization

- Organize projects with clear separation of concerns
- Use consistent directory naming conventions across projects
- Maintain a flat structure where possible to avoid deep nesting
- Group related files by feature or domain rather than by file type

## Reference Implementation

Study the project structure for the canonical implementation of these standards.

## Standard Project Layout

**Reference Implementation**: The template provides this exact structure:

```text
project-root/
├── README.md
├── Taskfile.yml
├── pyproject.toml
├── src/
│   ├── shared/              # Shared code
│   │   ├── config/          # Configuration management
│   │   │   ├── config.py    # Project configuration (tags, etc.)
│   │   │   └── config_path.py  # Source-specific path configuration
│   │   ├── domain/          # Business logic and coordination
│   │   │   ├── models/      # Pydantic models (UserStatus, etc.)
│   │   │   └── services/    # Business services and coordination logic
│   │   ├── ports/           # Interfaces (UserStatusPort, etc.)
│   │   └── adapters/        # AWS integrations (DynamoDB, S3, SQS)
│   ├── functions/           # Lambda functions
│   │   └── update_status/
│   │       ├── handler.py   # Lambda entry point
│   │       └── requirements.txt
│   └── tests/               # Test code
│       ├── conftest.py      # Test fixtures and configuration
│       ├── integration/     # Integration tests with real AWS services
│       │   ├── adapters/    # Adapter integration tests
│       │   ├── functions/   # Function integration tests
│       │   ├── services/    # Service integration tests
│       │   └── test_*_model.py  # Model integration tests
│       ├── utils/           # Test utilities
│       └── payloads/        # Test data for Lambda functions
├── infrastructure/
│   ├── config_path.py       # Infrastructure-specific path configuration
│   ├── lambda_factory.py    # Lambda function factory
│   ├── scripts/             # Build and deployment scripts
│   │   └── lambda_build.py  # Lambda build script
│   ├── stacks/              # CDK stacks
│   │   └── update_status_stack.py
│   └── tests/               # Infrastructure tests
└── dist/                    # Build artifacts
    ├── layers/              # Packaged Lambda layers
    ├── shared/              # Packaged shared code
    └── functions/           # Packaged Lambda functions
```

## Component Organization

See architecture.md for detailed hexagonal architecture principles (Domain, Ports, Adapters, Functions layers).

### Key Directories

- **`src/shared/domain/`** - Business logic (models, services)
- **`src/shared/ports/`** - Interface definitions
- **`src/shared/adapters/`** - External system integrations
- **`src/functions/`** - Lambda handlers
- **`src/tests/`** - All test code
- **`infrastructure/`** - CDK stacks and build scripts

## Path Management

**Reference Implementation**: `src/shared/config/config_path.py` and `infrastructure/config_path.py`

### Key Principles

- Use existing `config_path.py` files for all path references
- Use `from_root` library to ensure paths are relative to project root
- Never use hardcoded paths or string concatenation for paths
- Always use `pathlib.Path` objects

### Path Files

- **`src/shared/config/config_path.py`** - Source paths (LAMBDA_ROOT, LAMBDA_SHARED, TESTS_ROOT, TEST_DATA)
- **`infrastructure/config_path.py`** - Infrastructure paths (CDK_STACKS, LAMBDA_DIST, LAMBDA_DIST_LAYERS)

See cdk.md for detailed path configuration and usage examples.
