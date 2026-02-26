# Architecture Standards

## Design Principles

- Follow fundamental principles: separation of concerns, single responsibility, DRY, KISS, SOLID
- Prioritize simplicity over complexity for maintainable designs
- Implement Clean Architecture with clearly separated layers
- Structure codebase to minimize dependencies and maximize testability
- Use modular design with loose coupling and high cohesion
- Perform continuous architectural refactoring to prevent technical debt
- Emphasize patterns, domain models, and integration points over detailed specifications

## Core Principles

- **Essential Architecture Only**: Focus on architectural decisions that matter, delegate implementation details to patterns
- **Framework Delegation**: Leverage AWS service defaults and built-in capabilities instead of custom implementations
- **Iterative Refinement**: Start simple and add complexity only when proven necessary
- **Clear Boundaries**: Maintain clean architectural boundaries with minimal implementation complexity

### Design Document Approach

- **Pattern Application**: List applied patterns with rationale, avoid pattern proliferation
- **Essential Information Only**: Remove detailed configuration explanations, cost-effectiveness discussions, and comprehensive error handling specifications that can be inferred from pattern application
- **Delegate Implementation Details**: Let established patterns handle specifics rather than documenting every configuration option
- **Focus on Business Value**: Emphasize what the architecture achieves rather than how every component works

### Code Implementation

- **Minimal Viable Implementation**: Implement the simplest solution that meets requirements
- **Framework Defaults**: Use AWS service defaults unless specific requirements demand customization
- **Progressive Enhancement**: Add features incrementally based on actual needs
- **Clean Architecture**: Maintain hexagonal architecture boundaries without over-abstraction

### Error Handling Strategy

- **Framework Delegation**: Use AWS Services default error handling and retry logic
- **Fail Fast**: Avoid complex error recovery logic unless proven necessary

### Testing Approach

- **Essential Tests**: Focus on core business logic and integration points
- **Happy Path Priority**: Ensure main workflows work correctly
- **Framework Trust**: Trust AWS services to handle their responsibilities

## Complexity Decision Framework

### When to Add Complexity

Only add architectural complexity when:

1. **Actual Problems Exist**: Current simple solution has measurable problems
2. **Business Value Clear**: Complexity provides clear, measurable business value
3. **Alternatives Exhausted**: Simpler solutions have been tried and proven inadequate
4. **Maintenance Acceptable**: Team can maintain the additional complexity long-term

### Complexity Budget

- **Track Complexity**: Maintain awareness of system complexity levels
- **Justify Additions**: Require clear justification for each complexity addition
- **Regular Review**: Periodically review if complexity is still needed
- **Simplification Opportunities**: Look for opportunities to remove unnecessary complexity

## Common Anti-Patterns to Avoid

### Over-Engineering

- **Premature Optimization**: Adding complexity for theoretical performance gains
- **Pattern Proliferation**: Applying multiple patterns without clear need
- **Custom Implementations**: Building custom solutions when framework capabilities exist
- **Comprehensive Upfront Design**: Detailed specifications that become outdated

### Under-Engineering

- **No Architecture**: Avoiding all patterns and structure
- **Framework Ignorance**: Not understanding framework capabilities and limitations
- **Technical Debt Accumulation**: Never refactoring simple solutions as they grow
- **Monitoring Neglect**: Not monitoring system health and performance

## Hexagonal Architecture

### Architecture Layers

**Domain Layer**: `src/shared/domain/`

- `models/` - Core business models and rules
- `services/` - Business logic orchestration

**Ports Layer**: `src/shared/ports/`

- Interfaces for external communication
- Define what the application needs without specifying how

**Adapters Layer**: `src/shared/adapters/`

- Secondary adapters for external systems
- Implement port interfaces with specific technologies

**Functions Layer**: `src/functions/`

- Primary adapters that handle incoming requests
- Lambda handlers, API endpoints, event handlers

### Key Principles

- Organize code using ports and adapters pattern (hexagonal architecture)
- Separate core business logic from external dependencies
- Define clear boundaries between domains using explicit interfaces
- Use dependency injection for all adapters to enable testability
- Ensure business logic has no dependencies on infrastructure code
- Design for technology independence and replaceability

