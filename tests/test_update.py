"""Live update: update files on top of a base graph, the before/after record on the page, and watch indicators."""
import hashlib
import json
import re
from pathlib import Path

import pytest
from rdflib import Graph, URIRef

from argraph.cli import main, site_specs
from argraph.rdfgraph import AG, instances, load, load_with_updates, solve_graph, validate, verify_sources
from conftest import SOURCES_RAW, needs_sources

BASE = 'data/thesis.ttl'
UPDATES = sorted(str(p) for p in Path('data/updates').glob('*.ttl'))


def statuses(graph, ids):
    res, info = solve_graph(graph)
    return {p: res.status(info['merged'].get(p, p)) for p in ids}


@pytest.fixture(scope='module')
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp('site')
    digests = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in [BASE, *UPDATES]}
    argv = ['build-site', BASE, *[x for u in UPDATES for x in ('--update', u)], 'data/pra.ttl', '-o', str(out)]
    assert main(argv) == 0
    assert digests == {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in digests}, 'build changed an input file'
    return out, json.loads((out / 'data.json').read_text())


def test_there_are_two_dated_update_files():
    assert [Path(u).name[:10] for u in UPDATES] == ['2026-10-08', '2026-11-05']


@pytest.mark.slow
@needs_sources
@pytest.mark.parametrize('update', UPDATES)
def test_each_update_passes_shacl_and_verify_sources_on_its_own_and_in_sequence(update):
    assert validate(load_with_updates(BASE, [update]))[0]
    results = verify_sources(load(update), Path(update).parent)
    assert results and set(results.values()) == {'verified'}
    assert main(['validate', BASE, '--update', update]) == 0
    assert main(['verify-sources', BASE, '--update', update]) == 0


@pytest.mark.slow
def test_all_updates_together_pass_shacl_and_every_new_item_is_proposed():
    g = load_with_updates(BASE, UPDATES)
    assert validate(g)[0]
    for update in UPDATES:
        added = load(update)
        nodes = set(instances(added, AG.Proposition) | instances(added, AG.Inference) | instances(added, AG.Conflict))
        assert nodes
        assert all(g.value(n, AG.curationStatus) == AG.Proposed for n in nodes)


def test_an_update_only_adds_triples():
    base = load(BASE)
    merged = load_with_updates(BASE, UPDATES)
    assert len(merged) == len(base | Graph().parse(UPDATES[0]) | Graph().parse(UPDATES[1]))
    assert all(t in merged for t in base)


@pytest.mark.slow
def test_before_and_after_statuses_equal_direct_solver_runs(built):
    _, data = built
    thesis = data['graphs'][0]
    update = thesis['update']
    keys = [s['id'] for s in update['steps']]
    base, merged = load(BASE), load_with_updates(BASE, UPDATES)
    before, after = statuses(base, keys), statuses(merged, keys)
    assert {s['id']: s['before'] for s in update['steps']} == before
    assert {s['id']: s['after'] for s in update['steps']} == after
    # Each source records the cumulative state before and after its own file.
    for n, source in enumerate(update['sources']):
        assert source['before'] == statuses(load_with_updates(BASE, UPDATES[:n]), keys)
        assert source['after'] == statuses(load_with_updates(BASE, UPDATES[:n + 1]), keys)
    # The two full exports are the two graphs, proposition by proposition.
    for exported, graph in ((update['before'], base), (thesis, merged)):
        res, info = solve_graph(graph)
        assert {p['id']: p['status'] for p in exported['propositions']} == {
            str(p): res.status(str(p)) for p in instances(graph, AG.Proposition)}
    # The verdict this update is meant to show, checked against the solver rather than assumed.
    # Since the baseline and persistence objections were encoded (6 December 2026), METR no longer moves it.
    main_claim = thesis['main']
    assert (before[main_claim], after[main_claim]) == ('unsupported', 'unsupported')
    assert {p['id']: p['status_detail'] for p in thesis['propositions']}[main_claim] == 'all-defeated'
    assert [s['before'] == s['after'] for s in update['sources']] == [True, True]


