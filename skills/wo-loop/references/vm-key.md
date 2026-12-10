---
name: vm-key
description: >-
  Device-side entry skill (the key). Use whenever a channel needs to reach the
  VM: run shell commands, open the WS tunnel, choose privilege level, or load
  the canonical TOOLS. This skill is the on-device map of which local script
  lives where; the VM stays the source of truth.
path: $HQ_ROOT/skills/vm-key/SKILL.md
---

# vm-key — the key to the VM (device side only)

**Rule:** the VM is the home. This device holds only the key: transport scripts,
protocol clients, and skills. No identity, no code, no secrets live here.
Canonical tool map: `$HQ_ROOT/system/TOOLS.md` (read it at boot).

## 1. Doors and commands — cite the crib

The doors and their exact commands live in `system/TOOL_CRIB.md` (read at boot):
§0 typed operations, §1 transport boundaries, §5 shell. This file does not restate them.

- `ws_exec` = the PRIMARY wire: small / structured / bulk / raw, over the one warm WS tunnel
  (~1.3 s, no per-command cost). `--detach` returns at once for long jobs.
- `om-ssh` = the dead-man wire: interactive / huge stdin / privileged root only. Never bulk,
  never one message = one SSH (Peach 2026-12-10).
- Resolve the route by job class: `bin/route.py resolve --lane L --class C`
  (names from `registry/transports.json`, never invented).
- Full privilege on the VM: `ws_exec {"command": "...", "root": true}`.

## 2. Where the device pieces live — cite the inventory

Generated account: `system/TOOL_INVENTORY.md` · live registry: `registry/tool_sources.json`
· transport/endpoint registrations and proof: `system/CONNECTION_POINTS.md`.
The device keymap table was retired 2026-11-15; this file does not carry a copy.

**Skill rule:** every skill has exactly ONE real copy at
`$HQ_ROOT/skills/<name>/` and `$HQ_ROOT/skills/<name>` is a symlink to it.
Two diverging copies = a bug.

## 3. Choose the door — cite the crib

Door selection by job class: `TOOL_CRIB.md` §1. Work-order verbs (`dispatch` /
`complete` / `pad`): `TOOLS.md` §2b. MCP surface by destination:
`system/TOOL_CATALOGUE.md` (generated).

## 4. Never on the device

`lanes/<scope>/identity/*`, `/home/ubuntu/chinchaflow`, secrets, reports, logs,
Firestore data, service state. Load identity from the VM, never from the phone.
