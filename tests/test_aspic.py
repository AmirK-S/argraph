"""Structured arguments: examples reproduced from Modgil & Prakken.

MP18 = S. Modgil, H. Prakken (2018). Abstract rule-based argumentation. In
Handbook of Formal Argumentation, vol. 1, College Publications, ch. 6. It
restates Modgil & Prakken (2013, AIJ 195) and the 2014 tutorial (Argument &
Computation 5(1)) with the erratum on argument orderings. "~" is negation.
"""

import pytest

from argraph.aspic import (LAST_LINK, REBUT, UNDERCUT, UNDERMINE, WEAKEST_LINK, Ordering, Rule, Theory,
                           build_arguments, compute_attacks, solve)
from argraph.dung import IN, OUT, preferred_extensions


def R(name, ants, cons, strict=False):
    return Rule(name, tuple(ants), cons, strict)


def running_example(**prefs):
    """MP18 Example 2.5: Kn = {p}, Kp = {s, u, x}, d1..d5, s1, s2."""
    return Theory(
        axioms={"p"}, premises={"s", "u", "x"},
        rules=[R("d1", ["p"], "q"), R("d2", ["s"], "t"), R("d3", ["t"], "~d1"), R("d4", ["u"], "v"),
               R("d5", ["v", "x"], "~t"), R("s1", ["p", "q"], "r", True), R("s2", ["v"], "~s", True)],
        **prefs)


# Argument names of MP18 Examples 2.5 and 2.11, keyed by their (unique) conclusions.
NAMES = {"p": "A1", "q": "A2", "r": "A3", "s": "B1", "t": "B2", "~d1": "B3",
         "u": "C1", "v": "C2", "~s": "C3", "x": "D3", "~t": "D4"}


def named(res):
    return {NAMES[a.conclusion]: a for a in res.arguments}


def in_set(res):
    return {NAMES[a.conclusion] for a in res.arguments if res.labels[a] == IN}


def test_mp18_example_2_15_arguments_and_attacks():
    """MP18 Examples 2.11 and 2.15: 11 arguments; B3 attacks A2 and A3; C3 attacks
    B1, B2, B3; D4 attacks B2 and B3; B2 attacks D4. Nothing else. B1 does not
    rebut C3 because C3 has a strict top rule."""
    res = solve(running_example(), transposition=False)
    assert sorted(NAMES[a.conclusion] for a in res.arguments) == sorted(NAMES.values())
    pairs = {(NAMES[x.attacker.conclusion], NAMES[x.target.conclusion]) for x in res.attacks}
    assert pairs == {("B3", "A2"), ("B3", "A3"), ("C3", "B1"), ("C3", "B2"), ("C3", "B3"),
                     ("D4", "B2"), ("D4", "B3"), ("B2", "D4")}
    kinds = {(NAMES[x.attacker.conclusion], NAMES[x.target.conclusion]): x.kind for x in res.attacks}
    assert kinds[("B3", "A2")] == UNDERCUT
    assert kinds[("C3", "B1")] == UNDERMINE
    assert kinds[("D4", "B2")] == REBUT and kinds[("B2", "D4")] == REBUT


def test_mp18_example_2_13_undercut_ignores_preferences():
    """MP18 Example 2.13: the undercut of B3 on A2 succeeds as a defeat
    irrespective of the argument ordering. Here d3 < d1 and d2 < d1 make B3
    weaker than A2 under both orderings; the undercut still defeats."""
    for ordering in (LAST_LINK, WEAKEST_LINK):
        res = solve(running_example(rule_prefs={("d3", "d1"), ("d2", "d1")}), ordering, transposition=False)
        a = named(res)
        assert Ordering(res.theory, ordering).less(a["B3"], a["A2"])
        assert (a["B3"], a["A2"]) in res.defeats


def test_mp18_example_3_7_last_link():
    """MP18 Example 3.7: u <' s, x <' s, d2 < d5, d4 < d2, last-link. C3 does not
    defeat B1 ({d4} is below the empty set); D4 strictly defeats B2 (d2 < d5).
    By Example 2.19 the unique extension is {A1, A2, A3, C1, C2, C3, D3, D4, B1}."""
    th = running_example(premise_prefs={("u", "s"), ("x", "s")}, rule_prefs={("d2", "d5"), ("d4", "d2")})
    res = solve(th, LAST_LINK, transposition=False)
    a = named(res)
    assert (a["C3"], a["B1"]) not in res.defeats
    assert (a["D4"], a["B2"]) in res.defeats and (a["B2"], a["D4"]) not in res.defeats
    assert in_set(res) == {"A1", "A2", "A3", "C1", "C2", "C3", "D3", "D4", "B1"}


