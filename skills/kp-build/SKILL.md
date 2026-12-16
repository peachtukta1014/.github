---
name: kp-build
description: "Build king-prawn on the device (iSH) with source pulled from the VM — the one build route for every lane. Use when asked to build, rebuild, preview or re-serve the app, or when the UI must be checked against fresh code."
---

# kp-build — device build, VM source

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

**Policy (Peach 2026-12-09):** iSH is the primary work surface. Source, records and work
orders live on the VM. Access the VM through `om-ssh` / `ws_exec` / the MCP gate, but run
the build on the device.

## Use the program that exists

```sh
/var/minis/shared/tools/bin/kp-build --serve
```

| flag | effect |
|---|---|
| (none) | sync source from VM, build, refresh `dist-e2e` |
| `--serve` | also (re)start the static server and print the URL |
| `--sync-only` | refresh the source tree only |
| `--pwa` | also generate the service worker (fails under iSH — see limits) |
| `--app <name>` | build another workspace app (default `app-shell`) |

Output lands in `/var/minis/shared/king-prawn/dist-e2e`; the server is
`http://127.0.0.1:8765/?v=<random>#/pos` (`#/billing`, `#/line`, `#/settings`).

## Where things are

- VM repo (primary working copy): `$KP_APP`
- GitHub `the app repo`: **backup copy only**, pushed up after the work
- deploy input: VM `apps/<app>/dist` (`kp-build --upload`) → `bin/deploy-<target>.sh` on the VM
- device source copy: `/var/minis/shared/king-prawn/build` (disposable)
- dist + server: `/var/minis/shared/king-prawn/{dist-e2e,serve.sh}`
- evidence: VM `logs/status/kp_build.jsonl` (one JSON line per build)
- runbook: VM `system/BUILD_ON_DEVICE.md`

## Rules

1. **Never build on the VM for a device check.** The VM holds the truth; the device runs it.
2. **Do not edit the shared build folder** — sync + rebuild instead.
3. **Verify by reading, not re-running**: read `logs/status/kp_build.jsonl` for the last
   `{git, app, ts}` instead of rebuilding to prove a build happened.
4. Service-worker generation is expected to fail under iSH; build without `--pwa` and say so
   in the report rather than pretending the SW shipped.
5. Shell work that touches the VM goes through `om-ssh` or `ws_exec`; one tunnel, no per-command ports.

## Evidence to quote in a report

```
git <sha> · app <app> · dist /var/minis/shared/king-prawn/dist-e2e · served 127.0.0.1:8765
```

## Where the work lives (Peach 2026-12-09)

- **VM + device = where the work happens.** The VM runs the deploy scripts to the live target.
- **GitHub = backup only.** Source is pushed up there afterwards; it is not the working copy
  and it plays no part in deploying. No GitHub Actions.
- Build on the device, upload the dist with kp-build --upload, then deploy from the VM.
