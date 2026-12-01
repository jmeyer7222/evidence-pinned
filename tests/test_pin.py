import json

from evidence_pinned import EvidenceSet, pin

EV = EvidenceSet(
    [
        {"id": "e1", "text": "HbA1c 6.2% on 2026-03-01"},
        {"id": "e2", "text": "HbA1c 5.8% on 2026-06-01"},
    ]
)


def fake(claims):
    """A stand-in model that just returns the claims we hand it, as JSON."""
    return lambda prompt: json.dumps({"claims": claims})


def test_keeps_well_cited_claim():
    r = pin(fake([{"text": "HbA1c fell from 6.2 to 5.8", "evidence": ["e1", "e2"]}]), EV, "trend?")
    assert len(r.kept) == 1
    assert r.kept[0].citations == ["e1", "e2"]
    assert r.kept[0].evidence[0].text.startswith("HbA1c 6.2%")
    assert not r.dropped


def test_drops_fabricated_citation():
    # The model cites e99, which does not exist. This is the case the library exists for.
    r = pin(fake([{"text": "HbA1c is 9.0% (fabricated)", "evidence": ["e99"]}]), EV, "trend?")
    assert not r.kept
    assert r.dropped and "mis-cited" in r.dropped[0].reason


def test_drops_uncited_claim():
    r = pin(fake([{"text": "The patient is doing great", "evidence": []}]), EV, "trend?")
    assert not r.kept
    assert r.dropped[0].reason == "uncited"


def test_keeps_valid_drops_invalid_in_one_response():
    r = pin(
        fake(
            [
                {"text": "HbA1c improved", "evidence": ["e1", "e2"]},
                {"text": "Cholesterol is high", "evidence": ["e7"]},
            ]
        ),
        EV,
        "summary?",
    )
    assert [c.text for c in r.kept] == ["HbA1c improved"]
    assert [d.text for d in r.dropped] == ["Cholesterol is high"]


def test_tolerates_prose_and_code_fences_around_json():
    f = lambda p: 'Sure!\n```json\n{"claims":[{"text":"x","evidence":["e1"]}]}\n```'
    r = pin(f, EV, "q")
    assert len(r.kept) == 1
