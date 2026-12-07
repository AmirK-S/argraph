"""Named SPARQL queries: one per competency question in docs/DESIGN.md.

Queries run over an rdflib Dataset with default_union=True: source triples are
matched only in the run's ag:sourceGraph, run results inside GRAPH ?run.
Unless stated, a query reads the latest run (greatest prov:startedAtTime).
"""

from __future__ import annotations

from rdflib import Dataset

PREFIXES = """PREFIX ag: <https://amirks.eu/ns/argraph#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dcterms: <http://purl.org/dc/terms/>
"""

LATEST = """{ SELECT ?run WHERE { GRAPH ?run { ?run a ag:Run ; prov:startedAtTime ?t } }
  ORDER BY DESC(?t) LIMIT 1 }"""

# CQ12, the gap map: a critical question of the scheme of a live inference that no live conflict raises
# about that inference. A conflict bears on an inference it undercuts, or on one that concludes or uses
# the proposition it contradicts (docs/DESIGN.md, Critical questions).
OPEN_QUESTIONS = """?inference ag:scheme ?scheme . ?scheme ag:criticalQuestion ?question . ?question ag:question ?text .
  FILTER NOT EXISTS { ?inference ag:curationStatus ?st FILTER (?st IN (ag:Declined, ag:Withdrawn)) }
  OPTIONAL { ?inference rdfs:label ?inferenceLabel }
  OPTIONAL { ?scheme rdfs:label ?schemeLabel }
  FILTER NOT EXISTS {
    ?c ag:raisesQuestion ?question .
    FILTER NOT EXISTS { ?c ag:curationStatus ?cs FILTER (?cs IN (ag:Declined, ag:Withdrawn)) }
    { ?c ag:conflicted ?inference } UNION { ?inference ag:conclusion ?t . ?c ag:conflicted ?t }
    UNION { ?inference ag:premise ?t . ?c ag:conflicted ?t } }"""
OPEN_VARS = "?inference ?inferenceLabel ?schemeLabel ?question ?text"

