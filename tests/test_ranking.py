import json

from evidence_pinned import rank

CANDS = [
    {"id": "c1", "text": "Option A"},
    {"id": "c2", "text": "Option B"},
    {"id": "c3", "text": "Option C"},
]


def fake(ranking):
    return lambda prompt: json.dumps({"ranking": ranking})


def test_orders_and_withholds():
    r = rank(fake([{"id": "c3", "reason": "best fit"}, {"id": "c1", "reason": "ok"}]), CANDS, "quality")
    assert [i.id for i in r.ordered] == ["c3", "c1"]
    assert r.withheld == ["c2"]
    assert not r.rejected


def test_rejects_introduced_item():
    # c9 is not a candidate — the model may not introduce it.
    r = rank(fake([{"id": "c1", "reason": "ok"}, {"id": "c9", "reason": "smuggled in"}]), CANDS, "quality")
    assert [i.id for i in r.ordered] == ["c1"]
    assert "c9" in r.rejected


def test_every_kept_item_has_a_reason():
    r = rank(fake([{"id": "c2", "reason": "clearest"}]), CANDS, "clarity")
    assert r.ordered[0].reason == "clearest"
