---
name: lesson-learned
description: "Mine git log/diff on the VM for grounded engineering lessons mapped to SE principles; record to the lane pad and docs/reports/<lane>/. Use after a change when asked what the lesson is."
tags: [2. Dev discipline, vm, KEEP, imported]
---

# Lesson Learned

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

## Where it runs here

- **VM repo root = repo, records, build-not:** all `git`
  commands, pads, reports and WOs live/run here.
- **Device (iSH) = scratch only:** draft text locally if you must; nothing
  durable is stored on the device.
- Bulk work travels through `ws_exec` (one-line: `--command`, larger jobs:
  `--script <file>`); the script runs as `/bin/sh` on the VM.
- Never clone a repo into `/var/minis/workspace`; never install deps to
  "try" a skill. This skill is dependency-free: `git` only.

## Before you begin

1. Read `references/se-principles.md` (principle catalogue + code signals).
2. Skim `references/anti-patterns.md` if the diff smells troubled.
3. Fix the scope (Phase 1). Do not start analysing without the catalogue.

## Phase 1 — Determine scope

Run every command below on the VM, from the repo root, via `ws_exec`.

| Scope | Git commands | When |
|-------|--------------|------|
| Feature branch | `git log main..HEAD --oneline` + `git diff main...HEAD` | Non-main branch (default) |
| Last N commits | `git log --oneline -N` + `git diff HEAD~N..HEAD` | Named range, or on main (default N=5) |
| One commit | `git show <sha>` | A specific change is named |
| Working tree | `git diff` + `git diff --cached` | "These changes?" before commit |

## Phase 2 — Gather changes

1. `git log` for the scope first: messages carry intent diffs miss.
2. `git diff` for the scope; if >500 lines, `git diff --stat` first, then
   read only the top 3-5 most-changed files.
3. Read changed files only — never sweep the whole repo.

## Phase 3 — Analyse

Find the **dominant pattern**: the single most instructive thing here.

- Structural decisions — boundaries chosen, and why those.
- Trade-offs — gained vs sacrificed (readability/performance, DRY/clarity,
  speed/correctness), as the diff and messages evidence them.
- Problems solved — before/after, and what made "after" better.
- Missed opportunities — present gently: "next time, consider ...".

Map each finding to a named principle in `references/se-principles.md`
(or an anti-pattern in `references/anti-patterns.md`). Be specific: name
files, commits and the actual change. Lead with what works; a good pattern
named is a lesson too. If the change is trivial (typo, config tweak), say
so honestly — "good housekeeping, no deep lesson" — do not manufacture one.

## Phase 4 — Present, then record (never chat-only)

One main lesson; at most 2 more in the short form. More than 3 dilutes it.

```markdown
## Lesson: [Principle Name]
**What happened in the code:** [2-3 sentences; files + commits]
**The principle at work:** [1-2 sentences]
**Why it matters:** [1-2 sentences]
**Takeaway for next time:** [one concrete, actionable sentence]
```

Short form: `### Also worth noting: [Principle]` + In the code / The
principle / Takeaway, one sentence each.

Then record it where the team reads it — on the VM, in this order:

1. Report file: `the lane pad (default)` holding the
   lesson text above plus the evidence (commit SHAs, files, diff stat).
   Resolve/register its doc id with:
   `python3 bin/doc.py idfor docs/reports/<lane>/<file>.md`
   (look up either way: `python3 bin/doc.py path <id-or-path>`).
2. Lane pad line (the one write door for pads):
   `python3 bin/padlog.py --lane <lane> --log "lesson: <principle> — <file> (see docs/reports/<lane>/<file>.md)"`
3. If a WO owns the change, close it with evidence:
   `wo_close` (device door) or `tools_run bin.wo` — `close --lane <lane> --evidence "<commit sha> + docs/reports/<lane>/<file>.md + padlog line>"`
   (fill `--wo`/title per `python3 bin/wo.py close --help`; never close on
   assertion alone).

## What NOT to do

| Avoid | Why | Instead |
|-------|-----|---------|
| Listing every principle that vaguely applies | Generic noise | 1 dominant + ≤2 short |
| Analysing files not in the diff | Scope creep | Stick to the diff |
| Skipping commit messages | Intent lives there | Read log before diff |
| Abstract advice, no file/line | Not actionable | Quote the actual change |
| Chat-only delivery | Team cannot find it later | Report + padlog (Phase 4) |
| Running git in `/var/minis/workspace` | Device is scratch only | VM via `ws_exec` |

## Style

Reflective, not prescriptive: "the approach here shows ...", never "you
should have ...". Every claim points at a commit, file or line you read.

## Pad first (Peach 2026-12-10)

A lesson is work product, so its home is the lane pad, not a new document:

    python3 bin/padlog.py --lane <lane> --log "lesson: <the pattern> -> <the principle> -> <what to do next time>"

Write a file under `docs/reports/<lane>/` **only** when the lesson is reusable by another
lane (`--reason cross-lane`), Peach asked for a file (`--reason asked`), or it is an audit
of record (`--reason audit`). `bin/preflight.py --doc <path> --reason <why>` enforces it.
