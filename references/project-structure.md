# Project Structure

```
backend/
  app/
    main.py          # FastAPI app factory, CORS, Firebase init
    config.py        # pydantic-settings
    database.py      # SQLAlchemy engine/session
    dependencies.py  # FastAPI dependency injection
    routers/         # auth, users, assessments, cvs
    models/          # SQLAlchemy models (user, assessment, cv)
    schemas/         # Pydantic request/response schemas
    services/        # Business logic (assessment, cv, gemini, question selector)
    templates/       # Jinja2 CV templates
    data/            # Static data (question bank)
  alembic/           # DB migrations
  tests/             # pytest tests
frontend/
  src/
    App.tsx / main.tsx / router.tsx
    components/      # React components
    pages/           # Route pages
    services/        # API client layer
    store/           # State management
    config/          # Firebase config etc.
    hooks/           # Custom React hooks
    types/           # TypeScript types
```
