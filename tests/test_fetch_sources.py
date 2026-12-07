"""scripts/fetch_sources.py on a small graph whose sources are local files (file:// URLs, no network)."""
import hashlib
import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / 'scripts' / 'fetch_sources.py'
spec = importlib.util.spec_from_file_location('fetch_sources', SCRIPT)
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)

GRAPH = """@prefix ag: <https://amirks.eu/ns/argraph#> . @prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ex: <https://example.org/g#> .
ex:same a ag:SourceDocument ; dcterms:title "Same" ; dcterms:source "{same_url}" ;
    ag:localCopy "../../sources-raw/same.txt" ; ag:sha256 "{same_hash}" .
ex:changed a ag:SourceDocument ; dcterms:title "Changed" ; dcterms:source "{changed_url}" ;
    ag:localCopy "../../sources-raw/changed.txt" ; ag:sha256 "{old_hash}" .
ex:q1 ag:inDocument ex:changed ; ag:quote "the rate doubled" .
ex:q2 ag:inDocument ex:changed ; ag:quote "a sentence that is gone" .
"""


def test_fetch_writes_matching_copies_and_sets_mismatches_aside(tmp_path, capsys):
    root, web = tmp_path / 'repo', tmp_path / 'web'
    (root / 'data').mkdir(parents=True)
    web.mkdir()
    same = 'The text as it was.\n'
    (web / 'same.txt').write_text(same)
    (web / 'changed.txt').write_text('Since then the rate doubled, they say.\n')
    (root / 'data' / 'g.ttl').write_text(GRAPH.format(
        same_url=(web / 'same.txt').as_uri(), same_hash=hashlib.sha256(same.encode()).hexdigest(),
        changed_url=(web / 'changed.txt').as_uri(), old_hash='0' * 64))
    assert fetch.main(['--root', str(root), '--dry-run']) == 0
    assert not (tmp_path / 'sources-raw').exists()
    assert fetch.main(['--root', str(root)]) == 1
    raw = tmp_path / 'sources-raw'
    assert (raw / 'same.txt').read_text() == same
    assert not (raw / 'changed.txt').exists() and (raw / 'changed.fetched.txt').exists()
    out = capsys.readouterr().out
    assert 'fetched     same.txt: hash matches' in out
    assert 'mismatch    changed.txt' in out and '1 of 2 quotes found' in out
    # A second run finds the good copy and still refuses to write the changed one.
    assert fetch.main(['--root', str(root), '--only', 'same']) == 0
    assert 'present     same.txt' in capsys.readouterr().out


def test_sources_yaml_urls_take_precedence(tmp_path):
    (tmp_path / 'sources.yaml').write_text('sources:\n  - id: "a"\n    fetched_url: "https://example.org/a.pdf"\n'
                                           '    raw_file: "sources-raw/a.txt"\n  - id: "b"\n    raw_file: "sources-raw/b.txt"\n')
    assert fetch.fetched_urls(tmp_path / 'sources.yaml') == {'a.txt': 'https://example.org/a.pdf'}


def test_html_is_reduced_to_text():
    html = b'<!doctype html><html><head><style>p{}</style><script>x()</script></head><body><p>One</p><p>Two &amp; three</p></body></html>'
    text = fetch.to_text(html, 'text/html')
    assert 'One' in text and 'Two & three' in text and 'x()' not in text and 'p{}' not in text
