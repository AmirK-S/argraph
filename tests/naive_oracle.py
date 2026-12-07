"""Deliberately naive reference semantics, used only to cross-check argraph.dung.

Everything is read straight off Dung (1995): enumerate every subset, keep the
admissible ones (Def. 6), the complete ones (Def. 23), take the least complete
extension as grounded (Theorem 25) and the maximal admissible ones as preferred
(Def. 7). No shared code with argraph.dung.
"""

from itertools import combinations


def subsets(args):
    args = sorted(args, key=str)
    for k in range(len(args) + 1):
        for c in combinations(args, k):
            yield frozenset(c)


def defends(s, a, att):
    return all(any((d, b) in att for d in s) for (b, x) in att if x == a)


def admissible(s, att):
    return not any((x, y) in att for x in s for y in s) and all(defends(s, a, att) for a in s)


def complete_extensions(args, att):
    return [s for s in subsets(args) if admissible(s, att) and all(a in s for a in args if defends(s, a, att))]


def grounded(args, att):
    comp = complete_extensions(args, att)
    least = frozenset.intersection(*comp)
    assert least in comp
    return least


def preferred(args, att):
    adm = [s for s in subsets(args) if admissible(s, att)]
    return {s for s in adm if not any(s < t for t in adm)}
