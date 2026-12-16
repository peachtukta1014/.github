---
name: final-release-review
description: "Audit a release candidate against the previous tag in the app repo: plain git tags (no Release Please), the HQ verification gate, contract and docs audit, ending in a BLOCKED or GREEN-LIGHT-TO-SHIP verdict. Use before cutting or shipping a release."
allowed-tools: [shell_execute, file_write, file_edit, file_read]
tags: [2. Dev discipline, vm, KEEP, imported]
---

# Final Release Review

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

Audit `BASE_TAG...TARGET` and end with exactly one controlling verdict:
callers must stop on **BLOCKED** and may continue only on
**GREEN LIGHT TO SHIP**. Producing the report text is not itself a passing
result — the gate run is the evidence.

**Announce at start:** "I'm using the final-release-review skill to audit this release candidate."

## Where it runs here

- **Edits / builds / tests = device (iSH).** Any candidate build/test probe
  runs in the device shell (or via `kp-build` for the app build); never on
  the VM to "check quickly", and never in `/var/minis/workspace` — that is
  scratch, not a checkout. Do not clone a repo there to look at code.
- **Canonical files / records = VM.** Tag/diff inspection happens against
  the VM working copy `$KP_APP` via `ws_exec`
  (`python3 /var/minis/shared/tools/bin/ws_exec.py --script /tmp/x.sh`),
  and the verdict/evidence is recorded on the VM (pad/room via the wo doors).
- **Deploy = VM only,** through `registry/deploy_targets.json` +
  `bin/deploy-<target>.sh` — this audit never deploys; it only says whether
  shipping is allowed. A green light is permission for the VM deploy door,
  not a deploy.
- **Never** `apk add` / `npm i -g` to "try" a skill or tool; check
  `which <tool>` on the VM first. There is no API-key ritual here: do not
  set, unset or strip `OPENAI_API_KEY` or any other key for this review —
  no live model/API calls are part of it, and secrets never travel (they are
  read on the VM from `$HQ_VAULT/`).

## Our release model (read first)

- Tags are **plain git tags** on `the app repo`. There is no
  Release Please, no release PR, no manifest/snapshot dance: a human tags a
  commit, and `BASE_TAG` is the previous such tag. Verify with
  `git ls-remote --tags git@github.com:the app repo.git`
  (run on the VM, where the SSH key lives) or the github MCP
  (`gate_call category=github`). Measured 2026-12-10: the repo currently has
  **0 tags** — when `ls-remote` returns none, say so and fall back to an
  explicit base commit the caller names; never invent a tag.
- The candidate is a commit on `main` (or a named release branch). Version
  metadata, if the app carries any, is checked against that commit directly;
  unchanged metadata in planning mode is not a blocker.
- Findings come from the `BASE...TARGET` diff plus the two HQ gates below —
  no external CI approval ritual, no `Release readiness` check to wait for.

## The gates (both, with fresh output)

Run on the VM via `ws_exec`, from `$HQ_ROOT`, and quote the
real numbers — a verdict without them is unsupported:

```sh
bin/verify_gate.sh            # must end 40 passed / 0 failed
bin/wo.py status              # open orders / sheet state at review time
```

Plus the tag/diff evidence for the app repo (VM):

```sh
scripts/find_latest_release_tag.sh origin 'v*'   # from this skill dir; see scripts/
git -C $KP_APP log --oneline -1 <TARGET>
git -C $KP_APP diff --stat BASE...TARGET
git -C $KP_APP diff --name-status BASE...TARGET
```

## Modes

- **Pre-release planning:** target (usually `origin/main`) declares no
  candidate yet. The caller may supply a tentative patch/minor intent;
  recommend the minimum compatible type; unchanged version metadata never
  blocks.
- **Final candidate:** caller asks for a ship decision, target is a release
  branch, or metadata already bumped past BASE. Compare declared intent with
  the minimum type the diff requires; under-versioning blocks.

## Minimum release type

`minor` when the diff has a breaking change to a non-beta public API,
protocol, config, env var or durable serialized boundary, or a major
user-facing feature. `patch` otherwise.

| Mode | Intended | Minimum required | Verdict |
|---|---|---|---|
| planning | unspecified / patch / minor | any | recommend; revise plan to minor if needed — not blocking |
| candidate | patch | minor | under-versioned — **BLOCKED** |
| candidate | minor | patch or minor | compatible (note if minor is optional) |
| candidate | patch | patch | compatible |

## Gate policy

