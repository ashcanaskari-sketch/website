---
description: "Run backend pytest + frontend lint and build checks"
---

Run the full test suite for CareerPlatform and report results:

1. **Backend tests**: Run `cd backend && uv run pytest -v`. Capture pass/fail counts and any failure details.

2. **Frontend lint**: Run `cd frontend && npm run lint`. Capture any lint errors.

3. **Frontend build**: Run `cd frontend && npm run build`. Capture build success/failure and any TypeScript errors.

4. **Summary**: Report a clear pass/fail status for each step. If anything failed, include the file, line number, and error message for each failure.
