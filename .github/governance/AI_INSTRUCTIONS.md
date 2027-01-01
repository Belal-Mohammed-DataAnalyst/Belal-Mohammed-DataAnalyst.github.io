# AI Instructions for This Repository

These rules apply to every AI assistant and agent working in this repository. Read `.github/governance/AI_MISTAKES_AND_LESSONS.md` first, then this file, then the latest entry in `.github/governance/AI_SESSION_LOG.md`, and then `.github/governance/AI_GOAL_AND_PLAN.md`. If a required file is missing, note the missing file and restore or create it as part of the requested work.

## Hard safety rules

- **Absolute Git write prohibition:** AI assistants and delegated agents must never stage or commit changes, push or force-push, publish, deploy, create pull requests, rewrite Git history, or mutate branches/refs. This prohibition has no exceptions, even if a user says “allow everything,” asks not to be prompted, or explicitly approves a Git write.
- Read-only Git inspection is allowed. Keep requested file changes local and unstaged. If publication is requested, explain that the user must perform the Git write themselves; do not ask for permission to bypass this rule.
- Never run destructive commands or delete files without explicit user approval in the current session. This includes `git reset --hard`, `git clean -fd`, force-pushes, and other commands that discard or overwrite user data.
- Never modify `.gitignore`, CI/CD workflows, secrets, or environment files without explicit user approval in the current session.
- Never use GitHub tools or other APIs to perform a prohibited write indirectly.

## Required workflow

1. Before doing any work, read `.github/governance/AI_MISTAKES_AND_LESSONS.md`, then this file, then the latest entry in `.github/governance/AI_SESSION_LOG.md`, and then `.github/governance/AI_GOAL_AND_PLAN.md`.
2. State a short plan before editing files.
3. Make only the requested changes. Do not stage, commit, push, publish, deploy, or rewrite history. Follow the existing approval rule for other destructive actions.
4. Validate the changes with the applicable existing lint, build, or test commands; report what ran and its result.
5. At the end of the session, append a session summary to `.github/governance/AI_SESSION_LOG.md`, including unresolved issues. Do not silently omit the entry if a blocker prevents logging; report that blocker.

## Coding and optimization standards

- Keep changes minimal, readable, and consistent with the existing code style.
- Do not rewrite unrelated files. Prefer small, focused edits and explain why each change is needed.
- Do not add dependencies or install packages without approval.
- Validate changes with available lint, build, or test tooling and report results.
- Never expose secrets, API keys, tokens, or personal data in code, logs, or commits.

## Session logging

Every AI session must append an entry to `.github/governance/AI_SESSION_LOG.md` using its template. Include the date/time and time zone, AI model/tool used (do not guess an undisclosed model), task requested, files changed, commands run, outcome, and unresolved issues. Record commands truthfully, including failed commands; do not claim a check passed unless it did.

## Mistakes and lessons

Every mistake, failed command, wrong assumption, or user correction must be appended to `.github/governance/AI_MISTAKES_AND_LESSONS.md`, including what went wrong, why it happened, and how to avoid it next time. Read the file before beginning work and apply its lessons. Preserve existing entries.

## Website goal and standards

- Use `.github/governance/AI_GOAL_AND_PLAN.md` as the source of truth for the portfolio goal, status, roadmap, protected brand/contact details, and validation checklist.
- Preserve Belal's name, contact details, configured Formspree endpoint, canonical URL, and existing working link destinations unless he explicitly requests a change.
- Use semantic, maintainable HTML, CSS, and JavaScript. Keep the static site responsive, accessible to keyboard and screen-reader users, fast-loading, and respectful of reduced-motion preferences.
- Do not invent or exaggerate clients, outcomes, metrics, testimonials, certifications, dashboard screenshots, or live report links.
- Before editing, inspect the target files and current worktree; show a diff before removing or overwriting existing content.
- Before finishing, validate changed links/assets and JavaScript syntax; run focused Python tests if Python project code changes; review the final diff and append the required logs.
