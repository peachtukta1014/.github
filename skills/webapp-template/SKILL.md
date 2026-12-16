---
name: webapp-template
description: "Vite + React 19 + TypeScript + Tailwind v4 + shadcn/ui starter, adapted to the HQ split: scaffold and build on the device, canonical source and deploy on the VM. Use when creating a new web app, dashboard or interactive interface."
allowed-tools: [shell_execute, browser_use, file_write, file_edit, file_read]
tags: [7. Devices + UI, vm, KEEP, imported]
---

# Webapp Template

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

Opinionated starter for a new web app: Vite + React 19 + TypeScript +
Tailwind CSS v4 + shadcn/ui (New York). Keep the ordered setup below — steps
3, 6 and 7 are load-bearing — but run every step on its real host.

**Announce at start:** scaffold on device, source + deploy on VM.

## Where it runs here

- **Edits / builds / tests = device (iSH).** Scaffold, `npm install`, `vite
  build` and the preview server run in the iSH shell. Use the `kp-build`
  skill for the king-prawn app (`/var/minis/shared/tools/bin/kp-build`,
  `--app <workspace>` for any other `vite.config.js` workspace); see
  `system/BUILD_ON_DEVICE.md` on the VM.
- **Canonical files / records = VM.** Source, registry entries, pads and
  evidence live in `$HQ_ROOT` (HQ) and the app repo
  (`$KP_APP`). Read/write them with `ws_exec` only — e.g.
  `python3 /var/minis/shared/tools/bin/ws_exec.py --script /tmp/x.sh`.
- **Deploy = VM only.** Through `registry/deploy_targets.json` +
  `bin/deploy-*.sh` run on the VM (see Step 9). Never from the device, never
  from GitHub Actions. Secrets are read on the VM from `$HQ_VAULT/`.
