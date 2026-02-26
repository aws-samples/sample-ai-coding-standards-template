---
inclusion: fileMatch
fileMatchPattern: "**/*.js*"
fileMatchPattern: "**/*.ts*"
fileMatchPattern: "**/*.md*"
---

# User Interface Development Standards

## Design Principles

- Implement fluid typography scale that adapts seamlessly across device sizes
- Ensure touch targets meet minimum size requirements (44x44px) with adequate spacing
- Create responsive design that maintains visual appeal across all screen sizes
- Design mobile-first, enhance for larger screens

## Technology Stack

- React 18+ with concurrent features
- TypeScript 5+ in strict mode
- Vite for build tooling
- React Query (TanStack Query) for server state
- Tailwind CSS for styling
- Playwright for e2e tests (via MCP)
- PWA capabilities for offline support

### Code Style

- Use ESLint configuration strictly - no overrides without team approval
- Maximum function length: 75 lines (exceptions for complex forms/data transformations)
- Maximum file length: 300 lines (refactor into smaller modules if exceeded)
- Prefer named exports over default exports
- Use meaningful names (allowed abbreviations: `id`, `url`, `api`, `ui`, `db`)

## Accessibility Standards

- Prioritize WCAG 2.1 AA standards as core requirement
- Maintain contrast ratios: 4.5:1 for text, 3:1 for UI components
- All interactive elements must be keyboard accessible
- Provide ARIA labels for screen readers
- Test with keyboard navigation and screen readers

## Observability & Error Handling

### Logging Standards

- **Keep logging simple**
- **Development only** - Logs should be disabled in production by default
- **Structured format** - Use consistent format
- **Context included** - Always include relevant context

### Debugging Best Practices

1. **Add logging to all critical operations**
2. **Log start, success, and error** - Complete visibility of operation lifecycle
3. **Include context**

## Architecture Principles

```bash
frontend/src/
├── components/     # UI components only
├── hooks/          # Business logic & state
├── modules/        # Feature modules with utils/
│   └── auth/
│       ├── utils/  # Module-specific utilities
│       ├── providers/
│       └── hooks/
├── services/       # External integrations
├── pages/          # Route-level components
├── types/          # TypeScript definitions
├── utils/          # Pure utility functions
└── config/         # Configuration files
```

### Service Layer Pattern

- All external API calls must go through service modules
- Services are singletons with clear interfaces
- Provider pattern for swappable implementations (see auth service)
- Never call APIs directly from components
- Define explicit types for all API responses
- Use discriminated unions for polymorphic responses
- Validate API responses at runtime (use Zod)

### Dependency Rules

- Components depend on hooks, not services directly
- Hooks depend on services
- Services depend on API clients
- Utils have no dependencies
- No circular dependencies allowed

### Component Guidelines

1. UI Components (`frontend/src/components/ui/`): Pure presentational, no business logic
2. Feature Components (`frontend/src/components/`): Business logic via hooks
3. Page Components (`frontend/src/pages/`): Route-level orchestration only

- Use composition over prop drilling (max 3 levels, then use Context)
- Prefer children prop over multiple conditional renders
- Keep components focused - single responsibility
- Wrap feature sections in error boundaries

### Props Guidelines

- Use TypeScript interfaces for all props
- Destructure props at function signature
- Provide default values for optional props
- Document complex props with JSDoc comments

### Hook Guidelines

- Custom hooks must start with `use`
- One hook per file
- Return objects, not arrays (except for simple cases)
- Handle loading and error states
- Clean up side effects

## TypeScript Guidelines

### Type Safety

- Strict mode enabled - no `any` types allowed
- Use `unknown` instead of `any` for truly unknown types
- Explicitly type all function parameters and return values
- Use type inference for variables when obvious
- Create shared types in `frontend/src/types/` directory

### Type Patterns

