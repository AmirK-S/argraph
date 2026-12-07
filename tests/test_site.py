"""Public build counts and references must agree with the actual solver."""
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from argraph.cli import main
from argraph.rdfgraph import load, solve_graph, instances, AG


@pytest.mark.slow
def test_build_site(tmp_path):
    paths = ['data/thesis.ttl', 'data/pra.ttl']
    assert main(['build-site', *paths, '-o', str(tmp_path)]) == 0
    data = json.loads((tmp_path / 'data.json').read_text())
    for path, graph in zip(paths, data['graphs'], strict=True):
        source = load(path)
        res, info = solve_graph(source)
        assert graph['counts'] == dict(propositions=len(instances(source, AG.Proposition)),
            arguments=len(res.arguments), attacks=len(res.attacks), defeats=len(res.defeats),
            inferences=len(res.rules))
        assert Counter(a['label'] for a in graph['arguments']) == Counter(res.labels.values())
        assert {p['id']: p['status'] for p in graph['propositions']} == {
            str(p): res.status(str(p)) for p in instances(source, AG.Proposition)}
        props = {p['id'] for p in graph['propositions']}
        rules = {r['id'] for r in graph['inferences']}
        args = {a['id'] for a in graph['arguments']}
        conflicts = {c['id'] for c in graph['conflicts']}
        assert graph['main'] in props
        for p in graph['propositions']:
            assert p['canonical'] in props
            if p['quote']:
                assert p['source_title'] and p['url'] and p['locator']
        for a in graph['arguments']:
            assert a['conclusion'] in props
            assert a['inference'] is None or a['inference'] in rules
            assert set(a['premises']) <= props
            assert set(a['subarguments']) <= args
        for a in graph['attacks']:
            assert {a['attacker'], a['target'], a['on']} <= args
            assert set(a['conflicts']) <= conflicts
            assert a['critical_question']
        for r in graph['inferences']:
            assert set(r['premises']) <= props
            assert r['conclusion'] in props
            assert r['scheme']
    html = (tmp_path / 'index.html').read_text()
    embedded = html.split('<script id="site-data" type="application/json">')[1].split('</script>')[0]
    assert json.loads(embedded) == data
    for asset in ('app.js', 'style.css'):
        assert (tmp_path / asset).stat().st_size
        assert asset in html


@pytest.mark.slow
def test_rendered_crux_prose_has_no_internal_ids(tmp_path):
    import re
    assert main(['build-site', 'data/thesis.ttl', 'data/pra.ttl', '-o', str(tmp_path)]) == 0
    data = json.loads((tmp_path / 'data.json').read_text())
    for graph in data['graphs']:
        assert graph['cruxes']['findings']
        for finding in graph['cruxes']['findings']:
            prose = [finding['text'], *finding['settled_by']]
            for source in finding['sources']:
                prose.append(source['citation'])
                assert source['passages']
                assert source['url']
            assert len({s['url'] for s in finding['sources']}) == len(finding['sources'])
            for text in prose:
                assert text
                assert 'CQ' not in text
                assert not re.search(r'\ba[0-9]+\b|https://amirks.eu/data/|\(graph wording\)', text)
        conflicts = {c['id'] for c in graph['conflicts']}
        propositions = {p['id'] for p in graph['propositions']}
        preferences = {x['id'] for x in graph['preferences']}
        for intervention in graph['cruxes']['interventions']:
            assert intervention['id'] in (conflicts if intervention['operation'] == 'remove' else preferences)
            assert intervention['title'] and intervention['evidence_to_settle']
            assert all(s['proposition'] in propositions for s in intervention['sources'])


