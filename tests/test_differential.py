"""Differential tests against independent implementations.

1. Random Dung frameworks: argraph.dung versus py_arg (Utrecht, package
   "python-argumentation" 2.0.2) and versus the naive brute force in
   naive_oracle.py, for grounded and preferred semantics.
2. Random small ASPIC+ theories (literals, strict and defeasible rules,
   undercutters, axioms, ordinary premises, random strict preferences):
   argument structures, defeats and grounded extensions of argraph.aspic versus py_arg's ASPIC+
   implementation, under elitist last-link and weakest-link.

Seeds are fixed so a failure is reproducible.
"""

import random

import pytest

import naive_oracle as naive
from argraph.aspic import LAST_LINK, WEAKEST_LINK, Rule, Theory, neg, solve, transitive_closure
from argraph.dung import IN, grounded_labelling, preferred_extensions

py_arg = pytest.importorskip("py_arg")
pytestmark = pytest.mark.slow
from py_arg.abstract_argumentation_classes.abstract_argumentation_framework import (  # noqa: E402
    AbstractArgumentationFramework)
from py_arg.abstract_argumentation_classes.argument import Argument  # noqa: E402
from py_arg.abstract_argumentation_classes.defeat import Defeat  # noqa: E402
from py_arg.algorithms.semantics.get_grounded_extension import get_grounded_extension  # noqa: E402
from py_arg.algorithms.semantics.get_preferred_extensions import get_preferred_extensions  # noqa: E402
from py_arg.aspic_classes.argumentation_system import ArgumentationSystem  # noqa: E402
from py_arg.aspic_classes.argumentation_theory import ArgumentationTheory  # noqa: E402
from py_arg.aspic_classes.defeasible_rule import DefeasibleRule  # noqa: E402
from py_arg.aspic_classes.literal import Literal  # noqa: E402
from py_arg.aspic_classes.orderings.argument_orderings.last_link_ordering import LastLinkElitistOrdering  # noqa: E402
from py_arg.aspic_classes.orderings.argument_orderings.weakest_link_ordering import (  # noqa: E402
    WeakestLinkElitistOrdering)
from py_arg.aspic_classes.orderings.preference_preorder import PreferencePreorder  # noqa: E402
from py_arg.aspic_classes.strict_rule import StrictRule  # noqa: E402

N_DUNG = 400
N_ASPIC = 300


def random_af(rng):
    n = rng.randint(1, 8)
    p = rng.choice([0.1, 0.2, 0.3, 0.5])
    args = [f"a{i}" for i in range(n)]
    return args, {(x, y) for x in args for y in args if rng.random() < p}


def test_dung_grounded_and_preferred_against_py_arg_and_brute_force():
    rng = random.Random(20261205)
    for case in range(N_DUNG):
        args, att = random_af(rng)
        ours_g = {a for a, lab in grounded_labelling(args, att).items() if lab == IN}
        ours_p = set(preferred_extensions(args, att))
        objs = {a: Argument(a) for a in args}
        af = AbstractArgumentationFramework("af", list(objs.values()), [Defeat(objs[x], objs[y]) for x, y in att])
        assert ours_g == {a.name for a in get_grounded_extension(af)}, (case, args, att)
        assert ours_g == naive.grounded(args, att), (case, args, att)
        assert ours_p == naive.preferred(args, att), (case, args, att)
        assert ours_p == {frozenset(a.name for a in e) for e in get_preferred_extensions(af)}, (case, args, att)


def random_theory(rng):
    atoms = ["a", "b", "c", "d", "e"]
    lits = atoms + ["~" + x for x in atoms]
    kb = rng.sample(lits, rng.randint(2, 6))
    axioms = {x for x in kb if rng.random() < 0.25}
    premises = set(kb) - axioms
    rules, seen = [], set()
    for i in range(rng.randint(4, 9)):
        ants = tuple(sorted(set(rng.sample(lits, rng.randint(1, 2)))))
        strict = rng.random() < 0.25
        defeasible_names = [r.name for r in rules if not r.strict]
        if defeasible_names and rng.random() < 0.25:
            cons = "~" + rng.choice(defeasible_names)
        else:
            cons = rng.choice([x for x in lits if x not in ants])
        if (ants, cons) in seen:  # py_arg identifies rules by their text
            continue
        seen.add((ants, cons))
        rules.append(Rule(f"r{i}", ants, cons, strict))

    def random_order(items):
        items = list(items)
        rng.shuffle(items)
        pairs = {(items[i], items[j]) for i in range(len(items)) for j in range(i + 1, len(items)) if rng.random() < 0.4}
        return transitive_closure(pairs)

    return Theory(axioms, premises, rules,
                  rule_prefs=random_order(r.name for r in rules if not r.strict),
                  premise_prefs=random_order(premises))


