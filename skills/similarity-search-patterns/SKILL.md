---
name: similarity-search-patterns
description: "REFERENCE ONLY on this VM: distance metrics, Flat/HNSW/IVF index choice, hybrid search and recall/latency tuning for semantic search / RAG retrieval design. No vector store is installed here today."
tags: [6. Data, vm, KEEP, imported]
---

# Similarity Search Patterns — REFERENCE

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

> **No vector store exists on this VM today** (verified 2026-12-10):
> `python3 -c "import faiss"` → `ModuleNotFoundError: No module named 'faiss'`;
> `chromadb`/`qdrant_client` specs also absent; `ls tools/` shows no vector
> tool. Read this to design; do not claim a working stack until someone
> installs and proves one on the VM.

## Where it runs here

- **Device (iSH/phone): scratch only** — never clone a repo into
  `/var/minis/workspace`; never install faiss/a vector DB just to try it.
- **VM (`$HQ_ROOT`, via `ws_exec`):** where a future store
  would be installed, benchmarked and served. Today: numpy/sklearn exist,
  faiss/chromadb/qdrant do not.

## When to use

Semantic search, RAG retrieval, recommendations, latency optimisation,
scaling to millions of vectors, hybrid semantic+keyword search.

## Distance metrics

| Metric | Best for |
|---|---|
| Cosine `1-(A·B)/(‖A‖‖B‖)` | Normalized embeddings (most common) |
| Euclidean (L2) | Raw embeddings, geometry matters |
| Dot product | Magnitude matters (e.g. trained MIPS) |
| Manhattan (L1) | Sparse/high-dim vectors |

Pick the metric the embedding model was trained/evaluated with — mixing
metrics silently destroys recall.

## Index choice

| Index | Recall | Cost | Use when |
|---|---|---|---|
| Flat (exact) | 100% | O(n) scan | Small data / ground-truth baseline |
| HNSW (graph) | ~95–99% | O(log n), RAM-heavy | Default for medium–large, low latency |
| IVF / IVF+PQ | ~90–95% | O(√n), quantized | Very large, memory-bound |

Start Flat, measure recall@k against it, then move to HNSW/IVF only when
latency/scale forces it. Tune `ef_search` (HNSW) / `nprobe` (IVF) on the
recall–latency curve; pre-filter on metadata before the vector scan.

## Hybrid + evaluation

- Combine vector hits with keyword/BM25 (RRF or weighted), and re-rank.
- Measure recall@k on labelled queries **before** optimising; watch p99
  latency, not just mean. Vector storage cost grows fast — budget it.
- Don'ts: skip evaluation, over-index early, ignore p99, assume a higher
  `ef`/`nprobe` is free.

Full templates/worked examples: `references/details.md`.