@pytest.mark.slow
def test_main_claim_and_steps_come_from_the_markers(tmp_path):
    from rdflib import Literal, URIRef
    from argraph.site import export_graph
    graph = export_graph('data/thesis.ttl')
    assert graph['main'].endswith('#main')
    assert [s['id'].rsplit('#', 1)[1] for s in graph['steps']] == ['L1claim', 'L2claim', 'main']
    assert [s['order'] for s in graph['steps']] == [1, 2, 3]
    assert graph['cruxes']['keys'] == sorted(s['id'] for s in graph['steps'])
    # Move the marker: the page follows the data, not the id order.
    g = load('data/thesis.ttl')
    main, l2 = URIRef('https://amirks.eu/data/thesis#main'), URIRef('https://amirks.eu/data/thesis#L2claim')
    g.set((main, AG.keyOrder, Literal(2)))
    g.remove((main, AG.mainClaim, None))
    g.set((l2, AG.keyOrder, Literal(3)))
    g.set((l2, AG.mainClaim, Literal(True)))
    moved = tmp_path / 'moved.ttl'
    g.serialize(moved, format='turtle')
    assert export_graph(moved)['main'] == str(l2)
    # An unmarked graph keeps the structural fallback.
    assert export_graph('data/toy.ttl')['main']


@pytest.mark.slow
def test_withdrawn_and_hedged_are_exported_with_their_rationale():
    from argraph.site import export_graph
    graph = export_graph('data/thesis.ttl')
    by = {c['decision']: c for c in graph['curation']}
    assert set(by) == {'withdrawn', 'hedged'}
    assert by['withdrawn']['item'].endswith('#cheapPapers') and by['withdrawn']['kind'] == 'inference'
    assert by['hedged']['item'].endswith('#L1claim') and by['hedged']['replacement'].endswith('#L1hedged')
    assert all(c['rationale'] for c in graph['curation'])
    withdrawn_id = by['withdrawn']['item']
    assert withdrawn_id not in {r['id'] for r in graph['inferences']}
    assert next(s for s in graph['steps'] if s['id'] == by['hedged']['item'])['narrowed_to'] == by['hedged']['replacement']
    assert export_graph('data/pra.ttl')['curation'] == []


@pytest.mark.slow
def test_a_curator_decision_is_signed_only_by_an_approved_review_of_its_record(tmp_path):
    """Both decisions in the thesis graph carry the author's sign-off; without the sign-off review they carry none."""
    from rdflib import Graph
    from argraph.rdfgraph import AG
    from argraph.site import export_graph
    signed = export_graph('data/thesis.ttl')['curation']
    assert len(signed) == 2
    assert all(c['signed_by'] == 'Amir Kellou-Sidhoum' and c['signed_on'] == '7 December 2026' for c in signed)
    g = Graph().parse('data/thesis.ttl')
    for record in list(g.subjects(AG.decision, AG.Approved)):
        g.remove((record, None, None))
    for review in g.subjects(AG.decision, AG.Hedged):
        g.set((review, AG.curationStatus, AG.Proposed))
    for review in g.subjects(AG.decision, AG.Withdrawn):
        g.set((review, AG.curationStatus, AG.Proposed))
    unsigned = tmp_path / 'unsigned.ttl'
    g.serialize(unsigned, format='turtle')
    assert all(c['signed_by'] is None and c['signed_on'] is None for c in export_graph(unsigned)['curation'])


def _prose(tmp_path, mutate=None):
    import shutil
    import subprocess
    from pathlib import Path
    node = shutil.which('node')
    if node is None:
        import pytest
        pytest.skip('node is not installed')
    updates = sorted(str(p) for p in Path('data/updates').glob('*.ttl'))
    argv = ['build-site', 'data/thesis.ttl', *[x for u in updates for x in ('--update', u)], 'data/pra.ttl', '-o', str(tmp_path)]
    assert main(argv) == 0
    data = json.loads((tmp_path / 'data.json').read_text())
    if mutate:
        mutate(data)
    (tmp_path / 'data.json').write_text(json.dumps(data))
    out = subprocess.run([node, str(Path(__file__).parent / 'prose_runner.js'), str(tmp_path), str(tmp_path / 'data.json')],
                         capture_output=True, text=True, check=True)
    return data, json.loads(out.stdout)


