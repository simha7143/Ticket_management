---
applyTo: 'ticket-frontend/src/**/*.tsx,ticket-frontend/src/**/*.ts,ticket-frontend/package.json,ticket-frontend/vite.config.ts,ticket-frontend/tsconfig*.json'
---

# Frontend Instructions

These instructions apply to the React TypeScript source under
`ticket-frontend/src/`, plus the frontend package and build configuration.

The actual frontend uses `.tsx` and `.ts` files. It does not currently contain
`.js` or `.jsx` application sources.

## React and TypeScript Conventions

- Use React 19 functional components and hooks.
- Keep reusable components in `ticket-frontend/src/components/`.
- Keep shared interfaces and union types in
  `ticket-frontend/src/types/ticket.ts`.
- Keep HTTP and authentication functions in
  `ticket-frontend/src/services/ticketApi.ts`.
- Keep application-level view state in `App.tsx`; do not put the entire
  application in it or duplicate existing components.
- Prefer named exports for components, typed props interfaces, and explicit
  callback/state types.
- Use `useEffect` for data loading where appropriate and `useCallback` for
  callbacks passed into or depended on by effects.
- Avoid unnecessary re-renders and duplicated state. Reset dependent UI state
  when sign-out or refresh actions require it.
- Existing source style uses semicolons and double quotes in most components.
  Follow the style of the file being changed.

## State and API Integration

- Use local React state for component-level loading, filtering, form, and error
  state, as shown in `TicketList.tsx`, `TicketForm.tsx`, and `TicketDetails.tsx`.
- Use `ticketApi.ts` rather than duplicating `fetch` calls or API URL logic.
- Preserve the existing bearer-token mechanism through `setAccessToken()`.
- The API base URL comes from `VITE_API_BASE_URL`, with
  `http://127.0.0.1:8000` as the existing fallback.
- Use the existing types and endpoints in `ticketApi.ts`. Do not invent endpoint
  paths or response fields.
- Preserve existing query parameters such as `status`, `priority`, `skip`, and
  `limit` unless a feature specification intentionally changes the contract.
- Serialize query parameters only as valid, API-defined values and do not treat
  frontend validation alone as sufficient server-side validation.

## Loading, Error, and Empty States

- Reuse `Loading.tsx` and `ErrorMessage.tsx` for existing loading and error
  presentation.
- Preserve explicit loading, success, empty, and retry behavior.
- For API failures, surface `ApiRequestError.message` through existing error
  components when appropriate and provide a retry action for reloadable views.
- Do not expose credentials, bearer tokens, password hashes, or unrelated server
  details in displayed errors or console output.

## Forms and Accessibility

- Use semantic elements and labeled form controls. Keep existing `id`/`label`
  associations and add `aria-*` attributes when validation state requires them.
- Use `noValidate` only when the component provides equivalent accessible client
  validation, as in `TicketForm.tsx`.
- Trim text inputs where existing conventions do so, and preserve server
  constraints.
- Existing validation examples include ticket titles of 3–200 characters,
  password values of 8–1024 characters, supported status/priority enums, and
  required fields. Do not weaken backend validation.
- Use visible focus-compatible controls and keyboard-operable buttons, selects,
  and links. Preserve navigation labels and `aria-current` usage.
- Update success/error live regions appropriately (`role="status"` or
  `role="alert"`), following the existing components.

## Testing

- Use Vitest and React Testing Library for frontend unit/component tests, as
  indicated by the current package dependencies.
- Place tests beside the corresponding source module or in an established
  `src` test location when that convention is introduced.
- Test user interactions, URL/query construction, loading/error/empty states,
  form validation, accessibility-critical labels, and API authorization effects
  through the existing service boundary.
- Mock HTTP behavior at `fetch` or `ticketApi.ts` boundaries without changing
  the real API contract.
- Vitest configuration is not currently present; add it only when frontend
  test setup is intentionally implemented.
- Run frontend checks from `ticket-frontend/`:

  ```powershell
  npm run test -- --run
  npm run build
  npm run lint
  ```

