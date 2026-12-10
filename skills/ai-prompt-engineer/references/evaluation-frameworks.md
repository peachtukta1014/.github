# Evaluation Frameworks (condensed)

Load when measuring prompt/agent quality. Hierarchy, cheapest first:
exact-match/metrics -> automated test suites -> LLM-as-judge ->
human/gold-set review -> production metrics. Work up only as needed.

## Test set discipline

- Diverse, realistic cases incl. edge cases: empty, malformed, oversized,
  contradictory, hostile/injection-shaped input.
- Freeze the set before iterating; keep a baseline result per prompt version.
- One change at a time; re-run the whole set, not just the case you fixed.
- Accuracy below target on the set -> find failure patterns (ambiguous
  instruction, missing example, edge gap) before tuning further.

## Rubric (default for agent output)

| Dimension | Weight | PASS evidence |
|-----------|--------|---------------|
| Accuracy / grounding | 0.4 | Every claim traceable to source/input |
| Contract compliance | 0.3 | Format/schema valid, all fields present |
| Completeness | 0.3 | Edge cases handled, nothing silently dropped |

Score each 1-5 with a one-line justification naming the failing span.

## LLM-as-judge: use and limits

Judge may rank/compare drafts and draft critiques. Known failure modes:
position bias, verbosity bias, self-preference, rubric drift. Mitigate:
blind order-swapped pairs, judge against the rubric text, spot-check with
a gold set. A judge verdict is advisory — on this team it NEVER closes a
WO. Closure needs mechanical evidence (below).

## Evaluator-optimizer loop, the team way

```
generate -> score vs rubric + run checks -> weakest dimension -> refine
(max 3 rounds; stop when score stops improving; log every round)
```

Doors (all on the VM; see SKILL.md for the full commands):

- Checklist on the pad: `python3 bin/padlog.py --lane <lane> --checklist '[...]'`
- Tick only proven items: `python3 bin/wo.py tick --lane <lane> --items <n> --evidence "<proof>"`
- Final gate: `bin/verify_gate.sh` — keep its real output.
- Close: `python3 bin/wo.py close --lane <lane> --evidence "<gate + test proof>"`

Evidence, not assertion: if there is no command output, file, or test
result behind a PASS, the item stays todo.
