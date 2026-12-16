---
name: gcp-cost-and-security-review
description: "Review our GCP stack (Cloud Run / gen2 / Firebase) on two checklists: cost (instances, CPU, egress, retention, budgets) and security (service accounts, secrets in $HQ_VAULT, ingress, IAM). Run gcloud from the VM only. Adapted from cloud-gcp-waf."
tags: [5. Ops + infra, vm, KEEP, imported]
---

# GCP Cost & Security Review — our stack, from the VM only

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

A review skill, not a deploy skill: inspect what is really running in
project `chincha-eeed6`, score it against the two checklists below, report
findings with evidence, and change nothing unless the owner approves the
change. Deploys stay behind the existing doors (`bin/deploy-*.sh`).

## Where it runs here

- **Device (scratch only):** read this file, draft findings. No `gcloud`, no
  credentials, no installs on the device — ever.
- **VM (`$HQ_ROOT`):** all inspection runs here — registry,
  deploy scripts, and `gcloud` through `ws_exec` (`--script` for multi-line).
  Records/findings live on the VM or in the target repo.
- **No installs or clones on the device:** nothing to install anywhere —
  `gcloud` on the VM is the tool; if it is missing, report that, do not
  work around it. Never accept a key pasted into a chat; keys live only in
  `$HQ_VAULT` (see Security).

## Ground truth — read before reviewing

1. `registry/deploy_targets.json` — the generated registry (do not hand-edit,
   never edit it as part of a review). Real facts it carries today: project
   `chincha-eeed6`; targets `reno`, `chinchaflow`, `king-prawn-app` (firebase,
   with `handler: bin/deploy-<name>.sh`), `trunk` (VM systemd services), plus
   code-only targets with no deploy surface. Credentials pointer:
   `creds.firebase_sa.path` = `$HQ_VAULT/auth/firebase-sa.json`.
2. `bin/deploy-*.sh` + `bin/deploy_lib.sh` — the only deploy doors
   (reno, chinchaflow, king-prawn-app, trunk). `deploy_lib.sh: firebase_cli()`
   exports `GOOGLE_APPLICATION_CREDENTIALS` from the vault SA. Note the real
   pattern in `deploy-king-prawn-app.sh`: gen2 functions are deployed with
   `gcloud functions deploy ... --gen2 --allow-unauthenticated`, and LINE
   secrets are read from the vault env dir into a 600 temp file, shredded
   after — values never echoed. Review against that bar, not an ideal.
3. Live state from the VM (below) — the registry says what *should* deploy;
   `gcloud ... describe` says what *is* running. Disagreement is a finding.

Note honestly what this stack is: Firebase surfaces (hosting, Firestore,
gen2 Cloud Functions) — the Cloud Run cost/security levers apply to the
gen2 functions' backing services and to any direct Cloud Run service;
hosting/Firestore findings use the billing/IAM checks. Do not invent
services the registry does not list.

## Run gcloud — from the VM, through ws_exec only

```bash
# via ws_exec --command / --script, on the VM, project pinned explicitly:
gcloud run services list     --project=chincha-eeed6
gcloud run services describe <svc> --region=<r> --project=chincha-eeed6 --format=json
gcloud functions describe <fn> --region=asia-southeast1 --project=chincha-eeed6 --format=json
gcloud iam service-accounts list --project=chincha-eeed6
gcloud billing budgets list --billing-account=<from VM config, never guessed>
gcloud artifacts repositories list --project=chincha-eeed6
```

Rules: pin `--project` on every call; read-only verbs (`list`/`describe`/
`get`) for a review; a fix is a separate, approved change through
`bin/deploy-*.sh`, never an ad-hoc `gcloud ... set/add` during review.
Never echo secret values; never put a key in a command line, a chat, or a repo.

## Checklist A — COST

Evidence per item: the `describe` JSON field, billing export, or "not
checked — no access". No evidence, no claim.

- [ ] **Min instances:** every Cloud Run / gen2 service — is `minScale > 0`
  justified (latency) or just left on? Min instances bill 24/7; the default
  to argue for is 0 unless a measured cold-start problem says otherwise.
