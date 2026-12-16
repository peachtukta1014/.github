---
name: wo-loop
description: "The lane work loop: the MCP doors that open/tick/close work orders, write pads and post room messages, plus ACK/RESULT discipline and closeout. Boot is lane-boot; bridge health is bridge-check."
---

# wo-loop

## Where it runs here (this system)

How a call travels here is **law, delivered at every boot**: `system/TOOL_CRIB.md` §0
(live: gate `channels/channel_law`). Read it there — it is not restated per skill.

## Ownership — one fact, one home

| this skill owns | this skill does NOT own |
|---|---|
| the doors that change VM state (WO, pad, room) | boot, identity, trigger words → `lane-boot` |
| dispatch direction, ACK/RESULT, closeout with evidence | probe and opener of the bridge → `bridge-check` |
| the PR / close branch of a work order | generic shell work → direct exec (MCP never runs shell) |

Raw command forms are **not** listed here. There is exactly one table — the doors — and that
is the only way state is touched.

## 1. Boot first

Booting is `lane-boot`'s job: `agent_boot {"lane":"<lane>"}` (lane required, no default) on the
device; `bash bin/om-boot <lane>` only from a VM shell — the same one program, never a second door.
Never read a pad, a board row or a room file before boot has printed its resume block.

## 1.1 When พี่พีช orders the work — she is `peach`, not a lane

She has no pad and no lane inbox, so her order is recorded differently:

| step | what happens |
|---|---|
| open | the order is opened on the **receiving** lane's pad with `from=peach` (device door `wo_open` with `from`, or `tools_run bin.wo --from peach`) |
| start | the lane's first `working` pad write auto-posts ONE `ack` - to `all` when the opener is peach, to the ordering lane otherwise (see S5); never hand-post an ack to `owner`/`peach` |
| close | `RESULT ... ` goes to the room `team` addressed to **`owner`**, and wakes nobody — a wake to `peach` would never land |

Rules that keep it clean:

- A lane that relays her order **never uses its own name as `from`**; otherwise the ACK/RESULT
  lands in the relayer's chat and she loses the answer.
- The relay is still the lane's own door call: `wo_open` on the receiver's pad, then a
  `room_post` note naming the WO id. Never open a second WO for work that is already open —
  send a message instead.
- The close sheet stores `result_to`, `opener` and `origin_notify`, so the archive itself
  proves who was told (no need to trust the chat).
- Result proof: the room line `to=owner` (kind `done`) is the record; `result_to` in the close
  JSON is where it went. Nothing is polled.
- If she ordered inside a lane's own chat, that lane opens with `--from peach` and closes itself
  the same way.

### Parameter reference - `owner`/`peach` are record addresses, never lane targets

`peach` (order opener) and `owner` (room addressee) are NOT lanes: no pad, no inbox, no
`session_bind` entry. Using either as a lane-style target makes the reply/wake land wrong or
nowhere. The recipient of every call is fixed by the field below - pick params by this table,
never by intuition:

| call | correct params for a peach order | never do this |
|---|---|---|
| open (`wo_open` / `bin.wo open`) | `to`/`--lane` = the **receiving lane**; `from`/`--from` = `peach` (the opener) | `from` = the relaying lane's own name - ACK/RESULT then wake the relayer, not the record |
| start (first `working` pad write, `bin.padlog`) | no recipient param exists: the script auto-posts the ack - `--to all` (kind `ack`) if opener is peach, `--to <ordering lane>` otherwise | hand-posting an ack with `--to owner` or `--to peach` |
| close (`wo_close` / `bin.wo close`) | `to`/`--lane` = **your own lane** (the pad being closed - NOT the recipient), `job`/`--wo`, `summary`/`--result`, `evidence`. There is no recipient/`--from` param: the opener is read from the pad (`active_task.from`), `reply_target` maps a non-lane opener to `owner`, and the RESULT room line is posted `--to owner --kind done` with the wake intentionally skipped | `to=owner`/`to=peach` on close (unknown lane), or expecting a wake - proof is `result_to`/`origin_notify` in the close JSON + sheet |
| room (`room_post` / `bin/room post`) | `--to owner` (`--to peach` is normalized to `owner`) = room record only; `--to all` = broadcast record only (no per-lane push - lanes read it at boot/unread). Only `--to <real lane>` pushes via `sse_dispatch` | treating `owner`/`all` as a delivery target that wakes someone |
| dispatch (`sse_dispatch`) | `--to` = a real lane id from `registry/channels.json`, always | `--to owner` / `--to peach`: enqueues `n3:in:owner`, marks a dirty lane the waker cannot bind (no session), and strands the wake. A reply to peach is the room line above, never an SSE wake |