@pytest.mark.slow
def test_page_prose_is_generated_from_the_data(tmp_path):
    data, prose = _prose(tmp_path)
    thesis = next(g for g in data['graphs'] if g['id'] == 'thesis')
    opening, why, steps = prose['thesis']['opening'], prose['thesis']['explanation'], ' '.join(prose['thesis']['steps'])
    items = [p for p in thesis['propositions'] if p['review_status'] != 'generated'] + thesis['inferences']
    approved = sum(p['review_status'] == 'approved' for p in items)
    for fact in ('This is an argument map of one contested claim about AI progress', 'Models drafted the extraction',
                 f'{approved} of {len(items)} graph items approved',
                 f"Three models from other families labelled two samples of {data['pipeline']['second']['sample']} extractions blind",
                 'a rewrite of it that I did not keep',
                 'The main claim comes out unsupported', 'The forecasts assume full automation, with no date'):
        assert fact in opening, fact
    for text in (opening, why, steps, prose['pra']['opening'], prose['pra']['explanation'], prose['thesis']['errors'],
                 prose['thesis']['method'], *prose['thesis']['shows']):
        assert '—' not in text and '–' not in text and 'all three' not in text.lower()
        assert not re.search(r'\b(delve|robust|seamless|leverage|powerful|unlock|journey|at a glance)\b', text, re.I), text
    assert 'the line through step 2' in why and 'bypasses steps 1 and 2' in why
    assert 'Step 1.' in steps and 'Step 2.' in steps and 'preferred extensions' in steps
    assert [c.split(':')[0] for c in prose['thesis']['curation']] == ['Narrowed', 'Withdrawn']
    assert all('Why:' in c for c in prose['thesis']['curation'])
    assert prose['thesis']['curationTitle'] == 'Withdrawn or narrowed, signed off on 7 December 2026'
    assert 'I have signed off the two decisions in section 3 that narrow or withdraw a claim.' in opening
    assert any('I signed both on 7 December 2026.' in row for row in prose['thesis']['shows'])
    assert prose['pra']['curationHidden'] and 'accepted' in prose['pra']['opening']
    # The PRA observation is on the PRA tab only; the gap map and the caught errors come from the data.
    assert prose['pra']['authors'].startswith('How often is a capability under-elicited?') and not prose['thesis']['authors']
    assert f"{len(thesis['cq_gaps'])} critical questions" in prose['thesis']['gaps']
    pipeline = data['pipeline']
    assert f"flagged {pipeline['flagged']} of {pipeline['claims']}" in prose['thesis']['errors']
    assert all(c['claim'] in prose['thesis']['errors'] for c in pipeline['caught'])
    second = pipeline['second']
    assert 'I have not hand-labelled the sample' in prose['thesis']['errors']
    assert f"an error in {second['errors']} of {second['sample']} claims" in prose['thesis']['errors']
    assert f"flagged {second['errors_caught']} of those {second['errors']} and passed {second['errors_missed']}" in prose['thesis']['errors']
    assert all(c['claim'] in prose['thesis']['errors'] for c in second['missed'])
    assert len(prose['thesis']['shows']) == 2 * 10


@pytest.mark.slow
def test_page_prose_follows_the_data_not_a_script(tmp_path):
    def accept_everything(data):
        thesis = data['graphs'][0]
        for step in thesis['steps']:
            step['status'] = 'accepted'
        for p in thesis['propositions']:
            if p['id'] in {s['id'] for s in thesis['steps']}:
                p['status'] = 'accepted'
        thesis['curation'] = []
    _, prose = _prose(tmp_path, accept_everything)
    opening = prose['thesis']['opening']
    assert 'main claim comes out accepted' in opening
    for stale in ('unsupported', 'undecided', 'hedged', 'withdrew', 'held there'):
        assert stale not in opening
    assert prose['thesis']['curationHidden']


