"""Build a self-contained, read-only public view of solved RDF graphs."""
from __future__ import annotations

import json
import re
from importlib.resources import files
from pathlib import Path
from shutil import copytree
from argraph.cruxes import key_claims, sensitivity

from rdflib import RDF, URIRef
from rdflib.namespace import DCTERMS, PROV, RDFS

from argraph.aspic import UNSUPPORTED
from argraph.dung import acceptance_in_preferred, preferred_extensions
from argraph.queries import open_critical_questions
from argraph.rdfgraph import AG, arg_iri, instances, load, load_with_updates, solve_graph, text_of, validate
from argraph.sandbox import Reference, build_sandbox


def short(value) -> str:
    return str(value).rsplit('#', 1)[-1].lower() if value is not None else ''


def signoff(g, review) -> dict:
    """Who signed a curator decision, and on which day. A sign-off is an approved review of the review record."""
    if short(g.value(review, AG.curationStatus)) == 'approved':
        for r in sorted(g.subjects(AG.reviews, review), key=str):
            who, when = g.value(r, PROV.wasAssociatedWith), g.value(r, PROV.endedAtTime)
            if short(g.value(r, AG.decision)) == 'approved' and who is not None and when is not None:
                day = when.toPython()
                return dict(signed_by=str(g.value(who, RDFS.label) or who), signed_on=f"{day.day} {day:%B %Y}")
    return dict(signed_by=None, signed_on=None)


def find_main(live, inferences, links):
    """The main claim: concluded by an inference, premise of none, in no conflict.

    Each condition is dropped in turn if nothing satisfies it; the first match in id order wins.
    """
    concluded = {r['conclusion'] for r in inferences}
    used = {q for r in inferences for q in r['premises']}
    contested = {x for pair in links.values() for x in pair}
    for pool in ([p for p in live if p in concluded and p not in used and p not in contested],
                 [p for p in live if p in concluded and p not in used], live):
        if pool:
            return pool[0]
    raise ValueError('no live proposition')


def support_depths(main, inferences):
    """Longest premise-chain distance from the main claim to each proposition it rests on."""
    concluding = {}
    for r in inferences:
        concluding.setdefault(r['conclusion'], []).append(r)
    depth = {}
    def walk(lit, d, path):
        if depth.get(lit, -1) >= d or lit in path:
            return
        depth[lit] = d
        for r in concluding.get(lit, []):
            for q in r['premises']:
                walk(q, d + 1, path | {lit})
    walk(main, 0, frozenset())
    return depth, set(concluding)


def conflict_steps(links, inferences, step_of):
    """For each conflict, the 1-based step of the argument it bears on.

    `step_of` maps each key proposition (a conclusion on the main claim's support chain) to its
    position, first step first. A conflict bears on the step that concludes its target: the
    target rule's conclusion, or the target proposition itself. A reply, whose target is itself
    the attacker of another conflict, takes the step of the objection it answers.
    """
    rules = {r['id']: r for r in inferences}
    def of_conflict(c, seen):
        target = links[c][1]
        return of_literal(rules[target]['conclusion'] if target in rules else target, seen | {c})
    def of_literal(lit, seen):
        if lit in step_of:
            return step_of[lit]
        if lit in seen:
            return 0
        found = [of_conflict(c, seen | {lit}) for c, (a, _) in links.items() if a == lit and c not in seen]
        found += [of_literal(r['conclusion'], seen | {lit}) for r in inferences if lit in r['premises']]
        return min((x for x in found if x), default=0)
    return {c: of_conflict(c, frozenset()) for c in links}


def preferred_export(res, info, key_order, propmap) -> dict:
    """Credulous and sceptical acceptance of each key claim under preferred semantics.

    Same arguments and defeats as the grounded labels; `preferred_extensions` reduces by the grounded
    extension and splits the rest into independent components (docs/DESIGN.md, Preferred semantics).
    """
    extensions = preferred_extensions(res.arguments, res.defeats)
    claims = []
    for p in key_order:
        lit = info['merged'].get(p, p)
        contra = res.theory.contradictories(lit)
        counts = acceptance_in_preferred(extensions, [a for a in res.arguments if a.conclusion == lit],
                                         [a for a in res.arguments if a.conclusion in contra])
        claims.append(dict(id=p, text=propmap[p]['text'], grounded=propmap[p]['status'], **counts))
    return dict(semantics='preferred', extensions=len(extensions), claims=claims,
                method='grounded extension plus the preferred extensions of each independent undecided component')