## 2. The doors — a pad/WO/room write has exactly one implementation

| I want to | device door (minis-tools MCP) | typed door (gate `tools_run`) | the one VM implementation |
|---|---|---|---|
| open a WO on a lane pad | `wo_open` | `bin.wo` | `bin/wo.py open` |
| tick checklist items | `wo_tick` | `bin.wo` | `bin/wo.py tick` |
| close a WO with evidence | `wo_close` | `bin.wo` | `bin/wo.py close` |
| read WO state | `wo_status` | `bin.wo` | `bin/wo.py status` |
| read one lane pad | `pad_status` | `bin.pad` | `bin/pad.py status` |
| close/patch one checklist item | `pad_item` | `bin.pad_item` | `bin/pad_item.py` |
| append log / status / next action | `pad_log` | `bin.padlog` | `bin/padlog.py` |
| post a room message | `room_post` | `bin.room` | `bin/room post` |

Rules that keep it from drifting:

- **The pad file is the state and it never leaves the VM**: `lanes/<lane>/scratchpad.json`.
  The device tool is only the hand; the VM script is the owner.
- Prefer the device door inside a chat (it fan-outs and wakes lanes); the typed id is for a
  scripted or batch flow. Never invoke `bin/*.py` from the shell to write state.
- `wo_close` needs **both** `from` and `to` (normally the same lane); missing either fails
  with `unknown lane ''`. The ordering lane is `open_orders[i].from`, never a fixed hub.
- A `next_action` is a memo, not a fact: pass its proof (`--next-source`) or mark it verified,
  otherwise it prints as `[UNVERIFIED ...]` at boot.
- Never hand-edit pad JSON.

## 3. Ops with a typed door only — no device tool exists, do not invent one

| want | typed id via `vm-hq-gate` `tools_run` |
|---|---|
| compact / rebuild a pad chain | `bin.pad_compact`, `bin.chain_index` |
| search recorded memory, messages, docs | `bin.memsearch` |
| report to พี่พีช (she has no lane inbox) | `bin.peach_report` — there is no `report_peach` device tool |
| open a PR from `wo/<lane>/<WO-id>` | `bin.gh-pr.sh` |

## 4. Talking to the team — one wire, SSE

A question is a message, not a shell call.

| I want to | call | lands where |
|---|---|---|
| ask ONE lane a spec question | `room_post` `to=<lane>`, `kind=ask` | that lane's room + inbox → its chat |
| answer a lane | `room_post` `to=<lane>`, `kind=note` | same, back to the asker |
| tell the whole team | `room_post` `to=all` | team room record only - NO per-lane push (lanes read it at boot/unread); use a directed `to=<lane>` line when a push is needed |
| send a typed envelope directly | `sse_dispatch` (device tool) | the target lane's inbox only |

- Attach the job id (`WO-...`) when the question belongs to a work order, so the answer can
  be filed against it.
- A delivery marks its lane in the wake set (`n3:wake:dirty`) and queues **one** wake job;
  a burst of messages therefore costs one run, never one race per message
  (see `system/DELIVERY_QUEUES.md` for the six layers).
- Every consumed envelope is archived first in
  `lanes/_mesh/inbox-archive/<lane>.jsonl` (raw body + `mesh_id`), so a question is recoverable.
- Do not wait in a loop: post the ask and carry on. The reply arrives as a lane delivery
  (`[waker] ... from <lane>`) and the same text sits in the room for the record.
- A question never opens or closes work. If the answer changes scope, update the WO.

## 4.1 How a message actually reaches the other chat — the write is the trigger

1. `room_post` -> `bin/room post` appends the record **and** hands the same text to the one
   ingest door `bin/gate/sse_dispatch.py`, once per addressed lane (the sender is skipped, so a
   lane never echoes to itself).
2. The door writes a wo/1 envelope (`type=NOTE`) and stamps a 24 h dedupe key
   `(wo_id = message id, task, lane)`: a repeat answers `duplicate: true` and is never routed twice.
3. The envelope is queued in the lane's inbox (Redis `n3:in:<lane>`) and a **wake job** is put on
   the device queue.
4. The device worker (already running on iSH) pops that job and runs
   `waker.py --apply --lane <lane>`, which posts the pending items into that lane's chat
   using `session_bind.json`.
5. `delivery: queued-not-delivered` is the honest answer: the message exists, the chat does not
   have it yet. Delivery proof is the lane's chat or `lanes/_mesh/inbox-archive/<lane>.jsonl`,
   never the HTTP 201.

**No timer, no poll loop.** The write is what wakes the receiver; the only sweep is the bridge
opener (`bridge-check`), which drains what piled up while the bridge was down.

