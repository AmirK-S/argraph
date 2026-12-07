"""Switchable items for the in-browser sandbox, and the Python reference they must match.

A reader can switch off any conflict (an objection or a reply) or any source-backed
premise. The browser recomputes grounded labels and proposition statuses from the
compiled framework exported here, without re-solving the theory. This module also
defines, in `Reference`, what "switched off" means in the theory, and `build_sandbox`
proves the export faithful by construction (see docs/DESIGN.md, section "Sandbox").

Definitions
  - Switching off a conflict deletes that conflict's contradictory pair from the theory.
    Premises, rules, preferences and every other conflict stay. Two conflicts that
    declare the same pair keep the pair alive until both are off. Contrariness by
    plain negation ("~x" against "x") has no conflict behind it and cannot be switched.
  - Switching off a premise deletes that literal from the knowledge base (axioms or
    ordinary premises). Rules, conflicts and preferences stay, so the strength
    ordering of the remaining arguments does not change.
"""
from __future__ import annotations

import json
from itertools import combinations

from rdflib import Graph

from argraph import aspic
from argraph.aspic import Theory, neg
from argraph.rdfgraph import AG, arg_iri, instances, theory_from_graph

MAX_ENUMERATED_CONFLICTS = 12


def _rule_sig(rule) -> object:
    # A transposed rule is named by creation order, which depends on which pairs exist;
    # its content is what identifies it across runs.
    return ['T', list(rule.antecedents), rule.consequent] if rule.transposed_from else rule.name


def arg_sig(a, memo: dict) -> str:
    """Identity of an argument that does not depend on transposed rule names."""
    if a not in memo:
        if a.rule is None:
            memo[a] = json.dumps(['ax' if a.axiom else 'p', a.conclusion])
        else:
            memo[a] = json.dumps(['r', _rule_sig(a.rule), a.conclusion, [arg_sig(s, memo) for s in a.subs]])
    return memo[a]


class Reference:
    """The theory of a graph, re-solved with chosen conflicts and premises switched off."""

    def __init__(self, g: Graph, premises: str = 'sourced'):
        if premises not in ('sourced', 'all'):
            raise ValueError(premises)
        self.g = g
        self.th, self.info = theory_from_graph(g)
        self.pairs = {c: frozenset(v) for c, v in self.info['conflict_pairs'].items()}
        if set(self.pairs.values()) != self.th.contradictory_pairs:
            raise ValueError('conflict pairs do not account for the theory pairs')
        self.conflicts = sorted(self.pairs)
        merged, declined = self.info['merged'], set(self.info['declined'])
        kb = self.th.axioms | self.th.premises
        sourced = {str(p) for p in instances(g, AG.Proposition)
                   if g.value(p, AG.fromPassage) is not None and str(p) not in declined
                   and merged.get(str(p), str(p)) == str(p)}
        self.premises = sorted(kb if premises == 'all' else kb & sourced)
        self.full = self.solve()
        self.sig_to_id = {arg_sig(a, {}): str(arg_iri(a)) for a in self.full.arguments}
        known = {str(p) for p in instances(g, AG.Proposition)}
        self.entries = [dict(id=str(p), literal=merged.get(str(p), str(p)), declined=str(p) in declined)
                        for p in sorted(instances(g, AG.Proposition), key=str)]
        self.entries += [dict(id=lit, literal=lit, declined=False)
                         for lit in sorted({a.conclusion for a in self.full.arguments} - known)]

    def theory(self, off_conflicts=(), off_premises=()) -> Theory:
        unknown = (set(off_conflicts) - set(self.conflicts)) | (set(off_premises) - set(self.premises))
        if unknown:
            raise ValueError(f'not switchable: {sorted(unknown)}')
        pairs = {p for c, p in self.pairs.items() if c not in set(off_conflicts)}
        off = set(off_premises)
        th = self.th
        return Theory(th.axioms - off, th.premises - off, th.rules, pairs, th.rule_prefs, th.premise_prefs)

    def solve(self, off_conflicts=(), off_premises=()) -> aspic.Result:
        return aspic.solve(self.theory(off_conflicts, off_premises))

    def statuses(self, res: aspic.Result) -> dict[str, str]:
        return {e['id']: 'declined' if e['declined'] else res.status(e['literal']) for e in self.entries}

    def labels(self, res: aspic.Result) -> dict[str, str]:
        """Grounded labels keyed by the argument ids of the full theory."""
        memo: dict = {}
        out = {}
        for a, label in res.labels.items():
            sig = arg_sig(a, memo)
            if sig not in self.sig_to_id:
                raise AssertionError('switching items off created an argument the full theory lacks')
            out[self.sig_to_id[sig]] = label
        return out


def _minimal(subsets) -> list[list[str]]:
    sets = sorted({frozenset(s) for s in subsets}, key=lambda s: (len(s), sorted(s)))
    keep: list[frozenset] = []
    for s in sets:
        if not any(k <= s for k in keep):
            keep.append(s)
    return [sorted(k) for k in keep]


