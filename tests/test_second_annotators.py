"""The second-annotator figures: the statistics on small known cases, and the page against the file."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_kappa_on_known_cases():
    ag = load('annotator_agreement')
    assert ag.kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert ag.kappa([1, 1, 0, 0], [0, 0, 1, 1]) == -1.0
    assert ag.kappa([1, 0, 1, 0], [1, 1, 0, 0]) == 0.0
    assert ag.kappa([1, 1, 1, 1], [1, 1, 1, 1]) is None  # no variation: undefined, not 1
    assert ag.fleiss([[1, 1, 1], [0, 0, 0], [1, 1, 1], [0, 0, 0]]) == 1.0
    assert ag.wilson(0, 15)[0] == 0 and ag.wilson(15, 15)[1] == 1


def test_annotators_never_see_the_pipeline_verdict():
    sa = load('second_annotators')
    rows = list(sa.items())
    assert len(rows) == 30
    for _, _, prompt, verdict in rows:
        assert verdict in ('verified', 'flagged')
        assert 'Pipeline verdict' not in prompt and 'not entailed' not in prompt and 'Human verdict' not in prompt
    for rule in sa.RULES.values():
        assert '{RULE}' not in sa.SYSTEM.replace('{RULE}', rule)


def test_agreement_file_matches_the_labels():
    ag = load('annotator_agreement')
    pipe, pop = ag.pipeline()
    stored = json.loads((ROOT / 'data/extraction/annotators/agreement.json').read_text())
    for standard in ('passage', 'quote'):
        fresh = json.loads(json.dumps(ag.one(standard, pipe, pop)))
        assert fresh == stored[standard]
        assert len(fresh['annotators']) == 3 and fresh['items'] == 30


def test_page_numbers_come_from_the_agreement_file():
    from argraph.site import pipeline_export
    second = pipeline_export(ROOT / 'data/extraction')['second']
    stored = json.loads((ROOT / 'data/extraction/annotators/agreement.json').read_text())['passage']
    rows = stored['by_item']
    assert second['errors'] == sum(r['majority_error'] for r in rows.values())
    assert second['errors_caught'] + second['errors_missed'] == second['errors']
    assert second['flags'] == sum(r['checker'] == 'flagged' for r in rows.values())
    assert second['kappa_checker_passage'] == stored['majority_vs_checker']['kappa']
    for missed in second['missed']:  # passed by the checker, rejected by all three
        assert len(missed['notes']) == 3 and all(n['verdict'] != 'ok' for n in missed['notes'])


def test_the_second_sample_on_the_page_comes_from_the_check_v2_results():
    """Every figure of the retest block is read from data/extraction/check-v2/results.json."""
    import json
    from pathlib import Path
    from argraph.site import STORED_CHECKER, retest_export
    folder = Path(__file__).resolve().parents[1] / 'data' / 'extraction'
    res = json.loads((folder / 'check-v2' / 'results.json').read_text())
    t = retest_export(folder)
    test = res['samples']['test']
    assert t['errors'] == test['annotators']['passage']['errors_by_majority']
    assert t['stored']['caught'] == test['checkers'][STORED_CHECKER]['passage']['caught']
    both = res['both_samples'][STORED_CHECKER]['passage']
    assert (t['both']['caught'], t['both']['errors'], t['both']['flags']) == (both['caught'], both['errors_by_majority'], both['flags'])
    assert both['items'] == 2 * t['sample']
    for run, model in zip(t['runs'], ('haiku', 'qwen3.5-397b')):
        assert run['original']['kappa'] == test['checkers'][f'check-v1 / {model}']['passage']['kappa']
        assert run['rewrite']['flags'] == test['checkers'][f'check-v2 / {model}']['passage']['flags']
        assert run['rewrite_first_sample']['caught'] == res['samples']['dev']['checkers'][f'check-v2 / {model}']['passage']['caught']


def test_the_rewritten_prompt_is_the_frozen_one():
    """The check-v2 template in scripts/ still has the hash recorded before the second sample was scored."""
    import importlib.util, json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location('check_v2', root / 'scripts' / 'check_v2.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    frozen = json.loads((root / 'data' / 'extraction' / 'check-v2' / 'FROZEN.json').read_text())
    assert mod.template_sha() == frozen['template_sha256']