Default **GREEN LIGHT TO SHIP** unless a blocking trigger is proven.
**BLOCKED** only with concrete evidence + an actionable unblock condition.
Blocking: confirmed regression/bug in `BASE...TARGET`; candidate-mode
under-versioning or inconsistent version metadata; breaking change with no
usable migration/fallback; concrete data-loss/corruption/security impact
with unresolved mitigation; release-critical build/runtime path broken by
the diff; or either HQ gate failing (`verify_gate.sh` not 40/0, or a `wo.py
status` anomaly that touches this release).

Never blocking by themselves: large diff, speculative "could regress",
not re-running routine CI locally, missing/stale/post-release docs,
unchanged metadata in planning mode. Documentation gaps are reported
separately and never block — but a docs review that exposes a real runtime
defect blocks for the defect. Any change to base, target, metadata or
contract after review invalidates the verdict: re-review the new candidate.

## Workflow

1. **Pin inputs.** `BASE_TAG` (script below; user-specified base wins, still
   refresh tags), TARGET commit sha, review mode, intended type. Record the
   GitHub compare URL for `the app repo`.
2. **Map the diff.** `--stat`, `--dirstat`, `--name-status`, log order;
   identify high-risk areas; read changed tests as behaviour evidence.
3. **Run both gates** above; attach output (counts, timestamps) as evidence.
4. **Audit contracts.** Compare BASE vs TARGET (not TARGET alone): public
   APIs/exports/defaults, persisted schemas + migration or backward-read
   path, config/env, dependencies, deploy surfaces touched (a diff touching
   `firebase.json`/functions without a registry handler is a finding).
   Smallest BASE-vs-TARGET probe on the device when static evidence cannot
   decide. Rate risks LOW (verified consideration) / MODERATE (concrete
   unresolved signal) / HIGH (confirmed blocker); every item carries
   Evidence, Impact, Files, Action.
5. **Docs coverage (non-blocking).** Derive obligations from the runtime
   audit (breaking changes, migrations, defaults, new features, changed
   workflows); check open PRs/issues read-only via the github MCP before
   claiming a gap; classify covered / partially / not covered / stale /
   unverified (use unverified when GitHub access fails — never claim "no
   docs PR exists" from a failed search).
6. **Form the verdict** in the template below. Blocked ⇒ exact unblock
   checklist with pass conditions. Green ⇒ evidence table including the
   `verify_gate.sh` count and `wo.py status` line.

## Output format (required)

One copyable block, English, repo-relative paths only, bare compare URL
`https://github.com/the app repo/compare/<BASE>...<TARGET-sha>`:

```markdown
### Release readiness review (<BASE_TAG> -> TARGET <ref>)

### Diff
https://github.com/the app repo/compare/<BASE>...<target-sha>

### Release intent
- Review mode: <pre-release planning | final candidate>
- Intended release: <patch/minor + version, or unspecified>
- Minimum required release type: <patch | minor>
- Versioning verdict: <compatible | compatible plan | revise plan to minor | under-versioned>

### Release call
**<GREEN LIGHT TO SHIP | BLOCKED>** <one-line rationale>

### Evidence table
| Check | Result | Evidence |
|---|---|---|
| verify_gate.sh (VM) | <40 passed / 0 failed | <output tail / timestamp> |
| wo.py status (VM) | <state> | <output line> |
| Latest tag (ls-remote) | <tag or "none"> | <script output> |
| Build (device, kp-build) | <pass/fail/n-a> | <git sha, dist path> |

### Scope summary
- <N files changed (+A/-D); key areas: ...>

### Risk assessment (ordered by impact)
1. **<Title>** — Risk: **<LOW|MODERATE|HIGH>**
   - Evidence: <BASE-vs-TARGET evidence>
   - Impact: <user-visible effect>
   - Files: <repo-relative paths>
   - Action: <next step + pass condition>

### Documentation coverage (non-blocking)
- Status: <covered | partially covered | not covered | stale/conflicting | unverified>
- Gaps / post-release suggestions: <exact file/section/claim, or none>

### Unblock checklist        (only when BLOCKED)
1. [ ] <action> — Exit criteria: <what must be true>

### Key Changes draft        (only for intended/recommended minor)
## Key Changes
<one paragraph: why minor, breaking or not; then 3-7 highlights>
```

Omit the unblock checklist when green; omit Key Changes for patch unless
asked. A behaviour-affecting green release keeps at least one LOW
consideration — never a bare "no risks".

## Resources

- `scripts/find_latest_release_tag.sh` — refresh remote tags, print newest match (run it on the VM in the app repo; fix `origin`/pattern args if the remote differs).
- `references/review-checklist.md` — discovery signals and evidence requirements.