- Use `interface` for object shapes
- Use `type` for unions, intersections, and utilities
- Use enums sparingly (prefer union types)
- Use `Readonly<T>` for immutable data
- Use `Pick`, `Omit`, `Partial` for type transformations

## API & Data Fetching

### API Client Usage

- Use centralized `apiClient` from `services/api/`
- All endpoints defined in `services/api/endpoints/`
- Automatic token injection via apiClient
- Handle errors at service layer

## Security Best Practices

### Authentication

- Never store tokens in localStorage (use httpOnly cookies or secure storage)
- Check authentication state on route level
- Implement proper logout cleanup
- Handle token expiration gracefully

## Testing Strategy

### E2E Testing Best Practices (Playwright)

#### Test Data Management

- Generate unique test data:
- **DON'T** Share test data between tests:

## Testing Strategy (General)

### Integration Tests

- Test user flows (login, checkout, etc.)
- Test form submissions
- Test error scenarios
- Do not mock external services

### E2E Tests (Playwright via MCP)

- Test critical user journeys
- Test across browsers (Chrome, Firefox, Safari)
- Run before deployment
- Keep tests fast (< 5 min total)

## Documentation Standards

### Code Documentation

- Document complex algorithms with comments
- Use JSDoc for public APIs and hooks
- Explain WHY, not WHAT
- Update comments when code changes

### Component Documentation

- Document props with JSDoc
- Include usage examples for complex components
- Document variants and their use cases
- Note accessibility considerations

## State Management

### State Location Rules

1. Local state (useState): Component-specific UI state (toggles, form inputs)
2. Hook state: Reusable business logic shared across components
3. Context: Theme, auth, rarely-changing global state (max 2-3 contexts)
4. URL state: Shareable app state (search params, filters, pagination)
5. React Query: ALL server state (fetching, caching, mutations)

### When to Use Context vs Service State

- Context: User preferences, theme, auth status (< 5 updates/minute)
- Service state: Frequent updates, complex logic, external integrations

### React Query (TanStack Query)

- Use for ALL server state - no exceptions
- Configure defaults in `main.tsx`: staleTime, cacheTime, retry logic
- Query keys pattern: `['resource', id, ...filters]`
- Implement optimistic updates for mutations
- Use error boundaries for query errors

### State Anti-patterns

- Don't store derived state (use useMemo instead)
- Don't duplicate server state in local state
- Don't use Context for frequently changing values (causes re-renders)
- Don't use state for constants (move to config files)

## Error Handling

### Error Boundaries

- Place at page level for full-page errors
- Place around feature sections for isolated failures
- Provide fallback UI with retry option
- Log errors to monitoring service

### Service Layer Errors

- Use try-catch in all service methods
- Return typed errors: `Result<T, Error>` pattern
- Map API errors to user-friendly messages
- Log errors with context (user action, timestamp, request details)

### User-Facing Errors

- Show toast notifications for transient errors
- Show inline errors for form validation
- Show error boundaries for critical failures
- Always provide actionable next steps

## Performance Optimization

### Performance Budgets

- Initial bundle: < 200KB gzipped
- Largest Contentful Paint (LCP): < 2.5s
- First Input Delay (FID): < 100ms
- Cumulative Layout Shift (CLS): < 0.1

### React Performance

- Use React.memo() only for expensive components (profile first)
- Use useMemo() for calculations > 5ms
- Use useCallback() for callbacks passed to memoized children
- Implement code splitting with React.lazy() for routes and heavy components

### Image Optimization

- Use WebP with JPEG/PNG fallbacks
- Lazy load images below the fold
- Use responsive images with srcset
- Compress images: < 100KB for hero images, < 50KB for thumbnails

### Bundle Optimization

- Analyze bundle monthly with webpack-bundle-analyzer
- Lazy load all routes
- Split vendor chunks (React, UI library, utilities)
- Tree-shake unused code
- Remove unused dependencies quarterly

### Loading Patterns

