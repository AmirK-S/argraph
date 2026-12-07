"""LLM extraction pipeline with the LLM mocked: quote check, taxonomy parsing, queue sampling,
nothing dropped, RDF export, CLI replay flow."""

import json
import subprocess
from pathlib import Path

import pytest

from argraph.cli import main
from argraph.pipeline import extract, llm, queue, taxonomy, verify
from argraph.pipeline.llm import ClaudeCLI, LLMError, LLMResult, ReplayBackend, prompt_hash
from argraph.pipeline.run import run_source, to_graph
from argraph.rdfgraph import validate

RAW = """Title line

Abstract
We find that allowing AI tools increases completion time by 19% for
experienced developers in mature repositories. Some developers said quality
differed. Our results suggest that progress may continue at a similar pace.
The authors’ “messier” tasks score much lower; results might not trans-
fer to other settings.
"""

SOURCES_YAML = """sources:
  - id: "toy-src"
    role: "baseline"
    title: "A toy study"
    authors: "Someone"
    date: "2025-07"
    url: "https://example.org/toy"
    type: "paper"
    raw_file: "sources-raw/toy-src.txt"
    links:
      L1:
        stance: "weakens"
"""

CLAIMS = {"claims": [
    {"claim": "AI tools increased completion time by 19% for experienced developers in mature repositories.",
     "quote": "allowing AI tools increases completion time by 19% for experienced developers",
     "locator": "Abstract", "link": "L1", "stance": "weakens", "kind": "measured"},
    {"claim": "Developers said quality differed.", "quote": "Some developers said quality differed.",
     "locator": "Abstract", "link": "L1", "stance": "mixed", "kind": "reported"},
    {"claim": "Progress will continue at the same pace.", "quote": "We show that progress will continue",
     "locator": "Abstract", "link": "L3", "stance": "supports", "kind": "measured"},
    {"claim": "Results may not transfer.", "quote": "results might not transfer to other settings",
     "locator": "Abstract", "link": "L1", "stance": "weakens", "kind": "opinion"},
]}

CHECK = {"results": [
    {"id": "c00", "verdict": "entailed", "errors": [], "explanation": ""},
    {"id": "c01", "verdict": "not_entailed", "errors": ["Quantifier drift"], "explanation": "'Some' dropped."},
]}


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    (root / "data").mkdir(parents=True)
    (root / "data" / "sources.yaml").write_text(SOURCES_YAML, encoding="utf-8")
    (tmp_path / "sources-raw").mkdir()
    (tmp_path / "sources-raw" / "toy-src.txt").write_text(RAW, encoding="utf-8")
    return root


class Fake:
    """Answers extraction and check prompts with canned JSON and records what it saw."""

    def __init__(self, extraction=CLAIMS, check=CHECK, fail_check=False):
        self.extraction, self.check, self.fail_check = extraction, check, fail_check
        self.calls = []

    def complete(self, prompt, model):
        self.calls.append((model, prompt))
        if prompt.startswith("You are an adversarial checker"):
            if self.fail_check:
                raise LLMError("checker down")
            return LLMResult(json.dumps(self.check), model, "fake", prompt_hash(prompt))
        return LLMResult("```json\n" + json.dumps(self.extraction) + "\n```", model, "fake", prompt_hash(prompt))


# --- deterministic verifier ---------------------------------------------------------------

def test_find_quote_whitespace_and_typography():
    span = verify.find_quote("increases completion time by 19% for experienced developers", RAW)
    assert span is not None
    assert "19% for\nexperienced" in RAW[span[0]:span[1]]
    # straight quotes match curly ones in the source
    assert verify.find_quote('The authors\' "messier" tasks', RAW) is not None


def test_find_quote_rejects_edits():
    assert verify.find_quote("increases completion time by 20% for experienced developers", RAW) is None
    assert verify.find_quote("we find that allowing AI tools", RAW) is None  # case changed
    assert verify.find_quote("", RAW) is None


@pytest.mark.parametrize("quote, diagnosis", [
    ("results might not transfer to other settings", "dehyphenation"),
    ("we find that allowing ai tools increases completion time", "case_or_punctuation"),
    ("We find that allowing AI tools ... progress may continue at a similar pace", "stitched"),
    ("allowing AI tools increases completion time by 19% for nearly all programmers everywhere", "paraphrased"),
    ("Compute bottlenecks will stop an intelligence explosion", "not_in_source"),
])
def test_diagnose(quote, diagnosis):
    assert verify.find_quote(quote, RAW) is None
    assert verify.diagnose(quote, RAW)["diagnosis"] == diagnosis
    assert diagnosis in taxonomy.DIAGNOSES


def test_quote_flags_truncated_at_line_break():
    span = verify.find_quote("increases completion time by 19% for", RAW)
    assert verify.quote_flags(RAW, span) == ["truncated_at_line_break"]
    span = verify.find_quote("Some developers said quality\ndiffered.", RAW)
    assert verify.quote_flags(RAW, span) == []


# --- taxonomy and parsing -----------------------------------------------------------------