## 5. Every order is answered — ACK when you start, RESULT when you close

| moment | what happens | emitted by |
|---|---|---|
| the order is opened | the wake text names the ordering lane and asks for the reply | `bin/wo.py open` fan-out |
| the receiver starts | the first pad write with `working` posts one `ack` line and stamps `acked_at` | `bin/padlog.py --status working` |
| the work is closed | a `RESULT` envelope with result + evidence goes back to the ordering lane - or, when peach ordered it, a room line `to=owner` (kind `done`) with **no wake** (record only, S1.1) | `bin/wo.py close` |

- When peach ordered the work, ACK and RESULT are **not** the same address: **ACK -> room `to=all`**
  (kind `ack`, auto-posted by the first `working` pad write in `bin/padlog.py`); **RESULT -> room
  `to=owner`** (kind `done`, posted by `bin/wo.py close` via `notify_origin`, wake intentionally
  skipped). She has no inbox/session bind, so neither is a wake - the room lines plus
  `acked_at` / `result_to` are the record. Never hand-route either to `peach` as if she were a lane.
- Never chase a lane for an ack in chat: an empty `acked_at` means the lane has not started,
  and that is a fact to report, not a message to resend.
- A test order uses a scratch pad or the lane's own pad — never a real lane's queue.

## 6. Dispatch direction — pick by who owns the state

| I want to | door | what it actually does |
|---|---|---|
| order ANOTHER lane | `sse_dispatch` `to=<lane>`, `job=WO-...` | opens the WO on the receiver's pad, notifies its inbox, wakes it, then drains into its chat |
| close a job another lane sent me | `sse_dispatch` `to=<lane>`, `job=WO-...`, summary | closes via `bin/wo.py close`, archives the report, notifies the orderer, drains the RESULT back |
| open/tick/close my OWN work | `wo_open` / `wo_tick` / `wo_close` | the VM state owner for my own pad |

- Writing a pad through `sse_dispatch` is **not** `wo_open`: the former targets the receiver,
  the latter targets yourself.
- An empty `WS wake: {}` is **not** delivery — it means queued. The doors call the waker for
  the target themselves; if that step fails, run one `bridge-check` and report it.
- Dispatch is not done until the receiver has the order in its chat and its pad shows the WO.
- Resolve before acting: `bin/intent_resolve.py "<the words>"` or `bin.find.py <words>`.

## 7. Bridge boundary

`bridge-check` is the only place the bridge is probed or reopened. Run it once when it is
needed, report the verdict verbatim, never loop-retry, and never let a bridge action create,
own or close work-order state.

## 8. Rules

- Ask before assuming: voice input may be misspelled.
- Job IDs: `WO-<lane>-<slug>-<YYYYMMDD>-NN`.
- One asset, one owner; a shared skill has no lane owner.
- Read `specs/00_INDEX.md` and the callers before touching a shared script.
- No ACK/RESULT means the job is not done.
- Update the VM-owned pad before ending any turn that changed work.
- Report to พี่พีช in Thai: what, measurable result, risk, and what she must decide.
- Only a lane closes its own work order, and only with evidence.

## 9. CI — code in GitHub, proof on the VM

PR flow: `specs/protocol/pr-flow.md` (revised 2026-12-04). Branch `wo/<lane>/<WO-id>` → `main`,
then **prove it green on the VM** (run the repo tests/build, record the evidence on the pad) and
merge, squash/merge, delete the branch, pull `main`. This fleet carries at most `pr-status.yml`
(notify only, never a gate), so there are no GitHub checks to poll; where a repo genuinely has
checks, the CI event workflow reports their outcome and the lane closes its own WO after the
VM proof.

## Locator

```json
{
  "skill_file": "registry/skills.json -> skills/wo-loop/SKILL.md",
  "per_scope_detail": "skills/wo-loop/<scope>/SKILL.md",
  "vm_wo_loop": "runtime-verified VM entry; declared by the VM authority model",
  "vm_pad": "boot-reported VM path",
  "protocol_map": "specs/00_INDEX.md",
  "doors": "minis-tools MCP (chat) / vm-hq-gate tools_run (scripted)",
  "ws_exec": "resolved WS capability, when selected by registry"
}
```

## Groups quick index

Every tool below belongs to one job group; the generated map is `system/TOOL_NAV.md` (group → tool id → first move). Current groups: `wo` ใบงาน · `bridge` สะพาน/คิว · `gate` ประตู MCP · `registry` ทะเบียน · `cloud` GCP · `github` · `host` วินิจฉัย · `skills` · `docs` · `device` เครื่อง · `ops` ดูแลระบบ · `exec` รันคำสั่ง.

minis_url: minis://skills/wo-loop/SKILL.md
