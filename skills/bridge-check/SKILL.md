---
name: bridge-check
description: "Probe the VM bridge and, when it is down, run the ONE opener. Use when the app was suspended, a tunnel died, queued events stopped flowing, or Peach says เช็คสะพาน / ต่อสะพาน / เชื่อมสะพาน."
---

# bridge-check

## Where it runs — directly on iSH, no gate hop, not pulled to the VM

Every script in this skill — **both the probe and the opener — runs on the device (iOS iSH) as one
unit**. Call it straight through `shell_execute` on iSH itself. Do not go to the gate (`tools_run`)
and do not pull it to run on the VM. In the registry (`registry/device_tools.json`) this script is
`host: ish`.

- Code that actually runs: `/var/minis/shared/tools/bin/bridge_open_event.sh` (wrapper) → `bridge_open_event.py`
- Runs on **your device**, straight through the iSH shell (what `shell_execute` uses). No gate hop, no VM pull.
- It only reaches the VM for the two things a phone cannot do by itself: restarting a service (`hq-core` / `ws-bridge`)
  and writing Firestore — and the script does that itself internally (via ws_exec / om-ssh), not by us ordering it through the gate.

No daemon, no loop, one shot. Two halves in one skill: **probe** answers "is the path alive?"; the
**opener** reopens it and **drains what was piling up while it was closed**. Both live in one script on the
same device. Neither writes a pad, a room or a work order — the bridge carries messages, it does not hold state.

## How to run it (the ONE way, no other)

```bash
bash /var/minis/shared/tools/bin/bridge_open_event.sh
```

Run it through `shell_execute` directly on iSH. Run it **once**, then report the single-line verdict verbatim.

What the script does, in order (once):

1. starts the device exec worker (the only VM → device path), idempotent;
2. probes `hq-core` health over the ws tunnel; restarts it over SSH **only if dead**;
3. probes the `ws-bridge` listener on 4301; restarts it over SSH **only if dead**;
4. **drains each lane's inbox and pushes it into that lane's chat** (`waker.py --once --apply`) —
   the delivery step that used to be missing, the reason a dispatch could sit queued for hours;
5. marks those rows `delivered` in `mesh_messages` (`bin/mesh_mark.py`) so stats match reality;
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

1. **Run.** Call `bash /var/minis/shared/tools/bin/bridge_open_event.sh` directly on iSH
   (through `shell_execute`). Run it once.
2. **Read the verdict.** Note the verdict plus the `delivered=` / `still queued:` tail it printed.
   - data issues (`lanes.missing_pad` etc.) = a data problem, not a bridge problem; report it, do not fix it here.
   - any service not `active` → name the service; the opener restarts only `hq-core` and `ws-bridge`.
3. **Report.** One line with the verdict verbatim plus the delivered/queued tail.
4. If the result is `HEALED` or `FAILED` → the drained work wakes that lane; follow the boot-first rule.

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
- **Never run it through the gate `tools_run` or pull it onto the VM** — this script is a device/iSH script; iSH is enough.

## What to leave behind

Nothing durable: a wake is an operation, not a fact. If the path kept dying, that is a lesson for
the room (`bin/room post team --from <lane> --kind note "…"`) — not a pad entry and not a new file.

minis_url: minis://skills/bridge-check/SKILL.md