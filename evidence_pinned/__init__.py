"""evidence-pinned — make an LLM's output traceable to evidence it was given.

    from evidence_pinned import EvidenceSet, pin

    ev = EvidenceSet([
        {"id": "e1", "text": "HbA1c 6.2% on 2026-03-01"},
        {"id": "e2", "text": "HbA1c 5.8% on 2026-06-01"},
    ])
    result = pin(my_llm, ev, "What is the trend?")
    print(result.report())   # kept claims cite real rows; the rest are dropped
"""
from .core import Claim, DroppedClaim, Evidence, EvidenceSet, PinResult, pin
from .ranking import RankedItem, RankResult, rank

__all__ = [
    "EvidenceSet",
    "Evidence",
    "Claim",
    "DroppedClaim",
    "PinResult",
    "pin",
    "rank",
    "RankResult",
    "RankedItem",
]
__version__ = "0.1.0"