- Show skeleton loaders for content (not spinners)
- Implement optimistic UI for mutations
- Use Suspense for code-split components
- Consistent loading states: skeleton → content → error

## Progressive Web App (PWA) Standards

- Provide `apple-touch-icon` with multiple resolutions (no transparency)
- Add Apple splash screens for all device resolutions
- Set `"display": "standalone"` in `manifest.json` with `apple-mobile-web-app-status-bar-style` as `black-translucent`
- Persist local state (redux-persist, localStorage) to handle frequent iOS restarts
- Implement explicit navigation with back buttons (iOS has no system button in standalone)
- Implement robust cache strategy with service worker (monitor 50MB iOS limit)
- Define app shortcuts in `manifest.json`
- Test PWA added to home screen, not just in browser
- Optimize performance and accessibility per WCAG standards, even offline.

## Connected TV Coding Rules

### General Principles

- **10-foot UI design**: Always target large fonts (minimum 24px), high contrast, and limited on-screen options readable from 3–4 meters
- **Remote-only interaction**: All interactions must be possible using only a TV remote (D-pad arrows, OK/Enter, Back). Never rely on mouse hover, touch gestures, drag & drop, or precise cursor pointing
- **Lean-back experience**: Design for content consumption with minimal user actions and clear visual hierarchy

### Layout and Structure

- Prefer **grid-based or row-based layouts** (rows of cards, vertical lists, simple side menus) to simplify spatial navigation
- Maintain **sufficient spacing** between focusable elements to ensure predictable navigation behavior
- Place **primary actions early** in the focus order (top/left for LTR languages)
- Keep the number of focusable elements per screen **reasonable** (avoid "wall of buttons")
- Design screens as **clear states** with obvious entry/exit points, not arbitrary pages

### Focus Management

- There must always be **exactly one focused element** visible on screen
- Never leave focus "nowhere" and never show multiple elements as focused simultaneously
- The focused element must have a **strong visual indicator** (outline, color change, scale, glow) visible at TV distance
- Restore focus to the previous element when closing modals or dialogs

Every interactive component must support these states:

- **Default**: Normal unfocused appearance
- **Focused**: Clear visual indicator (border, glow, scale)
- **Pressed/Active**: Visual feedback when OK/Enter is pressed
- **Disabled**: Visually distinct and non-focusable

Do not rely on `:hover` CSS states; use `:focus` and `:active` states instead.

### Spatial Navigation

- Implement spatial navigation using a **dedicated abstraction** (e.g., react-tv-space-navigation) rather than ad-hoc keydown handlers on each component
- Model the UI as navigation **nodes** or **views** (lists, rows, menus) with explicit directional behavior

Ensure directional movement is predictable:

- **UP/DOWN**: Move between rows or items in a vertical list
- **LEFT/RIGHT**: Move between items in a row or between side menu and main content
- **ENTER/OK**: Activate the focused element
- **BACK**: Close current dialog/overlay or navigate to previous screen

#### Implementation Guidelines

- Wrap focusable components with a focus management component (e.g., `Focusable`, `SpatialNavigationNode`)
- Define explicit navigation relationships between elements
- When opening modals or dialogs, **trap focus** inside until closed

### Remote Input Handling

- **Centralize** remote event handling in one place (e.g., `RemoteInputProvider` component)
- Map platform key codes to an internal enum: `UP`, `DOWN`, `LEFT`, `RIGHT`, `ENTER`, `BACK`
- **Do not attach** raw `keydown` listeners in individual components
- Components should react to **abstract navigation events** or focus changes only
- The BACK button must always do something intuitive: close overlay or navigate back

### Component Development Rules

#### Interactive Components Must

- Be **focusable** via a focus wrapper component
- Have **clear visual differentiation** for all states (default, focused, pressed, disabled)
- Be large enough for comfortable selection (minimum touch target equivalent)
- Respond immediately to ENTER/OK button press

#### Forms and Input

