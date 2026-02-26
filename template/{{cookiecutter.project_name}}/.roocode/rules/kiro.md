---
inclusion: fileMatch
fileMatchPattern: ".kiro/**/*.md"
---
# Specification Standards

## Guiding Principles

- Use Simplicity First (SF) principle - choose simplest viable solution
- Apply Readability Priority (RP) for human and AI understanding
- Maintain consistent naming conventions and terminology
- Align specifications with hexagonal architecture patterns

### Functional Specifications

- Detailed behavior
- Business logic requirements mapped to domain services

### Data Model Specifications

- Model definitions
- DB table design and access patterns
- Entity relationships and business constraints

### AWS Service Integration Specifications

- Step Functions workflow definitions defined in mermaid diagram
- Lambda function signature with hexagonal architecture
- Data flow specifications

## Documentation Format

- Include Mermaid diagrams for visual clarity
- Reference hexagonal architecture layers explicitly

### Design Phase Best Practices

**Design Structure:**

- Start with high-level architecture diagram showing all components (Services, Adapters, External Services)
- Include sequence diagrams to show workflow interactions
- Use correct technology implementations (verify with MCP servers when available)
- Remove full implementation details - focus on high-level design concepts
- Use domain models instead of primitive types in method signatures
- Do not add code, only signatures.

**Architecture Principles:**

- Follow hexagonal architecture with clear separation of concerns
- Design for dependency injection and testability

### Tasks Phase Best Practices

**Task Organization:**

- Include integration tests within each task, not as separate tasks
- Include deployment code within each task, not as separate tasks
- Deployment has to succeed if task is completed
- Integration tests have to succeed if task is completed
