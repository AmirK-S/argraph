"""Agreement between the pipeline checker and the blind second annotators.

Reads data/extraction/REVIEW.md (pipeline verdicts) and
data/extraction/annotators/{passage,quote}/*.jsonl, writes
data/extraction/annotators/agreement.json and prints a summary.
All figures are on the binary question "ok" versus "some error".
"""
import json
import math
import re
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "data" / "extraction"


def pipeline():
    text = (EXT / "REVIEW.md").read_text()
    head = re.search(r"verified (\d+) of (\d+), flagged (\d+) of (\d+)", text)
    parts = re.split(r"\n## (\d+)\. `([^`]+)`\n", text)[1:]
    verdicts = {int(parts[i]): re.search(r"\*\*Pipeline verdict[^:]*:\*\* (\w+)", parts[i + 2]).group(1)
                for i in range(0, len(parts), 3)}
    return verdicts, {"verified": int(head.group(2)), "flagged": int(head.group(4))}


def kappa(a, b):
    """Cohen's kappa for two binary label lists."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else round((po - pe) / (1 - pe), 2)


def fleiss(rows):
    """Fleiss' kappa, binary, rows = one list of rater labels per item."""
    n, k = len(rows), len(rows[0])
    p1 = sum(sum(r) for r in rows) / (n * k)
    pe = p1 ** 2 + (1 - p1) ** 2
    pi = [(sum(r) ** 2 + (k - sum(r)) ** 2 - k) / (k * (k - 1)) for r in rows]
    return None if pe == 1 else round((sum(pi) / n - pe) / (1 - pe), 2)


def wilson(x, n, z=1.96):
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 2), round(min(1, c + h), 2)]


def one(standard, pipe, pop):
    files = sorted((EXT / "annotators" / standard).glob("*.jsonl"))
    if not files:
        return None
    labels = {f.stem: {r["n"]: r["label"]["verdict"] for r in map(json.loads, f.read_text().splitlines())}
              for f in files}
    ns = sorted(pipe)
    flagged = [pipe[n] == "flagged" for n in ns]
    err = {m: [labels[m][n] != "ok" for n in ns] for m in labels}
    majority = [sum(err[m][i] for m in err) * 2 > len(err) for i in range(len(ns))]
    unanimous = [len({err[m][i] for m in err}) == 1 for i in range(len(ns))]
    f_idx = [i for i, f in enumerate(flagged) if f]
    v_idx = [i for i, f in enumerate(flagged) if not f]
    confirmed = sum(majority[i] for i in f_idx)
    missed = sum(majority[i] for i in v_idx)
    prec, miss = confirmed / len(f_idx), missed / len(v_idx)
    est_err = pop["flagged"] * prec + pop["verified"] * miss
    return {
        "standard": standard,
        "annotators": list(labels),
        "items": len(ns),
        "per_annotator": {m: {"errors_found": sum(err[m]),
                              "agreement_with_checker": round(sum(x == y for x, y in zip(err[m], flagged)) / len(ns), 2),
                              "kappa_with_checker": kappa(err[m], flagged)} for m in labels},
        "pairwise_kappa": {f"{a} / {b}": kappa(err[a], err[b]) for a, b in combinations(labels, 2)},
        "fleiss_kappa": fleiss([[err[m][i] for m in err] for i in range(len(ns))]) if len(err) > 2 else None,
        "unanimous_items": sum(unanimous),
        "majority_vs_checker": {
            "flagged_sampled": len(f_idx), "flagged_confirmed": confirmed, "flag_precision": round(prec, 2),
            "flag_precision_ci95": wilson(confirmed, len(f_idx)),
            "verified_sampled": len(v_idx), "verified_with_error": missed, "miss_rate": round(miss, 2),
            "miss_rate_ci95": wilson(missed, len(v_idx)),
            "kappa": kappa(majority, flagged),
            "queue_estimate": {"note": "sample rates weighted by the strata sizes of the queue",
                               "flagged": pop["flagged"], "verified": pop["verified"],
                               "items_with_error": round(est_err),
                               "checker_recall": round(pop["flagged"] * prec / est_err, 2) if est_err else None},
        },
        "by_item": {n: {"checker": pipe[n], **{m: labels[m][n] for m in labels}, "majority_error": majority[i]}
                    for i, n in enumerate(ns)},
    }


def main():
    pipe, pop = pipeline()
    out = {s: r for s in ("quote", "passage") if (r := one(s, pipe, pop))}
    # items the annotators accept in context but reject on the quote alone: the claim is fine, the quote is too short
    if len(out) == 2:
        q, p = out["quote"]["by_item"], out["passage"]["by_item"]
        out["quote_too_short"] = [n for n in q if q[n]["majority_error"] and not p[n]["majority_error"]]
        out["error_under_both"] = [n for n in q if q[n]["majority_error"] and p[n]["majority_error"]]
    (EXT / "annotators" / "agreement.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for s in ("quote", "passage"):
        if s in out:
            r = out[s]
            print(s, r["annotators"], "fleiss", r["fleiss_kappa"], "unanimous", r["unanimous_items"])
            print("  ", {k: v for k, v in r["majority_vs_checker"].items() if k != "queue_estimate"})
            print("  ", r["per_annotator"])
    print({k: out[k] for k in ("quote_too_short", "error_under_both") if k in out})


if __name__ == "__main__":
    main()
