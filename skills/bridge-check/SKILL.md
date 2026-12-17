---
name: bridge-check
description: "Probe the VM bridge and, when it is down, run the ONE opener. Use when the app was suspended, a tunnel died, queued events stopped flowing, or Peach says เช็คสะพาน / ต่อสะพาน / เชื่อมสะพาน."
---

# bridge-check

## The wire it protects (Peach 2026-12-17)

The bridge carries **one long-lived WS session**: `ws_exec` rides a single `ssh -L`
opened by `ws_tunnel.py`; every call after that is a local HTTP POST with no new SSH
handshake (measured: 8 `ws_exec` = 0 new sshd logins, ~1.8 s each; 8 `om-ssh` = 8
logins, ~3.0 s each). Keepalive (`15s × 8` + TCPKeepAlive) only holds a live process —
the **health probe is the decider**. If the app was killed the `ssh -N` dies with it;
this opener is the single restart, then all lanes reuse it. A local port stuck in iSH
is handled by the tunnel's port stretch, published at `/tmp/ws_tunnel.port`.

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

## What the script does, in order (once)

1. starts the device exec worker (the only VM → device path), idempotent;
2. probes `hq-core` health over the ws tunnel; restarts it over SSH **only if dead**;
3. probes the `ws-bridge` listener on 4301; restarts it over SSH **only if dead**;
4. **drains each lane's inbox and pushes it into that lane's chat** (`waker.py --apply`) —
   since 2026-12-05 deliveries are **event-driven**: the doors (`sse_dispatch` etc.) put a devq wake
   job on 2xx, the device worker BRPOPs it and `waker` pushes into the chat right away. The opener's
   drain stays as the safety net that catches anything that piled up while the bridge was closed;
5. marks those rows `delivered` in `mesh_messages` (`bin/mesh_mark.py`) so stats match reality;
6. publishes the on-demand heartbeat (`bin/mesh_watch.py --beat-only`) — **verdict must never say
   healthy with a stale heartbeat** (this used to fail silently via an unset `$VM_REPO`). The VM root is one
name now — `$HQ_ROOT`, exported by `ws-bridge.service` and `/etc/profile.d/10-hq-root.sh` — so remote
commands say `cd $HQ_ROOT`, never a literal absolute VM path (code literals are drift: `bin/drift_device.sh`);
7. prints exactly one verdict — **every branch always carries `queued=` and `heartbeat=`**.

## After the opener: the woken lane boots FIRST

The wake message begins with `[BOOT FIRST]`. A lane that wakes must load its identity through the
one door (`agent_boot {"lane":"<lane>"}`; the program inside is `bin/om-boot <lane>`) **before its first action** — a wake is not
permission to skip the boot.

## When to run

Run **once** when any of these is true:

- the app was backgrounded or killed and the chat went quiet;
- a wake alert arrived in the inbox;
- the WS tunnel or the SSE path stopped delivering events;
- Peach asks to check / reopen the bridge.

Do not run it on a timer, and do not run it twice to be sure.

## Reporting the result

This skill is the **single owner of bridge policy**: `wo-loop` §7 and `lane-boot` §5 point here
instead of restating it.

1. **Read the verdict.** Note the verdict plus the `queued=` / `heartbeat=` tail it printed
   (and `delivered=` / `still queued:` when there was anything to drain).
   - data issues (`lanes.missing_pad` etc.) = a data problem, not a bridge problem; report it, do not fix it here.
   - any service not `active` → name the service; the opener restarts only `hq-core` and `ws-bridge`.
2. **Report.** One line with the verdict verbatim plus the queued/heartbeat tail.
3. If the result is `HEALED` or `FAILED` → the drained work wakes that lane; follow the boot-first rule.

## Reading the dispatch result honestly

`sse_dispatch` step `[3/6] WS wake:` is delivery proof only when it is **non-empty**. An empty
`{}` means "queued, not delivered" (the chat was asleep) — the JSON now says
`"delivery": "queued-not-delivered"` in that case. Do not read HTTP 201 from the SSE step as
"the lane has it": the SSE lands on the VM door, the device still has to deliver (the queued wake job normally does this in seconds).

## Verdicts you may report

- `bridge healthy; no action (queued=N · heartbeat=published)` — probe green, queue empty, nothing was done.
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
the room (`room_post` `to=all`, `kind=note`) — not a pad entry and not a new file.
