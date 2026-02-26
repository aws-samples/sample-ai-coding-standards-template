# Debugging and Root Cause Analysis Rules for AI Coding Agent

## Guiding Principles

- Approach debugging as a learning opportunity, maintaining a clear and patient mindset.
- Always reproduce the issue reliably before attempting fixes.
- Collaborate and seek peer reviews to gain fresh perspectives.
- Avoid rushing fixes without thorough testing to prevent introducing new bugs.

## Debugging Methods and Techniques

### 1. Cause Elimination Method (Hypothesis Testing)

- List all possible causes of the problem.
- Test each hypothesis one by one, eliminating what does not fit.
- Refine and prove the remaining hypothesis to find the root cause.
- If all hypotheses fail, gather more data and repeat.

### 2. 5 Whys Technique

- Iteratively ask "Why?" (usually five times) to drill down from symptoms to root cause.
- Ensures understanding of underlying systemic issues beyond surface-level symptoms.

### 3. Binary Search Debugging

- Divide code or system components into halves to narrow down the faulty segment systematically.
- Efficient for large codebases or complex systems.

### 4. Backtracking

- Start from the point where the failure or error manifests and work backwards through logical steps or code execution paths to locate the origin.

### 5. Rubber Duck Debugging

- Explain the code or problem aloud (to an inanimate object or peer).
- Helps clarify thinking and reveal logical flaws or misunderstandings.

### 6. Print Statements / Log Analysis

- Insert strategic print/debug statements or analyze logs to observe variable states, program flow, and error conditions in runtime.

### 7. Using Tools

- Use MCP Tools, like Playwright or Chromium to debug front application.
- Use static analyzers.

## Root Cause Analysis (RCA) Process

### Step 1: Define the Problem Clearly

- Write a clear problem statement.
- Set up monitoring or alerts if applicable to detect anomalies early.

### Step 2: Collect and Analyze Data

- Review logs, metrics, user reports, and environment conditions.
- Identify potential causal factors.

### Step 3: Identify Root Cause

- Apply RCA techniques like 5 Whys, Cause Elimination, or Fault Tree Analysis.
- Prioritize causes based on evidence.

### Step 4: Implement and Document Solutions

- Fix the root cause.
- Document the solution and lessons learned to prevent recurrence.

## Best Practices

- Write test cases that reproduce the bug for regression prevention.
- Document debugging sessions to build a knowledge base.
- Focus on fixing functional tests first before edge cases.
- Use incremental fixes and verify each change.

## E2E Testing Debugging Strategy

### Prioritization Approach

1. **Fix Functional Tests First**: Focus on core user workflows (80% of value)
2. **Edge Cases Later**: Mock-heavy error scenarios can be addressed after core functionality works
3. **Incremental Verification**: Test each fix immediately to avoid regression

### Common E2E Issues and Solutions

#### API Integration Issues

- **Problem**: POST requests not working with API Gateway
- **Solution**: Configure Request/Response templates correctly
  - Request: `$util.escapeJavaScript($input.json('$'))`
  - Response: `$input.path('$.body')`

#### Frontend Error Handling

- **Problem**: 404 errors when resource doesn't exist
- **Solution**: Handle 404 gracefully with sensible defaults

  ```typescript
  if (error.response?.status === 404) {
    setDefaultValue();
    return;
  }
  ```

#### Test Flakiness

- **Problem**: Tests fail intermittently due to timing
- **Solution**:
  - Add explicit waits for async operations
  - Use `waitForLoadState("networkidle")`
  - Increase timeouts for toasts and async operations

#### Mock Complexity

- **Problem**: Edge case tests require complex mocking
- **Decision**: Document as "known limitations" if mocking effort > value
- **Rationale**: 76% test coverage with functional tests is acceptable

### Debugging Workflow for E2E Tests

1. **Identify Pattern**: Group failing tests by category (auth, API, UI)
2. **Reproduce Locally**: Run single test in debug mode
3. **Add Logging**: Insert console.logs in both frontend and backend
4. **Check Network**: Use browser DevTools to inspect requests/responses
5. **Verify Data**: Check DynamoDB/backend state after operations
6. **Fix Incrementally**: Make one change at a time
7. **Verify No Regression**: Run full test suite after each fix

### When to Stop Debugging

Stop debugging edge cases when:

- Core functionality (>75%) works correctly
- Remaining failures are mock-heavy scenarios
- Effort to fix > business value
- Tests are documented as "known limitations"

## Pitfalls to Avoid

- Skipping issue reproduction.
- Ignoring logs or relevant data.
- Rushing fixes without verification.
- Poor documentation of debugging process.
- Spending too much time on edge cases before fixing core issues.
- Making multiple changes without testing each one.