- **Never** clone a repo into `/var/minis/workspace` to look at code (the
  only sanctioned device clone is `kp-build`'s own scratch sync), and never
  `apk add` / `npm i -g` to "try" a skill. Check `which <tool>` first.

Measured toolchain (2026-12-10): device node v22.23.5 / npm 10.9.1;
VM node v22.22.1 / npm 9.2.0; `corepack` 0.24.0 on the VM only; **pnpm absent
on both** — use npm unless corepack is enabled first (`corepack enable` +
`corepack prepare pnpm@latest --activate`, device: only when the task needs
pnpm, never as a try-it), or check `which pnpm` before promising it.

## When to use

New web app from scratch, "what stack?", dashboard / interactive tool /
content site, or a Vite workspace to add to an existing app repo.

## Complexity -> stack variation

Pick one; all share the core stack (TanStack Router + Query, react-hook-form
+ Zod, Tailwind v4, shadcn/ui, Lucide, Motion, Sonner, CVA/clsx/tailwind-merge,
react-error-boundary, next-themes):

| Level | Variation | Adds |
|---|---|---|
| Micro tool / light app | default | nothing — `references/stacks.md` |
| Content showcase | content | `marked` |
| Data dashboard | dashboard | Recharts, date-fns |
| Complex app (CRM, multi-view) | complex | Zustand, date-fns |

## Ordered setup (do not reorder)

Run in the device shell, in the `kp-build` scratch tree or a fresh device
workspace — never a cloned copy of a VM/GitHub repo under `/var/minis/workspace`.
Sync the finished source up to the VM with `ws_exec` afterwards.

1. **Check the toolchain first:** `node -v && npm -v && (pnpm -v || true)`.
   Node 18+ required (measured 22.x above). If `node` is missing: `apk add
   nodejs npm` in iSH (a task requirement, not a skill trial).
2. **Scaffold:** `npm create vite@latest my-app --template react-ts`
   (pnpm form `pnpm create vite@latest my-app --template react-ts` only if
   pnpm was verified in step 1).
3. **Install + tooling:** `npm install`;
   `npm i -D tailwindcss @tailwindcss/vite @biomejs/biome @tanstack/router-plugin`.
4. **Configure TS path aliases BEFORE shadcn** (`@/* -> ./src/*`) in BOTH
   `tsconfig.json` and `tsconfig.app.json`, and the same `@` alias in
   `vite.config.ts`:

   ```ts
   import { defineConfig } from 'vite'
   import react from '@vitejs/plugin-react'
   import tailwindcss from '@tailwindcss/vite'
   import { TanStackRouterVite } from '@tanstack/router-plugin/vite'
   import path from 'path'

   export default defineConfig({
     plugins: [TanStackRouterVite(), react(), tailwindcss()],
     resolve: { alias: { '@': path.resolve(__dirname, './src') } },
   })
   ```

5. **Init shadcn** (now succeeds): `npx shadcn@latest init` (New York style).
6. **Install shadcn components BEFORE writing any custom component** that
   imports them: `npx shadcn@latest add button card input form dialog avatar
   badge separator`. Verify `ls src/components/ui/` lists them. Writing the
   consumer first is the classic self-inflicted TS error.
7. **Add packages:** `npm i @tanstack/react-router @tanstack/react-query
   lucide-react motion sonner react-hook-form zod @hookform/resolvers clsx
   tailwind-merge class-variance-authority react-error-boundary next-themes`
   (+ the variation's adds from the table above).
8. **Write code:** routes (`src/routes/__root.tsx`), OKLCH theme variables in
   `src/index.css` (`@import 'tailwindcss';` — Tailwind v4 syntax; `@tailwind`
   directives are v3), error boundary, responsive mobile-first layout. Single
   theme by default; WCAG AA contrast (4.5:1 normal, 3:1 large text).
9. **Build + preview on device:** for king-prawn use `kp-build`
   (`kp-build --serve`, preview `http://127.0.0.1:8765/?v=<random>#/<route>`;
   `--pwa` service-worker generation fails under iSH — build without it and
   say so). For a standalone app: `npm run build` + device static server.
   Evidence: quote git sha + dist path; the build line lands in VM
   `logs/status/kp_build.jsonl`.
10. **Sync source up to the VM** (`ws_exec` tar/base64 or `om-ssh`), into the
    app repo on the VM (`$KP_APP`). Canonical source never lives
    only on the phone.
11. **Deploy — VM only.** Confirm the target is registered:
    `registry/deploy_targets.json` entry with a `bin/deploy-<target>.sh`
    handler, then run that handler **on the VM** via `ws_exec`/`om-ssh`
    (the order starts on the device; execution is on the VM):

    ```sh
    # on the VM, in $HQ_ROOT
    python3 -c "import json; d=json.load(open('registry/deploy_targets.json')); print(json.dumps(d['targets']['king-prawn-app'], indent=1))"
    bin/deploy-king-prawn-app.sh --check   # surfaces without touching anything
    bin/deploy-king-prawn-app.sh hosting   # or: all|rules|functions
    ```

    Verified live targets are Firebase surfaces (hosting `chincha-shrimp`,
    Firestore rules, gen2 functions `customers`/`lineOaReceive` on
    `chincha-eeed6`) — there is no registered `gcloud run deploy` (Cloud Run)
    handler as of 2026-12-10. For a genuinely new Cloud Run target: add its
    entry to the registry (generated by `bin/gen_deploy_registry.py` — do not
    hand-edit the JSON) and a `bin/deploy-<target>.sh` that reads secrets
    from `$HQ_VAULT/` on the VM, then run it from the VM. Never
    deploy from the device, never paste a key into a command line, and never
    claim a deploy succeeded without the handler's own output + a live URL
    check (HTTP code).

## Project structure

```
my-app/
  index.html  package.json  tsconfig.json  tsconfig.app.json
  vite.config.ts  biome.json
  src/
    main.tsx  App.tsx  index.css
    components/ui/    # shadcn — generated, do not hand-edit
    components/       # custom components
    hooks/  lib/      # use-mobile.tsx; utils.ts (cn), data.ts
    routes/__root.tsx # TanStack Router
  public/
```

## Performance targets

INP < 200ms · LCP < 2.5s · CLS < 0.1. Levers: React Compiler / memoization,
route lazy-loading + code-splitting, WebP/AVIF + lazy images, variable fonts
with `font-display: swap`. Details: `references/performance-checklist.md`.

## References (kept: 3 of the original 11)

- `references/stacks.md` — the four stack variations, one section each.
- `references/design-system.md` — OKLCH palette discipline, typography and
  component patterns (merged; palettes/typography bloat pruned).
- `references/performance-checklist.md` — Core Web Vitals + build tuning.

Dropped on purpose: the long palette/typography catalogues, the separate
`prd-template.md` and Radix migration guide (Radix is still what shadcn ships;
revisit only on a real migration task), and the four per-stack files
(merged into `references/stacks.md`).

## Troubleshooting

| symptom | do |
|---|---|
| `Cannot find module '@/components/ui/...'` | step 6 was skipped — install components first, then write consumers |
| `shadcn init` validation error | step 4 aliases missing in either tsconfig or vite.config |
| `pnpm: not found` | expected (measured) — use npm, or `corepack` on the VM |
| service worker dies under iSH | rebuild without `--pwa` (see `system/BUILD_ON_DEVICE.md`) |
| stale UI | reopen preview with a fresh `?v=` |
| deploy not registered | no handler in `bin/deploy-*.sh` — register the target first, do not ad-hoc deploy |