QUERIES: dict[str, tuple[str, str]] = {
    "proposition-status": (
        "CQ1. What is the status of each proposition in the latest run, and how many IN arguments conclude it?",
        """SELECT ?proposition ?text ?status (COUNT(DISTINCT ?arg) AS ?inArguments) WHERE {
  LATEST
  GRAPH ?run { ?proposition ag:acceptance ?status }
  GRAPH ?source { ?proposition ag:text ?text . }
  OPTIONAL { GRAPH ?run { ?arg ag:concludes ?proposition ; ag:label ag:In } }
} GROUP BY ?proposition ?text ?status ORDER BY ?status ?text"""),
    "accepted-single-source": (
        "CQ2. Which accepted claims rest on a single source document?",
        """SELECT ?proposition ?text (SAMPLE(?title) AS ?document) WHERE {
  LATEST
  GRAPH ?run { ?proposition ag:acceptance ag:Accepted .
               ?arg ag:concludes ?proposition ; ag:label ag:In ; ag:usesPremise ?premise . }
  GRAPH ?source { ?premise ag:fromPassage/ag:inDocument ?doc . ?doc dcterms:title ?title . }
  GRAPH ?source { ?proposition ag:text ?text . }
} GROUP BY ?proposition ?text HAVING (COUNT(DISTINCT ?doc) = 1) ORDER BY ?text"""),
    "unanswered-attacks": (
        "CQ3. Which arguments are defeated by an attacker that nothing defeats (an unanswered attack)?",
        """SELECT DISTINCT ?argument ?conclusion ?attacker ?attackerConclusion ?kind WHERE {
  LATEST
  GRAPH ?run { ?x ag:attacked ?argument ; ag:attacker ?attacker ; ag:isDefeat true ; ag:attackKind ?kind .
               ?argument ag:concludes ?c . ?attacker ag:concludes ?ac .
               FILTER NOT EXISTS { ?y ag:attacked ?attacker ; ag:isDefeat true } }
  OPTIONAL { GRAPH ?source { ?c ag:text ?ct } } OPTIONAL { GRAPH ?source { ?ac ag:text ?act } }
  BIND (COALESCE(?ct, STR(?c)) AS ?conclusion) BIND (COALESCE(?act, STR(?ac)) AS ?attackerConclusion)
} ORDER BY ?conclusion"""),
    "failed-attacks": (
        "CQ4. Which attacks did not succeed as defeats, because the attacker is weaker under the argument ordering?",
        """SELECT DISTINCT ?attacker ?attackerConclusion ?attackedConclusion ?kind ?ordering WHERE {
  LATEST
  GRAPH ?run { ?run ag:ordering ?ordering .
               ?x ag:isDefeat false ; ag:attacker ?attacker ; ag:onSubArgument ?on ; ag:attackKind ?kind .
               ?attacker ag:concludes ?ac . ?on ag:concludes ?oc . }
  OPTIONAL { GRAPH ?source { ?ac ag:text ?act } } OPTIONAL { GRAPH ?source { ?oc ag:text ?oct } }
  BIND (COALESCE(?act, STR(?ac)) AS ?attackerConclusion) BIND (COALESCE(?oct, STR(?oc)) AS ?attackedConclusion)
} ORDER BY ?attackerConclusion"""),
    "undercut-rules": (
        "CQ5. Which defeasible rules are undercut, by which claim, and what is that claim's status?",
        """SELECT ?rule ?ruleLabel ?undercutter ?undercutterText ?undercutterStatus WHERE {
  LATEST
  GRAPH ?source {
  ?c ag:conflictKind ag:Undercutter ; ag:conflicting ?undercutter ; ag:conflicted ?rule .
  ?undercutter ag:text ?undercutterText .
  OPTIONAL { ?rule rdfs:label ?ruleLabel }
  }
  OPTIONAL { GRAPH ?run { ?undercutter ag:acceptance ?undercutterStatus } }
}"""),
    "unverified-propositions": (
        "CQ6. Which source-derived propositions are unverified or failed their extraction check?",
        """SELECT ?proposition ?text ?check ?document WHERE {
  LATEST
  GRAPH ?source {
  ?proposition ag:extractionCheck ?check ; ag:text ?text ; ag:fromPassage/ag:inDocument/dcterms:title ?document .
  FILTER (?check != ag:Verified)
  }
} ORDER BY ?check ?text"""),
    "premises-without-source": (
        "CQ7. Which premises (knowledge-base items or premises of an inference) have no source passage, and who added them, why?",
        """SELECT DISTINCT ?proposition ?text ?author ?rationale WHERE {
  LATEST
  GRAPH ?source {
  { ?proposition ag:kbRole ?role } UNION { ?inference ag:premise ?proposition }
  ?proposition ag:text ?text .
  FILTER NOT EXISTS { ?proposition ag:fromPassage ?p }
  OPTIONAL { ?proposition prov:wasAttributedTo ?author }
  OPTIONAL { ?proposition ag:rationale ?rationale }
  }
} ORDER BY ?text"""),
    "provenance-trail": (
        "CQ8. For each source-derived proposition: document, version, hash, locator, quote, extraction, check, review?",
        """SELECT ?proposition ?document ?version ?sha256 ?locator ?quote ?model ?promptId ?runId ?check ?reviewer ?decision ?reviewedAt WHERE {
  LATEST
  GRAPH ?source {
  ?proposition ag:fromPassage ?pa ; ag:extractionCheck ?check ; prov:wasGeneratedBy ?ex .
  ?pa ag:quote ?quote ; ag:locator ?locator ; ag:inDocument ?d .
  ?d dcterms:title ?document ; ag:version ?version ; ag:sha256 ?sha256 .
  ?ex ag:model ?model ; ag:promptId ?promptId ; ag:runId ?runId .
  OPTIONAL { ?rv ag:reviews ?proposition ; ag:decision ?decision ; prov:wasAssociatedWith ?reviewer ; prov:endedAtTime ?reviewedAt }
  }
} ORDER BY ?proposition"""),
    "awaiting-review": (
        "CQ9. Which items still await a review decision?",
        """SELECT DISTINCT ?item ?text WHERE {
  LATEST
  GRAPH ?source {
  { ?item ag:curationStatus ag:Proposed }
  UNION { ?item ag:fromPassage ?p FILTER NOT EXISTS { ?r ag:reviews ?item } }
  OPTIONAL { ?item ag:text ?text }
  }
} ORDER BY ?item"""),
    "pending-merges": (
        "CQ10. Which merge proposals await a decision, and which propositions would they merge?",
        """SELECT ?proposal ?candidate ?text ?comment WHERE {
  LATEST
  GRAPH ?source {
  ?proposal a ag:MergeProposal ; ag:mergeCandidate ?candidate .
  FILTER NOT EXISTS { ?proposal ag:curationStatus ?s FILTER (?s IN (ag:Approved, ag:Declined)) }
  ?candidate ag:text ?text .
  OPTIONAL { ?proposal ag:comment ?comment }
  }
} ORDER BY ?proposal ?candidate"""),
    "diff-runs": (
        "CQ11. What changed between two runs (proposition status, for every earlier/later pair of runs)?",
        """SELECT ?text ?before ?after ?earlier ?later WHERE {
  GRAPH ?earlier { ?earlier a ag:Run ; prov:startedAtTime ?t1 . ?proposition ag:acceptance ?before }
  GRAPH ?later { ?later a ag:Run ; prov:startedAtTime ?t2 ; ag:sourceGraph ?source . ?proposition ag:acceptance ?after }
  FILTER (?t1 < ?t2 && ?before != ?after)
  GRAPH ?source { ?proposition ag:text ?text . }
} ORDER BY ?earlier ?later ?text"""),
    "open-critical-questions": (
        "CQ12. Which critical questions of the schemes in use have no recorded objection (the gap map)?",
        f"""SELECT DISTINCT {OPEN_VARS} WHERE {{
  LATEST
  GRAPH ?source {{
  {OPEN_QUESTIONS}
  }}
}} ORDER BY ?inference ?question"""),
}


def open_critical_questions(g) -> list[dict]:
    """CQ12 on one plain graph (no run needed): one row per inference and unasked critical question."""
    rows = g.query(PREFIXES + f"SELECT DISTINCT {OPEN_VARS} WHERE {{ {OPEN_QUESTIONS} }} ORDER BY ?inference ?question")
    return [dict(inference=str(r.inference), inference_label=str(r.inferenceLabel or ''), scheme=str(r.schemeLabel or ''),
                 question=str(r.question), text=str(r.text)) for r in rows]


def sparql(name: str) -> str:
    return PREFIXES + QUERIES[name][1].replace(
        "LATEST", LATEST + "\n  GRAPH ?run { ?run ag:sourceGraph ?source }")


def run_query(ds: Dataset, name: str) -> tuple[list[str], list[tuple]]:
    result = ds.query(sparql(name))
    names = [str(v) for v in result.vars]
    return names, [tuple(row) for row in result]
