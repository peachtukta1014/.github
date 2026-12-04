---
name: bridge-check
description: "Probe the VM bridge and, when it is down, run the ONE opener. Use when the app was suspended, a tunnel died, queued events stopped flowing, or Peach says เช็คสะพาน / ต่อสะพาน / เชื่อมสะพาน."
---

# bridge-check

## Where it runs here (this system)

Registered tool/script → gate (`tools_run`, discover with `tools_find`) · shell → `ws_exec` (small/structured)
or `om-ssh` (large/raw/bulk/interactive/root) · device-local → iSH · VM → device → `device_queue`/`device_run`.
Files live on the VM; iSH is a shell, not a store. Law: `system/TOOL_CRIB.md` §0 · gate `channels/channel_law`.

**This skill:** probe via gate `tools_run {"id":"tools.bin.bridge-check"}` or minis-tools `bridge_check`;
the opener is a **device script that runs on the phone** — `/var/minis/shared/tools/bin/bridge_open_event.sh`
(wrapper) → `bridge_open_event.py` (the work). It reaches the VM only for the two things a phone cannot
do by itself: restarting a service and writing Firestore. No daemon, no loop, one shot.

Two halves, one skill. **Probe** answers "is the path alive?"; **opener** reopens it and **drains what
was piling up while it was closed**. Neither writes a pad, a room or a work order — the bridge carries
messages, it does not hold state.

## What is alive today (2026-12-04, WO-jii-BRIDGEFIX)

| half | where it runs | how you call it | what you get |
|---|---|---|---|
| probe | VM | MCP tool `bridge_check` (server `minis-tools`) or `tools_run bin.bridge-check` | JSON `{"bridge":"ok"}` plus `hq_core`, `services`, `mesh_heartbeat`, `lanes`, `device_reachable` |
| opener | **device (iSH)** | `bash /var/minis/shared/tools/bin/bridge_open_event.sh` (or registry tool `bridge_open_event`) | one verdict line: `bridge healthy; no action …`, `HEALED: …`, `FAILED: …` |

Older docs said "the opener is a thin forwarder to the VM". That was true until 2026-12-04 and it hid
the real bug: reopening the bridge did **not** drain the lane inbox, so a dispatch could sit `queued`
for hours while every probe looked green.

## What the opener actually does (in this order, once)

1. starts the device exec worker (the only VM → device path), idempotent;
2. probes hq-core health over the ws tunnel; restarts hq-core over SSH **only if dead**;
3. probes the ws-bridge listener on 4301; restarts it over SSH **only if dead**;
4. **drains each lane's inbox and pushes it into that lane's chat** (`waker.py --once --apply`) —
   the delivery step that used to be missing;
5. marks those rows `delivered` in `mesh_messages` (`bin/mesh_mark.py`) so `mesh_stats` stops
   reporting phantom queued work;
6. publishes the on-demand heartbeat (`bin/mesh_watch.py --beat-only`);
7. prints exactly one verdict.

## After the opener: the woken lane boots FIRST

The wake message begins with `[BOOT FIRST]`. A lane that wakes must load its identity through the
door (`agent_boot <lane>` / `bin/om-boot <lane>`) **before its first action** — a wake is not
permission to skip the boot.

## When to run

Run **once** when any of these is true:

- the app was backgrounded or killed and the chat went quiet;
- a wake alert arrived in the inbox;
- the WS tunnel or the SSE path stopped delivering events;
- Peach asks to check / reopen the bridge.

Do not run it on a timer, and do not run it twice to be sure.

## The four steps

1. **Probe.** Call `bridge_check`. Read all sub-checks, not just `bridge`.
   - `lanes.missing_pad` non-empty → a data problem, not a bridge problem; report it, do not fix it here.
   - `services` with anything not `active` → name the service; the opener restarts only hq-core and ws-bridge.
2. **Decide.** Everything green **and** `queuedByRecipient` empty → report `bridge healthy; no action` and stop.
   Green probe with queued rows is **not** healthy: something has not been delivered — run the opener.
3. **Open.** Call the opener **once**, on the device. Use its verdict verbatim.
4. **Report.** One line with the verdict plus the `delivered=` / `still queued:` tail it printed.

## Reading the dispatch result honestly

`ws_dispatch` step `[3/6] WS wake:` is delivery proof only when it is **non-empty**. An empty
`{}` means "queued, not delivered" (the chat was asleep) — the JSON now says
`"delivery": "queued-not-delivered"` in that case. Do not read HTTP 201 from the SSE step as
"the lane has it": the SSE lands on the VM door, the device still has to drain.

## Verdicts you may report

- `bridge healthy; no action` — probe green, queue empty, nothing was done.
- `HEALED: <what the opener said>` — the opener ran and the path is up (it also lists `delivered=`).
- `FAILED: <exact opener line>` — the opener ran and did not heal it. Do not retry in the same turn.
- `UNKNOWN: probe unavailable` — the probe itself could not run (VM unreachable). Stop and say so.

## Never

- Never retry in a loop or start a keep-alive daemon: the opener is one shot by design.
- Never claim healthy without fresh probe output from this turn.
- Never write a pad, a room entry or a work order as part of a bridge check.
- Never invent a host, URL, token or device path — the registry is the only place those live
  (`registry/transports.json`, `registry/device_tools.json`).

## What to leave behind

Nothing durable: a wake is an operation, not a fact. If the path kept dying, that is a lesson for
the room (`bin/room post team --from <lane> --kind note "…"`) — not a pad entry and not a new file.