def test_mp18_example_3_9_weakest_link():
    """MP18 Example 3.9: same preferences, weakest-link. C3 does not defeat B1;
    B2 strictly defeats D4. By Example 2.19 the unique extension is
    {A1, B1, B2, B3, C1, C2, C3, D3}: r is not justified."""
    th = running_example(premise_prefs={("u", "s"), ("x", "s")}, rule_prefs={("d2", "d5"), ("d4", "d2")})
    res = solve(th, WEAKEST_LINK, transposition=False)
    a = named(res)
    assert (a["C3"], a["B1"]) not in res.defeats
    assert (a["B2"], a["D4"]) in res.defeats and (a["D4"], a["B2"]) not in res.defeats
    assert in_set(res) == {"A1", "B1", "B2", "B3", "C1", "C2", "C3", "D3"}
    assert res.status("r") == "unsupported"


def test_mp18_example_2_19_mutual_rebut_grounded_vs_preferred():
    """MP18 Example 2.19, last case: B2 and D4 defeat each other and C3 does not
    defeat B1 (last-link, no preferences: {d4} is below the empty set). Grounded
    extension {A1, B1, C1, C2, C3, D3}; two preferred extensions, one with D4,
    A2, A3 and one with B2, B3."""
    res = solve(running_example(), LAST_LINK, transposition=False)
    a = named(res)
    assert (a["B2"], a["D4"]) in res.defeats and (a["D4"], a["B2"]) in res.defeats
    assert in_set(res) == {"A1", "B1", "C1", "C2", "C3", "D3"}
    prefs = preferred_extensions(res.arguments, res.defeats)
    base = {"A1", "B1", "C1", "C2", "C3", "D3"}
    assert {frozenset(NAMES[x.conclusion] for x in e) for e in prefs} == {
        frozenset(base | {"D4", "A2", "A3"}), frozenset(base | {"B2", "B3"})}


def library(ordering):
    """MP18 Example 3.10: Kp = {Snores, Professor}; d1: Snores => Misbehaves;
    d2: Misbehaves => AccessDenied; d3: Professor => ~AccessDenied;
    Snores <' Professor; d1 < d2, d1 < d3, d3 < d2."""
    th = Theory(premises={"Snores", "Professor"},
                rules=[R("d1", ["Snores"], "Misbehaves"), R("d2", ["Misbehaves"], "AccessDenied"),
                       R("d3", ["Professor"], "~AccessDenied")],
                premise_prefs={("Snores", "Professor")}, rule_prefs={("d1", "d2"), ("d1", "d3"), ("d3", "d2")})
    return solve(th, ordering)


def test_mp18_example_3_10_last_link_vs_weakest_link():
    """MP18 Example 3.10. Last-link: B2 < A3, A3 strictly defeats B2, conclude
    AccessDenied. Weakest-link: A3 < B2, B2 strictly defeats A3, conclude
    ~AccessDenied."""
    ll = library(LAST_LINK)
    assert ll.status("AccessDenied") == "accepted"
    wl = library(WEAKEST_LINK)
    assert wl.status("AccessDenied") == "rejected" and wl.status("~AccessDenied") == "accepted"
    a3 = next(a for a in wl.arguments if a.conclusion == "AccessDenied")
    b2 = next(a for a in wl.arguments if a.conclusion == "~AccessDenied")
    assert Ordering(wl.theory, WEAKEST_LINK).less(a3, b2)
    assert Ordering(ll.theory, LAST_LINK).less(b2, a3)


def test_mp18_example_3_11_whisky_weakest_link():
    """MP18 Example 3.11: same form with empirical generalisations; weakest-link
    gives ~LikesWhisky, which MP18 call the reasonable outcome."""
    th = Theory(premises={"BornInScotland", "FitnessLover"},
                rules=[R("d1", ["BornInScotland"], "Scottish"), R("d2", ["Scottish"], "LikesWhisky"),
                       R("d3", ["FitnessLover"], "~LikesWhisky")],
                premise_prefs={("BornInScotland", "FitnessLover")},
                rule_prefs={("d1", "d2"), ("d1", "d3"), ("d3", "d2")})
    assert solve(th, WEAKEST_LINK).status("~LikesWhisky") == "accepted"


def married(strict_rules):
    """MP18 Example 3.1 (after Caminada & Amgoud 2007, Example 4):
    d1: WearsRing => Married; d2: PartyAnimal => Bachelor;
    s1: Married -> ~Bachelor; s2: Bachelor -> ~Married; Kp = {WearsRing, PartyAnimal}."""
    strict = {"s1": R("s1", ["Married"], "~Bachelor", True), "s2": R("s2", ["Bachelor"], "~Married", True)}
    return Theory(premises={"WearsRing", "PartyAnimal"},
                  rules=[R("d1", ["WearsRing"], "Married"), R("d2", ["PartyAnimal"], "Bachelor")]
                  + [strict[s] for s in strict_rules], rule_prefs={("d1", "d2")})


