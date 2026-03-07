#!/bin/bash
# strip-coauthor.sh — PostToolUse hook to strip Co-Authored-By from commits
# Runs after every Bash tool call; only acts on git commit commands
set -euo pipefail

INPUT=$(cat)

# Parse tool_input.command from the JSON stdin using Python (jq not available)
COMMAND=$(echo "$INPUT" | python -c "import sys,json; d=json.load(sys.stdin); print(d.get('tool_input',{}).get('command',''))" 2>/dev/null || echo "")

# Only proceed if this was a git commit command
if ! echo "$COMMAND" | grep -q "git commit"; then
  exit 0
fi

# Check if the latest commit message contains Co-Authored-By
COMMIT_MSG=$(git log -1 --format=%B 2>/dev/null || echo "")

if echo "$COMMIT_MSG" | grep -qi "Co-Authored-By"; then
  # Strip Co-Authored-By lines and trailing blank lines
  CLEAN_MSG=$(echo "$COMMIT_MSG" | grep -vi "Co-Authored-By" | sed -e :a -e '/^\n*$/{$d;N;ba;}')
  git commit --amend -m "$CLEAN_MSG" --no-verify 2>/dev/null
  echo "Stripped Co-Authored-By from commit" >&2
fi

exit 0
