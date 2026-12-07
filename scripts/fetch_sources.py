"""Download the public sources behind the published graphs and check them against the recorded hashes.

Run from the repository root:  uv run python scripts/fetch_sources.py [--dry-run] [--only NAME]

Each source document in the graphs names a local copy (ag:localCopy, relative to the graph file) and the
sha256 of that copy (ag:sha256). The copies are plain text extracted from the published page or PDF and live
outside the repository, in ../sources-raw/. For every document whose copy is missing, this script:

1. takes the download URL from data/sources.yaml (`fetched_url` of the entry whose `raw_file` has the same
   file name), or else the document's dcterms:source;
2. downloads it and turns it into text: `pdftotext` for a PDF, tag stripping for HTML, as is for plain text;
3. compares the sha256 of that text with the recorded one. On a match it writes the file where the graph
   expects it, and `argraph verify-sources` can check it. On a mismatch it writes `<name>.fetched.txt` next to
   that path instead and reports how many of the document's quotes it finds in the new text (whitespace and
   typography normalised), so a page that changed, or a different PDF extractor, never passes for the copy
   the graph was built on.

Exit status: 0 when every document is either present with the right hash or fetched with a matching hash,
1 otherwise. Nothing in the repository is changed.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import DCTERMS

AG = Namespace("https://amirks.eu/ns/argraph#")
REPO = Path(__file__).resolve().parent.parent
USER_AGENT = "argraph-fetch-sources/0.1"


def graph_files(root: Path) -> list[Path]:
    return sorted([*root.glob("data/*.ttl"), *root.glob("data/updates/*.ttl"), *root.glob("data/variants/*.ttl")])


def fetched_urls(sources_yaml: Path) -> dict[str, str]:
    """`raw_file` name -> `fetched_url`, read line by line (the file is flat enough not to need a YAML parser)."""
    out, url = {}, None
    if not sources_yaml.exists():
        return out
    for line in sources_yaml.read_text(encoding="utf-8").splitlines():
        if re.match(r"\s*- id:", line):
            url = None
        m = re.match(r'\s*fetched_url:\s*"?([^"\s]+)"?', line)
        if m:
            url = m.group(1)
        m = re.match(r'\s*raw_file:\s*"?([^"\s]+)"?', line)
        if m and url:
            out[Path(m.group(1)).name] = url
    return out


def documents(files: list[Path], urls: dict[str, str]) -> dict[Path, dict]:
    """Every source document with a local copy, keyed by the resolved path of that copy."""
    docs: dict[Path, dict] = {}
    for f in files:
        g = Graph().parse(f, format="turtle")
        for doc, copy in g.subject_objects(AG.localCopy):
            path = (f.parent / str(copy)).resolve()
            entry = docs.setdefault(path, dict(sha256=str(g.value(doc, AG.sha256) or ""), quotes=set(),
                                               url=urls.get(path.name) or str(g.value(doc, DCTERMS.source) or ""),
                                               title=str(g.value(doc, DCTERMS.title) or path.name), graphs=set()))
            entry["graphs"].add(f.name)
            for passage in g.subjects(AG.inDocument, doc):
                quote = g.value(passage, AG.quote)
                if quote is not None:
                    entry["quotes"].add(str(quote))
    return docs


class _Text(HTMLParser):
    BLOCKS = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section", "article", "blockquote"}

    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def to_text(raw: bytes, content_type: str) -> str:
    if raw[:5] == b"%PDF-" or "pdf" in content_type:
        if shutil.which("pdftotext") is None:
            raise RuntimeError("the source is a PDF and pdftotext is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "source.pdf"
            pdf.write_bytes(raw)
            subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), str(Path(tmp) / "source.txt")], check=True)
            return (Path(tmp) / "source.txt").read_text(encoding="utf-8", errors="replace")
    text = raw.decode("utf-8", errors="replace")
    if "html" in content_type or text.lstrip()[:15].lower().startswith(("<!doctype html", "<html")):
        parser = _Text()
        parser.feed(text)
        text = re.sub(r"\n\s*\n+", "\n\n", "".join(parser.parts))
    return text


def normalise(text: str) -> str:
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("\xa0", " "), ("­", "")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text).strip()


def download(url: str, timeout: float) -> tuple[bytes, str]:
    url = re.sub(r"^https://arxiv\.org/abs/", "https://arxiv.org/pdf/", url)  # the abstract page holds no quotes
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read(), response.headers.get("Content-Type", "")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", type=Path, default=REPO, help="repository root (default: this script's repository)")
    p.add_argument("--dry-run", action="store_true", help="list what would be fetched, download nothing")
    p.add_argument("--only", action="append", default=[], metavar="NAME",
                   help="fetch only local copies whose file name contains NAME (repeatable)")
    p.add_argument("--timeout", type=float, default=60.0)
    a = p.parse_args(argv)
    urls = fetched_urls(a.root / "data" / "sources.yaml")
    docs = documents(graph_files(a.root), urls)
    problems = 0
    for path, doc in sorted(docs.items()):
        if a.only and not any(n in path.name for n in a.only):
            continue
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == doc["sha256"]:
            print(f"present     {path.name}")
            continue
        if path.exists():
            print(f"differs     {path.name}: the copy on disk does not have the recorded hash; left as it is")
            problems += 1
            continue
        if not doc["url"]:
            print(f"no url      {path.name}: neither sources.yaml nor the graph gives a download address")
            problems += 1
            continue
        if a.dry_run:
            print(f"would fetch {path.name} from {doc['url']}")
            continue
        try:
            raw, content_type = download(doc["url"], a.timeout)
            text = to_text(raw, content_type)
        except Exception as error:  # report and go on with the next source
            print(f"failed      {path.name}: {error}")
            problems += 1
            continue
        data = text.encode("utf-8")
        path.parent.mkdir(parents=True, exist_ok=True)
        if hashlib.sha256(data).hexdigest() == doc["sha256"]:
            path.write_bytes(data)
            print(f"fetched     {path.name}: hash matches")
            continue
        side = path.with_name(path.stem + ".fetched.txt")
        side.write_bytes(data)
        body = normalise(text)
        found = sum(normalise(q) in body for q in doc["quotes"])
        print(f"mismatch    {path.name}: hash differs (the page changed or the text extractor differs); "
              f"{found} of {len(doc['quotes'])} quotes found in {side.name}")
        problems += 1
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
