---
name: huggingface-datasets
description: "Read-only Hugging Face Dataset Viewer API: resolve config/split, page rows, search, filter, fetch parquet URLs and size/statistics via curl. Keyless for public datasets; gated datasets use a vault token on the VM, never pasted."
tags: [6. Data, vm, KEEP, imported]
---

# Hugging Face Dataset Viewer

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

## Where it runs here

- **Device (iSH/phone): scratch only** — never clone a repo into
  `/var/minis/workspace`; never install `hf`/`huggingface_hub` just to try it.
- **VM (`$HQ_ROOT`, via `ws_exec`):** run every `curl` here —
  the VM has the network. Gated/private datasets: read the token **on the VM**
  from `$HQ_VAULT` (e.g. under `tokens/`/`env/` — list names only,
  never print values) into a shell variable inside the same VM command.
  **Never paste a token into a chat, commit, or a literal command line**
  that gets logged; send it as an `Authorization: Bearer` header built on
  the VM from the vault value, and never echo it.

## Core workflow (read-only, GET)

Base URL `https://datasets-server.huggingface.co`, params URL-encoded,
`offset` 0-based, `length` max 100 on row-like endpoints.

1. `/is-valid?dataset=<ns/repo>` — availability check (optional)
2. `/splits?dataset=<ns/repo>` — resolve `config` + `split`
3. `/first-rows?dataset=…&config=…&split=…` — preview
4. `/rows?dataset=…&config=…&split=…&offset=<int>&length=<int>` — paginate
5. `/search?…&query=<text>&offset=…&length=…` — text match (string columns)
6. `/filter?…&where=<predicate>&orderby=<sort>&offset=…&length=…` — predicates
7. `/parquet?dataset=…`, `/size?dataset=…`, `/statistics?dataset=…&config=…&split=…`, `/croissant?dataset=…`

```bash
# run on the VM via ws_exec
curl -s "https://datasets-server.huggingface.co/rows?dataset=stanfordnlp/imdb&config=plain_text&split=train&offset=0&length=100"
curl -s "https://datasets-server.huggingface.co/rows?dataset=stanfordnlp/imdb&config=plain_text&split=train&offset=100&length=100"
```

## Pagination + rate limits

- Drive continuation off `num_rows_total`, `num_rows_per_page`, `partial`
  in the response; stop when `offset + length >= num_rows_total`.
- Expect HTTP 429/rate-limiting on bulk paging: back off, page serially,
  keep `length=100`, and cache shards locally instead of refetching.
  A token raises limits — from the vault, as above, never hardcoded.

## Gated datasets

- Public: no auth. Gated/private: add
  `-H "Authorization: Bearer $HF_TOKEN"` where `$HF_TOKEN` is populated
  **on the VM** from `$HQ_VAULT` in the same command (no echo, no
  chat). If the vault has no usable token, report that — do not invent one
  or ask anyone to paste one.

## Creating / uploading (only when asked)

- Zero-dep: Hub UI `https://huggingface.co/new-dataset`, upload parquet,
  verify with `/parquet?dataset=<ns>/<repo>`.
- CLI: `npx -y @huggingface/hub upload datasets/<ns>/<repo> ./local/parquet data`
  (`--private` for private) — on the VM, token from vault as above.
- Agent traces (Claude Code/Codex/Pi JSONL): default **private** datasets —
  traces may contain prompts, paths, secrets, PII. Preserve raw `.jsonl`,
  nest by project/cwd: `hf upload <ns>/<repo> ~/.codex/sessions codex/<proj> --type dataset`.
