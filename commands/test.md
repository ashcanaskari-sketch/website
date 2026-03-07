---
description: "Run backend pytest + frontend lint and build checks. Use /test backend or /test frontend to run only one suite."
argument-hint: "[backend|frontend]"
---

Run the test suite for CareerPlatform based on the arguments provided:

**If arguments are "backend"**: Run only backend tests.
**If arguments are "frontend"**: Run only frontend checks.
**If no arguments (or "all")**: Run both suites.

Arguments: $ARGUMENTS

## Backend tests (skip if frontend-only)

Run `cd backend && uv run pytest -v`. Capture pass/fail counts and any failure details.

## Frontend lint (skip if backend-only)

Run `cd frontend && npm run lint`. Capture any lint errors.

## Frontend build (skip if backend-only)

Run `cd frontend && npm run build`. Capture build success/failure and any TypeScript errors.

## Summary

Report a clear pass/fail status for each step that was run. If anything failed, include the file, line number, and error message for each failure.
