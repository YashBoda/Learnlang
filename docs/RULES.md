# Development Rules

## General

- Use TypeScript.
- Reuse existing components.
- Do not duplicate logic.
- Keep functions small.
- Do not modify unrelated files.
- Follow the existing current folder structure. Do not introduce a new architecture pattern without discussion.
- Client state goes in Redux Toolkit. Server state goes in TanStack Query. Do not mix the two or add RTK Query.

## Before Coding

- Read the relevant project documentation (PRD, this file).
- Inspect existing implementation before writing new code.
- Reuse existing functionality where possible.
- Make a plan for large changes before touching code.
- Confirm which MVP phase a feature belongs to — do not build Phase 2/3 features (accounts, dubbing, multi-platform, etc.) into the MVP.

## UI

- Follow DESIGN.md.
- Maintain responsive design.
- Include loading states.
- Include error states.
- Include empty states.
- Keep the caption UI (Original / English / Romanized toggle) consistent across the player and any future screens.
- Use stage-based progress indicators, not fake percentage bars, on the processing screen.

## Native / Platform

- Android is the MVP target. Do not add iOS-specific code paths unless explicitly asked.
- Keep native share-intent handling isolated from React Native UI logic.
- Do not perform video/audio processing on-device — that belongs to the backend pipeline.

## Security

- Never expose API keys.
- Validate user input, including the shared Reel URL, before sending it to the backend.
- Verify authorization server-side.
- Never log or persist raw Reel URLs or caption content beyond what's needed for local history.

## Testing

- Add tests for important functionality, especially caption sync logic and API response parsing.
- Run tests after implementation.
- Fix failing tests before continuing.

## Git

- Make small commits.
- Use descriptive commit messages.
- Do not commit `.env`, API keys, or build artifacts.