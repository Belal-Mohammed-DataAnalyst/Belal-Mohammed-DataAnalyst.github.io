# Copilot instructions

Before doing any work, read `.github/governance/AI_MISTAKES_AND_LESSONS.md`, then `.github/governance/AI_INSTRUCTIONS.md`, then the latest entry in `.github/governance/AI_SESSION_LOG.md`, and then `.github/governance/AI_GOAL_AND_PLAN.md`. Follow the repository workflow and portfolio goal, roadmap, status, and validation checklist.

## Absolute Git write prohibition

Never stage or commit changes, create or mutate branches/refs, push or force-push, publish, deploy, create pull requests, or rewrite Git history. This rule has no exceptions, even if a user asks. Keep all changes local and unstaged. If publication is requested, the user must do it manually; never perform a prohibited write through GitHub tools or another API.

## Portfolio requirements

- Preserve Belal's personal brand, contact details, configured Formspree endpoint, canonical URL, and existing working links unless he explicitly requests a change.
- Use clean semantic HTML, readable CSS and JavaScript, responsive layouts, accessible controls and focus states, reduced-motion support, and fast-loading assets.
- Do not fabricate or exaggerate clients, outcomes, metrics, testimonials, certifications, screenshots, or live report links.
- Append a truthful session summary to `.github/governance/AI_SESSION_LOG.md`; append mistakes, failed commands, wrong assumptions, and user corrections to `.github/governance/AI_MISTAKES_AND_LESSONS.md`. Preserve prior entries.

## Five-page website guardrail

- Keep exactly these five routes and navigation labels: Home (`/`), Experience
  (`/skills-experience.html`), Projects (`/projects-services.html`), My Blog
  (`/blog-contact.html`), and Contact Me (`/contact.html`). Never add a sixth
  page, sub-page, redirect, or generated route.
- Once this five-page site has passed the local preview and is merged, freeze
  page templates, navigation, layout, and routes from automation. Any website
  presentation or route change requires a separate manual PR labeled
  `website-change-approved`; `.github/workflows/validate.yml` enforces the
  label for changes under `website/` other than the card manifest. Require the
  workflow's `validate` check in branch protection so the label gate blocks
  merging.
- Scheduled card automation may write only within `weekly_linkedin_card/` and
  `website/data/manifest.json`. It must never edit website pages, navigation,
  styles, scripts, or routes.
- After any website update, build and validate the site, start a localhost
  preview, verify all five routes and the Home landing view, and include the
  exact preview URL and launch command in the handoff.
- Keep AI changes local and unstaged; a human must publish them. Preserve prior
  entries.
