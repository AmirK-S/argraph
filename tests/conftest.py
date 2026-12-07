"""Shared test settings: the slow marker and the check for the raw source texts.

The published graphs point at local copies of their sources in ../sources-raw/, outside the repository.
A fresh clone does not have them; tests that re-read those copies skip with the reason below.
`uv run python scripts/fetch_sources.py` downloads them.
"""
from pathlib import Path

import pytest

SOURCES_RAW = Path(__file__).resolve().parent.parent.parent / 'sources-raw'
needs_sources = pytest.mark.skipif(
    not SOURCES_RAW.is_dir(),
    reason=f'{SOURCES_RAW} is absent: run `uv run python scripts/fetch_sources.py` to download the public sources')