@pytest.mark.slow
def test_update_prose_is_generated_plain_and_first_person(built):
    _, data = built
    update = data['graphs'][0]['update']
    assert update['heading'] == 'Update: new evidence from October and November 2026'
    assert 2 <= len(update["summary"]) <= 4
    prose = [update['heading'], *update['summary'], *(s['text'] for s in update['sources']), *(s['citation'] for s in update['sources'])]
    for text in prose:
        assert '—' not in text and '–' not in text
        assert not re.search(r'\ba[0-9]+\b|https://amirks.eu/data/|\bCQ\b', text)
        assert not re.search(r'\b(groundbreaking|revolutionary|game-changing|unprecedented|powerful|cutting-edge|seamless)\b', text, re.I)
    assert all(s['text'].startswith('I added') for s in update['sources'])
    assert all(s['url'].startswith('https://') for s in update['sources'])
    # Prose follows the data: the moved step and the objection that stays unanswered are named from the graph.
    titles = {c['id']: c['title'] for c in data['graphs'][0]['conflicts']}
    assert update['summary'][0] == 'The update leaves the verdict unchanged: the main claim was unsupported before it and is still unsupported.'
    assert "the objection “The lab's earlier rate is not the 2020 to 2024 trend” has no reply in any source" in update['summary'][1]
    assert any(t in update['summary'][1] for t in titles.values())


@pytest.mark.slow
def test_every_listed_crux_has_a_watch_indicator(built):
    _, data = built
    thesis = data['graphs'][0]
    for graph in (thesis, thesis['update']['before']):
        listed = [i for f in graph['cruxes']['findings'] for i in f['items']]
        assert listed
        watched = {c['id']: c for c in graph['conflicts']}
        for i in listed:
            assert watched[i]['watch'] and watched[i]['watch_url'].startswith('https://'), i
        for f in graph['cruxes']['findings']:
            assert len(f['watch']) == len({(w['text'], w['url']) for w in f['watch']})
            for w in f['watch']:
                assert '—' not in w['text'] and '–' not in w['text']


@pytest.mark.slow
def test_page_shows_the_update_section_and_both_graphs(built, tmp_path):
    import shutil
    import subprocess
    out, data = built
    node = shutil.which('node')
    if node is None:
        pytest.skip('node is not installed')
    run = subprocess.run([node, str(Path(__file__).parent / 'prose_runner.js'), str(out), str(out / 'data.json')],
                         capture_output=True, text=True, check=True)
    prose = json.loads(run.stdout)['thesis']
    assert 'main claim comes out unsupported' in prose['opening']
    assert ("an objection with no reply defeats each one: the line through step 2 falls to “The forecasts assume full "
            "automation, with no date”; the METR line, which bypasses steps 1 and 2, falls to “The lab's earlier rate is "
            "not the 2020 to 2024 trend”") in prose['explanation']
    assert 'The update leaves the verdict unchanged' in prose['update']
    assert any('What to watch:' in f for f in prose['findings'])
    for text in (prose['opening'], prose['explanation']):
        assert '—' not in text and '–' not in text
    # The base graph alone still gives the earlier verdict and names its crux.
    before = dict(data, graphs=[data['graphs'][0]['update']['before']])
    (tmp_path / 'before.json').write_text(json.dumps(before))
    shutil.copytree(out, tmp_path / 'site', ignore=shutil.ignore_patterns('data.json'))
    run = subprocess.run([node, str(Path(__file__).parent / 'prose_runner.js'), str(tmp_path / 'site'), str(tmp_path / 'before.json')],
                         capture_output=True, text=True, check=True)
    assert 'The forecasts assume full automation, with no date' in json.loads(run.stdout)['thesis']['opening']


def test_build_site_arguments_attach_each_update_to_the_base_before_it():
    assert site_specs(['a.ttl', '--update', 'u1.ttl', '--update=u2.ttl', 'b.ttl', '-o', 'out']) == (
        [('a.ttl', ['u1.ttl', 'u2.ttl']), ('b.ttl', [])], 'out')
    with pytest.raises(ValueError):
        site_specs(['--update', 'u1.ttl', 'a.ttl', '-o', 'out'])
    with pytest.raises(ValueError):
        site_specs(['a.ttl', '--bogus', '-o', 'out'])


@pytest.mark.slow
def test_solve_accepts_update_files(capsys):
    assert main(['solve', BASE, *[x for u in UPDATES for x in ('--update', u)]]) == 0
    assert 'undecided' in capsys.readouterr().out


def test_page_script_declares_no_browser_globals():
    """A top-level `let top` (or name, status...) is a SyntaxError in browsers but not under node's vm."""
    source = (Path(__file__).parent.parent / 'src' / 'argraph' / 'static' / 'app.js').read_text()
    declared = {n for decl in re.findall(r'^(?:let|const|var) ([^;]+);', source, re.M)
                for n in re.findall(r'(?:^|,)\s*([A-Za-z_$][\w$]*)', decl)}
    assert not declared & {'top', 'parent', 'self', 'name', 'status', 'length', 'frames', 'origin', 'history', 'location'}


METR = 'data/updates/2026-11-05-metr-anthropic-rd-accel.ttl'
VARIANT = 'data/variants/2026-11-05-metr-redaction-as-objection.ttl'
RAW = Path('../sources-raw/metr-anthropic-rd-accel-2026-11-refetch-2026-12-06.txt')
EX = 'https://amirks.eu/data/thesis#'


