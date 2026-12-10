# Release Diff Review Checklist

Operational companion to `../SKILL.md` (the SKILL is normative). Adapted:
plain git tags on `peachtukta1014/king-prawn-app`, HQ gates, no Release
Please, no API-key ritual.

## Establish the review inputs

- Latest tag: run `../scripts/find_latest_release_tag.sh origin 'v*'` on the
  VM inside `/srv/repos/king-prawn-app`, or
  `git ls-remote --tags git@github.com:peachtukta1014/king-prawn-app.git`.
  If it returns none (true on 2026-12-10), record "no tags" and take the base
  commit from the caller.
- TARGET: default `origin/main`; record the exact commit sha.
- Mode (planning vs final candidate) and intended type, each with its evidence.
- HQ gates, fresh output, both quoted in the report:
  `bin/verify_gate.sh` in `/srv/repos/hq/vm-hq-core` (expect 40 passed /
  0 failed) and `bin/wo.py status`.
- Diff map: `git diff --stat BASE...TARGET`, `--dirstat=files,0`,
  `git log --oneline --reverse BASE..TARGET`, `--name-status`.
  Working-tree changes and open docs-PR diffs stay outside the comparison.

## Determine the minimum release type

`minor` if the diff breaks a non-beta public API/protocol/config/env/durable
boundary, or adds a major user-facing feature; else `patch`. In final
candidate mode, check declared version metadata (where the app carries any)
against the target commit and the branch name. In planning mode, unchanged
metadata is not a declared patch candidate.

## Audit (BASE vs TARGET, never TARGET alone)

| Changed surface | Check |
|---|---|
| Public API / exports | identity, signatures, defaults, enums, order |
| Persisted state / schemas | backward read or usable migration |
| Config / env vars | renames have a fallback or a migration note |
| Dependencies / runtime | versions, lockfile, install + boot still work |
| Deploy surfaces | `firebase.json`, functions, rules vs `registry/deploy_targets.json` handler |
| Tests | removed assertions, new skips, uncovered failure paths |

Promote a candidate only when the diff proves impact. Smallest
BASE-vs-TARGET probe (device shell / `kp-build`) when static evidence is
inconclusive. Every risk item: Evidence, Impact, Files, Action; rate
LOW / MODERATE / HIGH.

## Documentation coverage (non-blocking)

- Obligations derived from the runtime audit (breaks, migrations, defaults,
  features, changed workflows).
- Before claiming a gap, search open PRs/issues read-only via the github MCP
  (`gate_call category=github`) by version, feature names, linked PRs,
  changed doc paths — not the title alone.
- Classify per obligation set: covered / partially covered / not covered /
  stale-conflicting / unverified (unverified when GitHub access failed;
  never assert "no docs PR exists" from a failed search).
- Docs gaps never block; a runtime defect found through docs does.

## Evidence requirements for the verdict

- GREEN LIGHT requires: gates quoted (verify_gate counts, wo.py status),
  tag evidence (script/ls-remote output or explicit "no tags"), target sha,
  and the evidence table filled. A complete-looking template is not evidence.
- BLOCKED requires: concrete BASE-vs-TARGET evidence per blocker plus an
  unblock checklist whose exit criteria are checkable.
- Any change to base/target/metadata/contract after review invalidates the
  verdict — full re-review of the new candidate.