- **Avoid long or multi-step forms**
- Prefer simple choices: lists, toggles, sliders
- Consider companion experiences (QR codes to complete tasks on mobile) for complex input
- Validate input immediately and provide clear error states

### Navigation Flow

- Keep navigation flows **shallow and linear** where possible
- Avoid deep navigation stacks (more than 3–4 levels)
- Provide breadcrumbs or visual indicators of current location
- Ensure users always understand "where they are" and "what happens if they press BACK"

## UX Design Principles Reference

### Design System

- Foundation: Material Design 3 Expressive
- Navigation: Material Design 3 patterns (bottom nav mobile, side nav desktop)
- NEVER use arbitrary colors - only design tokens
- Color tokens: `--primary`, `--secondary`, `--accent`, `--surface`, `--error`
- Spacing scale: 4px base (0.5rem, 1rem, 1.5rem, 2rem, 3rem, 4rem)
- Typography scale: 12px, 14px, 16px, 20px, 24px, 32px, 48px
- Create variants in components, not one-off styles

### Tailwind Guidelines

- Use Tailwind classes for 95% of styling
- Extract repeated class combinations to component variants
- Use `@apply` sparingly and only for component classes
- Mobile-first responsive design (default = mobile)
- Use design system spacing scale

### Component Variants

- Use `class-variance-authority` (CVA) for variant management
- Define all variants in component file
- Keep variant logic in one place
- Document available variants

### Dark Mode

- All components must support dark mode - no exceptions
- Use `prefers-color-scheme` media query
- Store user preference in localStorage
- Test both themes before committing
- Use CSS custom properties that adapt automatically

### Jakob Nielsen - 10 Usability Heuristics

1. Visibility of System Status: Keep users informed with progress bars, loading indicators, and status notifications
2. Match Between System and Real World: Use familiar language and real-world conventions, not internal jargon
3. User Control and Freedom: Provide undo/redo and cancel buttons for easy error recovery
4. Consistency and Standards: Follow platform conventions—same words and actions mean the same thing
5. Error Prevention: Prevent problems through constraints, confirmations, and good defaults
6. Recognition Rather than Recall: Make elements and options visible—don't make users remember information
7. Flexibility and Efficiency: Provide shortcuts for experts (keyboard shortcuts, gestures, personalization)
8. Aesthetic and Minimalist Design: Focus on essentials—remove irrelevant or rarely needed information
9. Help Users Recover from Errors: Use plain language, indicate the problem, suggest solutions
10. Help and Documentation: Provide searchable, task-focused help in context when needed

### Ben Shneiderman - 8 Golden Rules

1. Strive for Consistency: Uniform icons, colors, menu hierarchies, and user flows
2. Enable Universal Usability: Design for diverse users with shortcuts, accessibility, and customization
3. Offer Informative Feedback: Every action generates appropriate feedback (success messages, progress bars)
4. Design Dialogs to Yield Closure: Clear beginning, middle, end with completion messages
5. Prevent Errors: Input constraints, real-time validation, disable invalid options
6. Permit Easy Reversal: Undo/redo, cancel buttons, action history
7. Support Internal Locus of Control: Users initiate actions, not unexpected automatic behaviors
8. Reduce Short-Term Memory Load: Recognition over recall (dropdowns, icons, pre-filled forms)

### Don Norman - 7 Fundamental Principles

1. Discoverability: Make possible actions easily discoverable and visible
2. Feedback: Immediate information about action results
3. Conceptual Model: Coherent mental representation matching user expectations
4. Affordances: Properties suggesting how objects can be used
5. Signifiers: Perceptible cues showing where and how to act (labels, icons, indicators)
6. Mapping: Logical correspondence between controls and effects
7. Constraints: Physical, semantic, cultural, and logical limits guiding appropriate actions

### Luke Wroblewski - Mobile First Principles

