# Prompt Patterns (condensed)

Load when choosing or tuning a prompting pattern. Full upstream detail
(model-family tables, token-cost curves) was dropped in adaptation;
context-budget and system-prompt material lives in SKILL.md's skeleton.

## Pattern selection

| Pattern | Best for | Cost | Reliability | Watch out |
|---------|----------|------|-------------|-----------|
| Zero-shot | Simple, well-defined tasks | Low | Medium | Ambiguous tasks drift |
| Few-shot | Format/variance problems | Medium | High | Examples must match target distribution |
| Chain-of-thought | Multi-step reasoning | Medium | High | Ask for steps, then final answer line |
| ReAct | Tasks needing tool/environment steps | High | Medium | Needs a stop condition |
| Tree/self-consistency | Hard reasoning, budget available | Very high | High | Rarely worth it; try CoT first |

Selection: simple+common -> zero-shot. Needs reasoning -> CoT (add few-shot
if format drifts). Needs actions -> ReAct. Reliability still short ->
few-shot before anything exotic.

## Templates

Zero-shot:
```text
Classify the sentiment of the review as Positive, Negative, or Neutral.
Review: {{review}}
Sentiment:
```

Few-shot (same task, stabilised):
```text
Classify the sentiment of the review as Positive, Negative, or Neutral.
Review: "The battery life is incredible, lasts all day." Sentiment: Positive
Review: "Stopped working after two weeks." Sentiment: Negative
Review: "It arrived on time and matches the description." Sentiment: Neutral
Review: {{review}}
Sentiment:
```

CoT:
```text
Solve step by step, then give the final answer on its own line as
"ANSWER: <value>".
Problem: {{problem}}
```

ReAct loop shape: `Thought: ... / Action: tool(args) / Observation: ...`
repeated until the model emits a final answer; cap iterations.

## Tuning rules

- Change one variable at a time; keep the baseline result.
- Vague prompt -> add contract (count, format, source limits), not volume:
  "Summarize in exactly 3 bullets, one sentence each, action verbs first,
  nothing not in the document."
- Context is an attention budget: irrelevant tokens degrade output.
  Put the task contract near the end, inputs in named slots, cut filler.
- Examples teach format; instructions set behaviour. If they conflict,
  the example usually wins — fix the conflict.
