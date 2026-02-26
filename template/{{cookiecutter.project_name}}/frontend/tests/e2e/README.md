# E2E Testing Strategy

## Overview

This project uses **integration E2E testing** with Playwright to test complete user flows with real AWS services.

## Testing Approach

All tests are **integration tests** that:

- ✅ Use real application pages (`/`, `/dashboard`)
- ✅ Connect to real AWS services (Cognito, Lambda, DynamoDB)
- ✅ Test complete user workflows
- ✅ Validate data persistence
- ✅ Test authentication and authorization

**No mocks, no test pages, just real integration testing.**

## Why Integration Testing Only?

### Benefits

- Tests real user experience
- Validates complete AWS integration
- Catches infrastructure issues early
- Tests data persistence in DynamoDB
- Validates session management with Cognito
- No artificial test scenarios

### Trade-offs

- Slower execution (~4 minutes)
- Requires AWS deployment
- Requires test data cleanup

## Test Files

| File | Purpose | AWS Services | Duration |
|------|---------|--------------|----------|
| `auth.spec.ts` | Authentication flows | Cognito | ~3m |
| `status.spec.ts` | Status updates | Lambda, DynamoDB | ~1m |

## Test Structure

### Authentication Tests (`auth.spec.ts`)

```bash
Authentication - Native Mode
├── Sign Up Flow
│   └── Complete signup with Cognito verification
├── Sign In Flow
│   ├── Login with valid credentials
│   ├── Fail with invalid credentials
│   └── Fail with non-existent user
├── Password Reset Flow
│   └── Complete password reset via Cognito
├── Logout and Session Management
│   └── Logout and clear Cognito session
├── Token Persistence
│   ├── Persist across page reload
│   └── Persist in new browser tab
└── Automatic Token Refresh
    └── Maintain session during extended use
```

### Status Update Tests (`status.spec.ts`)

```bash
Status Updates - Integration with AWS
├── End-to-End Status Updates
│   ├── Update to Active and persist in DynamoDB
│   ├── Update to Inactive and persist in DynamoDB
│   └── Update to Pending and persist in DynamoDB
├── Multiple Status Updates
│   └── Handle consecutive updates
├── Cross-Session Persistence
│   ├── Persist across logout/login
│   └── Persist in new browser tab
├── API Error Handling
│   ├── Handle API errors gracefully
│   └── Handle network timeout
└── Authentication Integration
    ├── Include auth token in requests
    └── Handle expired token
```

## Running Tests

```bash
# Run all E2E tests
npm run test:e2e

# Run specific test file
npm run test:e2e -- auth.spec.ts
npm run test:e2e -- status.spec.ts

# Run in headed mode (see browser)
npm run test:e2e -- --headed

# Run in debug mode
npm run test:e2e -- --debug

# Run with specific browser
npm run test:e2e -- --project=chromium
```

## Prerequisites

### AWS Infrastructure

Tests require deployed AWS infrastructure:

- Cognito User Pool
- API Gateway
- Lambda Functions
- DynamoDB Tables

### Environment Variables

```bash
# Required for tests
VITE_USER_POOL_ID=us-east-1_xxxxx
VITE_USER_POOL_CLIENT_ID=xxxxx
VITE_API_URL=https://xxxxx.execute-api.us-east-1.amazonaws.com/prod/
```