def curator_notes(g, path, updates, keys) -> list[dict]:
    """Curator notes with the passages they cite, and for a modelling choice the effect of its alternative.

    The alternative file is resolved against the folder of the base graph, added on top of the graph
    as exported (base plus updates), validated and solved; `effects` lists the key claims that change.
    """
    def value(node, predicate):
        return str(g.value(node, predicate) or '') if node is not None else ''
    out = []
    for note in sorted(instances(g, AG.CuratorNote), key=str):
        citations = []
        for passage in sorted(g.objects(note, AG.cites), key=str):
            doc = g.value(passage, AG.inDocument)
            citations.append(dict(passage=str(passage), quote=value(passage, AG.quote), locator=value(passage, AG.locator),
                                  title=value(doc, DCTERMS.title), url=value(doc, DCTERMS.source),
                                  citation=', '.join(filter(None, [value(doc, DCTERMS.creator), value(doc, DCTERMS.date),
                                                                   value(doc, DCTERMS.title)]))))
        kind = {AG.ModellingChoice: 'modelling-choice', AG.ObservationForAuthors: 'observation-for-authors'}.get(g.value(note, AG.noteKind), '')
        item = dict(id=str(note), kind=kind, about=value(note, AG.about),
                    title=value(note, AG.title), body=value(note, AG.body), citations=citations,
                    review_status=short(g.value(note, AG.curationStatus)) or 'unreviewed', alternative=None)
        alt = value(note, AG.alternative)
        if alt:
            file = Path(path).parent / alt
            trial = load_with_updates(path, [*updates, file])
            ok, report = validate(trial)
            if not ok:
                raise ValueError(f'{file}: SHACL validation failed\n{report}')
            base_res, base_info = solve_graph(g)
            alt_res, alt_info = solve_graph(trial)
            before = {k: base_res.status(base_info['merged'].get(k, k)) for k in keys}
            after = {k: alt_res.status(alt_info['merged'].get(k, k)) for k in keys}
            item['alternative'] = dict(file=alt, statuses=after,
                                       effects=[dict(proposition=k, before=before[k], after=after[k])
                                                for k in keys if before[k] != after[k]])
        out.append(item)
    return out


