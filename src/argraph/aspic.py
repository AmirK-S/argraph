"""A restricted ASPIC+ fragment: arguments, attacks, defeats, orderings.

Definitions follow Modgil & Prakken (2018), "Abstract rule-based
argumentation", Handbook of Formal Argumentation vol. 1, ch. 6 (cited below as
MP18), which restates Modgil & Prakken (2013, 2014) with the published erratum
on argument orderings. What is in and out of scope is listed in docs/DESIGN.md.

Language: literals are strings. "~x" is the negation of "x". Repeated leading negation is rejected.
Further contradictory pairs can be declared (always symmetric). The name n(r)
of a defeasible rule r is the literal r.name, so an argument concluding a
contradictory of r.name undercuts r.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from itertools import product
import json

from argraph.dung import IN, UNDEC, grounded_labelling

NEG = "~"
WEAKEST_LINK, LAST_LINK = "weakest-link", "last-link"
UNDERCUT, REBUT, UNDERMINE = "undercut", "rebut", "undermine"
UNSUPPORTED = ("no-argument", "all-defeated")


def neg(lit: str) -> str:
    if lit.startswith("~~"):
        raise ValueError("noncanonical literal: repeated negation")
    return lit[1:] if lit.startswith(NEG) else NEG + lit


@dataclass(frozen=True)
class Rule:
    name: str
    antecedents: tuple[str, ...]
    consequent: str
    strict: bool
    transposed_from: str | None = None

    def __post_init__(self) -> None:
        for lit in (self.name, *self.antecedents, self.consequent):
            neg(lit)

    def __str__(self) -> str:
        arrow = "->" if self.strict else "=>"
        return f"{', '.join(self.antecedents)} {arrow} {self.consequent}"


@dataclass
class Theory:
    """An argumentation theory: knowledge base, rules, contrariness, preferences.

    rule_prefs / premise_prefs hold (weaker, stronger) pairs. They are closed
    transitively; a cycle is rejected because the strict order must be acyclic.
    """

    axioms: set[str] = field(default_factory=set)
    premises: set[str] = field(default_factory=set)
    rules: list[Rule] = field(default_factory=list)
    contradictory_pairs: set[frozenset[str]] = field(default_factory=set)
    rule_prefs: set[tuple[str, str]] = field(default_factory=set)
    premise_prefs: set[tuple[str, str]] = field(default_factory=set)

    def __post_init__(self) -> None:
        for lit in (self.axioms | self.premises
                    | {x for pair in self.contradictory_pairs for x in pair}
                    | {x for pair in self.premise_prefs | self.rule_prefs for x in pair}):
            neg(lit)
        if self.axioms & self.premises:
            raise ValueError(f"axioms and ordinary premises overlap: {self.axioms & self.premises}")
        names = [r.name for r in self.rules]
        if len(names) != len(set(names)):
            raise ValueError("rule names must be unique")

    def contradictories(self, lit: str) -> set[str]:
        out = {neg(lit)}
        for pair in self.contradictory_pairs:
            if lit in pair:
                out |= pair - {lit}
        return out


def transitive_closure(pairs: set[tuple[str, str]]) -> set[tuple[str, str]]:
    closure = set(pairs)
    while True:
        new = {(a, d) for a, b in closure for c, d in closure if b == c} - closure
        if not new:
            break
        closure |= new
    if any(a == b for a, b in closure):
        raise ValueError("preference cycle: the strict order must be acyclic")
    return closure


def close_under_transposition(th: Theory) -> list[Rule]:
    """Strict rules added so that Rs is closed under transposition (MP18 Def 3.2).

    For phi_1..phi_n -> psi and each i, add phi_1..-psi..phi_n -> -phi_i, for
    every contradictory -psi of psi and -phi_i of phi_i, until a fixpoint.
    """
    have = {(frozenset(r.antecedents), r.consequent) for r in th.rules if r.strict}
    queue = [r for r in th.rules if r.strict]
    added: list[Rule] = []
    names = {r.name for r in th.rules}
    while queue:
        r = queue.pop(0)
        root = r.transposed_from or r.name
        for i, phi in enumerate(r.antecedents):
            for c in sorted(th.contradictories(r.consequent)):
                for d in sorted(th.contradictories(phi)):
                    ants = tuple(sorted(set(r.antecedents[:i] + (c,) + r.antecedents[i + 1:])))
                    key = (frozenset(ants), d)
                    if key in have:
                        continue
                    have.add(key)
                    serial = len(added) + 1
                    while f"{root}/t{serial}" in names:
                        serial += 1
                    name = f"{root}/t{serial}"
                    names.add(name)
                    new = Rule(name, ants, d, True, root)
                    added.append(new)
                    queue.append(new)
    return added


class Argument:
    """An ASPIC+ argument (MP18 Def 2.4). Equal structure means equal argument."""

    def __init__(self, conclusion: str, rule: Rule | None, subs: tuple["Argument", ...], axiom: bool = False):
        self.conclusion = conclusion
        self.rule = rule
        self.subs = subs
        self.axiom = axiom
        if rule is None:
            self.key = json.dumps(("ax" if axiom else "p", conclusion), separators=(",", ":"))
            self.sub_args = frozenset({self})
            self.prem = frozenset({conclusion})
            self.prem_p = frozenset() if axiom else frozenset({conclusion})
            self.def_rules = frozenset()
            self.last_def_rules = frozenset()
            self.conclusions = frozenset({conclusion})
        else:
            self.key = json.dumps(("rule", rule.name, rule.antecedents, rule.consequent,
                                   rule.strict, conclusion, tuple(s.key for s in subs)), separators=(",", ":"))
            self.sub_args = frozenset({self}).union(*(s.sub_args for s in subs))
            self.prem = frozenset().union(*(s.prem for s in subs))
            self.prem_p = frozenset().union(*(s.prem_p for s in subs))
            below = frozenset().union(*(s.def_rules for s in subs))
            self.def_rules = below if rule.strict else below | {rule.name}
            # MP18 Def 3.5
            if rule.strict:
                self.last_def_rules = frozenset().union(*(s.last_def_rules for s in subs))
            else:
                self.last_def_rules = frozenset({rule.name})
            self.conclusions = frozenset({conclusion}).union(*(s.conclusions for s in subs))

    @property
    def strict(self) -> bool:  # MP18 Def 2.6
        return not self.def_rules

    @property
    def firm(self) -> bool:
        return not self.prem_p

    @property
    def is_premise(self) -> bool:
        return self.rule is None

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Argument) and self.key == other.key

    def __hash__(self) -> int:
        return hash(self.key)

    def __repr__(self) -> str:
        return self.key


def build_arguments(th: Theory, rules: list[Rule], max_arguments: int = 5000) -> list[Argument]:
    """All arguments, built bottom-up to a fixpoint.

    Restriction (not in MP18): an argument is not built if its conclusion
    already occurs among the conclusions of its sub-arguments. This keeps the
    set finite when rules are cyclic.
    """
    by_conc: dict[str, list[Argument]] = defaultdict(list)
    seen: dict[str, Argument] = {}

    def add(a: Argument) -> bool:
        if a.key in seen:
            return False
        if len(seen) >= max_arguments:
            raise ValueError(f"more than {max_arguments} arguments; graph too large for this prototype")
        seen[a.key] = a
        by_conc[a.conclusion].append(a)
        return True

    for p in sorted(th.axioms):
        add(Argument(p, None, (), axiom=True))
    for p in sorted(th.premises):
        add(Argument(p, None, ()))
    changed = True
    while changed:
        changed = False
        for r in rules:
            options = [[a for a in by_conc.get(x, []) if r.consequent not in a.conclusions] for x in r.antecedents]
            if not all(options):
                continue
            for combo in product(*options):
                if add(Argument(r.consequent, r, tuple(combo))):
                    changed = True
    return list(seen.values())


def set_less(g: frozenset, h: frozenset, lt: set[tuple[str, str]]) -> bool:
    """Elitist strict set comparison (MP18 Def 3.4, s = Eli)."""
    if not g:
        return False
    if not h:
        return True
    return any(all((x, y) in lt for y in h) for x in g)


class Ordering:
    """Strict argument ordering A < B (MP18 Def 3.6 last-link, Def 3.8 weakest-link)."""

    def __init__(self, th: Theory, principle: str = WEAKEST_LINK):
        if principle not in (WEAKEST_LINK, LAST_LINK):
            raise ValueError(principle)
        self.principle = principle
        self.rule_lt = transitive_closure(th.rule_prefs)
        self.prem_lt = transitive_closure(th.premise_prefs)

    def less(self, a: Argument, b: Argument) -> bool:
        if self.principle == LAST_LINK:
            if set_less(a.last_def_rules, b.last_def_rules, self.rule_lt):
                return True
            return (not a.last_def_rules and not b.last_def_rules
                    and set_less(a.prem_p, b.prem_p, self.prem_lt))
        if a.strict and b.strict:
            return set_less(a.prem_p, b.prem_p, self.prem_lt)
        if a.firm and b.firm:
            return set_less(a.def_rules, b.def_rules, self.rule_lt)
        return set_less(a.prem_p, b.prem_p, self.prem_lt) and set_less(a.def_rules, b.def_rules, self.rule_lt)


@dataclass(frozen=True)
class Attack:
    """A attacks B on its sub-argument `on`; `defeat` says whether it succeeds."""

    attacker: Argument
    target: Argument
    on: Argument
    kind: str
    defeat: bool


def compute_attacks(th: Theory, args: list[Argument], ordering: Ordering) -> list[Attack]:
    """MP18 Def 2.10 (attacks) and Def 2.12 (defeats)."""
    out: list[Attack] = []
    contra = {a.conclusion: th.contradictories(a.conclusion) for a in args}
    for a in args:
        hits = contra[a.conclusion]
        for b in args:
            for s in b.sub_args:
                if s.is_premise:
                    if not s.axiom and s.conclusion in hits:
                        out.append(Attack(a, b, s, UNDERMINE, not ordering.less(a, s)))
                elif not s.rule.strict:
                    if s.rule.name in hits:
                        out.append(Attack(a, b, s, UNDERCUT, True))
                    if s.conclusion in hits:
                        out.append(Attack(a, b, s, REBUT, not ordering.less(a, s)))
    return out


def axiom_inconsistencies(th: Theory, rules: list[Rule]) -> list[tuple[str, str]]:
    """Contradictory pairs in the strict closure of the axioms (MP18 Def 3.12)."""
    closure = set(th.axioms)
    changed = True
    while changed:
        changed = False
        for r in rules:
            if r.strict and r.consequent not in closure and all(x in closure for x in r.antecedents):
                closure.add(r.consequent)
                changed = True
    return sorted({tuple(sorted((x, y))) for x in closure for y in th.contradictories(x) if y in closure})


@dataclass
class Result:
    theory: Theory
    rules: list[Rule]
    added_rules: list[Rule]
    arguments: list[Argument]
    attacks: list[Attack]
    labels: dict[Argument, str]
    ordering: str
    transposition: bool
    warnings: list[str]

    @property
    def defeats(self) -> set[tuple[Argument, Argument]]:
        return {(x.attacker, x.target) for x in self.attacks if x.defeat}

    def detailed_status(self, lit: str) -> str:
        """Status of a literal from the labels of the arguments (docs/DESIGN.md, section 2).

        One of accepted, rejected, inconsistent, undecided, and two kinds of unsupported:
        "no-argument" (no argument concludes the literal) and "all-defeated" (arguments for it
        exist, and every one of them is OUT).
        """
        contra = self.theory.contradictories(lit)
        pro = [self.labels[a] for a in self.arguments if a.conclusion == lit]
        con = [self.labels[a] for a in self.arguments if a.conclusion in contra]
        if IN in pro and IN in con:
            return "inconsistent"
        if IN in pro:
            return "accepted"
        if IN in con:
            return "rejected"
        if UNDEC in pro or UNDEC in con:
            return "undecided"
        return "all-defeated" if pro else "no-argument"

    def status(self, lit: str) -> str:
        """The five-way status: both kinds of unsupported are reported as "unsupported"."""
        detail = self.detailed_status(lit)
        return "unsupported" if detail in UNSUPPORTED else detail


def solve(th: Theory, ordering: str = WEAKEST_LINK, transposition: bool = True) -> Result:
    """Theory -> arguments -> attacks and defeats -> Dung framework -> grounded labels."""
    added = close_under_transposition(th) if transposition else []
    rules = list(th.rules) + added
    order = Ordering(th, ordering)
    args = build_arguments(th, rules)
    attacks = compute_attacks(th, args, order)
    labels = grounded_labelling(args, {(x.attacker, x.target) for x in attacks if x.defeat})
    warnings = [f"axioms are inconsistent under strict rules: {x} vs {y}" for x, y in axiom_inconsistencies(th, rules)]
    if not transposition and any(r.strict for r in th.rules):
        warnings.append("strict rules not closed under transposition: consistency is not guaranteed")
    return Result(th, rules, added, args, attacks, labels, ordering, transposition, warnings)
