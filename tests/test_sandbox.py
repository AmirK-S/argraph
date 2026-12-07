"""The browser sandbox must give exactly what the Python solver gives with the same items switched off."""
import json
import random
import re
import shutil
import subprocess
from importlib.resources import files
from itertools import combinations
from pathlib import Path

import pytest

from rdflib import Graph, URIRef

from argraph.cruxes import intervene
from argraph.rdfgraph import AG, load, solve_graph
from argraph.sandbox import Reference, build_sandbox

GRAPHS = {'thesis': 'data/thesis.ttl', 'pra': 'data/pra.ttl', 'toy': 'data/toy.ttl'}
ROOT = Path(__file__).parent

# One strict rule a -> b and a premise nb against b. Transposition turns the conflict {b, nb}
# into a rule nb -> ~a, so an argument for ~a (which undermines a) exists only while it is on.
TRANSPOSED = """
@prefix ag: <https://amirks.eu/ns/argraph#> . @prefix ex: <https://example.org/t#> .
ex:a a ag:Proposition ; ag:text "a" ; ag:kbRole ag:OrdinaryPremise .
ex:nb a ag:Proposition ; ag:text "not b" ; ag:kbRole ag:OrdinaryPremise .
ex:b a ag:Proposition ; ag:text "b" .
ex:s a ag:StrictInference ; ag:premise ex:a ; ag:conclusion ex:b .
ex:c a ag:Conflict ; ag:conflictKind ag:Contradiction ; ag:conflicting ex:nb ; ag:conflicted ex:b .
"""


def graphs():
    for name, path in GRAPHS.items():
        yield name, load(path)
    yield 'transposed', Graph().parse(data=TRANSPOSED, format='turtle')


def cases(ref):
    """Nothing off, every single switch, every pair, everything off, and seeded random subsets."""
    items = [('c', c) for c in ref.conflicts] + [('p', p) for p in ref.premises]
    chosen = [()] + [(i,) for i in items] + list(combinations(items, 2)) + [tuple(items)]
    rng = random.Random(7)
    chosen += [tuple(rng.sample(items, rng.randint(3, len(items)))) for _ in range(60)] if len(items) > 3 else []
    return [dict(off_conflicts=sorted(i for k, i in c if k == 'c'), off_premises=sorted(i for k, i in c if k == 'p'))
            for c in chosen]


def prepared():
    out = []
    for name, g in graphs():
        ref = Reference(g, premises='all')
        sandbox = build_sandbox(g, premises='all', ref=ref)
        rows = []
        for c in cases(ref):
            res = ref.solve(c['off_conflicts'], c['off_premises'])
            rows.append(dict(c, statuses=ref.statuses(res), labels=ref.labels(res)))
        out.append(dict(name=name, sandbox=sandbox, cases=rows))
    return out


@pytest.mark.slow
def test_js_matches_python(tmp_path):
    node = shutil.which('node')
    if node is None:
        pytest.skip('node is not installed; the JavaScript half of the parity test cannot run')
    graphs = prepared()
    fixture = tmp_path / 'cases.json'
    fixture.write_text(json.dumps(graphs))
    run = subprocess.run([node, str(ROOT / 'sandbox_runner.js'), str(files('argraph') / 'static' / 'sandbox.js'),
                          str(fixture)], capture_output=True, text=True, check=True)
    actual = json.loads(run.stdout)
    total = 0
    for graph, got in zip(graphs, actual, strict=True):
        assert len(got) == len(graph['cases'])
        for case, result in zip(graph['cases'], got, strict=True):
            where = (graph['name'], case['off_conflicts'], case['off_premises'])
            assert result['statuses'] == case['statuses'], where
            assert result['labels'] == case['labels'], where
            total += 1
    print(f'parity: {total} cases ' + ', '.join(f"{g['name']} {len(g['cases'])}" for g in graphs))
    assert total >= 600


