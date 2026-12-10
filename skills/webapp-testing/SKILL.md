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

### The runner, adapted for this VM (2026-12-10)

| flag | why it exists here |
|---|---|
| `--cwd <dir>` | the monorepo case: run `npm run preview` inside `apps/app-shell` |
| `--json` | one verdict line (`ok`, per-server `ready`, child `exit`) to paste as pad evidence |
| `--timeout N` | default 45 s; a cold vite preview is slower than upstream's 30 s |

Fixed defects, measured: the upstream version piped server output to an unread buffer, so a
chatty dev server blocked and the port answered nothing (`RemoteDisconnected`); it also killed
only the shell parent, leaving `python3 -m http.server` (and `vite`) alive on the port after the
run. Now: server output goes to a log file, the child's whole process group is killed, and a
port closed after exit is part of the contract.

Proof run: `--server "python3 -m http.server 8799 ..." --port 8799 --json -- python3 -c <fetch>`
-> `FETCH: ok-body`, `{"ok": true, ... "exit": 0}`, and `8799 still CLOSED` after the run.

## Where it runs here

- How a call travels here is **law, delivered at every boot**: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`). Read it there — it is not restated per skill.