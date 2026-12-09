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

## 2.5 The device tool set (iSH) — call these, not raw VM commands

Every pad/WO operation exists once, as a VM script (`bin/wo.py`, `bin/pad.py`,
`bin/pad_item.py`, `bin/padlog.py`, `bin/room`). The device carries a thin tool over WS;
the data always travels to the VM script through MCP. Do not fork a script onto the phone.

| device tool (minis-tools MCP) | one VM implementation | what it does |
|---|---|---|
| `wo_open` | `bin/wo.py open` | open a WO on a lane pad + fan-out SSE |
| `wo_close` | `bin/wo.py close` | close with evidence + fan-out |
| `wo_tick` | `bin/wo.py tick` | tick checklist items on the active WO |
| `wo_status` | `bin/wo.py status` | read WO state computed from pads |
| `pad_status` | `bin/pad.py status` | read one lane pad |
| `pad_item` | `bin/pad_item.py` | close/patch one checklist item |
| `pad_log` | `bin/padlog.py` | append log / status / next action |
| `room_post` | `bin/room post` | post a room message (its fan-out wakes lanes) |

Same scripts are exposed typed through `vm-hq-gate` → `tools_run` (ids `bin.wo`,
`bin.pad`, `bin.pad_item`, `bin.padlog`). Pad files themselves never leave the VM:
`lanes/<lane>/scratchpad.json` is the state, the device tool is only the hand.

## 2.6 Asking and discussing with the team — always over SSE

A question is a message, not a shell call. Talk to the team through the same one wire the
work uses, so the answer lands in a lane chat and is recorded.

| I want to | call | lands where |
|---|---|---|
| ask ONE lane a spec question | `room_post` with `to=<lane>`, `kind=ask` | that lane's room + inbox → its chat |
| answer a lane | `room_post` with `to=<lane>`, `kind=note` | same, back to the asker |
| tell the whole team | `room_post` with `to=all` | team room + every lane's inbox |
| send a typed envelope directly | `sse_dispatch` (device tool) | the target lane inbox only |

Rules:

- Ask with a job id when the question belongs to a WO (`WO-...`), so the answer can be attached to it.
- Every drained envelope is archived first: `lanes/_mesh/inbox-archive/<lane>.jsonl` keeps the raw body (with `mesh_id`), so a question or an answer is always recoverable after the chat has moved on.
- Do not wait in a loop: post the ask, then continue your own work. The reply arrives as a lane
  delivery (`[waker] ... from <lane>`) and the same text is in the room for the record.
- A question never opens or closes work by itself. If the answer changes scope, update the WO.
- Everything that must last is on the VM: the room file is the record, the pad is the state.

## 3. VM-side logical commands

```text
lane-boot <scope>
sse_dispatch --to <lane> --from <me> --job WO-... --title "..." [--checklist "a|b"]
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
| send an order to ANOTHER lane | `sse_dispatch --to <lane> --from <me> --job WO-... --title "..."` | opens the WO on the RECEIVER's pad, SSE-notifies its inbox, WS wake, then auto-drains that lane's inbox into its chat |
| close a job another lane sent ME | `sse_dispatch --to <lane> --job WO-... --summary "..."` | closes through `bin/wo.py close`, archives the report, notifies the orderer, then auto-drains the RESULT into the orderer's chat |
| open/tick/close/status on MY OWN work | `bin/wo.py` (`open`/`tick`/`close`/`status`) | the VM state owner for a lane's own pad |
| wake lanes whose inbox holds a queued order | `python3 /var/minis/shared/tools/bin/waker.py --once --apply` | drains `n3:in:<lane>` and posts into that lane's chat via `session_bind.json` |
| send a raw Minis -> VM event | `sse_dispatch` | internal path of `sse_dispatch`; an agent does not call it directly |

Rules that stop the guessing:

- `sse_dispatch` writing a pad is **not** `bin/wo.py open`: the former targets the receiver, the latter targets yourself.
- An empty `WS wake: {}` is **not** delivery — it means queued. `sse_dispatch` and `sse_dispatch` now call `waker.py` for the target lane themselves; if that step fails, run `waker.py --once --apply` by hand.
- Dispatch is not done until the receiver has the order in its chat and its pad shows the WO.
- Resolve before acting: `bin/intent_resolve.py "<the words>"` (intents `wo.dispatch` / `wo.complete` / `wo.boot`) or `bin/find.py <words>`.

## 3.6 Every order is answered — ACK when you start, RESULT when you close

An order is not delivered until the ordering lane hears back. Both replies go to the lane
that ordered the work (`open_orders[i].from`), never to a fixed hub.

| moment | what happens | where it comes from |
|---|---|---|
| the order is opened | the wake text names the ordering lane and asks for the reply | `bin/wo.py open` fan-out |
| the receiver starts | the first pad write that says `working` posts one `ack` line to the ordering lane and stamps `acked_at` (a failed post retries next time) | `bin/padlog.py --status working` |
| the work is closed | a `RESULT` envelope goes back to the ordering lane with the result and evidence | `bin/wo.py close` |

- The ordering lane is `--from` on `open`: when Peach ordered it, the ack/result go to the team room (`to=all`), because Peach has no lane inbox.
- Never chase a lane for an ack in chat: if `acked_at` is empty, the lane has not started, and that is a fact worth reporting, not a message to resend.
- A test order must use a scratch pad or the lane's own pad — never a real lane's queue.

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
  "dispatch": "logical sse_dispatch",
  "complete": "logical bin/wo.py close",
  "message": "logical bin/peach_report.py",
  "ws_exec": "resolved WS capability, when selected by registry"
}
```

## Groups quick index

Every tool below belongs to one job group; the generated map is `system/TOOL_NAV.md` (group → tool id → first move). Current groups: `wo` ใบงาน · `bridge` สะพาน/คิว · `gate` ประตู MCP · `registry` ทะเบียน · `cloud` GCP · `github` · `host` วินิจฉัย · `skills` · `docs` · `device` เครื่อง · `ops` ดูแลระบบ · `exec` รันคำสั่ง.
