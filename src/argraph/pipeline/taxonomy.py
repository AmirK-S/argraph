"""Fixed error taxonomy for extracted claims. Defined before the first run; see docs/pipeline.md.

The checker may only use these codes. Anything else it returns is kept verbatim
but mapped to OTHER and counted, so a drifting checker shows up in the numbers.
"""

from __future__ import annotations

# code -> one-line definition (the same text goes into the checker prompt)
ERROR_TYPES: dict[str, str] = {
    "overstatement": "the claim is stronger or more certain than the quote (hedge dropped, 'may' becomes 'will', 'suggests' becomes 'shows')",
    "quantifier_drift": "a quantifier or number changed ('some' becomes 'most', a figure, unit, rounding or direction differs)",
    "scope_loss": "a condition, population, setting, task type or budget that limits the quote is missing from the claim",
    "date_drift": "a date, period or time horizon is changed, added or dropped",
    "causal_upgrade": "an association, correlation or co-occurrence becomes a cause, or a cause is asserted that the quote does not state",
    "stance_flip": "the claim or its stance label points the opposite way from the quote with respect to the assigned link",
    "speculation_as_result": "an author's guess, forecast, hypothesis or model output is presented as a measured finding, or the reverse",
    "attribution_error": "a view the source reports from others (interviewees, cited work, critics) is presented as the authors' own, or the reverse",
    "extrapolation": "the claim adds an inference the quote does not make, typically a jump to the link itself (for example to 2030 or to AI research)",
    "link_mismatch": "the quote does not bear on the assigned link at all",
}
OTHER = "other"

# Deterministic layer only (the checker never sees quotes that were not found).
QUOTE_NOT_FOUND = "quote_not_found"

# Diagnosis of a quote that was not found verbatim, most benign first.
DIAGNOSES = (
    "dehyphenation",        # found once PDF line-break hyphens are joined: a text artefact, not a fabrication
    "case_or_punctuation",  # found once case and punctuation are ignored: copied with small edits
    "stitched",             # every fragment is in the source but not contiguously: spliced quote
    "paraphrased",          # a long common run exists (>= 50% of the quote) but the rest is rewritten
    "not_in_source",        # nothing close: fabricated or from model memory
)


def parse_codes(raw) -> tuple[list[str], list[str]]:
    """Map a checker's error list onto the taxonomy.

    Returns (codes, unknown) where codes are taxonomy codes in first-seen order
    (unknown ones become OTHER once) and unknown keeps the raw strings that
    did not match. Accepts a list or a comma separated string; tolerant of case,
    spaces and hyphens ('Scope loss', 'scope-loss').
    """
    if raw is None:
        return [], []
    if isinstance(raw, str):
        raw = [x for x in raw.split(",")]
    codes: list[str] = []
    unknown: list[str] = []
    for item in raw:
        key = str(item).strip().lower().replace("-", "_").replace(" ", "_")
        if not key or key == "none":
            continue
        if key in ERROR_TYPES:
            code = key
        else:
            unknown.append(str(item))
            code = OTHER
        if code not in codes:
            codes.append(code)
    return codes, unknown


def prompt_block() -> str:
    return "\n".join(f"- {k}: {v}" for k, v in ERROR_TYPES.items())
