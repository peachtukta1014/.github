---
name: webapp-testing
description: "Drive a real headless Chromium on the VM to verify a web app: open a URL, wait for a selector, read rendered text, run page JS, capture screenshots and console errors. Use when a frontend change must be proven in a browser, not by reading code."
license: Apache-2.0 (idea from anthropics/skills web-app-testing; runner, install and invocation here are ours)
tags: [2. Dev discipline, vm, KEEP, playwright]
---

# Web Application Testing (VM only, one door: `bin/pw-run`)

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

The browser lives on **the VM**, never on the phone. This skill is instructions plus one
registered program; the program does the work.

| | |
|---|---|
| registry route | `device-queue` (the wire: `ws_exec` / `om-ssh`) → `vm-shell` (`bin/pw-run`) |
| tool | `bin/pw-run` (+ `bin/pw_run.cjs`, the node driver) |
| package | `playwright` 1.66.0 at `/home/ubuntu/tooling/pw` |
| browsers | `~/.cache/ms-playwright/chromium-1259` (+ headless shell), ~1.4 GB |
| server runner | `scripts/with_server.py` — only for a **local** dev server, not for a deployed URL |

## How a call actually travels (get this right, it is the whole skill)

Two doors reach the same program; pick by what you are doing.

**A. Typed door — MCP gate (default, discoverable).** The gate registers every script that
lands in `bin/`, so `bin/pw-run` is already a tool: search it, read its help, run it by id.

```
gate_call tools tools_find   {"query":"browser test screenshot playwright"}
gate_call tools tools_help   {"id":"bin.pw-run"}
gate_call tools tools_run    {"id":"bin.pw-run","args":["--url","https://ko-seafood.top/","--text","--json"]}
```

Proven 2026-12-16 through this door: `exit 0, ms 14046` →
`{"ok":true,"status":200,"title":"โกอ้วนกุ้งแม่น้ำ","text_len":202,"shot_bytes":40623}`.

**B. Shell door — `ws_exec`** (the WS tunnel, opened once by `om-ssh`). Use it for scripts,
multi-step checks and anything the registry does not model:

```
iPhone iSH → /var/minis/shared/tools/bin/ws_exec.py → /bin/sh on the VM → bin/pw-run ...
```

- One-liner → `--command`. Quotes / many lines / heredoc → a **local** `.sh` + `--script`
  (base64-piped to `sh -s`, so quoting cannot break).
- `--root` is not needed: Playwright and its cache belong to `ubuntu`.
- Longer than the timeout → `--detach`, read the log it prints (`DETACHED <log>`), quote its `rc=`.
- The gate runs *registered tools by id*; it does not proxy arbitrary shell. For a free-form
  command, that is `ws_exec`, by job class — never a `gate_call` hack.

## Invocation — copy these

One-line check from the device:

```sh
python3 /var/minis/shared/tools/bin/ws_exec.py --command \
  'cd "$HQ_ROOT" && bin/pw-run --url https://ko-seafood.top/ --text --json'
```

A multi-step check → file, then script:

```sh
# /var/minis/workspace/check.sh  (local, disposable)
cd "$HQ_ROOT"
bin/pw-run --url "https://ko-seafood.top/#/billing" \
  --cookie "kp.session=$KP_TOKEN" \
  --wait "text=ยอดค้างชำระ" \
  --js "document.body.innerText.includes('ยอดค้างชำระ')" \
  --shot /tmp/billing.png --json
```

```sh
python3 /var/minis/shared/tools/bin/ws_exec.py --script /var/minis/workspace/check.sh
```

### `bin/pw-run` flags

| flag | effect |
|---|---|
| `--url` | required |
| `--shot <path>` / `--full` | screenshot (viewport / full page) |
| `--text` | adds rendered `text_len` |
| `--js "expr"` | evaluates in the page; result returned as `js` |
| `--wait "<css or text=…>"` | wait for a selector before reading |
| `--cookie name=value` | repeatable, set on the URL host (e.g. `kp.session=…`) |
| `--header k=v` | repeatable extra request header |
| `--timeout ms` / `--viewport 430x932` | defaults 45000 / 430x932 |
| `--json` | single-line verdict |

Verdict: `{ok, status, title, text_len, js, shot, shot_bytes, console_errors, ms}`.
Exit 0 only when `status < 400`. Measured 2026-12-16: `ok:true status:200
title:"โกอ้วนกุ้งแม่น้ำ" text_len:202 shot_bytes:40623 console_errors:[] ms:9124`.