def test_mp18_example_3_1_rebut_only_on_defeasible_conclusions():
    """MP18 Example 3.1: A3 rebuts B3 on B2 and B3 rebuts A3 on A2; A2 does not
    rebut B3 since B3 applies a strict rule; likewise for B2 and A3."""
    res = solve(married(["s1", "s2"]), LAST_LINK, transposition=False)
    by = {a.conclusion: a for a in res.arguments}
    rebuts = {(x.attacker.conclusion, x.target.conclusion, x.on.conclusion) for x in res.attacks if x.kind == REBUT}
    assert ("~Bachelor", "~Married", "Bachelor") in rebuts
    assert ("~Married", "~Bachelor", "Married") in rebuts
    assert not any(x.attacker == by["Married"] and x.target == by["~Married"] for x in res.attacks)
    assert not any(x.attacker == by["Bachelor"] and x.target == by["~Bachelor"] for x in res.attacks)


def test_mp18_section_3_3_consistency_needs_transposition():
    """MP18 Section 3.3.1: with only s1, d1 < d2 and last-link, nothing is
    defeated and the extension holds both Bachelor and ~Bachelor (direct
    consistency fails). Adding the transposition s2 gives a unique extension of
    all arguments except A2 and A3."""
    bad = solve(married(["s1"]), LAST_LINK, transposition=False)
    assert not bad.defeats
    assert bad.status("Bachelor") == "inconsistent"
    assert any("transposition" in w for w in bad.warnings)
    good = solve(married(["s1"]), LAST_LINK, transposition=True)
    assert [str(r) for r in good.added_rules] == ["Bachelor -> ~Married"]
    out = {a.conclusion for a in good.arguments if good.labels[a] == OUT}
    assert out == {"Married", "~Bachelor"}
    assert good.status("Bachelor") == "accepted" and good.status("Married") == "rejected"


def test_cyclic_rules_terminate():
    """Restriction documented in DESIGN.md: no conclusion repeats on a branch,
    so p => q, q => p yields finitely many arguments."""
    th = Theory(premises={"p"}, rules=[R("r1", ["p"], "q"), R("r2", ["q"], "p")])
    assert len(build_arguments(th, th.rules)) == 2


def test_preference_cycle_rejected():
    with pytest.raises(ValueError):
        Ordering(Theory(rule_prefs={("a", "b"), ("b", "a")}))


def test_axiom_inconsistency_warns():
    res = solve(Theory(axioms={"a", "b"}, rules=[R("s", ["a"], "~b", True)]))
    assert any("axioms are inconsistent" in w for w in res.warnings)


def test_attack_list_keeps_failed_attacks():
    """Attack and defeat stay apart: a rebut that fails on preference is still listed."""
    res = library(WEAKEST_LINK)
    failed = [x for x in res.attacks if not x.defeat]
    assert [(x.attacker.conclusion, x.on.conclusion) for x in failed] == [("AccessDenied", "~AccessDenied")]
    assert compute_attacks(res.theory, res.arguments, Ordering(res.theory, WEAKEST_LINK)) == res.attacks


def test_transposition_name_collision_preserves_arguments():
    res = solve(Theory(premises={"~q"}, rules=[R("s", ["p"], "q", True), R("s/t1", ["~q"], "z")]))
    assert {a.conclusion for a in res.arguments} == {"~q", "~p", "z"}
    assert len({r.name for r in res.rules}) == len(res.rules)


@pytest.mark.parametrize("conclusion,strict", [("z", False), ("q", True)])
def test_argument_iri_changes_with_rule_content(conclusion, strict):
    from argraph.rdfgraph import arg_iri
    def derived(cons, is_strict):
        res = solve(Theory(premises={"p"}, rules=[R("r", ["p"], cons, is_strict)]), transposition=False)
        return next(a for a in res.arguments if a.rule)
    assert arg_iri(derived("q", False)) != arg_iri(derived(conclusion, strict))


@pytest.mark.parametrize("where", ["premise", "axiom", "rule", "pair", "preference", "status"])
def test_repeated_negation_is_rejected(where):
    with pytest.raises(ValueError, match="noncanonical"):
        if where == "premise":
            solve(Theory(premises={"~~p", "~p"}))
        elif where == "axiom":
            Theory(axioms={"~~p"})
        elif where == "rule":
            R("r", ["~~p"], "q")
        elif where == "pair":
            Theory(contradictory_pairs={frozenset({"~~p", "q"})})
        elif where == "preference":
            Theory(premise_prefs={("~~p", "q")})
        else:
            solve(Theory()).status("~~p")


def test_unsupported_is_split_into_no_argument_and_all_defeated():
    """'unsupported' covers two cases that the detailed status keeps apart: no argument concludes the
    literal, or every argument for it is OUT. status() still reports both as 'unsupported'."""
    th = Theory(premises={"a", "u"}, rules=[Rule("r1", ("a",), "b", False)],
                contradictory_pairs={frozenset({"u", "r1"})})
    res = solve(th)
    assert res.detailed_status("b") == "all-defeated" and res.status("b") == "unsupported"
    assert res.detailed_status("c") == "no-argument" and res.status("c") == "unsupported"
    assert res.detailed_status("a") == "accepted"
