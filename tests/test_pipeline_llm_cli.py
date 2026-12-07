"""Slow, optional: one real call through the local Claude Code CLI.

Skipped unless ARGRAPH_LLM_TESTS=1, because it spends subscription quota and needs
`claude` logged in (`claude auth status`). Run with:
    ARGRAPH_LLM_TESTS=1 UV_NO_EDITABLE=1 uv run pytest -q tests/test_pipeline_llm_cli.py
"""

import os
import shutil

import pytest

from argraph.pipeline import extract, verify
from argraph.pipeline.llm import ClaudeCLI
from argraph.pipeline.sources import Source

pytestmark = pytest.mark.skipif(
    os.environ.get("ARGRAPH_LLM_TESTS") != "1" or shutil.which("claude") is None,
    reason="real LLM call: set ARGRAPH_LLM_TESTS=1 and have the claude CLI logged in")

TEXT = ("Abstract\nWe find that allowing AI tools increases completion time by 19% for experienced "
        "open-source developers working in their own repositories. Developers expected a 24% speed-up.\n")


def test_slow_real_extraction_quotes_are_found():
    chunk = extract.chunk_text(TEXT)[0]
    prompt = extract.build_prompt(Source(id="t", title="Toy RCT"), chunk, max_claims=2)
    res = ClaudeCLI(timeout=300).complete(prompt, "haiku")
    claims, _ = extract.parse_claims(res.text, 2)
    assert claims, res.text
    assert all(verify.find_quote(c["quote"], TEXT) for c in claims), claims
    assert res.raw.get("type") == "result"
