#!/bin/bash
# Auto-format hook: formats .py files with ruff, .ts/.tsx/.js/.jsx/.css with prettier
FILE_PATH="$CLAUDE_FILE_PATH"
if [ -z "$FILE_PATH" ]; then exit 0; fi

case "$FILE_PATH" in
  *.py)
    cd backend && uv run ruff format "$FILE_PATH" 2>/dev/null
    ;;
  *.ts|*.tsx|*.js|*.jsx|*.css)
    cd frontend && npx prettier --write "$FILE_PATH" 2>/dev/null
    ;;
esac
exit 0
