---
inclusion: fileMatch
fileMatchPattern: "**/*.py"
fileMatchPattern: "**/*.md"
---

# AWS CDK Standards

## Resource Management

- Make all AWS resource changes through CDK code only
- Do not use AWS API directly to modify AWS services
- Do not name aws resource by yourself, let cdk generate those names. For example with DynamoDB or S3

## Deployment Process

- Deploy all changes using `cdk deploy` without approval
- All cdk commands are used through taskfile.dev
- Verify deployment success after each change
- Iterate and fix issues until deployment succeeds

## Infrastructure Configuration

### Path Management

**Reference Implementation**: `infrastructure/config_path.py`

Centralized path configuration for infrastructure:

- `PROJECT_ROOT` - Project root directory
- `INFRASTRUCTURE_ROOT` - Infrastructure directory
- `LAMBDA_DIST` - Distribution path for Lambda functions
- `LAMBDA_DIST_LAYERS` - Distribution path for Lambda layers
- `LAMBDA_SHARED` - Source path for shared code

### Stack Configuration

**Reference Implementation**: `infrastructure/config.py`

- `STACK_PREFIX` - Prefix for all CDK stacks
- `TAG_KEY` / `TAG_VALUE` - Tags for resource identification

## Lambda Factory Pattern

**Reference Implementation**: `infrastructure/lambda_factory.py`

Create Lambda functions with consistent configuration:

### LambdaConfig

```python
@dataclass
class LambdaConfig:
    function_name: str
    handler: str
    memory_size: int = 128
    timeout: cdk.Duration = cdk.Duration.seconds(30)
    runtime: lambda_.Runtime = lambda_.Runtime.PYTHON_3_12
    environment: dict[str, str] = field(default_factory=dict)
    layers: list[lambda_.ILayerVersion] = field(default_factory=list)
    tracing: lambda_.Tracing = lambda_.Tracing.ACTIVE
```

### Usage

```python
factory = LambdaFactory(self)
function = factory.create_function(LambdaConfig(
    function_name="my_function",
    handler="handler.lambda_handler",
    memory_size=256,
    environment={"TABLE_NAME": table.table_name}
))
```

### Features

- Automatic IAM role creation with basic execution permissions
- X-Ray tracing enabled by default
- Consistent tagging (Name, ResourceId, custom tags)
- Validation of function path existence

## Lambda Build Process

**Reference Implementation**: `infrastructure/scripts/lambda_build.py`

### Build Process

- Package functions individually with specific dependencies
- Create shared layers with common code
- Handle import resolution between local development and Lambda runtime
- Install dependencies using `uv pip install`

### Deployment Scenarios

Lambda functions work consistently across deployment scenarios:

1. **Local Development**: Uses `setup.py` with editable installs (`pip install -e .`)
2. **Lambda Inline Deployment**: Shared code copied directly to function root without `shared/` prefix
3. **Lambda Layer Deployment**: Shared code deployed as a layer with proper Python packaging

### Python Packaging Configuration

**Project Root Setup** (`setup.py`):

```python
setup(
    name="project-name",
    packages=find_namespace_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.11",
)
```

**PyProject Configuration** (`pyproject.toml`):

```toml
[tool.pytest.ini_options]
pythonpath = [
    "src/shared",  # For domain, adapters, models, etc.
    "src",         # For functions, tests
]

[tool.mypy]
mypy_path = [
    "src/shared",
    "src"
]
```

### Directory Structure

```text
dist/
├── functions/
│   └── function_name/
│       ├── handler.py
│       └── dependencies/
└── layers/
    └── shared/
        └── python/
            └── shared/
```

## Resource Tagging Strategy

**Reference Implementation**: `src/shared/config/config.py`

Use consistent tags for resource discovery:

```python
TAG_KEY = "Project"
TAG_VALUE = "project-name"
```

Apply tags to all CDK resources for:

- Cost allocation
- Resource discovery in tests
- Environment identification

## Library documentation

Always use awslabs.aws-iac-mcp-server when I need cdk code generation, setup or configuration steps, or
CDK API documentation. This means you should automatically use the awslabs.cdk-mcp-server MCP
tools to get cdk docs without me having to explicitly ask.