def test_parse_codes():
    assert taxonomy.parse_codes(["Scope loss", "scope-loss", "OVERSTATEMENT"]) == (["scope_loss", "overstatement"], [])
    assert taxonomy.parse_codes("date_drift, made up") == (["date_drift", "other"], [" made up"])
    assert taxonomy.parse_codes(None) == ([], [])
    assert taxonomy.parse_codes(["none", ""]) == ([], [])


def test_parse_check_consistency():
    text = json.dumps({"results": [
        {"id": "c00", "verdict": "entailed", "errors": ["overstatement"]},
        {"id": "c01", "verdict": "not_entailed", "errors": []},
        {"id": "zz", "verdict": "entailed", "errors": []},
    ]})
    out = verify.parse_check(text, ["c00", "c01", "c02"])
    assert out["c00"]["verdict"] == "not_entailed" and out["c00"]["errors"] == ["overstatement"]
    assert out["c01"]["errors"] == ["other"] and out["c01"]["problems"]
    assert out["c02"]["verdict"] == "missing"
    assert "zz" not in out


def test_parse_claims_keeps_malformed_and_over_cap():
    data = {"claims": [{"claim": "a", "quote": "q", "link": "L9", "stance": "supports", "kind": "measured"},
                       "bare string", *[{"claim": f"c{i}", "quote": "q", "link": "L1", "stance": "mixed",
                                         "kind": "opinion"} for i in range(3)]]}
    claims, problems = extract.parse_claims("Here you go:\n" + json.dumps(data), max_claims=3)
    assert len(claims) == 5
    assert any("L9" in p for p in problems)
    assert claims[1]["claim"] == "bare string" and "empty quote" in claims[1]["format_problems"]
    assert claims[4]["format_problems"] == ["beyond the cap of 3"]


def test_parse_json_reply_errors():
    with pytest.raises(LLMError):
        llm.parse_json_reply("no json here")


def test_chunks_cover_text_at_paragraphs():
    text = "\n\n".join(f"paragraph {i} " + "x" * 300 for i in range(40))
    chunks = extract.chunk_text(text, size=2000)
    assert "".join(c.text for c in chunks) == text
    assert all(len(c.text) <= 2000 for c in chunks)
    assert all(c.text.startswith("\n\n") for c in chunks[1:])


# --- queue sampling -----------------------------------------------------------------------

def _items(n_verified, n_flagged, n_failed):
    out = []
    for status, n in (("verified", n_verified), ("flagged", n_flagged), ("failed: quote not found", n_failed)):
        out += [{"id": f"{status[:4]}-{i:03d}", "status": status, "run_id": "r", "source_id": "s", "index": i}
                for i in range(n)]
    return out


def test_sample_reproducible_and_stratified():
    items = _items(80, 40, 5)
    a = queue.sample(items, 30, seed=7)
    b = queue.sample(list(reversed(items)), 30, seed=7)
    assert [x["id"] for x in a] == [x["id"] for x in b]
    assert [x["id"] for x in queue.sample(items, 30, seed=8)] != [x["id"] for x in a]
    counts = {s: sum(queue.stratum(x) == s for x in a) for s in ("verified", "flagged", "failed")}
    assert counts == {"verified": 13, "flagged": 12, "failed": 5}  # short stratum taken whole, rest shared
    assert len({x["id"] for x in a}) == 30


def test_sample_small_queue_takes_everything():
    items = _items(3, 2, 0)
    assert len(queue.sample(items, 30)) == 5


# --- whole source, nothing dropped --------------------------------------------------------

def test_run_source_nothing_dropped(repo):
    fake = Fake()
    items = run_source(repo, "toy-src", "r1", fake, fake, "sonnet", "haiku")
    assert len(items) == len(CLAIMS["claims"])
    status = [it["status"] for it in items]
    assert status == ["verified", "flagged", "failed: quote not found", "failed: quote not found"]
    assert items[1]["check"]["errors"] == ["quantifier_drift"]
    assert items[2]["quote_diagnosis"]["diagnosis"] == "not_in_source"
    assert items[3]["quote_diagnosis"]["diagnosis"] == "dehyphenation"
    # the checker only saw the two quotes that were found, with a different model
    models = [m for m, _ in fake.calls]
    assert models == ["sonnet", "haiku"]
    assert '"id": "c00"' in fake.calls[1][1] and '"id": "c02"' not in fake.calls[1][1]
    ex = items[0]["extraction"]
    assert ex["prompt_id"] == extract.PROMPT_ID and len(ex["prompt_sha256"]) == 64 and ex["run_id"] == "r1"
    run_dir = repo / "data" / "extraction" / "runs" / "r1" / "toy-src"
    for f in ("extract.prompt.txt", "extract.response.json", "check.prompt.txt", "check.response.json",
              "items.json", "meta.json"):
        assert (run_dir / f).exists(), f


def test_checker_failure_keeps_items_unchecked(repo):
    fake = Fake(fail_check=True)
    items = run_source(repo, "toy-src", "r1", fake, fake)
    assert [it["status"] for it in items][:2] == ["unchecked", "unchecked"]
    assert "checker down" in items[0]["check"]["problems"][0]


