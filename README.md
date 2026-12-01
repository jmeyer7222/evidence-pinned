# evidence-pinned

**Make an LLM's output traceable to evidence you gave it — and drop anything it can't cite.**

Language models are useful right up until they state a fact that isn't in front of
them. `evidence-pinned` closes that gap with a small, deterministic contract: you
hand the model evidence rows with stable IDs, and every factual claim it returns
must cite one. Claims that cite nothing, or cite an ID that doesn't exist, are
dropped before they reach your application. What survives is attached to the exact
rows that support it.

It is provider-agnostic — `pin()` and `rank()` take **any** `prompt -> text`
function, so you can wrap whatever model you already use (one-line adapters for
Anthropic and OpenAI are included). The whole library is small enough to read in
one sitting, and the validator is plain Python with no model in the loop, so the
check is reproducible and auditable.

There's also a **ranking mode** for the adjacent problem: when you want a model to
order a list, it may *reorder* and *withhold*, but it may **not introduce** an item
that wasn't a candidate. Re-rank and drop, never invent.

## Install

```bash
pip install evidence-pinned                 # core, zero dependencies
pip install "evidence-pinned[anthropic]"    # + Anthropic adapter
pip install "evidence-pinned[openai]"       # + OpenAI adapter
```

## Pinning claims to evidence

```python
from evidence_pinned import EvidenceSet, pin
from evidence_pinned.adapters import anthropic_llm

evidence = EvidenceSet([
    {"id": "e1", "text": "HbA1c 6.2% on 2026-03-01"},
    {"id": "e2", "text": "HbA1c 5.8% on 2026-06-01"},
])

result = pin(anthropic_llm(), evidence, "What is the HbA1c trend?")
print(result.report())
```

### Before / after

A model, left alone, might answer:

> "HbA1c improved from 6.2% to 5.8%, and kidney function is stable."

The second half is unsupported — there is no kidney row. With `evidence-pinned`
the model is asked to cite, and the validator does the rest:

```
kept 1 / dropped 1
  OK  HbA1c improved from 6.2% to 5.8%  [e1, e2]
  XX  Kidney function is stable  (uncited)
```

`result.kept` carries the surviving claims with their `Evidence` rows attached;
`result.dropped` tells you exactly what was cut and why. A fabricated citation
(`["e99"]`) is dropped as `mis-cited`.

## Ranking: reorder and withhold, never introduce

```python
from evidence_pinned import rank

candidates = [{"id": "c1", "text": "Plan A"}, {"id": "c2", "text": "Plan B"}, {"id": "c3", "text": "Plan C"}]
result = rank(my_llm, candidates, criterion="lowest risk first")

print(result.report())
# ordered items each carry the model's reason; anything the model tried to
# invent lands in result.rejected, never in your output.
```

## Why this exists

This is the generic form of an adjudication step from a clinical product, where the
rule is strict: the model may reorder and withhold, but it may never introduce a
fact the system can't trace to a row. Pulled out of that setting, it's just a
useful guard for any RAG or agent feature. Companion essay:
[*"Compute what must be true. Let the model judge the rest."*](https://pivotwellness.com/engineering) *(link pending publish)*.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## How this was built

I built this with heavy use of AI coding agents (Claude Code) — the same way I
build at Pivot Wellness, and the practice I'd bring to a forward-deployed role.
The design, the contract it enforces, the decisions about what to hold strict, and
the review are mine; the agent did much of the typing. I'm explicit about that
because being honest about how software actually gets made now is more useful than
pretending otherwise.

## License

MIT — see [LICENSE](LICENSE).