## Raw Playwright — only when the check needs several steps

Several pages, hover, upload, tracing → skip the CLI and drive it directly, still on the VM
through `ws_exec --script`:

```js
const { chromium } = require('/home/ubuntu/tooling/pw/node_modules/playwright');
process.env.PLAYWRIGHT_BROWSERS_PATH = '/home/ubuntu/.cache/ms-playwright';
const b = await chromium.launch({ headless: true });
```

`HOME=/home/ubuntu node script.js` — the browser cache is resolved from HOME.

## Install / repair (measured 2026-12-16)

```sh
mkdir -p /home/ubuntu/tooling/pw && cd /home/ubuntu/tooling/pw
npm init -y && npm i playwright
HOME=/home/ubuntu npx playwright install chromium
```

- `pip install playwright` fails here: PEP 668 externally-managed environment.
- `npm i -g` needs root and resolves a different HOME → prefer the directory above.
- **Never run `npm init` / `npm i` inside the VM repo (`$HQ_ROOT`).** The repo's
  `package.json` is `"type": "module"`, so the driver is `bin/pw_run.cjs` with a `bin/pw-run`
  shell door; an accidental install rewrites trunk `package.json`, adds `package-lock.json` and
  `node_modules/playwright` (recover with `git checkout -- package.json` + remove the lock/dirs).

## Login — how a test gets into the app (ask Peach once, never again)

The app signs in with **Firebase Auth email + password**. There is no `kp.session` cookie to
inject. Credentials are never written in this file, in a test script, or in a commit — read them
from the vault at run time:

The secrets vault directory is **`700 root:root`** (its real path is in `system/SECRETS.md`, never published) — a lane user cannot read it. Run the test
script as root through the gate (`ws_exec --root --script …`) and source the file there:

```sh
set -a; . "$VAULT_ROOT/env/king-prawn/app-accounts.env"; set +a
# $KP_APP_URL  $KP_QA_AGENT_EMAIL  $KP_QA_AGENT_PASSWORD   (role admin, approved 2026-12-16)
```

Measured 2026-12-16: as `ubuntu` the source dies `Permission denied`; as root the sign-in returns
`token_len=990`. Values in the env file must be quoted — an unquoted `(…)` value breaks `.`.

**Browser test — drive the real form, no shortcuts:**

```js
await page.goto(process.env.KP_APP_URL);
await page.fill('input[type="email"]', process.env.KP_QA_AGENT_EMAIL);
await page.fill('input[type="password"]', process.env.KP_QA_AGENT_PASSWORD);
await page.click('button[type="submit"]');
await page.waitForSelector('.kp-shell');          // logged-in frame
```

**API-level check — the same call the app makes, then reuse the token:**

```sh
API=$(python3 -c 'import json,os;print(json.load(open(os.environ["KP_FIREBASE_ENV"]))["apiKey"])')
TOKEN=$(curl -s "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=$API" \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"$KP_QA_AGENT_EMAIL\",\"password\":\"$KP_QA_AGENT_PASSWORD\",\"returnSecureToken\":true}" \
  | python3 -c 'import json,sys;print(json.load(sys.stdin).get("idToken","") or "")')
```

Facts that save a round-trip:

- A self-signed-up account lands **unapproved**: it can log in but reads no shop data until an
  admin presses อนุมัติ in ☰ → สมาชิก. The QA account in the vault is already approved
  (verified 2026-12-16, role `admin`).
- App data lives in Firestore database **`king-prawn`** (project `chincha-eeed6`) — app structure,
  separate from team data. A test reads the app there, never the team store.
- Login fails? Check `approved` + `role` on `kp_users/<uid>` first (Firestore REST with
  the service-account JSON named in `system/SECRETS.md`), before suspecting the password.
- The members screen has **no delete button and no search filter** (verified live 2026-12-16); a
  test must not assert on controls that do not exist.

## Rules

1. **No claim without a run.** Paste the verdict line with its real numbers; a screenshot alone
   is not a pass.
2. Logged-in screens: sign in with the vault credentials (see *Login* below) — there is no session cookie to inject; never print a token or a password, print only `len()`.
3. Screenshots go to `/tmp` or `/home/ubuntu/tooling/pw/` — never into the repo, never committed.
4. Local dev server: `scripts/with_server.py --cwd apps/app-shell --json -- <check>`; a deployed
   URL needs no server.
5. Device has node but no browser and no `node_modules` — never run any of this in iSH.
