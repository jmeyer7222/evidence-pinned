"""evidence_pinned.core — require every model claim to cite evidence it was given.

Hand the model evidence rows with stable IDs. Require each factual claim in the
response to cite a row ID. Validate those citations against the rows and drop (or
flag) anything uncited or mis-cited. Return the surviving claims with their
evidence attached. The validator is deterministic; the model never gets to
introduce a fact it cannot point to.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Callable, Iterable

# A model is just a function from prompt text to response text (JSON expected).
LLM = Callable[[str], str]


@dataclass(frozen=True)
class Evidence:
    id: str
    text: str


class EvidenceSet:
    """An immutable, id-keyed set of evidence rows."""

    def __init__(self, rows: Iterable[object]):
        self._rows: dict[str, Evidence] = {}
        for r in rows:
            ev = r if isinstance(r, Evidence) else Evidence(str(r["id"]), str(r["text"]))
            if not ev.id:
                raise ValueError("evidence row needs a non-empty id")
            if ev.id in self._rows:
                raise ValueError(f"duplicate evidence id: {ev.id}")
            self._rows[ev.id] = ev

    def __contains__(self, rid: str) -> bool:
        return rid in self._rows

    def __iter__(self):
        return iter(self._rows.values())

    def __len__(self) -> int:
        return len(self._rows)

    def get(self, rid: str) -> "Evidence | None":
        return self._rows.get(rid)

    def as_prompt_block(self) -> str:
        return "\n".join(f"[{e.id}] {e.text}" for e in self)


@dataclass
class Claim:
    text: str
    citations: list[str]
    evidence: list[Evidence] = field(default_factory=list)


@dataclass
class DroppedClaim:
    text: str
    citations: list[str]
    reason: str


@dataclass
class PinResult:
    kept: list[Claim]
    dropped: list[DroppedClaim]
    raw: str

    def report(self) -> str:
        lines = [f"kept {len(self.kept)} / dropped {len(self.dropped)}"]
        for c in self.kept:
            lines.append(f"  OK  {c.text}  [{', '.join(c.citations)}]")
        for d in self.dropped:
            lines.append(f"  XX  {d.text}  ({d.reason})")
        return "\n".join(lines)


def _extract_json(text: str) -> dict:
    """Tolerate code fences / prose around the JSON object the model returns."""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object found in model output")
    return json.loads(m.group(0))


def pin(llm: LLM, evidence: EvidenceSet, prompt: str) -> PinResult:
    """Answer `prompt` over `evidence`, keeping only claims that cite real rows.

    A claim is DROPPED when it cites nothing ("uncited") or cites any id that is
    not in the evidence set ("mis-cited"). Surviving claims come back with their
    evidence rows attached.
    """
    from .prompts import build_pin_prompt

    raw = llm(build_pin_prompt(evidence, prompt))
    data = _extract_json(raw)

    kept: list[Claim] = []
    dropped: list[DroppedClaim] = []
    for item in data.get("claims", []):
        text = str(item.get("text", "")).strip()
        cites = [str(c) for c in (item.get("evidence") or [])]
        if not text:
            continue
        if not cites:
            dropped.append(DroppedClaim(text, cites, "uncited"))
            continue
        bad = [c for c in cites if c not in evidence]
        if bad:
            dropped.append(
                DroppedClaim(text, cites, f"mis-cited: {', '.join(bad)} not in evidence")
            )
            continue
        kept.append(Claim(text, cites, [evidence.get(c) for c in cites]))  # type: ignore[arg-type]
    return PinResult(kept, dropped, raw)