@pytest.mark.slow
def test_new_data_fields_are_exported(tmp_path):
    """Fields added on 6 December 2026, documented in docs/DESIGN.md under "data.json fields"."""
    from argraph.dung import preferred_extensions
    from argraph.queries import open_critical_questions
    from argraph.rdfgraph import load_with_updates, solve_graph
    updates = sorted(str(p) for p in Path('data/updates').glob('*.ttl'))
    argv = ['build-site', 'data/thesis.ttl', *[x for u in updates for x in ('--update', u)], 'data/pra.ttl', '-o', str(tmp_path)]
    assert main(argv) == 0
    data = json.loads((tmp_path / 'data.json').read_text())
    thesis, pra = data['graphs']
    graphs = {'thesis': (thesis, load_with_updates('data/thesis.ttl', updates)), 'pra': (pra, load('data/pra.ttl'))}
    for name, (graph, g) in graphs.items():
        res, info = solve_graph(g)
        for p in graph['propositions']:
            assert p['status_detail'] in ('', 'no-argument', 'all-defeated')
            assert bool(p['status_detail']) == (p['status'] == 'unsupported')
            if p['status_detail']:
                assert p['status_detail'] == res.detailed_status(p['canonical'])
            assert bool(p['evidence_kind']) == bool(p['quote']), p['id']
        # Preferred semantics, recomputed here from the solver's defeats.
        exts = preferred_extensions(res.arguments, res.defeats)
        assert graph['preferred']['extensions'] == len(exts)
        for claim in graph['preferred']['claims']:
            pro = {a for a in res.arguments if a.conclusion == claim['id']}
            assert claim['accepted_in'] == sum(1 for e in exts if e & pro) and claim['of'] == len(exts)
            assert claim['sceptical'] == (claim['accepted_in'] == len(exts))
        assert [c['id'] for c in graph['preferred']['claims']] == [s['id'] for s in graph['steps']]
        # Critical questions: every conflict raises one of its scheme's questions; the gap list is CQ12.
        questions = {q['id'] for sc in graph['schemes'] for q in sc['questions']}
        assert all(c['question'] and c['question']['id'] in questions for c in graph['conflicts'])
        assert graph['cq_gaps'] == open_critical_questions(g) and graph['cq_gaps']
        assert all(gap['question'] in questions for gap in graph['cq_gaps'])
    main_claim = {c['id']: c for c in thesis['preferred']['claims']}[thesis['main']]
    assert (main_claim['accepted_in'], main_claim['grounded']) == (0, 'unsupported')
    assert thesis['preferred']['extensions'] > 1
    # The worked preference case is exported with its source-based grounds.
    assert {p['id'].rsplit('#', 1)[1] for p in thesis['preferences']} == {'prefTrialRule', 'prefTrialPremise'}
    assert all(p['grounds'] and all(x['quote'] for x in p['grounds']) for p in thesis['preferences'])
    # The PRA observation for the authors sits on the least-supported premise, with quotes and locators.
    (note,) = pra['notes']
    assert note['kind'] == 'observation-for-authors' and note['about'].endswith('#elicitation')
    assert note['body'].rstrip().endswith('?') and '—' not in note['body']
    assert any('under-elicitation is likely to be the norm' in c['quote'] for c in note['citations'])
    assert all(c['locator'] and c['url'].startswith('https://') for c in note['citations'])


@pytest.mark.slow
def test_crux_prose_says_what_was_computed(tmp_path):
    """The search removes objections or replies, up to three: the prose must not claim more ("only if").

    The published graphs have no removal set of size 3 or less for the main claim, so the sentence is
    checked on the updated thesis with the two newest METR objections taken out, where one set exists."""
    import re
    from rdflib import URIRef
    from argraph.rdfgraph import load_with_updates
    from argraph.site import export_graph
    updates = sorted(str(p) for p in Path('data/updates').glob('*.ttl'))
    g = load_with_updates('data/thesis.ttl', updates)
    for name in ('a17', 'a18', 'a19', 'redactionChoice'):
        g.remove((URIRef('https://amirks.eu/data/thesis#' + name), None, None))
    trial = tmp_path / 'trial.ttl'
    g.serialize(trial, format='turtle')
    for graph in (export_graph('data/thesis.ttl'), export_graph(trial)):
        texts = [f['text'] for f in graph['cruxes']['findings']]
        assert texts and not any('only if' in t or 'settle' in t for t in texts)
        for t in texts:
            assert "'" not in re.sub(r"\w'\w", '', t), t  # titles in curly quotes, not straight ones
    (first,) = [t for t in texts if 'smallest change I found' in t]
    assert first.startswith('No single removal makes the claim accepted. The smallest change I found removes three objections together:')
    assert first.endswith('I searched only removals of objections and replies, up to three at a time; '
                          'a larger or different change could also work.')