def export_graph(path: str | Path, updates=()) -> dict:
    """Export one graph for the page. With update files, the graph after the updates is exported, plus an
    `update` record that compares it with the base graph (see `update_record`)."""
    g = load_with_updates(path, updates)
    ok, report = validate(g)
    if not ok:
        raise ValueError(f'{path}: SHACL validation failed\n{report}')
    res, info = solve_graph(g)
    def value(node, predicate):
        return str(g.value(node, predicate) or '') if node is not None else ''
    def review(node):
        return short(g.value(node, AG.curationStatus)) or 'unreviewed'
    propositions = []
    for p in sorted(instances(g, AG.Proposition), key=str):
        passage = g.value(p, AG.fromPassage)
        doc = g.value(passage, AG.inDocument) if passage else None
        text = text_of(g, str(p))
        detail = res.detailed_status(info['merged'].get(str(p), str(p)))
        propositions.append(dict(id=str(p), text=text,
            status='declined' if str(p) in info['declined'] else res.status(info['merged'].get(str(p), str(p))),
            status_detail='' if str(p) in info['declined'] or detail not in UNSUPPORTED else detail,
            evidence_kind=str(g.value(p, AG.evidenceKind) or '').rsplit('#', 1)[-1] if passage else '',
            canonical=info['merged'].get(str(p), str(p)),
            kind=('author' if text.startswith('Author statement:') else 'source') if passage else 'curator',
            source_title=value(doc, DCTERMS.title), url=value(doc, DCTERMS.source),
            locator=value(passage, AG.locator), quote=value(passage, AG.quote),
            review_status=review(p), extraction_check=short(g.value(p, AG.extractionCheck)),
            rationale=value(p, AG.rationale)))
    arguments = [dict(id=str(arg_iri(a)), conclusion=a.conclusion, label=res.labels[a],
                      inference=a.rule.name if a.rule else None,
                      premises=sorted(a.prem), subarguments=[str(arg_iri(s)) for s in a.subs])
                 for a in sorted(res.arguments, key=lambda a: a.key)]
    conflicts = sorted((c for c in instances(g, AG.Conflict) if str(c) in info['conflict_pairs']), key=str)
    def questions(attacker, target):
        return [dict(id=str(c), text=value(c, AG.comment)) for c in conflicts
                if ({value(c, AG.conflicting), value(c, AG.conflicted)} == {attacker, target})]
    attacks = []
    for x in sorted(res.attacks, key=lambda x: (x.attacker.key, x.target.key, x.on.key, x.kind)):
        target = x.on.rule.name if x.kind == 'undercut' else x.on.conclusion
        qs = questions(x.attacker.conclusion, target)
        attacks.append(dict(id=f'attack-{len(attacks)+1}', attacker=str(arg_iri(x.attacker)),
            target=str(arg_iri(x.target)), on=str(arg_iri(x.on)), kind=x.kind, defeat=x.defeat,
            critical_question=' '.join(q['text'] for q in qs) or 'Does the opposing claim defeat this step?',
            conflicts=[q['id'] for q in qs]))
    inferences = []
    for r in res.rules:
        node = URIRef(r.name)
        scheme = g.value(node, AG.scheme)
        inferences.append(dict(id=r.name, text=text_of(g, r.name), scheme=value(scheme, RDFS.label),
            premises=list(r.antecedents), conclusion=r.consequent, review_status=review(node),
            rationale=value(node, AG.rationale), critical_questions=[value(c, AG.comment) for c in conflicts
                if value(c, AG.conflicted) == r.name]))
    # Include any literals generated by strict transposition so every reference resolves.
    known = {p['id'] for p in propositions}
    for literal in sorted({a.conclusion for a in res.arguments} - known):
        detail = res.detailed_status(literal)
        propositions.append(dict(id=literal, canonical=literal, text=text_of(g, literal), status=res.status(literal),
            status_detail=detail if detail in UNSUPPORTED else '', evidence_kind='', kind='curator', source_title='', url='', locator='', quote='', review_status='generated',
            extraction_check='', rationale='Generated by strict transposition.'))
    ref = Reference(g)
    sandbox = build_sandbox(g, ref=ref)
    canon = lambda x: info['merged'].get(x, x)
    def link(c):
        node = URIRef(c)
        kind, target = g.value(node, AG.conflictKind), value(node, AG.conflicted)
        return canon(value(node, AG.conflicting)), target if kind == AG.Undercutter else canon(target)
    links = {c: link(c) for c in sandbox['conflicts']}
    live = [p['id'] for p in propositions if p['status'] != 'declined']
    # The graph names its main claim and key steps (ag:mainClaim, ag:keyOrder). Graphs that do not
    # fall back to a structural guess.
    marked, marked_main = key_claims(g)
    if marked:
        if marked_main is None or marked_main not in live:
            raise ValueError(f'{path}: key steps are marked but there is no single live ag:mainClaim')
        main, key_order = marked_main, [p for p in marked if p in live]
    else:
        main = find_main(live, inferences, links)
        depth, concluded = support_depths(main, inferences)
        # Key propositions: the main claim and each intermediate claim it rests on, first step first.
        key_order = sorted((p for p in depth if p in concluded), key=lambda p: (-depth[p], p))
    step_of = {p: i + 1 for i, p in enumerate(key_order)}
    steps = conflict_steps(links, inferences, step_of)
    keys = sorted(step_of)
    cruxes = sensitivity(g, keys)
    propmap = {p['id']: p for p in propositions}
    rulemap = {r['id']: r for r in inferences}
    def evidence(literal, seen=None):
        seen = set() if seen is None else seen
        if literal in seen:
            return []
        seen.add(literal)
        p = propmap.get(literal, {})
        if p.get('quote'):
            return [literal]
        return sorted({q for r in inferences if r['conclusion'] == literal
                       for premise in r['premises'] for q in evidence(premise, seen)})
    for item in cruxes['interventions']:
        node = URIRef(item['id'])
        attacker = value(node, AG.conflicting)
        target = value(node, AG.conflicted)
        source_ids = evidence(attacker) if attacker else sorted(str(q) for q in g.objects(node, AG.groundedIn))
        if item['operation'] == 'flip':
            item['preference'] = dict(preferred=value(node, AG.preferred), dispreferred=value(node, AG.dispreferred))
        item.update(attack=dict(attacker=attacker, target=target) if item['operation'] == 'remove' else None,
                    title=value(node, AG.title) or ('An unresolved objection' if attacker else 'A preference'),
                    critical_question=value(node, AG.comment),
                    evidence_to_settle=value(node, AG.settledBy),
                    sources=[dict(proposition=q, quote=propmap[q]['quote'], title=propmap[q]['source_title'],
                                  locator=propmap[q]['locator'], url=propmap[q]['url']) for q in source_ids])
    # Public prose is exported once, alongside the raw, reproducible computation.
    interventions = {x['id']: x for x in cruxes['interventions']}
    def sources_for(ids):
        grouped = {}
        for id in ids:
            for source in interventions[id]['sources']:
                key = source['url']
                if key not in grouped:
                    doc = g.value(g.value(URIRef(source['proposition']), AG.fromPassage), AG.inDocument)
                    citation = ', '.join(filter(None, [value(doc, DCTERMS.creator), value(doc, DCTERMS.date), source['title']]))
                    grouped[key] = dict(title=source['title'], citation=citation, url=key, passages=[])
                passage = dict(quote=source['quote'], locator=source['locator'])
                if passage not in grouped[key]['passages']:
                    grouped[key]['passages'].append(passage)
        return list(grouped.values())
    rule_conclusion = {r['id']: r['conclusion'] for r in inferences}
    roles = {c: 'reply' if any(a == (rule_conclusion.get(t, t)) for c2, (a, _) in links.items() if c2 != c)
                 else 'objection' for c, (_, t) in links.items()}
    rule_text = {r['id']: re.sub(r'^[\w-]+: ', '', r['text']).rstrip('.') for r in inferences}
    def answered_step(reply):
        """The inference that the objection answered by this reply undercuts, as a short phrase."""
        target = links[reply][1]
        answered = [t for a, t in links.values() if a == rule_conclusion.get(target, target)]
        return next((rule_text[t] for t in answered if t in rule_text), None)
    def watch_for(ids):
        """One entry per distinct indicator; a crux with none says so (text empty)."""
        out = []
        for i in ids:
            entry = dict(text=value(URIRef(i), AG.watch), url=value(URIRef(i), AG.watchUrl), title=interventions[i]['title'])
            if not any(e['text'] == entry['text'] and e['url'] == entry['url'] for e in out if entry['text']):
                out.append(entry)
        return out
    def finding(text, ids):
        return dict(text=text, items=list(dict.fromkeys(ids)), settled_by=list(dict.fromkeys(interventions[i]['evidence_to_settle'] for i in ids)),
                    sources=sources_for(ids), watch=watch_for(list(dict.fromkeys(ids))))
    findings = []
    accepting = next((x for x in cruxes['minimum_sets'] if x['proposition'] == main and x['goal'] == 'accepted'), None)
    if accepting and accepting['sets']:
        sets = accepting['sets']
        def ordered(items):
            return sorted(items, key=lambda i: steps.get(i, 0))

        def titles(items):
            names = [interventions[i]['title'].rstrip('.') for i in ordered(items)]
            names = [f'“{n}”' for n in names]
            return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]

        number = {1: 'one', 2: 'two', 3: 'three'}.get(accepting['size'], str(accepting['size']))
        bound = {1: 'one', 2: 'two', 3: 'three'}.get(accepting['searched_through'], str(accepting['searched_through']))
        always = set.intersection(*(set(x['items']) for x in sets))
        either = [set(x['items']) - always for x in sets]
        kinds = {roles.get(i, 'objection') for x in sets for i in x['items']}
        noun = {('objection',): 'objection', ('reply',): 'reply'}.get(tuple(kinds), 'objection or reply')
        plural_noun = {'objection': 'objections', 'reply': 'replies'}.get(noun, 'objections and replies')
        method = (f' I searched only removals of objections and replies, up to {bound} at a time; '
                  'a larger or different change could also work.')
        if accepting['size'] == 1:
            text = (f'The smallest change I found that makes the claim accepted is removing one {noun}: '
                    f'{titles(sets[0]["items"])}.{method}')
        elif len(sets) == 1:
            text = (f'No single removal makes the claim accepted. The smallest change I found removes {number} '
                    f'{plural_noun} together: {titles(sets[0]["items"])}.{method}')
        else:
            text = (f'No single removal makes the claim accepted. The smallest change I found removes {number} '
                    f'{plural_noun} together, and {WORD.get(len(sets), len(sets))} such sets work.')
            if always:
                count = {1: 'One', 2: 'Two'}.get(len(always), str(len(always)))
                text += f' {count} {"is" if len(always) == 1 else "are"} in every set: {titles(always)}.'
            text += ' The last one can be either ' + ', or '.join(titles(e) for e in either if e) + '.' + method
        findings.append(finding(text, list(dict.fromkeys(i for x in sets for i in x['items']))))
    elif accepting and propmap[main]['status'] != 'accepted':
        depth_word = {1: 'one', 2: 'two', 3: 'three'}.get(accepting['searched_through'], str(accepting['searched_through']))
        findings.append(finding(f'Removing up to {depth_word} objections or replies, in any combination, never makes the '
                                'claim accepted. I searched only removals; adding evidence or a preference is not covered.', []))
    for item in cruxes['interventions']:
        effect = next((e for e in item['effects'] if e['proposition'] == main), None)
        if not effect:
            continue
        role = roles.get(item['id'], 'objection')
        if effect['after'] == 'unsupported':
            lost = next((e['proposition'] for e in item['effects']
                         if e['proposition'] != main and e['after'] == 'unsupported'), None)
            if lost:
                consequence = f"the claim “{propmap[lost]['text'].rstrip('.')}” would lose its support, and the main claim with it."
            else:
                step = answered_step(item['id'])
                consequence = (f"the step “{step}” would lose its support, and the main claim with it." if step
                               else 'the main claim would lose its support.')
            text = ('The claim depends on each reply holding. ' if role == 'reply' else '') + \
                   f"If the {role} “{item['title'].rstrip('.')}” failed, {consequence}"
        else:
            text = f"Without the {role} “{item['title'].rstrip('.')}”, the claim moves from {effect['before']} to {effect['after']}."
        findings.append(finding(text, [item['id']]))
    cruxes['findings'] = findings
    # Key steps in order, and the curator's withdrawals and narrowings with their rationale.
    revised_by = {str(old): str(new) for new, old in g.subject_objects(PROV.wasRevisionOf)}
    steps_out = [dict(id=p, order=i + 1, main=p == main, text=propmap[p]['text'], status=propmap[p]['status'],
                      narrowed_to=revised_by.get(p) if short(g.value(URIRef(p), AG.curationStatus)) == 'hedged' else None)
                 for i, p in enumerate(key_order)]
    curation = []
    for review in sorted(g.subjects(AG.decision, None), key=str):
        decision = short(g.value(review, AG.decision))
        item = g.value(review, AG.reviews)
        if decision not in ('withdrawn', 'hedged') or item is None:
            continue
        is_rule = (item, RDF.type, AG.DefeasibleInference) in g or (item, RDF.type, AG.StrictInference) in g
        curation.append(dict(decision=decision, item=str(item), kind='inference' if is_rule else 'proposition',
            text=rule_text[str(item)] if str(item) in rule_text else re.sub(r'^[\w-]+: ', '', text_of(g, str(item))).rstrip('.') if is_rule else text_of(g, str(item)),
            rationale=value(review, AG.rationale), replacement=revised_by.get(str(item)) if decision == 'hedged' else None,
            **signoff(g, review)))
    active = set(sandbox['conflicts'])
    exported_preferred = preferred_export(res, info, key_order, propmap)
    schemes = []
    for scheme in sorted(set(g.objects(None, AG.scheme)) | set(instances(g, AG.Scheme)), key=str):
        schemes.append(dict(id=str(scheme), label=value(scheme, RDFS.label), questions=[
            dict(id=str(q), text=value(q, AG.question), origin=value(q, AG.questionOrigin))
            for q in sorted(g.objects(scheme, AG.criticalQuestion), key=str)]))
    def question_of(c):
        q = g.value(c, AG.raisesQuestion)
        return dict(id=str(q), text=value(q, AG.question)) if q is not None else None
    preferences = []
    for pref in sorted(instances(g, AG.Preference), key=str):
        if str(pref) in info['declined']:
            continue
        grounds = sorted(str(q) for q in g.objects(pref, AG.groundedIn))
        preferences.append(dict(id=str(pref), title=value(pref, AG.title), preferred=value(pref, AG.preferred),
            dispreferred=value(pref, AG.dispreferred), rationale=value(pref, AG.rationale),
            grounds=[dict(proposition=q, quote=propmap[q]['quote'], title=propmap[q]['source_title'],
                          locator=propmap[q]['locator'], url=propmap[q]['url']) for q in grounds if q in propmap],
            review_status=short(g.value(pref, AG.curationStatus)) or 'unreviewed'))
    exported = dict(id=Path(path).stem, title=propmap[main]['text'],
        main=main, cruxes=cruxes, ordering=res.ordering, semantics='grounded', propositions=propositions,
        arguments=arguments, attacks=attacks, inferences=inferences, steps=steps_out, curation=curation,
        conflicts=[dict(id=str(c), text=value(c, AG.comment), title=value(c, AG.title),
                        role=roles.get(str(c)), step=steps.get(str(c)), switchable=str(c) in active,
                        answered=str(c) in active and any(rule_conclusion.get(links[d][1], links[d][1]) == links[str(c)][0]
                                                         for d in links if d != str(c)),
                        attacker=links[str(c)][0] if str(c) in active else '',
                        target=links[str(c)][1] if str(c) in active else '',
                        watch=value(c, AG.watch), watch_url=value(c, AG.watchUrl), question=question_of(c))
                   for c in conflicts],
        preferences=preferences, preferred=exported_preferred, schemes=schemes,
        cq_gaps=open_critical_questions(g), notes=curator_notes(g, path, updates, keys),
        sandbox=sandbox,
        counts=dict(propositions=len(propositions), arguments=len(arguments), attacks=len(attacks),
                    defeats=len(res.defeats), inferences=len(inferences)))
    if updates:
        exported['update'] = update_record(path, list(updates), exported, roles, links, rule_conclusion)
    return exported


MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December')
WORD = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}


def _join(items: list[str]) -> str:
    items = list(items)
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


def _quoted(titles) -> str:
    return _join([f'“{t.rstrip(".")}”' for t in titles])


def _date(text: str) -> str:
    year, month, day = (text.split('-') + ['', ''])[:3]
    if not (year.isdigit() and month.isdigit()):
        return text
    return f"{int(day)} {MONTHS[int(month) - 1]} {year}" if day.isdigit() else f"{MONTHS[int(month) - 1]} {year}"


def _steps_phrase(names: list[str]) -> str:
    """'step 1', 'steps 1 and 2', 'the main claim', 'steps 1 and 2 and the main claim'."""
    numbers = [n.split(' ', 1)[1] for n in names if n.startswith('step ')]
    out = [('step ' if len(numbers) == 1 else 'steps ') + _join(numbers)] if numbers else []
    out += [n for n in names if not n.startswith('step ')]
    return ' and '.join(out)


def update_record(path, updates, after, roles, links, rule_conclusion) -> dict:
    """Compare the graph after the update files with the base graph, file by file.

    Statuses come from direct solver runs on the base graph and on each cumulative graph (base plus the
    first n files). The prose is generated from those runs and from the items each file adds.
    """
    before = export_graph(path)
    keys = [s['id'] for s in after['steps']]
    last = max(s['order'] for s in after['steps'])  # the main claim is always the last key step
    name = {s['id']: 'the main claim' if s['order'] == last else f"step {s['order']}" for s in after['steps']}
    titles = {c['id']: c['title'] for c in after['conflicts']}
    answered = {c['id']: c['answered'] for c in after['conflicts']}
    status_after = {p['id']: p['status'] for p in after['propositions']}
    status_before = {p['id']: p['status'] for p in before['propositions']}
    rank = {'OUT': 0, 'UNDEC': 1, 'IN': 2}
    labels = {}
    for a in after['arguments']:
        if a['inference'] and rank[a['label']] >= rank[labels.get(a['inference'], 'OUT')]:
            labels[a['inference']] = a['label']
    attacked_by = {}
    for c, (attacker, _) in links.items():
        attacked_by.setdefault(attacker, []).append(c)

    def statuses(graph):
        res, info = solve_graph(graph)
        return {p: res.status(info['merged'].get(p, p)) for p in keys}

    graph = load(path)
    states = [statuses(graph)]
    sources, lines, origin = [], {}, {}
    for update in updates:
        added = load(update)
        graph = graph + added
        states.append(statuses(graph))
        docs = sorted(added.subjects(RDF.type, AG.SourceDocument), key=str)
        if len(docs) != 1:
            raise ValueError(f'{update}: an update file must add exactly one source document')
        doc = docs[0]
        get = lambda p: str(added.value(doc, p) or '')
        creator = get(DCTERMS.creator)
        org = re.search(r'\(([^)]+)\)$', creator)
        new_rules = sorted(r for r in map(str, instances(added, AG.Inference)) if r in rule_conclusion)
        new_conflicts = sorted(c for c in map(str, instances(added, AG.Conflict)) if c in links)
        parts, described = [], set()
        for rule in new_rules:
            key = rule_conclusion[rule]
            if key not in keys:
                continue
            lines.setdefault(key, []).append(rule)
            origin[rule] = org.group(1) if org else creator
            objections = [c for c in new_conflicts if links[c][1] == rule]
            replies = [d for d in new_conflicts for c in objections if links[d][1] == links[c][0]]
            described |= {links[c][0] for c in objections + replies}
            text = f'a new line of support for {name[key]}'
            if objections:
                text += f', with {WORD.get(len(objections), len(objections))} objections to it'
                replied = [c for c in objections if any(links[d][1] == links[c][0] for d in new_conflicts)]
                if len(replied) == len(objections):
                    text += ', each contested by a reply from the same source'
                elif replied:
                    text += f', {WORD.get(len(replied), len(replied))} of them contested by a reply from the same source'
            parts.append(text)
        for rule in new_rules:
            conclusion = rule_conclusion[rule]
            if conclusion in keys or conclusion in described or conclusion not in attacked_by:
                continue
            conflict = sorted(attacked_by[conclusion])[0]
            parts.append(f"an argument for the {roles[conflict]} “{titles[conflict]}”")
        previous, current = states[-2], states[-1]
        moved = [k for k in keys if previous[k] != current[k]]
        change = ('; '.join(f'{name[k]} moved from {previous[k]} to {current[k]}' for k in moved) + '.') if moved \
            else 'No status changed.'
        added_text = f'I added {parts[0]}.' if parts else 'I added no argument.'
        if len(parts) > 1:
            added_text += f' I also added {_join(parts[1:])}.'
        text = f"{added_text} {change[0].upper() + change[1:]}"
        sources.append(dict(file=Path(update).name, title=get(DCTERMS.title), creator=creator, date=get(DCTERMS.date),
                            url=get(DCTERMS.source), citation=', '.join(filter(None, [creator, _date(get(DCTERMS.date)), get(DCTERMS.title)])),
                            text=text, before=previous, after=current,
                            added=dict(inferences=new_rules, conflicts=new_conflicts)))
    first, final = states[0], states[-1]
    moved = [k for k in keys if first[k] != final[k]]
    still = [k for k in keys if first[k] == final[k]]
    summary = []
    # Arguments added to propositions that were already in the base graph, outside the key steps.
    other = [r for s in sources for r in s['added']['inferences']
             if rule_conclusion[r] not in keys and rule_conclusion[r] in status_before]
    unchanged = other and all(status_before[rule_conclusion[r]] == status_after.get(rule_conclusion[r]) for r in other)
    reason = ', because the arguments I added there join disputes that have no preference between their sides' \
        if unchanged else ''
    if moved:
        text = '; '.join(f'{name[k]} moved from {first[k]} to {final[k]}' for k in moved)
        if still:
            text += f"; {_steps_phrase([name[k] for k in still])} did not move{reason}"
        summary.append(text[0].upper() + text[1:] + '.')
    elif lines:
        summary.append('The update leaves the verdict unchanged: ' + '; '.join(
            f'{name[k]} was {first[k]} before it and is still {final[k]}' for k in keys if k in lines) + '.')
    else:
        summary.append(f'No step moved{reason}.')
    for key in keys:
        if key in moved or not lines.get(key):
            continue
        who = _join(sorted({origin[r] for r in lines[key]}))
        for rule in lines[key]:
            objections = sorted(c for c, (_, target) in links.items() if target == rule)
            open_ = [c for c in objections if not answered.get(c)]
            word = {'UNDEC': 'held at undecided', 'OUT': 'defeated', 'IN': 'not defeated'}[labels.get(rule, 'OUT')]
            if open_:
                summary.append(f"The line of support I added for {name[key]} from {who}'s report is {word}: "
                               f"{'the objection' if len(open_) == 1 else 'the objections'} {_quoted(titles[c] for c in open_)} "
                               f"{'has' if len(open_) == 1 else 'have'} no reply in any source.")
            else:
                summary.append(f"The line of support I added for {name[key]} from {who}'s report is {word} by "
                               f"{WORD.get(len(objections), len(objections))} objections, each contested by a reply.")
            rest = [c for c in objections if c not in open_]
            if open_ and rest:
                summary.append(f"Its other {WORD.get(len(rest), len(rest))} objections each meet a reply from the same report, "
                               "and nothing ranks one side above the other.")
    holding = {x['id'] for x in before['cruxes']['interventions'] if roles.get(x['id']) == 'objection'
               and any(e['proposition'] in moved for e in x['effects'])}
    for key in moved:
        new = lines.get(key, [])
        if not new:
            continue
        missed = [c for c in sorted(holding) if links[c][1] not in new]
        who = _join(sorted({origin[r] for r in new}))
        sentence = f"It moved because I added a line of support from {who}'s report"
        if missed:
            open_ = [c for c in missed if not answered.get(c)]
            sentence += f" that {'the objection' if len(missed) == 1 else 'the objections'} {_quoted(titles[c] for c in missed)} " \
                        f"{'does' if len(missed) == 1 else 'do'} not reach"
            if open_ and len(open_) == len(missed):
                sentence += f"; {'it still has' if len(missed) == 1 else 'they still have'} no reply, but " \
                            f"{'it bears' if len(missed) == 1 else 'they bear'} only on the older line"
        summary.append(sentence + '.')
        for rule in new:
            objections = [c for c, (_, target) in links.items() if target == rule]
            if not objections:
                continue
            word = {'UNDEC': 'held at undecided', 'OUT': 'defeated', 'IN': 'not defeated'}[labels.get(rule, 'OUT')]
            replied = all(answered.get(c) for c in objections)
            summary.append(f"The new line is {word} by {WORD.get(len(objections), len(objections))} objections"
                           f"{', each contested by a reply from the same report' if replied else ''}: "
                           f"{_quoted(titles[c] for c in sorted(objections))}.")
    if lines and not moved:
        summary.append('A source that moves nothing is still a result: the graph now holds the new evidence '
                       'and the reason it does not carry the claim.')
    months = sorted({tuple(s['date'].split('-')[:2]) for s in sources if s['date'].count('-') >= 1})
    by_year = {}
    for year, month in months:
        by_year.setdefault(year, []).append(MONTHS[int(month) - 1])
    when = ' and '.join(f'{_join(ms)} {year}' for year, ms in sorted(by_year.items()))
    steps = [{**s, 'before': first[s['id']], 'after': final[s['id']]} for s in after['steps']]
    return dict(heading=f'Update: new evidence from {when}', summary=summary, steps=steps, sources=sources, before=before)