1. Prioritize Essential Content: Mobile constraints force focus on what's truly indispensable
2. Progressive Enhancement: Start with universal content, enrich for capable devices
3. Performance Optimization: Prioritize loading speed for slower mobile connections
4. Touch-First Design: Design for touch interactions before mouse and keyboard
5. Mobile Context Awareness: Users on the move with shorter sessions and specific goals
6. Innovation Through Constraints: Mobile limitations drive creative solutions
7. Leverage Mobile Capabilities: Use GPS, compass, accelerometer, multi-touch

### Dieter Rams – 10 Principles of Good Design

1. Good design is innovative: Uses new technologies and possibilities to create solutions that serve progress.
2. Good design makes a product useful: Focuses on usefulness, eliminating anything that detracts from its function or value.
3. Good design is aesthetic: Well-executed aesthetics are integral to usefulness and user well-being.
4. Good design makes a product understandable: Clarifies product structure, making its use self-explanatory.
5. Good design is unobtrusive: Neutral and restrained, leaving room for self-expression and not dominating the product's presence.
6. Good design is honest: Avoids making a product seem more innovative, powerful, or valuable than it truly is.
7. Good design is long-lasting: Steers clear of trends so the product remains relevant for many years.
8. Good design is thorough down to the last detail: Shows care and respect for the user, with nothing left to chance.
9. Good design is environmentally friendly: Conserves resources, minimizes pollution throughout the entire lifecycle.
10. Good design is as little design as possible: Focuses on the essentials, avoiding unnecessary elements—"Less, but better."

## Lessons Learned from Production Issues

### Observability is Critical

**Problem**: Without logs, debugging takes hours of blind iteration.

**Solution**: Add simple logging to all critical operations (auth, API calls, state changes).

**Impact**: Debugging time reduced from 2+ hours to minutes.

### Error Messages Matter

**Problem**: Generic error messages ("An error occurred") don't help users or developers.

**Solution**: Map technical errors to user-friendly messages, log technical details for developers.

**Impact**: Better UX and faster debugging.

### Test Data Isolation

**Problem**: Shared test data causes flaky tests and conflicts.

**Solution**: Generate unique test data for each test run.

**Impact**: Tests become reliable and can run in parallel.

### Form Validation Edge Cases

**Problem**: Multi-step forms can have validation issues when switching steps.

**Solution**: Only validate the current step, disable validation for hidden fields.

**Impact**: Forms work correctly in all scenarios.

### Admin API vs UI Testing

**Problem**: Mixing Admin API operations with UI form submission causes invalid state.

**Solution**: After using Admin API, bypass UI submission and go directly to next step.

**Impact**: Tests pass reliably without workarounds.

## Quick Reference Checklist

### Before finishing UI Code

- [ ] Added logging to critical operations (auth, API calls)
- [ ] Centralized error handling (no duplicate error parsing)
- [ ] Form validation works for all steps
- [ ] Loading states disable buttons
- [ ] Error messages are user-friendly
- [ ] Success feedback is clear (toast/redirect)
- [ ] Accessibility: keyboard navigation works
- [ ] Accessibility: ARIA labels present
- [ ] Mobile responsive (test on small screen)
- [ ] Dark mode supported

### Before finishing E2E Tests

- [ ] Test data is unique (no shared emails/usernames)
- [ ] Admin API usage doesn't conflict with UI
- [ ] Email marked as verified for password reset tests
- [ ] Selectors use simple patterns (`.first()` added)
- [ ] Waits are condition-based (not arbitrary timeouts)
- [ ] Debug logs captured if test is complex
- [ ] Test cleans up resources (delete test users)
- [ ] Test is idempotent (can run multiple times)

### Debugging Checklist

- [ ] Check browser console for errors
- [ ] Check network tab for failed requests
- [ ] Check application logs (if logging implemented)
- [ ] Create debug test to capture console logs
- [ ] Verify form validation state
- [ ] Verify button disabled/enabled state
- [ ] Check if error is from backend or frontend
- [ ] Verify test data setup (email verified, etc.)