def independent_rules(th, transposition):
    """Close raw strict rule texts without calling argraph's preprocessing."""
    rules = list(th.rules)
    if transposition:
        strict = {(frozenset(r.antecedents), r.consequent) for r in rules if r.strict}
        while True:
            additions = set()
            for ants, cons in strict:
                for ant in ants:
                    additions.add((frozenset((ants - {ant}) | {neg(cons)}), neg(ant)))
            additions -= strict
            if not additions:
                break
            for ants, cons in sorted(additions, key=lambda x: (sorted(x[0]), x[1])):
                rules.append(Rule(f"oracle/{len(rules)}", tuple(sorted(ants)), cons, True))
            strict |= additions
    return rules


def ours_structure(a):
    if a.rule is None:
        return ("axiom" if a.axiom else "premise", a.conclusion)
    r = a.rule
    return ("rule", r.strict, tuple(sorted(r.antecedents)), r.consequent,
            tuple(sorted(ours_structure(sub) for sub in a.subs)))


def py_arg_grounded_conclusions(th, rules, ordering):
    """Conclusions of py_arg's grounded extension, for the same theory and rule set."""
    names = {r.name for r in rules if not r.strict}

    def to_py(lit):  # py_arg writes the negation of a rule name n(r) as "-" + name
        return "-" + lit[1:] if lit.startswith("~") and lit[1:] in names else lit

    strings = set(names) | th.axioms | th.premises | {x for r in rules for x in (*r.antecedents, r.consequent)}
    strings |= {neg(x) for x in strings}
    lang = {to_py(x): Literal(to_py(x)) for x in strings}
    for x in strings:
        lang[to_py(x)].contraries_and_contradictories = {lang[to_py(neg(x))]}
    objs = {}
    for r in rules:
        cls = StrictRule if r.strict else DefeasibleRule
        objs[r.name] = cls(r.name, {lang[to_py(a)] for a in r.antecedents}, lang[to_py(r.consequent)])
    system = ArgumentationSystem(
        lang, {}, [objs[r.name] for r in rules if r.strict], [objs[r.name] for r in rules if not r.strict],
        PreferencePreorder([(objs[lo], objs[hi]) for lo, hi in th.rule_prefs]), add_defeasible_rule_literals=False)
    theory = ArgumentationTheory(system, [lang[x] for x in sorted(th.axioms)], [lang[x] for x in sorted(th.premises)],
                                 PreferencePreorder([(lang[lo], lang[hi]) for lo, hi in th.premise_prefs]))
    cls = LastLinkElitistOrdering if ordering == LAST_LINK else WeakestLinkElitistOrdering
    order = cls(system.rule_preferences, theory.ordinary_premise_preferences)
    af = theory.create_abstract_argumentation_framework("af", order)
    back = {"-" + n: "~" + n for n in names}

    def literal(x):
        return back.get(str(x), str(x))

    def structure(a):
        r = a.top_rule
        if r is None:
            return ("axiom" if a.axiom_premises else "premise", literal(a.conclusion))
        return ("rule", isinstance(r, StrictRule), tuple(sorted(literal(x) for x in r.antecedents)),
                literal(r.consequent), tuple(sorted(structure(sub) for sub in a.direct_sub_arguments)))

    return ({structure(a) for a in theory.all_arguments},
            {structure(a) for a in get_grounded_extension(af)},
            {(structure(d.from_argument), structure(d.to_argument)) for d in af.defeats})



@pytest.mark.parametrize("transposition", [False, True])
@pytest.mark.parametrize("ordering", [LAST_LINK, WEAKEST_LINK])
def test_aspic_grounded_conclusions_against_py_arg(ordering, transposition):
    rng = random.Random(7)
    nontrivial = 0
    for case in range(N_ASPIC):
        th = random_theory(rng)
        res = solve(th, ordering, transposition)
        ours_built = {ours_structure(a) for a in res.arguments}
        ours = {ours_structure(a) for a in res.arguments if res.labels[a] == IN}
        theirs_built, theirs, defeats = py_arg_grounded_conclusions(th, independent_rules(th, transposition), ordering)
        assert {(ours_structure(a), ours_structure(b)) for a, b in res.defeats} == defeats, (case, th)
        assert ours_built == theirs_built, (case, th)
        assert ours == theirs, (case, th, ours, theirs)
        nontrivial += any(x.defeat for x in res.attacks) and any(not x.defeat for x in res.attacks)
    assert nontrivial > N_ASPIC // 10  # enough cases where preferences actually decide something