def without(graph, *names):
    trial = Graph()
    trial += graph
    for name in names:
        trial.remove((URIRef(EX + name), None, None))
    return trial


@needs_sources
def test_metr_defeaters_are_encoded_from_exact_quotes():
    """Baseline mismatch and persistence to 2030 are objections to the METR line, quoted from the raw text."""
    g = load_with_updates(BASE, UPDATES)
    raw = RAW.read_text()
    line = URIRef(EX + 'measuredDoubling')
    undercutters = {str(c).rsplit('#', 1)[1] for c in g.subjects(AG.conflicted, line)}
    assert undercutters == {'a11', 'a13', 'a15', 'a17', 'a18'}
    for name in ('a17', 'a18', 'a19'):
        c = URIRef(EX + name)
        assert g.value(c, AG.title) and g.value(c, AG.settledBy) and g.value(c, AG.watch) and g.value(c, AG.raisesQuestion)
    # The baseline objection has no reply; persistence has one, from the same report, with no preference.
    assert not list(g.subjects(AG.conflicted, URIRef(EX + 'baselineGap')))
    assert [str(c).rsplit('#', 1)[1] for c in g.subjects(AG.conflicted, URIRef(EX + 'durationGap'))] == ['a19']
    for pid in ('m16', 'm17', 'm18', 'm19', 'm20'):
        passage = g.value(URIRef(EX + pid), AG.fromPassage)
        assert raw.count(str(g.value(passage, AG.quote))) == 1 and g.value(passage, AG.locator), pid
    results = verify_sources(load(METR), Path(METR).parent)
    assert results[EX + 'redactionPassage'] == results[EX + 'relyPassage'] == 'verified'
    assert set(results.values()) == {'verified'}


@pytest.mark.slow
def test_which_single_choice_the_verdict_depends_on():
    """The main claim is unsupported because two objections have no reply: the forecasts' conditions and
    the METR baseline. Removing either one alone gives undecided; the redaction choice no longer matters."""
    g = load_with_updates(BASE, UPDATES)
    main_claim = EX + 'main'
    assert statuses(g, [main_claim])[main_claim] == 'unsupported'
    assert statuses(without(g, 'a17'), [main_claim])[main_claim] == 'undecided'
    assert statuses(without(g, 'a10'), [main_claim])[main_claim] == 'undecided'
    assert statuses(without(g, 'a18'), [main_claim])[main_claim] == 'unsupported'
    with_variant = load_with_updates(BASE, [*UPDATES, VARIANT])
    assert validate(with_variant)[0]
    assert statuses(with_variant, [main_claim])[main_claim] == 'unsupported'
    # Without the baseline objection, the redaction choice alone would decide between undecided and unsupported.
    assert statuses(without(with_variant, 'a17'), [main_claim])[main_claim] == 'unsupported'
    if SOURCES_RAW.is_dir():  # the variant's quotes are re-read from the raw texts when they are present
        assert set(verify_sources(load(VARIANT), Path(VARIANT).parent).values()) == {'verified'}


@pytest.mark.slow
def test_redaction_note_exports_its_alternative_and_the_computed_effect(built):
    _, data = built
    thesis = data['graphs'][0]
    (note,) = [n for n in thesis['notes'] if n['kind'] == 'modelling-choice']
    assert note['about'] == EX + 'measuredDoubling' and note['title'] and note['body']
    assert len(note['citations']) == 2 and all(c['quote'] and c['locator'] for c in note['citations'])
    assert note['alternative']['file'] == 'variants/2026-11-05-metr-redaction-as-objection.ttl'
    keys = [s['id'] for s in thesis['steps']]
    direct = statuses(load_with_updates(BASE, [*UPDATES, VARIANT]), keys)
    assert note['alternative']['statuses'] == direct
    current = {s['id']: s['status'] for s in thesis['steps']}
    assert note['alternative']['effects'] == [dict(proposition=k, before=current[k], after=direct[k])
                                              for k in keys if current[k] != direct[k]] == []


def test_gap_map_shows_the_metr_defeaters_before_they_were_encoded():
    """CQ12 is the pre-hardening gap map: without the two new objections, their questions are open."""
    from argraph.queries import open_critical_questions
    g = load_with_updates(BASE, UPDATES)
    def gaps(graph):
        return {r['question'].rsplit('#', 1)[1] for r in open_critical_questions(graph)
                if r['inference'] == EX + 'measuredDoubling'}
    assert gaps(g) == set()
    assert gaps(without(g, 'a17', 'a18', 'a19')) == {'cqMeasuredBaseline', 'cqMeasuredDuration'}
