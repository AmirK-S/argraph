"""AIF JSON export round trip on the toy dataset."""

import json

import pytest

from argraph.aif import from_aif, to_aif
from argraph.rdfgraph import load, theory_from_graph

TOY = "data/toy.ttl"


def signature(aif: dict) -> tuple:
    """The AIF-level structure, by node text: I-nodes, RA premises/conclusion, CA and PA pairs."""
    text = {n["nodeID"]: n["text"] for n in aif["nodes"]}
    kind = {n["nodeID"]: n["type"] for n in aif["nodes"]}
    into = {k: sorted(text[e["fromID"]] for e in aif["edges"] if e["toID"] == k) for k in text}
    out = {k: sorted(text[e["toID"]] if kind[e["toID"]] == "I" else "RA:" + str(into[e["toID"]])
                     for e in aif["edges"] if e["fromID"] == k) for k in text}
    return (sorted(t for k, t in text.items() if kind[k] == "I"),
            sorted((kind[k], t, tuple(into[k]), tuple(out[k])) for k, t in text.items() if kind[k] != "I"))


def test_aif_shape_is_aifdb_like():
    aif = to_aif(load(TOY))
    assert set(aif) == {"nodes", "edges", "locutions"}
    assert {n["type"] for n in aif["nodes"]} == {"I", "RA", "CA", "PA"}
    assert all(set(e) == {"edgeID", "fromID", "toID"} for e in aif["edges"])
    counts = {t: sum(n["type"] == t for n in aif["nodes"]) for t in ("I", "RA", "CA", "PA")}
    # 13 propositions, 4 inferences, 3 contradictions x 2 directions + 1 undercutter, 5 preferences
    assert counts == {"I": 13, "RA": 4, "CA": 7, "PA": 5}
    json.dumps(aif)


def test_round_trip_keeps_the_theory():
    g = load(TOY)
    back = from_aif(json.loads(json.dumps(to_aif(g))))
    assert theory_from_graph(back)[0] == theory_from_graph(g)[0]


def test_round_trip_without_extension_keeps_aif_structure():
    """Strip our extension key: a plain AIF consumer still gets the same graph structure."""
    aif = to_aif(load(TOY))
    for n in aif["nodes"]:
        del n["x_argraph"]
    again = to_aif(from_aif(aif))
    assert signature(again) == signature(aif)


def test_lone_ca_between_i_nodes_is_refused():
    aif = {"nodes": [{"nodeID": "1", "text": "p", "type": "I"}, {"nodeID": "2", "text": "q", "type": "I"},
                     {"nodeID": "3", "text": "Conflict", "type": "CA"}],
           "edges": [{"edgeID": "1", "fromID": "1", "toID": "3"}, {"edgeID": "2", "fromID": "3", "toID": "2"}]}
    with pytest.raises(ValueError, match="asymmetric"):
        from_aif(aif)
