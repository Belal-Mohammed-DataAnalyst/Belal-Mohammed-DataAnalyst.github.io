# AI Instructions for This Repository

These rules apply to every AI assistant and agent working in this repository. Read this file, the latest entry in `AI_SESSION_LOG.md`, and `AI_MISTAKES_AND_LESSONS.md` before doing any work. The first repository file to read must be `AI_MISTAKES_AND_LESSONS.md`; then read this file and the latest session-log entry. If any of these files is missing, do not invent its contents; note the missing file and restore or create it as part of the requested work.

## Hard safety rules

- Never commit changes to Git on your own.
- Never create, switch, merge, or delete branches on your own.
- Never push, publish, deploy, or create pull requests on your own.
- Never run destructive commands or delete files without explicit user approval in the current session. This includes `git reset --hard`, `git clean -fd`, force-pushes, and other commands that discard or overwrite user data.
- Never modify `.gitignore`, CI/CD workflows, secrets, or environment files without explicit user approval in the current session.
- Never assume you may act autonomously on Git or GitHub. All Git/GitHub actions must be proposed as commands for the user to run manually unless the user explicitly authorizes the specific action in the current session.
- Ask for confirmation before any Git-related or destructive action. A general request to work in the repository is not approval for those actions.

## Required workflow

1. Before doing any work, read `AI_MISTAKES_AND_LESSONS.md` first, then this file, then the latest entry in `AI_SESSION_LOG.md`.
2. State a short plan before editing files.
3. Make only the requested changes. Ask for explicit confirmation before any Git-related or destructive action.
4. Validate the changes with the applicable existing lint, build, or test commands; report what ran and its result.
5. At the end of the session, append a session summary to `AI_SESSION_LOG.md`, including unresolved issues. Do not silently omit the entry if a blocker prevents logging; report that blocker.

## Coding and optimization standards

- Keep changes minimal, readable, and consistent with the existing code style.
- Do not rewrite unrelated files. Prefer small, focused edits and explain why each change is needed.
- Do not add dependencies or install packages without approval.
- Validate changes with available lint, build, or test tooling and report results.
- Never expose secrets, API keys, tokens, or personal data in code, logs, or commits.

## Session logging

Every AI session must append an entry to `AI_SESSION_LOG.md` using its template. Include the date/time and time zone, AI model/tool used (do not guess an undisclosed model), task requested, files changed, commands run, outcome, and unresolved issues. Record commands truthfully, including failed commands; do not claim a check passed unless it did.

## Mistakes and lessons

Every mistake, failed command, wrong assumption, or user correction must be appended to `AI_MISTAKES_AND_LESSONS.md`, including what went wrong, why it happened, and how to avoid it next time. Read the file before beginning work and apply its lessons. Preserve existing entries.