def _when(subsets) -> list[list[str]] | None:
    """None means always; otherwise the minimal sets of active conflicts that suffice."""
    m = _minimal(subsets)
    return None if m == [[]] else m


def _linear(ref: Reference):
    """No strict rules: no transposed rules exist, so the argument set cannot depend on conflicts."""
    res = ref.full
    args = {arg_sig(a, {}): [[]] for a in res.arguments}
    defeats: dict[tuple, list] = {}
    for x in res.attacks:
        if not x.defeat:
            continue
        a_lit = x.attacker.conclusion
        t_lit = x.on.rule.name if x.kind == aspic.UNDERCUT else x.on.conclusion
        sets = defeats.setdefault((arg_sig(x.attacker, {}), arg_sig(x.target, {})), [])
        if t_lit == neg(a_lit):
            sets.append([])
        sets += [[c] for c, p in ref.pairs.items() if len(p) == 2 and p == frozenset({a_lit, t_lit})]
    contra: dict[tuple, list] = {}
    for e in ref.entries:
        if e['declined']:
            continue
        lit = e['literal']
        contra.setdefault((lit, neg(lit)), []).append([])
        for c, p in ref.pairs.items():
            if lit in p and len(p) == 2:
                (other,) = p - {lit}
                contra.setdefault((lit, other), []).append([c])
    return args, defeats, contra


def _enumerated(ref: Reference):
    """Strict rules make transposed rules depend on conflicts: solve every subset of conflicts once."""
    k = len(ref.conflicts)
    if k > MAX_ENUMERATED_CONFLICTS:
        raise ValueError(f'{k} conflicts and strict rules: too many subsets to enumerate')
    lits = sorted({e['literal'] for e in ref.entries if not e['declined']})
    present: dict = {'arg': {}, 'defeat': {}, 'contra': {}}
    everyone = frozenset(ref.conflicts)
    subsets = [frozenset(c) for n in range(k + 1) for c in combinations(ref.conflicts, n)]
    for active in subsets:
        res = ref.solve(off_conflicts=everyone - active)
        memo: dict = {}
        for a in res.arguments:
            present['arg'].setdefault(arg_sig(a, memo), set()).add(active)
        for x in res.attacks:
            if x.defeat:
                present['defeat'].setdefault((arg_sig(x.attacker, memo), arg_sig(x.target, memo)), set()).add(active)
        th = ref.theory(off_conflicts=everyone - active)
        for lit in lits:
            for other in th.contradictories(lit):
                present['contra'].setdefault((lit, other), set()).add(active)
    for kind, table in present.items():
        for item, found in table.items():
            for s in found:
                for c in everyone - s:
                    if s | {c} not in found:
                        raise AssertionError(f'{kind} {item} is not monotone in the conflicts')
    return ({k_: [sorted(s) for s in v] for k_, v in present['arg'].items()},
            {k_: [sorted(s) for s in v] for k_, v in present['defeat'].items()},
            {k_: [sorted(s) for s in v] for k_, v in present['contra'].items()})


def build_sandbox(g: Graph, premises: str = 'sourced', mode: str = 'auto', ref: Reference | None = None) -> dict:
    """The compiled framework for the browser (see docs/DESIGN.md, section Sandbox).

    `when` lists the minimal sets of conflicts that make an item exist: it exists if
    every conflict of at least one set is on. A missing `when` means always.
    """
    ref = ref or Reference(g, premises)
    strict = any(r.strict for r in ref.th.rules)
    if mode not in ('auto', 'enumerated'):
        raise ValueError(mode)
    kind = 'enumerated' if strict or mode == 'enumerated' else 'linear'
    args, defeats, contra = (_enumerated if kind == 'enumerated' else _linear)(ref)
    toggled = set(ref.premises)
    arguments = []
    for a in sorted(ref.full.arguments, key=lambda a: a.key):
        item = dict(id=str(arg_iri(a)), conclusion=a.conclusion, uses=sorted(a.prem & toggled))
        when = _when(args[arg_sig(a, {})])
        if when is not None:
            item['when'] = when
        arguments.append(item)
    id_of = ref.sig_to_id
    edges = []
    for (att, tgt), sets in sorted(defeats.items(), key=lambda kv: (id_of[kv[0][0]], id_of[kv[0][1]])):
        item = dict(attacker=id_of[att], target=id_of[tgt])
        when = _when(sets)
        if when is not None:
            item['when'] = when
        edges.append(item)
    contraries: dict[str, list] = {}
    for (lit, other), sets in sorted(contra.items()):
        item = dict(lit=other)
        when = _when(sets)
        if when is not None:
            item['when'] = when
        contraries.setdefault(lit, []).append(item)
    return dict(version=1, mode=kind, conflicts=ref.conflicts, premises=ref.premises,
                propositions=ref.entries, arguments=arguments, defeats=edges, contraries=contraries)
