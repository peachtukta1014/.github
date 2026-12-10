---
name: web-design-guidelines
description: "Audit King Prawn UI code against the pinned Vercel Web Interface Guidelines: terse file:line findings by severity, then token/MAP fixes. Use for UI review, accessibility and UX audits."
license: "MIT (Vercel Labs); rules pinned in references/command.md, see Upstream attribution"
---

# Web Design Guidelines — King Prawn audit

Review UI code for compliance with the Web Interface Guidelines and
output terse, high-signal findings. This is a static code audit:
read the files, check them against the bundled rules, cite lines.

## Where it runs here

- King Prawn app source: VM `/srv/repos/hq/vm-hq-core` is the HQ repo; the
  app itself is VM `/srv/repos/king-prawn-app`. Builds/tests run on the
  DEVICE via `/var/minis/shared/tools/bin/kp-build`; canonical files and
  deploy live on the VM.
- The visual layer was separated 2026-12-10: ALL colours/radii/tap sizes
  are in `packages/ui-kit/src/design/tokens.css`; a plain-Thai change map
  is `packages/ui-kit/src/design/MAP.md`; bottom tabs in
  `apps/app-shell/src/navTabs.js`; hamburger menu in
  `apps/app-shell/src/App.jsx` (`SETTINGS_MENU`); per-screen text in
  `apps/app-shell/src/sections/*.jsx`.
- NEVER edit system/function code for a visual change:
  `apps/app-shell/src/api/`, `lib/customerPrice.js`, `lib/voiceOrder.js`,
  `line-bridge/`, `firestore.rules`, `registry/`, `bin/`.
  Findings inside those paths are out of scope for visual fixes — list
  them separately as "system code, not a visual fix" or omit with a note.
- No cloning/installing into `/var/minis/workspace`, no web editors,
  no npm installs to "try" a design.

## Rules source (pinned — read before every review)

1. Read `references/command.md` in this skill first. Do not fetch rules
   from the network during a review.
2. Verify the snapshot before trusting it:
   `sha256sum references/command.md` must equal the pinned SHA-256 below.
   If it differs, stop and report the mismatch — do not audit against
   unverified rules.
3. Where the rules file says `$ARGUMENTS`, use the files or pattern the
   user asked to review.

Pinned snapshot:

- Source: https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md
- SHA-256: `d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234`

To update the snapshot deliberately (a separate task, inside this skill
dir only): fetch the new commit SHA, download that commit's `command.md`
to `references/command.md`, recompute its SHA-256, and update the pin
above. Never silently re-pin mid-review.

## Scope

- Default scope when no files are named:
  `apps/app-shell/src/**` + `packages/ui-kit/src/**` in
  `/srv/repos/king-prawn-app` (visual layer only; respect the NEVER-edit
  list above when proposing fixes).
- If the user names files or a pattern, review exactly that.
- Read `tokens.css` and `MAP.md` first so token-level findings land in
  the right place instead of being repeated per screen.

## Output format

Terse findings, grouped by severity, then the token/MAP translation.
No preamble, no grammar sacrificed beyond brevity. One finding per line:

```text
## High
apps/app-shell/src/sections/pos.jsx:42 — icon-only button missing aria-label — add aria-label="…"
## Medium
packages/ui-kit/src/...:18 — transition: all — list the animated properties
## Low
apps/app-shell/src/...:55 — "..." → "…" — typographic ellipsis
✓ pass <area with no findings>
```

Severity mapping:

- High: blocks use — missing label/aria-label on a control, div/span
  click handlers, no keyboard alternative, zoom disabled, tap target
  below `--kp-tap`, focus outline removed with no replacement.
- Medium: degrades use — missing hover/focus states, `transition: all`,
  images without dimensions, hardcoded date/number formats instead of
  `Intl.*`, motion without `prefers-reduced-motion`.
- Low: polish — copy voice, ellipsis/quote typography, numeral style.

Then a short closing section, always present:

```text
## What to change in tokens.css / MAP.md
- tokens.css: <var> <old → new> — fixes <n findings>
- MAP.md: <plain-Thai line to add/update>
- (or: none)
```

State issue + location + fix. Skip explanation unless the fix is
non-obvious. Not every upstream rule applies to a Vite/React app with no
SSR — if a rule cannot apply (e.g. hydration), do not invent a finding;
note "n/a" once at most.

## Hard limits on claims

- This skill NEVER claims a browser test passed. Playwright is not
  installed for this work; do not write "verified in browser", do not
  cite e2e results, and do not treat a clean code read as visual proof.
- Screenshot/visual verification is a separate tool and a separate step.
  If asked whether the UI "looks right", say the audit covered code only
  and name the screenshot step as outstanding.
- A finding is only real with a `file:line` you actually read. No line,
  no finding.

## Upstream attribution

Adapted from Vercel Labs' `web-design-guidelines` skill
(github.com/vercel-labs/agent-skills, `skills/web-design-guidelines`,
v1.1.0, MIT License, Copyright (c) 2025 Vercel Labs). The rule set is the
pinned `command.md` snapshot in `references/command.md` (MIT, ibid.);
this wrapper adds the King Prawn scope, severity grouping, the
tokens.css/MAP.md closing section and the no-browser-claim limit.
Preserve these notices in any copy of this skill.
