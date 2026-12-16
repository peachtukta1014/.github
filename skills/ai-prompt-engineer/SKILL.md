---
name: ai-prompt-engineer
description: "Write, refactor and evaluate LLM prompts: templates, few-shot, CoT, structured/JSON output, rubrics, evaluator-optimizer loop gated by real VM evidence. Use for prompt design or prompt quality work."
tags: [8. Prompt + AI, vm, KEEP, imported]
---

# AI Prompt Engineer

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

## Where it runs here

- **VM repo root = repo, records, build-not:** prompts,
  test cases, rubrics, pads and WOs live/run here; quality is proven by the
  team's real gate (below), not by a model's say-so.
- **Device (iSH) = scratch only:** drafting space; nothing durable stored.
- Bulk work travels through `ws_exec` (`--command` one-liners, `--script`
  for larger jobs); scripts run as `/bin/sh` on the VM.
- Never clone a repo into `/var/minis/workspace`; never install deps to
  "try" a skill — no runtime dependency is needed to design a prompt.

## When to use

Designing or fixing a prompt; adding few-shot/CoT/structured output;
debugging inconsistent output; building a test set or rubric; migrating a
prompt between models; judging whether agent output is actually good.

## Core workflow

1. **Specify** — task, inputs, output contract (schema if structured),
   success criteria, edge cases (empty, malformed, oversized, hostile).
2. **Draft v1** — pick the cheapest pattern that fits (table below), write
   role/task/constraints/format explicitly. See
   `references/prompt-patterns.md`.
3. **Test** — run diverse realistic cases incl. edge cases; record results.
4. **Evaluate + iterate** — rubric-score against the contract; change ONE
   thing per iteration (instruction, example, or format — never all three).
5. **Ship with evidence** — version the prompt, note limits, gate it
   (Evaluation section below), record via pad/WO doors.

## Pattern picker

| Need | Pattern | Reference |
|------|---------|-----------|
| Simple, stable task | Zero-shot, precise instruction | prompt-patterns |
| Format/variance problems | Few-shot (3-5 matched examples) | prompt-patterns |
| Multi-step reasoning | Chain-of-thought ("reason step by step", then answer) | prompt-patterns |
| Tool/environment steps | ReAct (thought → action → observation) | prompt-patterns |
| Machine-consumed output | Schema-constrained JSON, validated | structured-outputs |
| Quality loop on agent output | Evaluator-optimizer + rubric (below) | evaluation-frameworks |

## Prompt skeleton

```text
Role: <who the model acts as, and its limits>
Task: <one imperative sentence>
Inputs: <named slots, e.g. {{document}}; say what each contains>
Rules: <constraints, edge-case behaviour, what to do when input is missing>
Format: <exact output shape; schema/example when structured>
Examples: <few-shot pairs matching the target distribution, if needed>
```

## Hard rules (prompt side)

- Few-shot examples must match the target distribution and never
  contradict the instructions.
- Validate structured output against its schema before use; on parse
  failure, repair once with the validator's error, then fail loud.
- No secrets or private data hardcoded in prompts/examples.
- Prompts do not transfer perfectly between models: retest on the target
  model/version before shipping. Note temperature/max-tokens used.
- One change at a time when debugging; keep a baseline result to compare.

## Evaluation: evaluator-optimizer, gated for real

The loop (generate → evaluate → critique → refine → output, max 3 rounds)
is sound; the pseudocode `llm()` is not a door here. On this team the
evaluator is a rubric + tests, and the gate is mechanical:

```text
generate ──► score vs rubric + run checks ──► weakest dimension ──► refine
                │  PASS: evidence recorded      ▲ (≤3 rounds, stop when
                ▼                               │  score stops rising)
   bin/verify_gate.sh · bin/wo.py tick · padlog --checklist
```

| Rubric dimension | Weight | FAIL looks like |
|------------------|--------|-----------------|
| Accuracy / grounding | 0.4 | Claims not in source, invented facts |
| Contract compliance | 0.3 | Wrong format, schema invalid, missing fields |
| Completeness | 0.3 | Edge cases ignored, partial answer |

Rules:

- **LLM-as-judge is advisory only** — it may rank drafts; it never closes
  a WO. A judge score with no test/command output behind it is an
  assertion, and assertions do not ship.
- Put the loop on the pad as a checklist, then tick items only as each is
  proven:
  `python3 bin/padlog.py --lane <lane> --checklist '[{"n":1,"step":"draft prompt v1","status":"todo","evidence":""},{"n":2,"step":"test set passes","status":"todo","evidence":""}]'`
  `wo_tick` (device door) or `tools_run bin.wo` — `tick --items 1 --evidence "<test output / file path>"`
- Convergence: stop at 3 rounds or when the rubric score stops improving;
  log every round (score + evidence) — the trajectory is the audit trail.
- Final gate before claiming done: run `bin/verify_gate.sh` on the VM and
  keep its real result; close with `wo_close` (or `tools_run bin.wo`) — `close --lane <lane>
  --evidence "<verify_gate output + prompt path + test results>"`.

Detail: `references/evaluation-frameworks.md`.

## Deliverable shape

Prompt (skeleton above) · test cases + results · usage notes (model,
temperature, max tokens) · rubric scores vs baseline · known limitations
and edge cases · gate/pad/WO evidence lines.

## References (load on demand, max 3 ship here)

| Topic | File | Load when |
|-------|------|-----------|
| Patterns & templates | `references/prompt-patterns.md` | Choosing/tuning a prompting pattern |
| Structured output | `references/structured-outputs.md` | JSON/function-output design + validation |
| Evaluation & rubric | `references/evaluation-frameworks.md` | Test sets, judges, evaluator-optimizer |
