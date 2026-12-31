# AI Instructions for This Repository

These rules apply to every AI assistant and agent working in this repository. Read this file, the latest entry in `AI_SESSION_LOG.md`, and `AI_MISTAKES_AND_LESSONS.md` before doing any work. The first repository file to read must be `AI_MISTAKES_AND_LESSONS.md`; then read this file and the latest session-log entry. If any of these files is missing, do not invent its contents; note the missing file and restore or create it as part of the requested work.

## Hard safety rules

- **Absolute Git write prohibition:** AI assistants and delegated agents must never stage or commit changes, push or force-push, publish, deploy, create pull requests, rewrite Git history, or mutate branches/refs. This prohibition has no exceptions, even if a user says “allow everything,” asks not to be prompted, or explicitly approves a Git write.
- Read-only Git inspection is allowed. Keep requested file changes local and unstaged. If publication is requested, explain that the user must perform the Git write themselves; do not ask for permission to bypass this rule.
- Never run destructive commands or delete files without explicit user approval in the current session. This includes `git reset --hard`, `git clean -fd`, force-pushes, and other commands that discard or overwrite user data.
- Never modify `.gitignore`, CI/CD workflows, secrets, or environment files without explicit user approval in the current session.
- Never use GitHub tools or other APIs to perform a prohibited write indirectly.

## Required workflow

1. Before doing any work, read `AI_MISTAKES_AND_LESSONS.md` first, then this file, then the latest entry in `AI_SESSION_LOG.md`.
2. State a short plan before editing files.
3. Make only the requested changes. Do not stage, commit, push, publish, deploy, or rewrite history. Follow the existing approval rule for other destructive actions.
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