def _sentence_around(context: str) -> str:
    """The sentence (or sentences) of the source passage that hold the [[quoted]] span, markers removed."""
    start, end = context.find('[['), context.find(']]')
    if start < 0 or end < 0:
        return re.sub(r'\s+', ' ', context).strip()
    plain = context.replace('[[', '').replace(']]', '')
    quote_end = end - 2
    boundary = re.compile(r'[.?!\]]\s+(?=[A-Z])')
    left = [m.end() for m in boundary.finditer(plain, 0, start + 1)]
    right = boundary.search(plain, max(quote_end - 1, 0))
    passage = plain[left[-1] if left else 0:right.start() + 1 if right else len(plain)]
    return re.sub(r'\s+', ' ', passage).strip()


ANNOTATOR_NAMES = {'glm-5.2': 'GLM-5.2', 'deepseek-v4-flash': 'DeepSeek V4 Flash', 'gpt-6.1-sol': 'GPT-6.1 Sol'}
CHECKER_NAMES = {'haiku': 'Claude Haiku', 'qwen3.5-397b': 'Qwen3.5 397B'}
STORED_CHECKER = 'check-v1 / haiku (stored in the queue, batches of 12 to 15)'


def retest_export(folder: Path) -> dict | None:
    """The second sample and the rewritten check, from `check-v2/results.json` (scripts/check_v2.py score).

    'dev' is the first review sample, on which the rewritten prompt was written; 'test' is the second sample,
    labelled after the prompt was frozen. Scores are against the annotators' majority, read in context. Returns
    None when the file or the second sample is absent. Every number is read from the file.
    """
    path = folder / 'check-v2' / 'results.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding='utf-8'))
    test, dev = data.get('samples', {}).get('test'), data.get('samples', {}).get('dev')
    if not test or not dev or 'both_samples' not in data:
        return None

    def cell(entry):
        e = entry['passage']
        return dict(caught=e['caught'], errors=e['errors_by_majority'], flags=e['flags'],
                    false_flags=e['false_flags'], kappa=e['kappa'])
    runs = []
    for model, name in CHECKER_NAMES.items():
        v1, v2 = test['checkers'].get(f'check-v1 / {model}'), test['checkers'].get(f'check-v2 / {model}')
        d2 = dev['checkers'].get(f'check-v2 / {model}')
        if v1 and v2 and d2:
            runs.append(dict(model=name, original=cell(v1), rewrite=cell(v2), rewrite_first_sample=cell(d2)))
    if not runs:
        return None
    psg = test['annotators']['passage']
    return dict(sample=test['checkers'][STORED_CHECKER]['passage']['items'], errors=psg['errors_by_majority'],
                fleiss_passage=psg['fleiss_kappa'], unanimous=psg['unanimous_items'],
                stored=cell(test['checkers'][STORED_CHECKER]), both=dict(
                    items=data['both_samples'][STORED_CHECKER]['passage']['items'],
                    **cell(data['both_samples'][STORED_CHECKER])), runs=runs)


