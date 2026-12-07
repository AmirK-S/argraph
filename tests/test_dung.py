"""Abstract argumentation: textbook frameworks with known answers."""

from argraph.dung import IN, OUT, UNDEC, grounded_labelling, labelling_from_extension, preferred_extensions


def ext(*names):
    return frozenset(names)


def test_dung_1995_example_3_reinstatement():
    """Dung 1995, Examples 3, 8 and 21: AR = {i1, i2, a}, attacks = {(i1,a), (a,i1), (i2,a)}.

    Exactly one preferred extension {i1, i2}, which is also the grounded
    extension: i2 defeats a and so reinstates i1.
    """
    args = {"i1", "i2", "a"}
    att = {("i1", "a"), ("a", "i1"), ("i2", "a")}
    assert grounded_labelling(args, att) == {"i1": IN, "i2": IN, "a": OUT}
    assert preferred_extensions(args, att) == [ext("i1", "i2")]


def test_dung_1995_example_9_nixon_diamond():
    """Dung 1995, Examples 9 and 22 (Nixon diamond): AR = {A, B}, attacks = {(A,B), (B,A)}.

    Two preferred extensions {A} and {B}; the grounded extension is empty.
    """
    args, att = {"A", "B"}, {("A", "B"), ("B", "A")}
    assert grounded_labelling(args, att) == {"A": UNDEC, "B": UNDEC}
    assert set(preferred_extensions(args, att)) == {ext("A"), ext("B")}


def test_dung_1995_lemma_15_self_attack():
    """Dung 1995, proof of Lemma 15: AR = {A}, attacks = {(A,A)}: empty preferred extension."""
    assert preferred_extensions({"A"}, {("A", "A")}) == [ext()]
    assert grounded_labelling({"A"}, {("A", "A")}) == {"A": UNDEC}


def test_dung_1995_section_6_self_defeating_attacker():
    """Dung 1995, Section 6: ({A, B}, {(A,A), (A,B)}): the only preferred extension is empty."""
    args, att = {"A", "B"}, {("A", "A"), ("A", "B")}
    assert preferred_extensions(args, att) == [ext()]
    assert grounded_labelling(args, att) == {"A": UNDEC, "B": UNDEC}


def test_caminada_2006_figure_1():
    """Caminada 2006, Figure 1 and the text under Definition 5.

    Left: A defeats B, B defeats C: one reinstatement labelling, A in, B out, C in.
    Middle: D and E defeat each other: three labellings; grounded has both undec.
    Right: F defeats itself: one labelling, F undec.
    """
    assert grounded_labelling({"A", "B", "C"}, {("A", "B"), ("B", "C")}) == {"A": IN, "B": OUT, "C": IN}
    middle = {("D", "E"), ("E", "D")}
    assert grounded_labelling({"D", "E"}, middle) == {"D": UNDEC, "E": UNDEC}
    prefs = preferred_extensions({"D", "E"}, middle)
    assert {frozenset(labelling_from_extension(e, {"D", "E"}, middle).items()) for e in prefs} == {
        frozenset({("D", IN), ("E", OUT)}), frozenset({("D", OUT), ("E", IN)})}
    assert grounded_labelling({"F"}, {("F", "F")}) == {"F": UNDEC}


def test_caminada_2006_example_1_odd_cycle():
    """Caminada 2006, Example 1: A<->B, B->C, C->D, D->E, E->C.

    Two preferred extensions: {B, D} and {A}. C, D, E form an odd cycle, so
    under {A} they stay undecided. Grounded: everything undecided.
    """
    args = set("ABCDE")
    att = {("A", "B"), ("B", "A"), ("B", "C"), ("C", "D"), ("D", "E"), ("E", "C")}
    assert set(preferred_extensions(args, att)) == {ext("B", "D"), ext("A")}
    assert set(grounded_labelling(args, att).values()) == {UNDEC}
    assert labelling_from_extension({"A"}, args, att) == {"A": IN, "B": OUT, "C": UNDEC, "D": UNDEC, "E": UNDEC}


def test_odd_cycle_of_three():
    """a->b->c->a (the cycle C, D, E of Caminada 2006, Example 1, on its own).

    By Dung 1995, Definitions 7 and 20: the only admissible set is empty, so the
    grounded extension and the unique preferred extension are both empty.
    """
    args, att = {"a", "b", "c"}, {("a", "b"), ("b", "c"), ("c", "a")}
    assert set(grounded_labelling(args, att).values()) == {UNDEC}
    assert preferred_extensions(args, att) == [ext()]


def _random_framework(rng, n, p):
    args = [f"a{i}" for i in range(n)]
    att = {(x, y) for x in args for y in args if rng.random() < p}
    return args, att


def test_preferred_with_reductions_equals_brute_force_on_small_graphs():
    """Grounded reduction and component decomposition change nothing: 600 seeded random frameworks of
    1 to 9 arguments, with and without self-attacks, against the naive oracle written from Dung's definitions."""
    import random
    import naive_oracle as naive
    rng = random.Random(2026)
    for case in range(600):
        args, att = _random_framework(rng, rng.randint(1, 9), rng.choice([0.08, 0.15, 0.25, 0.4]))
        assert set(preferred_extensions(args, att)) == naive.preferred(args, att), (case, args, att)


def test_preferred_scales_past_the_old_cap_when_components_are_small():
    """40 independent mutual attacks (80 arguments) plus a grounded chain: 2^40 extensions would be too
    many, so the extension cap is hit; 10 pairs give 1024 extensions, each with the grounded part."""
    import pytest
    pairs = [(f"x{i}", f"y{i}") for i in range(10)]
    chain = {("c0", "c1"), ("c1", "c2")}
    args = {a for p in pairs for a in p} | {"c0", "c1", "c2"} | {f"free{i}" for i in range(50)}
    att = {(x, y) for x, y in pairs} | {(y, x) for x, y in pairs} | chain
    exts = preferred_extensions(args, att)
    assert len(args) > 24 and len(exts) == 2 ** 10
    assert all({"c0", "c2"} | {f"free{i}" for i in range(50)} <= e and "c1" not in e for e in exts)
    many = [(f"x{i}", f"y{i}") for i in range(40)]
    big = {(x, y) for x, y in many} | {(y, x) for x, y in many}
    with pytest.raises(ValueError, match="max_extensions"):
        preferred_extensions({a for p in many for a in p}, big)
    ring = {(f"r{i}", f"r{(i + 1) % 26}") for i in range(26)}
    with pytest.raises(ValueError, match="max_args"):
        preferred_extensions({f"r{i}" for i in range(26)}, ring)


def test_acceptance_in_preferred_counts_credulous_and_sceptical():
    from argraph.dung import acceptance_in_preferred
    exts = preferred_extensions({"A", "B", "C"}, {("A", "B"), ("B", "A"), ("B", "C")})
    assert set(exts) == {ext("A", "C"), ext("B")}
    assert acceptance_in_preferred(exts, {"C"}, {"B"}) == dict(accepted_in=1, rejected_in=1, of=2, credulous=True, sceptical=False)
    assert acceptance_in_preferred(exts, set(), set())["credulous"] is False
