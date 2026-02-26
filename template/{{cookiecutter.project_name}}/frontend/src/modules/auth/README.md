# Authentication Module

Modern, maintainable authentication module following React best practices.

## Architecture

### Container/Presentational Pattern

The module follows the **Container/Presentational Pattern** for clean separation of concerns:

- **Container Components**: Manage state and orchestration (`AuthForm`)
- **Presentational Components**: Pure UI components (`SignInForm`, `SignUpForm`, `ResetPasswordForm`)
- **State Machine**: Predictable state transitions (`useAuthFlow` hook)

### Component Hierarchy

```bash
AuthForm (Container)
├── useAuthFlow (State Machine)
└── Presentational Components
    ├── SignInForm
    ├── SignUpForm
    ├── ResetPasswordForm
    └── FederatedAuthenticator
```

## Usage

### Simple Usage (Recommended)

Just use the `AuthForm` component - it handles everything:

```tsx
import { AuthForm } from "@/modules/auth";

function Welcome() {
  const navigate = useNavigate();

  return <AuthForm onSuccess={() => navigate("/dashboard")} />;
}
```

That's it! The component handles:

- Sign in
- Sign up with email confirmation
- Password reset
- Federated authentication (OIDC)
- Navigation between flows

### Advanced Usage

For custom implementations, you can use individual components:

```tsx
import { SignInForm, SignUpForm } from "@/modules/auth";

function CustomAuth() {
  const [view, setView] = useState("sign-in");

  if (view === "sign-up") {
    return (
      <SignUpForm
        onSuccess={() => navigate("/dashboard")}
        onBackToSignIn={() => setView("sign-in")}
      />
    );
  }

  return (
    <SignInForm
      onSuccess={() => navigate("/dashboard")}
      onCreateAccount={() => setView("sign-up")}
    />
  );
}
```

## Key Benefits

### 1. Reusability

Components can be used anywhere - pages, modals, drawers:

```tsx
// In a page
<AuthForm onSuccess={() => navigate("/dashboard")} />

// In a modal
<Modal>
  <AuthForm onSuccess={() => closeModal()} />
</Modal>
```

### 2. Testability

No router dependencies - easy to test:

```tsx
it("calls onSuccess after sign in", async () => {
  const onSuccess = jest.fn();
  render(<SignInForm onSuccess={onSuccess} />);

  // ... fill form and submit

  await waitFor(() => expect(onSuccess).toHaveBeenCalled());
});
```

### 3. Maintainability

- Single Responsibility: Each component does one thing
- Inversion of Control: Parent controls navigation
- State Machine: Predictable state transitions
- No prop drilling: Clean callback-based API

### 4. Extensibility

Easy to add new flows:

```tsx
// Add MFA flow
export function AuthForm() {
  const { currentView, navigateTo } = useAuthFlow();

  switch (currentView) {
    case "mfa":
      return <MFAForm onSuccess={onSuccess} />;
    // ... other cases
  }
}
```

## Hooks

### `useAuth` - Authentication Logic

Manages AWS Cognito/Amplify authentication:

```tsx
const {
  signIn,
  signUp,
  signOut,
  user,
  isAuthenticated,
  authMode
} = useAuth();
```

**Responsibilities:**

- AWS authentication operations
- User state management
- Auth mode detection (native vs federated)

### `useAuthFlow` - UI State Machine

Manages navigation between auth views:

```tsx
const {
  currentView,
  navigateTo,
  goBack,
  canGoBack
} = useAuthFlow();
```

**Responsibilities:**

- View state management (which form to show)
- Navigation between auth flows
- Navigation history

**Why separate?**

- **Single Responsibility**: Each hook has one clear purpose
- **Testability**: UI state can be tested without AWS
- **Reusability**: `useAuthFlow` works with any auth provider
- **Clarity**: Clear separation between business logic and UI state

## State Machine

The `useAuthFlow` hook manages view transitions:

```tsx
const { currentView, navigateTo, goBack, canGoBack } = useAuthFlow();

// Navigate to a view
navigateTo("sign-up");

// Go back to previous view
goBack();

// Check if can go back
if (canGoBack) {
  // Show back button
}
```

### Available Views

- `sign-in`: Sign in form
- `sign-up`: Sign up form with confirmation
- `reset-password`: Password reset flow
- `federated`: Federated authentication

## Component Props

### AuthForm

```tsx
interface AuthFormProps {
  /** Callback when authentication is successful */
  onSuccess?: () => void;
}
```

### SignInForm

```tsx
interface SignInFormProps {
  onSuccess?: () => void;
  onResetPassword?: () => void;
  onCreateAccount?: () => void;
}
```

### SignUpForm

```tsx
interface SignUpFormProps {
  onSuccess?: () => void;
  onBackToSignIn?: () => void;
}
```

### ResetPasswordForm

```tsx
interface ResetPasswordFormProps {
  onSuccess?: () => void;
  onBackToSignIn?: () => void;
}
```

## Design Principles

1. **Composition over Configuration**: Build complex UIs from simple components
2. **Controlled Components**: Parent controls state, children notify via callbacks
3. **Single Responsibility**: Each component has one clear purpose
4. **Inversion of Control**: Navigation logic lives in container, not presentational components
5. **Open/Closed Principle**: Easy to extend, no need to modify existing code

## Migration from Old Architecture

### Before (Multiple Pages)

```tsx
// App.tsx
<Routes>
  <Route path="/" element={<Welcome />} />
  <Route path="/sign-up" element={<CreateAccount />} />
  <Route path="/reset-password" element={<ResetPassword />} />
  <Route path="/dashboard" element={<Dashboard />} />
</Routes>

// Welcome.tsx
<SignInForm /> // Uses <Link to="/sign-up">

// CreateAccount.tsx
<SignUpForm /> // Uses <Link to="/">
```

### After (Single Component)

```tsx
// App.tsx
<Routes>
  <Route path="/" element={<Welcome />} />
  <Route path="/dashboard" element={<Dashboard />} />
</Routes>

// Welcome.tsx
<AuthForm onSuccess={() => navigate("/dashboard")} />
```

All auth flows are now handled within `AuthForm` - no separate routes needed!

## References

This architecture follows patterns used by modern React libraries:

- **React Hook Form**: Controlled components with callbacks
- **Radix UI**: Compound components with state management
- **TanStack Query**: Container/Presentational separation
- **XState**: State machine pattern for complex flows