def second_annotators_export(folder: Path, by_id: dict) -> dict | None:
    """What the blind second annotators found on the review sample, from `annotators/agreement.json`.

    The file is written by scripts/annotator_agreement.py. Two standards: 'passage' (the claim read against
    the source in context) and 'quote' (against the cited span alone, the checker's own rule). Returns None
    when the file is absent. Every number here is read or counted from that file, none is typed in.
    """
    path = folder / 'annotators' / 'agreement.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding='utf-8'))
    if 'passage' not in data or 'quote' not in data:
        return None
    psg, quo = data['passage'], data['quote']
    names = psg['annotators']
    rows = psg['by_item']
    errors = [n for n, r in rows.items() if r['majority_error']]
    caught = [n for n in errors if rows[n]['checker'] == 'flagged']
    filing = [n for n in errors if sum(rows[n][m] == 'link_mismatch' for m in names) * 2 > len(names)]
    flagged = [n for n, r in rows.items() if r['checker'] == 'flagged']
    notes = {}
    for m in names:
        f = folder / 'annotators' / 'passage' / f'{m}.jsonl'
        for line in f.read_text(encoding='utf-8').splitlines():
            r = json.loads(line)
            notes.setdefault(str(r['n']), {'id': r['id'], 'notes': []})['notes'].append(
                dict(annotator=ANNOTATOR_NAMES.get(m, m), verdict=r['label']['verdict'], note=r['label']['note']))
    missed = []
    for n in errors:  # passed by the checker, rejected by every annotator
        if rows[n]['checker'] == 'verified' and all(rows[n][m] != 'ok' for m in names):
            it = by_id.get(notes[n]['id'])
            if it:
                missed.append(dict(id=it['id'], source_id=it['source_id'], locator=it.get('locator', ''),
                                   claim=it['claim'], passage=_sentence_around(it.get('context', '')),
                                   notes=notes[n]['notes']))
    mv = psg['majority_vs_checker']
    return dict(annotators=[ANNOTATOR_NAMES.get(m, m) for m in names], sample=psg['items'],
                errors=len(errors), errors_caught=len(caught), errors_missed=len(errors) - len(caught),
                errors_filing=len(filing), flags=len(flagged),
                flags_accepted=sum(not rows[n]['majority_error'] for n in flagged),
                unanimous=psg['unanimous_items'], fleiss_passage=psg['fleiss_kappa'], fleiss_quote=quo['fleiss_kappa'],
                kappa_checker_passage=mv['kappa'], kappa_checker_quote=quo['majority_vs_checker']['kappa'],
                quote_errors=sum(r['majority_error'] for r in quo['by_item'].values()),
                missed=missed, retest=retest_export(folder))