### Shared Components Architecture

**Domain Models:**

- Business objects that contain only business rules
- No external SDK imports, no database queries, no API calls
- Can be tested without any external services running
- Example: User, Order, Payment models with validation logic

**Port Interfaces:**

- Define what your application needs without specifying how it gets it
- Example: `UserRepository` with methods like `save_user()`, `find_user_by_email()`
- Example: `PaymentProcessor` with `process_payment()` method
- Business logic uses these interfaces, not specific implementations

**Configuration Management:**

- Settings that change between environments (dev/staging/prod)
- Example: Database connection strings, API endpoints, feature flags
- Business logic doesn't know about deployment environment
- Configuration is injected, not hardcoded

**Validation Logic:**

- Business rules for what makes valid data
- Example: Email format validation, business rule that orders must have at least one item
- Can validate data regardless of input source
- Reusable across different adapters

**Event Models:**

- Business events that matter to your domain
- Example: `UserRegistered`, `OrderPlaced`, `PaymentProcessed` events
- Can be published to any event system (EventBridge, SQS, Kafka)
- Business logic creates these events, adapters decide where to send them

## Model-Driven Architecture

### Domain Models

**Reference Implementation**: `src/shared/domain/models/user_status.py`

- Start design with domain models before implementing services or handlers
- Use models as the foundation for all data structures
- Implement model validation at system boundaries
- Use Pydantic v2 with ConfigDict for validation
- Include business logic methods within models

### Service Interface Design

**Reference Implementation**: `src/shared/domain/services/user_status_service.py`

- Accept domain models directly as parameters
- Return domain models from service methods
- Ensure type safety through model validation
- Follow consistent object-oriented design principles
- Centralize model logic

### Pydantic Models

**Location**: `src/shared/domain/models/`

**Purpose:**

- **Data Validation**: Ensure incoming data meets business rules
- **Serialization**: Convert between JSON and Python objects
- **Type Safety**: Provide strong typing throughout the application
- **Documentation**: Auto-generate API schemas

**Integration Pattern:**

- Handlers receive raw JSON
- Convert to Pydantic models for validation
- Pass validated models to domain services
- Domain services use models for business logic
- Return Pydantic models serialized as JSON

### Domain Services

**Location**: `src/shared/domain/services/`

**Purpose:**

- **Business Logic**: Encapsulate complex business rules and workflows
- **Coordination**: Orchestrate operations across multiple domain models
- **Reusability**: Share business logic across multiple handlers
- **Testability**: Test business logic independently of infrastructure

**Examples:**

- `UserService` with methods like `create_user()`, `update_profile()`, `deactivate_account()`
- `OrderService` with methods like `process_order()`, `calculate_shipping()`, `apply_discounts()`
- `PaymentService` with methods like `validate_payment()`, `process_refund()`

### Service Layer Integration Principles

- **Single Responsibility**: Each service handles one domain area
- **Dependency Injection**: Use constructor injection for external clients
- **Configuration Management**: Centralized, environment-aware configuration
- **Error Handling**: Consistent error handling across all services

## Code Organization

**Reference Implementation**: Study the template structure for best practices

### Dependency Minimalism (DM)

- Justify every library addition
- Prefer standard library when possible
- Avoid dependency bloat

### File Structure

- Organize files logically (components, helpers, types)
- Apply DRY Principle to eliminate duplicate code
- Keep related code together

### Code Smell Detection (CSD)

- Functions under 30 lines
- Files under 300 lines
- Conditionals nested max 2 levels
- Classes with max 5 public methods

### Error Handling

- Apply Robust Error Handling (REH) for all edge cases
- Use domain-specific exceptions
- Provide clear error messages

## Configuration Management

**Reference Implementation**: `src/shared/config/config.py`

### Configuration Principles

- Centralized approach for configuration management
- Single source of truth for configuration values
- Flexible configuration through environment variables
- Consistent client initialization across services

### Configuration Best Practices

- **Environment-based Configuration**: Separate configs for dev/staging/prod
- **Secrets Management**: Store sensitive data securely
- **Configuration Caching**: Lazy loading and caching for performance
- **Type Safety**: Use Pydantic models for configuration validation