@pytest.mark.parametrize('name', GRAPHS)
def test_reference_equals_removing_the_conflict_from_the_graph(name):
    """Switching off conflicts is what cruxes.intervene does to the RDF graph."""
    g = load(GRAPHS[name])
    ref = Reference(g)
    for n in (1, 2):
        for ids in combinations(ref.conflicts, n):
            res, _ = intervene(g, ids)
            mine = ref.solve(off_conflicts=ids)
            assert {a.key: l for a, l in res.labels.items()} == {a.key: l for a, l in mine.labels.items()}, ids
            assert ref.statuses(mine) == {e['id']: 'declined' if e['declined'] else res.status(e['literal'])
                                          for e in ref.entries}, ids


@pytest.mark.parametrize('name', ['thesis', 'pra'])
def test_reference_equals_declining_a_source_proposition(name):
    """Where no rule concludes the premise, switching it off is declining it in the graph."""
    g = load(GRAPHS[name])
    ref = Reference(g)
    concluded = {r.consequent for r in ref.th.rules}
    assert ref.premises and not set(ref.premises) & concluded
    for p in ref.premises:
        trial = Graph()
        trial += g
        trial.set((URIRef(p), AG.curationStatus, AG.Declined))
        declined, _ = solve_graph(trial)
        mine = ref.solve(off_premises=[p])
        assert {a.key: l for a, l in declined.labels.items()} == {a.key: l for a, l in mine.labels.items()}, p
        for e in ref.entries:
            if e['id'] != p:
                assert declined.status(e['literal']) == mine.status(e['literal']), (p, e['id'])


@pytest.mark.parametrize('name', ['thesis', 'pra'])
def test_linear_export_equals_enumerating_every_subset(name):
    g = load(GRAPHS[name])
    ref = Reference(g)
    assert build_sandbox(g, ref=ref)['mode'] == 'linear'
    assert build_sandbox(g, ref=ref, mode='enumerated') == {**build_sandbox(g, ref=ref), 'mode': 'enumerated'}


def test_strict_rules_make_arguments_depend_on_conflicts():
    """Why the toy graph is enumerated: a conflict can create arguments through transposition."""
    sandbox = build_sandbox(Graph().parse(data=TRANSPOSED, format='turtle'))
    assert sandbox['mode'] == 'enumerated'
    dependent = [a for a in sandbox['arguments'] if 'when' in a]
    assert '~https://example.org/t#a' in {a['conclusion'] for a in dependent}
    assert all(a['when'] == [['https://example.org/t#c']] for a in dependent)
    assert build_sandbox(load(GRAPHS['toy']))['mode'] == 'enumerated'
    for name in ('thesis', 'pra'):
        assert all('when' not in a for a in build_sandbox(load(GRAPHS[name]))['arguments'])


@pytest.mark.slow
def test_site_exports_the_sandbox(tmp_path):
    from argraph.cli import main
    assert main(['build-site', 'data/thesis.ttl', 'data/pra.ttl', '-o', str(tmp_path)]) == 0
    data = json.loads((tmp_path / 'data.json').read_text())
    node = shutil.which('node')
    for graph in data['graphs']:
        sb = graph['sandbox']
        assert {p['id'] for p in sb['propositions']} == {p['id'] for p in graph['propositions']}
        assert {a['id'] for a in sb['arguments']} == {a['id'] for a in graph['arguments']}
        assert set(sb['conflicts']) == {c['id'] for c in graph['conflicts']}
        assert set(sb['premises']) == {p['id'] for p in graph['propositions'] if p['quote']}
        assert sb['premises']
        if node:
            code = ("const s=require(process.argv[1]);const g=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));"
                    "console.log(JSON.stringify(s.evaluate(g.sandbox,{}).statuses))")
            (tmp_path / 'g.json').write_text(json.dumps(graph))
            run = subprocess.run([node, '-e', code, str(files('argraph') / 'static' / 'sandbox.js'), str(tmp_path / 'g.json')],
                                 capture_output=True, text=True, check=True)
            assert json.loads(run.stdout) == {p['id']: p['status'] for p in graph['propositions']}


def test_site_py_has_no_hard_coded_graph_names():
    source = (ROOT.parent / 'src' / 'argraph' / 'site.py').read_text()
    assert not re.search(r"""['"#:]a[0-9]+['"]?""", source)
    for word in ('thesis', 'pra', 'L1claim', 'L2claim', 'L3claim', 'main', 'benchmarks', 'selective tests'):
        assert not re.search(rf"""['"#/ ]{word}['"\b]""", source), word
