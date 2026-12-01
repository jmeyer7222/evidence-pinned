"""Prompt templates. Kept deliberately small and readable — the whole point is
that the contract is legible, not clever."""
from __future__ import annotations

from .core import EvidenceSet

PIN_INSTRUCTIONS = (
    "You are given numbered EVIDENCE rows. Answer the QUESTION using ONLY those rows.\n"
    "Respond as JSON of the form:\n"
    '{"claims": [{"text": "<one factual statement>", "evidence": ["<id>", ...]}, ...]}\n'
    "Rules: every claim must cite at least one evidence id shown below; never state "
    "a fact you cannot cite; never invent an id."
)


def build_pin_prompt(evidence: EvidenceSet, question: str) -> str:
    return (
        f"{PIN_INSTRUCTIONS}\n\nEVIDENCE:\n{evidence.as_prompt_block()}\n\n"
        f"QUESTION:\n{question}\n\nJSON:"
    )


RANK_INSTRUCTIONS = (
    "You are given CANDIDATES by id. Return a ranking as JSON:\n"
    '{"ranking": [{"id": "<candidate id>", "reason": "<why it sits here>"}, ...]}\n'
    "Rules: you may reorder, you may withhold (omit) items, you MUST give a reason "
    "for every item you keep, and you may NOT introduce any id that is not a candidate."
)


def build_rank_prompt(candidates, criterion: str) -> str:
    block = "\n".join(f"[{c['id']}] {c['text']}" for c in candidates)
    return f"{RANK_INSTRUCTIONS}\n\nCRITERION:\n{criterion}\n\nCANDIDATES:\n{block}\n\nJSON:"
