# AWS Best Practices

## CLI Configuration

Disable the pager feature in AWS CLI v2, using the `--no-cli-pager` option.

## Hexagonal Architecture for AWS Services

### AWS-Specific Implementation

Apply hexagonal architecture (see architecture.md) to AWS Lambda applications:

**Reference Implementation Files:**

- **Domain Layer**: `src/shared/domain/models/user_status.py`, `src/shared/domain/services/user_status_service.py`
- **Ports Layer**: `src/shared/ports/user_status_port.py`
- **Adapters Layer**: `src/shared/adapters/user_status_storage.py` (DynamoDB), `src/shared/adapters/user_status_storage.py`
- **Functions Layer**: `src/functions/update_status/handler.py` (Lambda handler)
- **Infrastructure Layer**: `infrastructure/stacks/user_auth_status_stack.py`, `infrastructure/lambda_factory.py`

### AWS-Specific Considerations

- **Configuration**: Use `src/shared/config/config.py` for environment-specific settings (table names, endpoints)

### Step Functions Integration

Apply hexagonal architecture to Step Functions workflows:

- **Orchestration Layer**: Step Functions coordinate business operations without containing business logic
- **Lambda Functions**: Each Lambda maintains hexagonal architecture with ports and adapters
- **Data Flow**: Use Pydantic models for all data flowing through workflows
- **Map-Reduce**: Parallel processing of collections using Step Functions Map state
- **Functional Cohesion**: Group Lambda functions by business capability

## AWS Resource Discovery for Testing

**Reference Implementation**: `src/tests/utils/resource_discovery.py`

Use tag-based resource discovery to dynamically identify AWS resources in tests:

- Tag all CDK resources consistently (see cdk.md)
- Query resources by tags in test fixtures
- Enable tests to work across different environments

## Security Best Practices

### Authentication and Authorization

- **Principle of Least Privilege**: Grant minimal necessary permissions

### Data Protection

- **Encryption at Rest**: Encrypt all sensitive data in DynamoDB and S3
- **Encryption in Transit**: Use TLS for all API communications
- **Secrets Management**: Store all secrets in AWS Secrets Manager
- **Data Sanitization**: Validate and sanitize all input data

## Lambda Import Management

**Reference Implementation**: `src/functions/update_status/handler.py`

Use clean imports without custom import logic:

```python
# Clean imports that work in all environments
from domain.services.update_status_service import UserStatusService
```

### Core Principles

- **Native Python Packaging**: Uses `setup.py` and `pyproject.toml` for clean imports
- **No Custom Import Logic**: No path manipulation or custom import managers
- **IDE Compatible**: Full autocomplete and static analysis support
- **Consistent Behavior**: Same imports work in local development, tests, and Lambda runtime

See cdk.md for build process and packaging configuration details.

## Serverless Development Standards

### Lambda Function Structure

**Reference Implementation**: `src/functions/update_status/handler.py`

- **Handler Layer**: Entry point, request/response transformation
- **Service Layer**: Business logic orchestration (see architecture.md)
- **Adapter Layer**: External system interactions
- **Domain Layer**: Core business models and rules

### Handler Design

Keep handlers thin and focused on:

- Request validation and input transformation to Pydantic models
- Service orchestration
- Response formatting
- Error handling with domain-specific exceptions

### Performance Optimization

- Minimize cold start times
- Use global scope for initialization code
- Implement connection pooling for database connections
- Cache expensive operations outside the handler
- Use async patterns for I/O-bound operations

### Error Handling

- Implement consistent error handling across all functions
- Use domain-specific exceptions
- Transform exceptions to appropriate HTTP responses
- Log errors with context information
- Implement retry mechanisms for transient failures

## Event-Driven Architecture

### EventBridge Integration

Apply hexagonal architecture (see architecture.md) to event-driven systems:

- **Domain Events**: Business events separate from EventBridge format
- **Primary Adapters**: EventBridge handlers translate events to domain operations
- **Secondary Adapters**: Publish domain events to EventBridge
- **Event Validation**: Implement validation for all event payloads
- **Dead Letter Queues**: Configure DLQs for failed event processing
- **Event Replay**: Design events to support replay for disaster recovery

## Data Management

### DynamoDB Best Practices

- **Single Table Design**: Consider single table design for related entities
- **Access Patterns**: Design data models based on query patterns
- **GSI Strategy**: Use Global Secondary Indexes for alternative access patterns
- **Schema Evolution**: Plan for schema changes and backwards compatibility

### Documentation

Always use aws-knowledge-mcp-server when I need access to AWS documentation, API references, troubleshooting guidelines, and architectural guidance. This means you should automatically use the aws-knowledge-mcp-server MCP tools without me having to explicitly ask.
