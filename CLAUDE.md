# Project Name

<!-- TODO: Replace with your project description -->

## Product vision

<!-- TODO: Target users, core value prop, current/planned features, business model -->

## Architecture

<!-- TODO: Backend stack, frontend stack, infra, key services -->
- **Library docs**: Context7 MCP is available for fetching up-to-date package documentation when training data may be outdated. GSD agents use it; available for general use too.

## Project structure

See [references/project-structure.md](references/project-structure.md) for the full directory tree.

## Dev commands

<!-- TODO: Add your build/run/test commands -->

## Workflow

<!-- TODO: Add Jira project key, branch naming convention -->
- PRs target `main`. Commits reference the Jira ticket key for traceability.
- Commits are authored solely by the repository owner — omit Co-Authored-By lines. This preserves clean authorship in the public commit history.
- After merging a PR, the feature branch auto-deletes (repo setting).

## Key conventions

<!-- TODO: Add project-specific conventions (package managers, API contracts, etc.) -->
- Secrets and `.env` files stay gitignored. Committing these would expose credentials in a public repo.

## Working with code

- Before modifying a file, read the entire file and its imports/dependencies. Code often has implicit contracts with surrounding modules — reading broadly prevents breaking them.
- When editing multiple files, complete all changes to one file before moving to the next. Parallel edits to interdependent files can introduce inconsistencies (e.g., mismatched imports, type signatures, or API contracts).
- When investigating a bug, trace the full call chain before proposing a fix. Surface-level patches often miss the root cause.
- After completing a multi-file coding task, consider running the code-simplifier agent for clean, consistent output.
- Use subagents for isolated side-effect tasks (formatting, verification). Keep context-building work (investigation, architecture) in the main session.
- When spawning a subagent, include a specific purpose ("why") in the system prompt. This helps the subagent filter signal from noise and avoids overlapping results when multiple subagents run in parallel.

## Validation

Verify your changes compile and pass before reporting completion:

<!-- TODO: Add your specific test/lint/build commands -->
- If a test or build fails, fix the issue before reporting the task as done.

## Common mistakes to avoid

<!-- TODO: Add project-specific pitfalls with "why" explanations -->

## Troubleshooting

<!-- TODO: Add project-specific troubleshooting entries -->

## Known gotchas

<!-- TODO: Add project-specific gotchas -->

## Agent team guidance

<!-- TODO: Add notes about how your backend/frontend relate, test commands, required env vars -->

### Integrations (Jira + GitHub)

See [references/integrations.md](references/integrations.md) for MCP tool names, usage examples, and the Jira+GitHub workflow.

### When to use solo vs sub-agents vs agent teams

- **Solo**: Single-file changes, quick fixes, research, debugging.
- **Sub-agents**: Independent parallel queries, context isolation, verification tasks. Use for side effects, not context gathering.
- **Agent teams**: Multi-ticket work, cross-cutting backend+frontend features, coordinated releases.
- **Permissions principle**: Read-only agents (QA, reviewers) should have restricted tool access (Read/Bash/Glob/Grep only, no Write/Edit). This prevents accidental modifications and makes their role clear.

### Agent team defaults

Default team structure for multi-ticket work:

| Agent | Role | Responsibilities |
|-------|------|------------------|
| **team-lead** | Coordinator | Creates Jira tickets, creates branches, reviews diffs, creates/merges PRs, transitions Jira statuses, resolves merge conflicts |
| **backend-dev** | Backend engineer | Code changes, backend tests, commits and pushes branches |
| **frontend-dev** | Frontend engineer | UI code changes, lint/build verification, commits and pushes branches |
| **qa** | QA engineer | Runs tests, lint, and build checks. Validates PRs before merge. Reports failures to team lead. |

- Spawn **backend-dev only** for backend-only work (no frontend changes).
- Spawn **frontend-dev only** for frontend-only work (no backend changes).
- Spawn **both** for full-stack features where backend and frontend need coordinated changes.
- Spawn **qa** alongside dev agents when multiple tickets are in flight, to validate work in parallel.
- The user can override the team structure by specifying agents and roles before work begins.
- Dev agents work in worktrees to avoid conflicts with each other and the team lead.
- Each ticket gets its own branch and PR. Team lead rebases branches onto main before merging.
