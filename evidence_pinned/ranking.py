"""Ranking mode: the model may reorder and withhold, but may not introduce.

Give the model a candidate list (each with an id). It returns a permutation —
possibly a subset — with a reason per kept item. Any id it tries to add that was
not a candidate is rejected, not surfaced. This is the ordering constraint in its
generic form: re-rank and drop, never invent.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .core import LLM, _extract_json


@dataclass
class RankedItem:
    id: str
    reason: str


@dataclass
class RankResult:
    ordered: list[RankedItem]
    withheld: list[str]      # candidates the model chose to omit
    rejected: list[str]      # ids the model tried to introduce (not candidates)

    def report(self) -> str:
        lines = [
            f"ranked {len(self.ordered)}  withheld {len(self.withheld)}  "
            f"rejected {len(self.rejected)}"
        ]
        for i, it in enumerate(self.ordered, 1):
            lines.append(f"  {i}. {it.id} — {it.reason}")
        if self.withheld:
            lines.append(f"  withheld: {', '.join(self.withheld)}")
        if self.rejected:
            lines.append(f"  rejected (introduced): {', '.join(self.rejected)}")
        return "\n".join(lines)


def rank(llm: LLM, candidates: Sequence[dict], criterion: str) -> RankResult:
    from .prompts import build_rank_prompt

    ids = [str(c["id"]) for c in candidates]
    idset = set(ids)
    data = _extract_json(llm(build_rank_prompt(candidates, criterion)))

    ordered: list[RankedItem] = []
    rejected: list[str] = []
    seen: set[str] = set()
    for row in data.get("ranking", []):
        rid = str(row.get("id", ""))
        reason = str(row.get("reason", "")).strip()
        if rid not in idset:
            rejected.append(rid)      # may not introduce
            continue
        if rid in seen:
            continue                   # no duplicates
        seen.add(rid)
        ordered.append(RankedItem(rid, reason))

    withheld = [i for i in ids if i not in seen]
    return RankResult(ordered, withheld, rejected)
