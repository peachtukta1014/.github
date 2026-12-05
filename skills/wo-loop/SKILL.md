---
name: wo-loop
description: "Run the work-order loop across HQ VM lanes: boot, dispatch, pad, room, close, report, and PR."
---

# wo-loop

## Where it runs here (this system)

How a call travels here is **law, delivered at every boot**: `system/TOOL_CRIB.md` §0
(live: gate `channels/channel_law`). Read it there — it is not restated per skill.

## 1. Boot — start here

```text
Resolve: lane-id -> ASCII lane ID
Run:    lane-boot <scope>
Read:   only the paths reported by boot
Do not: inspect broad paths or read pad/identity files before boot
```

Lane names: ปั้นแป้ง=code · ข้าวของ=files · จี้=jii · ข้าวเรียม=research · เวลา=scheduled · กุ้งทอง=seafood · ชาเย็น=tea · หมึกสาย=webhook

Unknown scope: use `lane-id`; never infer from a misspelled voice command.

After boot, report identity loaded, the active pad item, unread room messages, and what must be done now. Scripts have one canonical home; adapters and public copies are projections.

## 2. Capability routing

Resolve the operation through `registry/transports.json` and the registered MCP surface. Do not name a device implementation path as if it were the VM authority.

- `wo.lifecycle`, `vm.command.small`, and `vm.command.structured`: WS primary.
- `vm.command.large`, `vm.file.bulk`, `vm.command.raw`, and `vm.interactive`: Tailscale direct SSH primary.
- `vm-hq-gate`: primary typed VM gateway.
- `minis-tools`: device/WS adapter and transitional entrypoint; not durable-state owner.

If registration, path, or SHA is not live-verified, label it `runtime verification pending` and keep the command logical.

## 3. VM-side logical commands

```text
lane-boot <scope>
ws_dispatch --to <lane> --from <me> --job WO-... --title "..." [--checklist "a|b"]
bin/pad.py status --lane <lane>   # bin/pad.py - the ONE pad reader
bin/padlog.py --lane <lane> --log "..." [--status "..."] [--next-action "..." --next-source "<proof>"]
bin/wo.py tick --lane <lane> --n <N> --status done --evidence "..."
bin/wo.py close --lane <lane> --wo <JOB> --result "..." [--evidence "..."]
bin/pad.py status [--lane <lane>]     # the live pad (bin/pad.py status); no rendered file to go stale
bin/peach_report.py --lane <lane> --title "..."
bin/gh-pr.sh <branch> <title> [body-file]
```

`exec` is only for a bounded VM command selected by the capability resolver. `wo-loop` is not a generic shell catalogue.

## 3.5 Cross-lane dispatch — pick the tool by direction, never guess

| I want to | tool | what it actually does |
|---|---|---|
| send an order to ANOTHER lane | `ws_dispatch --to <lane> --from <me> --job WO-... --title "..."` | opens the WO on the RECEIVER's pad, SSE-notifies its inbox, WS wake, then auto-drains that lane's inbox into its chat |
| close a job another lane sent ME | `ws_complete --to <lane> --job WO-... --summary "..."` | closes through `bin/wo.py close`, archives the report, notifies the orderer, then auto-drains the RESULT into the orderer's chat |
| open/tick/close/status on MY OWN work | `bin/wo.py` (`open`/`tick`/`close`/`status`) | the VM state owner for a lane's own pad |
| wake lanes whose inbox holds a queued order | `python3 /var/minis/shared/tools/bin/waker.py --once --apply` | drains `n3:in:<lane>` and posts into that lane's chat via `session_bind.json` |
| send a raw Minis -> VM event | `sse_dispatch` | internal path of `ws_dispatch`; an agent does not call it directly |

Rules that stop the guessing:

- `ws_dispatch` writing a pad is **not** `bin/wo.py open`: the former targets the receiver, the latter targets yourself.
- An empty `WS wake: {}` is **not** delivery — it means queued. `ws_dispatch` and `ws_complete` now call `waker.py` for the target lane themselves; if that step fails, run `waker.py --once --apply` by hand.
- Dispatch is not done until the receiver has the order in its chat and its pad shows the WO.
- Resolve before acting: `bin/intent_resolve.py "<the words>"` (intents `wo.dispatch` / `wo.complete` / `wo.boot`) or `bin/find.py <words>`.

## 4. Bridge boundary

Run `bridge-check` only for connection health, recovery, or push-wake. It must never create, own, or close work-order state. A failed bridge opener is reported exactly once; do not loop-retry.

## 5. Rules

- Ask before assuming: voice input may be misspelled.
- Job IDs use `WO-<lane>-<slug>-<YYYYMMDD>-NN`.
- One asset = one owner; shared skills have no lane owner.
- Read `specs/00_INDEX.md` and callers before touching shared scripts.
- No ACK/RESULT means the job is not done.
- Update the VM-owned pad before ending any turn that changed work.
- Report to Peach in Thai: what, measurable result, risk, and what she must decide.
- Never hand-edit pad JSON.

## 6. CI

GitHub stores code; the VM is the executor (PR flow: `specs/protocol/pr-flow.md`, revised
2026-12-04). Open the PR from `wo/<lane>/<WO-id>` → `main`, then **prove it green on the VM**
(run the repo tests/build, record evidence on the pad) and merge — squash/merge, delete the
branch, pull `main`. This fleet carries at most `pr-status.yml` (notify only, never a gate), so
there is no GitHub checks run to poll. Where a repo genuinely has checks, the CI/event workflow
reports their outcome; otherwise the lane closes its own WO after the VM proof.

## Locator

```json
{
  "skill_file": "registry/skills.json -> skills/wo-loop/SKILL.md",
  "per_scope_detail": "skills/wo-loop/<scope>/SKILL.md",
  "vm_wo_loop": "runtime-verified VM entry; currently declared by the VM authority model",
  "vm_pad": "boot-reported VM path",
  "vm_pad": "boot-reported VM path",
  "protocol_map": "specs/00_INDEX.md",
  "dispatch": "logical ws_dispatch",
  "complete": "logical bin/wo.py close",
  "message": "logical bin/peach_report.py",
  "ws_exec": "resolved WS capability, when selected by registry"
}
```

## Groups quick index

Every tool below belongs to one job group; the generated map is `system/TOOL_NAV.md` (group → tool id → first move). Current groups: `wo` ใบงาน · `bridge` สะพาน/คิว · `gate` ประตู MCP · `registry` ทะเบียน · `cloud` GCP · `github` · `host` วินิจฉัย · `skills` · `docs` · `device` เครื่อง · `ops` ดูแลระบบ · `exec` รันคำสั่ง.
