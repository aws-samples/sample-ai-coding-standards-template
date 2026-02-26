# Testing Strategy

## Testing Approach

- Follow Test-Driven Thinking (TDT)
- Design all code to be easily testable from inception
- Implement comprehensive test coverage:
  - Integration Tests: Verify component interactions
  - End-to-End Tests: Validate complete user workflows
  - Property-Based Tests: Verify universal properties across input spaces
- Do not mock AWS Services in tests
- Use Property-Based Testing (PBT) for specification correctness

## Testing with Python

- Use pytest for integration and end-to-end tests
- Do not create unit tests, focus on integration tests with AWS Services
- Do not mock AWS services in tests
- **Reference Implementation**: See `src/tests/conftest.py` for fixtures implementation
- To add new integration tests, create a new file in the appropriate `src/tests/integration/` subdirectory with the naming convention `test_*.py`
- Use the fixtures to interact with AWS services
- Add assertions to verify the expected behavior

## Reference Implementation

**Test Structure**: `src/tests/`

- `conftest.py` - Shared fixtures (Lambda events, DynamoDB tables, resource discovery)
- `integration/` - Integration tests organized by component type
- `utils/` - Test utilities (lambda_utils.py, resource_discovery.py)
- `payloads/` - Test data

**Configuration**: `pyproject.toml` - Pytest settings and test path configuration

## Best Practices

1. **Clean Up Resources**: Tests clean up any resources they create
2. **Use Unique Names**: Avoid conflicts with unique resource names
3. **Wait for Async Operations**: Use appropriate wait times for AWS operations
4. **Use CloudFormation Outputs**: Get resource names/ARNs from stack outputs
5. **No Mocking**: Test against real AWS services

## Test Organization

**Reference Implementation**: See template `src/tests/integration/` structure

### Test Types by Component

- **Adapters** (`adapters/`) - Test AWS service integrations (DynamoDB, S3, etc.)
- **Functions** (`functions/`) - Test Lambda handlers and request/response processing
- **Services** (`services/`) - Test business logic and service coordination
- **Models** (`test_*_model.py`) - Test domain models, validation, and serialization

### Key Testing Patterns

- Use fixtures from `conftest.py` for AWS resources
- Use resource discovery to find deployed resources by tags
- Test against real AWS services (no mocking)
- Import path constants from `config_path.py` for test data access
