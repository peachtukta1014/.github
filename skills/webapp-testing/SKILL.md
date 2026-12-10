---
name: webapp-testing
description: "Toolkit for interacting with and testing local web applications using Playwright. Supports verifying frontend functionality, debugging UI behavior, capturing browser screenshots, and viewing browser logs."
license: reference-only (no upstream content published; our wrapper ours)
tags: [reference, vm-only-content, KEEP]
---

# Web Application Testing (reference)

## Reference (this entry is a pointer, not a copy)

- Upstream: anthropics/skills - web-app-testing (Apache-2.0)
- Upstream URL: https://github.com/anthropics/skills/tree/main/webapp-testing
- This public entry contains **no upstream content**; it names the skill, points at it, and explains usage. The working copy lives on the private VM trunk and runs there.

## Usage

Use it to verify a local web app: start its server, wait for the port, run a check, then clean up.

- Ours (runs on the VM): `skills/webapp-testing/scripts/with_server.py` — a plain server runner
  (node v22 is installed there). It has **no registered gate tool**, so it is shell work on the
  VM by job class: `ws_exec`, per `system/TOOL_CRIB.md` §0.
- **Measured 2026-12-10:** Playwright is NOT installed on the VM (`python playwright` missing,
  `npx playwright` missing). The runner starts a server and runs your own script; browser
  automation only exists after a lane installs Playwright inside that repo — do not claim a
  browser test passed until it has.
- The device has neither node modules nor Playwright: never run this here.

## Where it runs here

- How a call travels here is **law, delivered at every boot**: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`). Read it there — it is not restated per skill.