- [ ] **Max instances:** capped? An uncapped service is an unbounded bill
  during a traffic spike or a retry loop.
- [ ] **CPU allocation & throttling:** CPU per instance vs measured use;
  is CPU throttled between requests / billed request-based? Oversized CPU
  paid for idle time is the classic Cloud Run leak — right-size from
  metrics, don't guess.
- [ ] **Request-based vs instance-based billing:** services billed per
  instance while serving ~0 requests are pure waste; request-based (or
  scale-to-zero) is the default for spiky/internal workloads.
- [ ] **Egress:** cross-region / internet egress from services, CDN in
  front of static-heavy paths, traffic kept in the serving region
  (`asia-southeast1` for this stack). Flag chatty cross-region calls.
- [ ] **Artifact Registry:** repos inventoried; retention/cleanup policies
  on container images (untagged + per-repo keep-N); old images are a silent
  storage bill and a stale-image risk.
- [ ] **Budgets + alerts:** a billing budget exists with alert thresholds
  (e.g. 50/80/100%) notifying a real inbox — "budget exists, nobody gets
  paged" counts as failing. Check the billing account from VM config.
- [ ] **Idle services:** services/functions with ~no traffic in the review
  window but still provisioned (min instances > 0, provisioned resources).
  List them; deletion is an owner decision, the review only names them.
- [ ] **Storage leftovers:** unused buckets/disks/snapshots, Firestore
  named databases (`king-prawn` in `asia-southeast1` vs the frozen
  `(default)` — see registry) — flag orphaned or duplicated stores.

## Checklist B — SECURITY

- [ ] **Service account per service:** each Cloud Run / gen2 function runs
  as its own dedicated SA. **Default compute SA anywhere = finding.**
  Flag shared SAs across unrelated services just as much.
- [ ] **Keys only in the vault:** credentials live only under
  `$HQ_VAULT` (e.g. `auth/firebase-sa.json`, `env/<app>/`) and are
  injected at deploy time. Secret Manager is preferred over env files for
  new secrets; an env file in the repo, or a value in git history, is a
  critical finding. **No SA JSON in the repo** — scan the target repo for
  `*.json` key material / `client_email` / `private_key` before reporting.
- [ ] **No key in chat or tickets:** if a secret ever appears in a chat
  transcript, the finding is "rotate it" — pasting it here never fixes it.
- [ ] **Cloud Run ingress:** `ingress` = internal/VPC-only vs `all`.
  Public ingress must be a deliberate, named decision per service
  (webhooks like LINE OA are public by design — say so explicitly);
  internal-only services exposed to `all` = critical finding.
- [ ] **Auth on public services:** `--allow-unauthenticated` /
  `allUsers` invoker binding present only where the endpoint is meant to
  be public, and the handler itself validates its callers (signature/
  token) where the platform trusts everyone. Webhook endpoints are the
  usual trap.
- [ ] **IAM least privilege:** each service SA has only the roles its code
  path uses (no Editor/Owner, no project-wide grants "for convenience").
  Findings name role + resource, not vibes.
- [ ] **Deploy door discipline:** deploys go through `bin/deploy-*.sh`
  (registry-driven, named surfaces) — a hand-run `firebase deploy` or
  `gcloud run deploy` outside the door is a process finding, because it
  bypasses the named-surface guard (RULE 12 in the deploy scripts).
- [ ] **Secrets at rest in CI/repo config:** `firebase.json`, env templates
  and workflow files contain variable *names*, never values.

## Report format

One finding per line, evidence attached:

```
[COST|SEC] [critical|high|medium|low] <target> — <what> — evidence: <file:line | gcloud field | http code> — fix: <one line, via which door>
```

End with: scope actually checked (targets/services), items **not** checked
and why (no access, missing billing account, …), and the registry/scripts
commit or read-time you grounded on. "All good" without the checked list is
not a review.

## What this skill deliberately is not

- Not a generic FinOps framework tour: no CUD/SUD purchasing advice, no
  dashboard programmes — our bill is Cloud Run/gen2 + Firebase surfaces,
  and the checklists above are sized to that.
- Not a deploy or remediation tool: findings first, changes after approval,
  through `bin/deploy-*.sh` only.
