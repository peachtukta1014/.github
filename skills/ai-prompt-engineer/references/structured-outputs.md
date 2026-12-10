# Structured Outputs (condensed)

Load when output is machine-consumed. Methods, weakest to strongest:
prompt-based format (flexible, unreliable) < JSON mode (valid JSON,
schema still yours to enforce) < function/tool calling (strict schema).

## Contract first

State the schema in the prompt AND validate after:

```json
{"title": "string", "sentiment": "positive|negative|neutral",
 "score": 0.0, "evidence": ["short quotes"], "missing": null}
```

Rules that prevent the common failures:

| Failure | Cause | Fix |
|---------|-------|-----|
| Invented structure | No schema in prompt | Specify fields + types + example |
| Inconsistent field names | Ambiguous names | Descriptive names, one example |
| Missing optional data | Null behaviour unstated | State "null if not found" per field |
| Deep nesting breaks | Over-complex schema | Flatten; split into multiple calls |
| Silent garbage | No validation | Validate every payload; reject/repair |

## Validation loop (mandatory)

1. Parse; on failure, one repair round feeding back the validator error.
2. Validate against the schema (types, enums, required fields).
3. Still invalid -> fail loud, keep the raw output for debugging.
   Never silently coerce or invent missing values.

## Team gate

Structured-output quality is proven like any other claim: a test case set
on the VM, results recorded, WO closed with `--evidence` (see SKILL.md
Evaluation). A schema that only "looked right" in chat is unproven.
