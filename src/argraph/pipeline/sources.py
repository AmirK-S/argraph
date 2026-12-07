"""Source metadata (data/sources.yaml) and the three links of the thesis.

The package has no YAML dependency, so this reads only the flat top-level
fields of each source entry (id, title, authors, date, url, role, raw_file).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

THESIS = ("By 2030, AI systems doing AI research will at least double the rate of frontier AI "
          "capability progress, compared with the 2020 to 2024 trend.")

# Same wording as ex:L1claim, ex:L2claim and ex:main in data/thesis.ttl.
LINKS: dict[str, str] = {
    "L1": "Task speed-up. By 2030, AI systems substantially speed up tasks needed for frontier AI research.",
    "L2": ("Research throughput. By 2030, task speed-ups translate into substantially higher usable "
           "frontier AI research throughput."),
    "L3": ("Capability gains. Higher research throughput at least doubles the rate of frontier AI "
           "capability progress relative to the 2020 to 2024 trend."),
}
STANCES = ("supports", "weakens", "mixed")
KINDS = ("measured", "model", "opinion", "reported")

FIELDS = ("id", "role", "title", "authors", "date", "url", "raw_file", "type")


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    authors: str = ""
    date: str = ""
    url: str = ""
    role: str = ""
    raw_file: str = ""
    type: str = ""


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v


def load_sources(path: str | Path) -> dict[str, Source]:
    entries: list[dict] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^  - id:\s*(.+)$", line)
        if m:
            entries.append({"id": _unquote(m.group(1))})
            continue
        m = re.match(r"^    (\w+):\s*(.+)$", line)
        if m and entries and m.group(1) in FIELDS:
            entries[-1].setdefault(m.group(1), _unquote(m.group(2)))
    return {e["id"]: Source(**{k: e.get(k, "") for k in FIELDS}) for e in entries}


def raw_path(repo_root: Path, source_id: str) -> Path:
    """Raw texts live next to the repository, in ../sources-raw/<id>.txt."""
    return repo_root.parent / "sources-raw" / f"{source_id}.txt"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