def pipeline_export(folder: Path) -> dict | None:
    """Counts from the extraction queue, the caught examples and the state of the human labels.

    Reads `queue.jsonl`, `caught-examples.txt` and `REVIEW.md` in `folder` (data/extraction); returns None
    when there is no queue, so graphs without a pipeline still build.
    """
    from argraph.pipeline.taxonomy import ERROR_TYPES
    queue = folder / 'queue.jsonl'
    if not queue.exists():
        return None
    items = [json.loads(line) for line in queue.read_text(encoding='utf-8').splitlines() if line.strip()]
    flagged = [it for it in items if it.get('status') == 'flagged']
    codes = {code: sum(code in (it.get('check') or {}).get('errors', []) for it in flagged) for code in ERROR_TYPES}
    by_id = {it['id']: it for it in items}
    wanted = folder / 'caught-examples.txt'
    caught = []
    for line in (wanted.read_text(encoding='utf-8').splitlines() if wanted.exists() else []):
        it = by_id.get(line.strip())
        if it is None:
            continue
        caught.append(dict(id=it['id'], source_id=it['source_id'], locator=it.get('locator', ''), claim=it['claim'],
                           quote=it['quote'], passage=_sentence_around(it.get('context', '')),
                           errors=(it.get('check') or {}).get('errors', []),
                           explanation=(it.get('check') or {}).get('explanation', '')))
    second = second_annotators_export(folder, by_id)
    review = folder / 'REVIEW.md'
    labels = []
    if review.exists():
        text = review.read_text(encoding='utf-8')
        labels = re.findall(r'^- \*\*Human verdict \(ok / error type\):\*\* *(.*)$', text, re.M)
    return dict(run_ids=sorted({it['run_id'] for it in items}), sources=len({it['source_id'] for it in items}),
                claims=len(items), quotes_found=sum(bool(it.get('quote_found')) for it in items),
                statuses={s: sum(it.get('status') == s for it in items) for s in ('verified', 'flagged', 'unchecked')},
                flagged=len(flagged), codes=sorted(({'code': c, 'count': n} for c, n in codes.items()),
                                                  key=lambda x: (-x['count'], x['code'])),
                caught=caught, second=second,
                review=dict(sample=len(labels), labelled=sum(bool(x.strip()) for x in labels)))


def build_site(paths, output: str | Path) -> dict:
    """`paths` holds base graph paths, or (base path, [update paths]) pairs."""
    specs = [(p, []) if isinstance(p, (str, Path)) else (p[0], list(p[1])) for p in paths]
    data = dict(version=1, graphs=[export_graph(base, updates) for base, updates in specs],
                pipeline=pipeline_export(Path(specs[0][0]).parent / 'extraction') if specs else None)
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'data.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name in ('index.html', 'app.js', 'sandbox.js', 'style.css'):
        content = (files('argraph') / 'static' / name).read_text(encoding='utf-8')
        # Embedded fallback also permits opening the page directly via file://.
        if name == 'index.html':
            content = content.replace('<!-- DATA -->', '<script id="site-data" type="application/json">' +
                json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>')
        (out / name).write_text(content, encoding='utf-8')
    copytree(files('argraph') / 'static' / 'fonts', out / 'fonts', dirs_exist_ok=True)
    return data
