"""Dung abstract argumentation: grounded labelling and preferred extensions.

The input is a set of argument ids and a set of (attacker, target) pairs. In
the ASPIC+ pipeline those pairs are *defeats*, never raw attacks.

References:
  Dung, P.M. (1995). On the acceptability of arguments and its fundamental role
  in nonmonotonic reasoning, logic programming and n-person games. AIJ 77.
  Caminada, M. (2006). On the issue of reinstatement in argumentation. JELIA
  2006 (technical report UU-CS-2006-023).
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable

IN, OUT, UNDEC = "IN", "OUT", "UNDEC"


def _attackers(args: set, defeats: set[tuple]) -> dict:
    attackers = {a: set() for a in args}
    for x, y in defeats:
        attackers[y].add(x)
    return attackers


def grounded_labelling(args: Iterable[Hashable], defeats: Iterable[tuple]) -> dict:
    """Return the grounded labelling as {argument: IN | OUT | UNDEC}.

    Fixpoint procedure: label IN every unlabelled argument whose attackers are
    all OUT, label OUT every unlabelled argument with an IN attacker, repeat;
    whatever is left is UNDEC. This yields the labelling with minimal IN
    (Caminada 2006, Theorems 12-15: it corresponds to Dung's grounded extension).
    """
    args = set(args)
    defeats = set(defeats)
    attackers = _attackers(args, defeats)
    label: dict = {}
    changed = True
    while changed:
        changed = False
        for a in args:
            if a in label:
                continue
            if all(label.get(b) == OUT for b in attackers[a]):
                label[a] = IN
                changed = True
        for a in args:
            if a not in label and any(label.get(b) == IN for b in attackers[a]):
                label[a] = OUT
                changed = True
    return {a: label.get(a, UNDEC) for a in args}


def is_conflict_free(s: set, defeats: set[tuple]) -> bool:
    return not any(x in s and y in s for x, y in defeats)


def is_admissible(s: set, args: set, defeats: set[tuple]) -> bool:
    """Dung 1995, Definition 6."""
    if not is_conflict_free(s, defeats):
        return False
    attackers = _attackers(args, defeats)
    return all(any((d, b) in defeats for d in s) for a in s for b in attackers[a])


def _preferred_search(order: list, defeats: set[tuple]) -> list[frozenset]:
    """Maximal admissible sets of a small framework, by exhaustive search.

    Depth-first search over include/exclude decisions with conflict-free
    pruning, then a maximality filter. Exponential in len(order).
    """
    argset = set(order)
    admissible: list[frozenset] = []

    def search(i: int, chosen: frozenset) -> None:
        if i == len(order):
            if is_admissible(set(chosen), argset, defeats):
                admissible.append(chosen)
            return
        a = order[i]
        if (a, a) not in defeats and not any(
            (a, c) in defeats or (c, a) in defeats for c in chosen
        ):
            search(i + 1, chosen | {a})
        search(i + 1, chosen)

    search(0, frozenset())
    return [s for s in admissible if not any(s < t for t in admissible)]


def _components(nodes: set, edges: set[tuple]) -> list[list]:
    """Weakly connected components, each sorted, in a stable order."""
    neighbours = {a: set() for a in nodes}
    for x, y in edges:
        neighbours[x].add(y)
        neighbours[y].add(x)
    seen, out = set(), []
    for start in sorted(nodes, key=str):
        if start in seen:
            continue
        stack, comp = [start], []
        seen.add(start)
        while stack:
            a = stack.pop()
            comp.append(a)
            for b in neighbours[a] - seen:
                seen.add(b)
                stack.append(b)
        out.append(sorted(comp, key=str))
    return out


def preferred_extensions(
    args: Iterable[Hashable], defeats: Iterable[tuple], max_args: int = 24,
    max_extensions: int = 100000,
) -> list[frozenset]:
    """Maximal admissible sets (Dung 1995, Definition 7).

    Two exact reductions before any search:
      1. Every preferred extension is complete, so it contains the grounded
         extension G and excludes every argument G defeats (Dung 1995,
         Theorem 25). An undecided argument is attacked only by undecided or
         defeated arguments, and G defends against the defeated ones, so the
         preferred extensions are exactly G united with the preferred
         extensions of the framework restricted to the undecided arguments.
      2. That restricted framework splits into weakly connected components
         with no defeat between them; its preferred extensions are the unions
         of one preferred extension per component.
    Each component is then searched exhaustively. `max_args` caps the size of
    one component (not of the whole graph), `max_extensions` the number of
    extensions returned; both raise ValueError when exceeded.
    """
    args = set(args)
    defeats = set(defeats)
    labels = grounded_labelling(args, defeats)
    grounded = frozenset(a for a, label in labels.items() if label == IN)
    undecided = {a for a, label in labels.items() if label == UNDEC}
    inner = {(x, y) for x, y in defeats if x in undecided and y in undecided}
    parts = []
    for comp in _components(undecided, inner):
        if len(comp) > max_args:
            raise ValueError(f"an undecided component of {len(comp)} arguments exceeds max_args={max_args}")
        members = set(comp)
        parts.append(_preferred_search(comp, {(x, y) for x, y in inner if x in members}))
    total = 1
    for p in parts:
        total *= len(p)
    if total > max_extensions:
        raise ValueError(f"{total} preferred extensions exceeds max_extensions={max_extensions}")
    out = [grounded]
    for p in parts:
        out = [e | s for e in out for s in p]
    return out


def acceptance_in_preferred(extensions: list[frozenset], pro: Iterable, con: Iterable) -> dict:
    """In how many preferred extensions an argument for a claim (pro) or against it (con) is included.

    Credulously accepted: in at least one extension; sceptically accepted: in all of them.
    """
    pro, con = set(pro), set(con)
    accepted = sum(1 for e in extensions if e & pro)
    rejected = sum(1 for e in extensions if e & con)
    n = len(extensions)
    return dict(accepted_in=accepted, rejected_in=rejected, of=n,
                credulous=accepted > 0, sceptical=n > 0 and accepted == n)


def labelling_from_extension(ext: set, args: Iterable, defeats: Iterable[tuple]) -> dict:
    """Ext2Lab (Caminada 2006, Definition 6)."""
    defeats = set(defeats)
    out = {y for x, y in defeats if x in ext}
    return {a: IN if a in ext else OUT if a in out else UNDEC for a in args}
