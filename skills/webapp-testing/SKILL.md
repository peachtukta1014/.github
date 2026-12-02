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

Use it to verify local web apps with Playwright: run the bundle, capture screenshots, view browser logs. Read the full guidance from the upstream repo; execute the runner below ON THE VM (the device has no Playwright).

- Ours (runs on the VM): scripts/with_server.py - our VM-side runner (ws_exec / om-ssh).

## Where it runs here

- Registered tool/script -> gate `tools_run` \ shell -> `ws_exec` / `om-ssh` \ device -> iSH. Files live on the VM. Law: `system/TOOL_CRIB.md` §0. **This skill runs on the VM.**