def test_checker_skipping_an_item_is_visible(repo):
    fake = Fake(check={"results": [{"id": "c00", "verdict": "entailed", "errors": []}]})
    items = run_source(repo, "toy-src", "r1", fake, fake)
    assert items[1]["status"] == "unchecked" and items[1]["check"]["verdict"] == "missing"


def test_upsert_keeps_human_labels(tmp_path):
    q = tmp_path / "queue.jsonl"
    item = {"id": "r/s/00", "run_id": "r", "source_id": "s", "index": 0, "status": "verified",
            "human_verdict": "", "note": ""}
    queue.upsert(q, [dict(item)])
    rows = queue.load_queue(q)
    rows[0]["human_verdict"] = "overstatement"
    q.write_text(json.dumps(rows[0]) + "\n")
    assert queue.upsert(q, [dict(item)]) == 1
    assert queue.load_queue(q)[0]["human_verdict"] == "overstatement"


def test_rdf_export_conforms(repo):
    fake = Fake()
    items = run_source(repo, "toy-src", "r1", fake, fake)
    ttl_dir = repo / "data" / "extraction" / "runs" / "r1"
    g = to_graph(items, repo, ttl_dir)
    ok, text = validate(g)
    assert ok, text
    checks = sorted(str(o).rsplit("#", 1)[1] for o in g.objects(None, verify_ns("extractionCheck")))
    assert checks == ["Failed", "Failed", "Unverified", "Verified"]
    # the stored passage of a found quote is the raw span, so the quote check in verify-sources passes
    from argraph.rdfgraph import verify_sources
    assert sorted(verify_sources(g, ttl_dir).values()) == ["failed", "failed", "verified", "verified"]


def verify_ns(name):
    from argraph.rdfgraph import AG
    return AG[name]


# --- CLI backend and commands -------------------------------------------------------------

def test_claude_cli_call_is_isolated(monkeypatch):
    seen = {}

    def fake_run(cmd, input, capture_output, text, cwd, env, timeout):
        seen.update(cmd=cmd, input=input, cwd=cwd, env=env)
        out = {"type": "result", "is_error": False, "result": '{"claims": []}', "total_cost_usd": 0.01,
               "modelUsage": {"claude-sonnet-x": {}}}
        return subprocess.CompletedProcess(cmd, 0, json.dumps(out), "")

    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.setenv("CLAUDE_CODE_SIMPLE", "1")
    monkeypatch.setattr(subprocess, "run", fake_run)
    r = ClaudeCLI().complete("PROMPT", "sonnet")
    assert seen["cmd"][:6] == ["claude", "-p", "--model", "sonnet", "--output-format", "json"]
    assert "--tools" in seen["cmd"] and "--no-session-persistence" in seen["cmd"]
    assert seen["input"] == "PROMPT"
    assert "CLAUDECODE" not in seen["env"] and "CLAUDE_CODE_SIMPLE" not in seen["env"]
    assert r.model == "claude-sonnet-x" and r.cost_usd == 0.01 and r.prompt_sha256 == prompt_hash("PROMPT")


def test_claude_cli_error_raises(monkeypatch):
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(
        cmd, 1, json.dumps({"is_error": True, "result": "Failed to authenticate"}), ""))
    with pytest.raises(LLMError, match="authenticate"):
        ClaudeCLI().complete("x", "haiku")


def test_cli_extract_replay_then_review(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    args = ["extract", "toy-src", "--run-id", "r1", "--backend", "replay", "--replay-label", "test"]
    replay = repo / "data" / "extraction" / "runs" / "r1" / "replay"
    answers = {"You are extracting": json.dumps(CLAIMS), "You are an adversarial": json.dumps(CHECK)}
    for _ in range(2):  # extraction prompt pending, then checker prompt pending
        assert main(args) == 2
        (pending,) = (replay / "pending").glob("*.prompt.txt")
        prompt = pending.read_text(encoding="utf-8")
        answer = next(v for k, v in answers.items() if prompt.startswith(k))
        (replay / f"{pending.name.split('.')[0]}.txt").write_text(answer, encoding="utf-8")
    assert main(args) == 0
    assert not list((replay / "pending").glob("*"))
    rows = queue.load_queue(repo / "data" / "extraction" / "queue.jsonl")
    assert len(rows) == 4 and rows[0]["extraction"]["model"] == "sonnet (test)"
    assert (repo / "data" / "extraction" / "runs" / "r1" / "extracted.ttl").exists()
    assert main(["review-sample", "--n", "3"]) == 0
    review = (repo / "data" / "extraction" / "REVIEW.md").read_text(encoding="utf-8")
    assert review.count("**Human verdict (ok / error type):**") == 3
    assert "seed 20261206" in review


def test_replay_backend_label(tmp_path):
    b = ReplayBackend(tmp_path, "subagent")
    b.path_for("p").write_text("{}")
    assert b.complete("p", "haiku").model == "haiku (subagent)"
