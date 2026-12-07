"""Extractor: one LLM call per source chunk proposes claims with an exact quote."""

from __future__ import annotations

from dataclasses import dataclass

from argraph.pipeline.llm import parse_json_reply
from argraph.pipeline.sources import KINDS, LINKS, STANCES, THESIS, Source

PROMPT_ID = "extract-v1"
CHUNK_CHARS = 40_000
MAX_CLAIMS = 15


@dataclass(frozen=True)
class Chunk:
    index: int
    total: int
    start: int
    end: int
    text: str


def chunk_text(text: str, size: int = CHUNK_CHARS) -> list[Chunk]:
    """Split at paragraph breaks (blank lines), else at a line break, never mid-line when avoidable."""
    bounds: list[tuple[int, int]] = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + size, n)
        if end < n:
            cut = text.rfind("\n\n", start + size // 2, end)
            if cut < 0:
                cut = text.rfind("\n", start + size // 2, end)
            if cut > start:
                end = cut
        bounds.append((start, end))
        start = end
    return [Chunk(i, len(bounds), a, b, text[a:b]) for i, (a, b) in enumerate(bounds)]


TEMPLATE = """You are extracting evidence for a structured argument map.

Thesis under study: "{thesis}"
It is split into three links:
{links}

Source: {title} ({authors}, {date}). Part {part} of {parts} of the text (characters {start} to {end}).

Task: propose up to {max_claims} claims from this text that bear on L1, L2 or L3. Prefer the claims a careful analyst would most want in the map, on both sides. For each claim give:
- "claim": one standalone sentence stating what the source says, faithful to its strength, scope, numbers, dates and hedges.
- "quote": the shortest passage that supports the claim, copied exactly, character for character, from the text below. One contiguous span, at most 50 words, no ellipses, no changes to spelling or punctuation.
- "locator": the nearest section heading or label as it appears in the text (for example "Abstract" or "3.2 Results"), or "unknown".
- "link": "L1", "L2" or "L3", the one the claim bears on most directly.
- "stance": "supports", "weakens" or "mixed", relative to that link.
- "kind": "measured" (a result the authors measured), "model" (output of a model or calculation), "opinion" (the authors' judgement, forecast or speculation) or "reported" (what others said, including interviewees and cited work).

Return only a JSON object of the form {{"claims": [{{"claim": "...", "quote": "...", "locator": "...", "link": "L1", "stance": "supports", "kind": "measured"}}]}}. No prose before or after.

TEXT:
<<<
{text}
>>>"""


def build_prompt(source: Source, chunk: Chunk, max_claims: int = MAX_CLAIMS) -> str:
    links = "\n".join(f"{k} ({v.split('.')[0].lower()}): {v.split('. ', 1)[1]}" for k, v in LINKS.items())
    return TEMPLATE.format(thesis=THESIS, links=links, title=source.title, authors=source.authors or "unknown",
                           date=source.date or "undated", part=chunk.index + 1, parts=chunk.total,
                           start=chunk.start, end=chunk.end, max_claims=max_claims, text=chunk.text)


def parse_claims(text: str, max_claims: int = MAX_CLAIMS) -> tuple[list[dict], list[str]]:
    """Return (claims, problems). Malformed claims are kept with a problem note, never dropped;
    claims beyond the cap are kept too and marked, so the cap is visible in the queue."""
    data = parse_json_reply(text)
    raw = data.get("claims", []) if isinstance(data, dict) else data
    claims: list[dict] = []
    problems: list[str] = []
    for i, c in enumerate(raw if isinstance(raw, list) else []):
        if not isinstance(c, dict):
            c = {"claim": str(c)}
        item = {k: str(c.get(k, "") or "").strip() for k in ("claim", "quote", "locator", "link", "stance", "kind")}
        notes = []
        if not item["claim"]:
            notes.append("empty claim")
        if not item["quote"]:
            notes.append("empty quote")
        if item["link"] not in LINKS:
            notes.append(f"link not in L1-L3: {item['link']!r}")
        if item["stance"] not in STANCES:
            notes.append(f"stance not in {STANCES}: {item['stance']!r}")
        if item["kind"] not in KINDS:
            notes.append(f"kind not in {KINDS}: {item['kind']!r}")
        if i >= max_claims:
            notes.append(f"beyond the cap of {max_claims}")
        item["format_problems"] = notes
        problems += [f"claim {i}: {n}" for n in notes]
        claims.append(item)
    return claims, problems
