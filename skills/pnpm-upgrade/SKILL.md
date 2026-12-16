---
name: pnpm-upgrade
description: "Supply-chain-safe pnpm bump: preflight the published package and the pnpm/action-setup self-installer, verify npm integrity, align packageManager, pin CI actions to commit SHAs. Activate only when a pnpm bump actually happens."
tags: [2. Dev discipline, vm, KEEP, imported]
---

# pnpm Upgrade

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

Activate **only when a pnpm bump actually happens** — not for routine work
in a pnpm project. Run every command from the target repo root **on the VM**.

## Where it runs here

- **Device (iSH/phone): scratch only** — never clone a repo into
  `/var/minis/workspace`; never install pnpm/deps just to try this skill.
- **VM (`$HQ_ROOT` and target repos, via `ws_exec`/`om-ssh`):**
  the repo, `curl`/`jq`/`node`/`npm`/`pnpm`/`corepack`, and network access to
  `registry.npmjs.org` + `api.github.com`. Preflight probes run in temp dirs.

## Steps

1. **Resolve the target release + integrity**
   - `PNPM_VERSION=$(curl -fsSL https://registry.npmjs.org/pnpm/latest | jq -r .version)`; abort if empty.
   - `PNPM_INTEGRITY=$(curl -fsSL "https://registry.npmjs.org/pnpm/${PNPM_VERSION}" | jq -r .dist.integrity)`; abort if missing or not `sha512-*`.
   - `PNPM_SHA512_HEX=$(printf '%s' "${PNPM_INTEGRITY#sha512-}" | base64 -d | xxd -p -c 256)` (lowercase hex).

2. **Resolve the action-setup release, then its immutable SHA**
   - `ACTION_TAG` from `curl -fsSL https://api.github.com/repos/pnpm/action-setup/releases/latest | jq -r .tag_name` (use `GITHUB_TOKEN`/`GH_TOKEN` if available; abort if missing).
   - `ACTION_SHA` via `git ls-remote https://github.com/pnpm/action-setup "refs/tags/${ACTION_TAG}^{}"`, fallback `refs/tags/${ACTION_TAG}`; abort if empty. Tags only discover the SHA — CI pins the SHA.

3. **Preflight (never skip, never bypass)**
   - `node skills/pnpm-upgrade/scripts/preflight.mjs --version "${PNPM_VERSION}" --action-ref "${ACTION_SHA}"`
     (from `vm-hq-core` root; use the absolute path if cwd is elsewhere).
   - The script rejects manifests with non-empty `dependencies`/`devDependencies`
     (pnpm bundles its runtime — e.g. broken `pnpm@11.12.0`), then reproduces both
     `pnpm/action-setup` bootstraps (regular `pnpm-lock.json`, standalone
     `@pnpm/exe` from `exe-lock.json`) in isolated temp `PNPM_HOME`s and
     self-updates each to the target. Any failure aborts the bump.

4. **Update locally** — `pnpm self-update "${PNPM_VERSION}"`; fallback only if
   pnpm is missing/cannot self-update: `corepack prepare "pnpm@${PNPM_VERSION}" --activate`
   (never to bypass a failed preflight). Confirm `pnpm -v` matches exactly.

5. **Align `package.json`** — set
   `packageManager` to `pnpm@${PNPM_VERSION}+sha512.${PNPM_SHA512_HEX}`,
   preserving formatting/trailing newline.

6. **Update workflows by hand** (no broad regex/multi-line sed) — every
   `.github/workflows/` file using `pnpm/action-setup`: set
   `uses: pnpm/action-setup@${ACTION_SHA}`, and `with: version:` to
   `${PNPM_VERSION}` if present (keep quoting/indent). Touch nothing else.

7. **Verify** — `pnpm -v` matches `packageManager` incl. the exact
   `+sha512.…` suffix; `git diff` shows only intended files. Then run the
   team skill **`dev-verification-gate`** (evidence before claiming done);
   if runtime code/tests changed, that includes the project's real test
   command. Commit `chore: upgrade pnpm toolchain`, open a PR.

## Notes

- Tools: `curl`, `jq`, `base64`, `xxd`, `node`, `npm`, `pnpm`/`corepack` — on the VM, not installed on the device for this.
- GitHub API rate-limited → retry with a token or bail out; never guess a tag/SHA.
- Prefer explicit per-file edits over global replacements.
