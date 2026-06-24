"""Aggregate persona findings into a ranked, semantically-deduplicated report.

The dedup pass exists because parallel personas frequently surface the *same*
underlying attack from different lenses (e.g., `methodology` and `related_work`
both attacking a missing TOFU/WHP citation on adjacent claims). Without dedup,
the high-severity inbox ends up with redundant `IN-NNN` items a human would
collapse on first read.

Approach: token-set Jaccard similarity on normalised (title + attack) text,
with a conservative threshold. No embeddings, no extra API calls — the dedup
must be deterministic and instant so the demo wall-clock stays honest.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field, replace

from redteam.runner import Finding, TaskResult


# A small English stopword list. Kept minimal on purpose: we want the residual
# tokens to carry semantic signal (claim IDs, citation names, attack vocabulary).
_STOPWORDS: frozenset[str] = frozenset(
    """
    a an the of in on at to for and or but is are was were be been being have has
    had do does did will would could should may might can shall must this that
    these those it its with by as from not no yes also so than then there here
    we our us you your they them their he she his her i my me one two three
    however therefore thus only just such which who whom whose what when where why
    how about into onto over under between among across through against during
    before after above below very more most less much many few some any all each
    every other another same own paper claim claims authors author reviewer
    """.split()
)

_TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z\-]{2,}")


def _tokens(text: str) -> set[str]:
    """Lowercase, drop punctuation, drop stopwords, drop 1-2 char tokens."""
    return {
        t.lower()
        for t in _TOKEN_RE.findall(text)
        if t.lower() not in _STOPWORDS
    }


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


# Default similarity floors. Tuned against the captured grok-4.3 sample run,
# where two findings share an underlying attack via rare anchor tokens
# (citation names like `tofu`, `whp`, `maini`, `zhang`) even when surface
# vocabulary diverges. Plain Jaccard on the full token set lands at 0.15–0.25
# for these cases — too low for a tight Jaccard threshold without hurting recall.
#
# Hybrid rule: merge if EITHER
#   (a) plain Jaccard >= JACCARD_TIGHT (high-confidence verbal overlap), OR
#   (b) plain Jaccard >= JACCARD_LOOSE AND >= ANCHOR_MIN shared anchor tokens
#       where an anchor is a residual token of length >= 4 (proper nouns,
#       method names, citation surnames — the load-bearing semantic content).
JACCARD_TIGHT = 0.45
JACCARD_LOOSE = 0.12
ANCHOR_MIN = 5
ANCHOR_MIN_LEN = 4


def _anchor_overlap(a: set[str], b: set[str]) -> int:
    """Count of shared tokens long enough to be semantically load-bearing."""
    return sum(1 for t in (a & b) if len(t) >= ANCHOR_MIN_LEN)


def _should_merge(a: set[str], b: set[str]) -> bool:
    j = _jaccard(a, b)
    if j >= JACCARD_TIGHT:
        return True
    if j >= JACCARD_LOOSE and _anchor_overlap(a, b) >= ANCHOR_MIN:
        return True
    return False


def cluster_findings(findings: list[Finding]) -> list[Finding]:
    """Greedy clustering of findings whose attacks describe the same underlying issue.

    Uses the hybrid Jaccard + anchor-overlap rule documented above. For each
    cluster, the highest-severity finding is kept as the representative. Its
    `evidence_cited` list is unioned across cluster members; `merged_from`
    records every (claim_id, persona) pair that collapsed into it — including
    the representative's own — so the audit trail is complete when a cluster
    has size > 1.

    Singleton findings pass through unchanged (empty `merged_from`).
    """
    if not findings:
        return []

    tokenised: list[tuple[Finding, set[str]]] = [
        (f, _tokens(f.title + " " + f.attack)) for f in findings
    ]

    clusters: list[list[int]] = []
    for i, (_, tok_i) in enumerate(tokenised):
        matched: int | None = None
        for ci, cluster in enumerate(clusters):
            rep_tokens = tokenised[cluster[0]][1]
            if _should_merge(tok_i, rep_tokens):
                matched = ci
                break
        if matched is None:
            clusters.append([i])
        else:
            clusters[matched].append(i)
            # Keep highest-severity at cluster head so we always merge into the
            # strongest representative.
            clusters[matched].sort(key=lambda idx: -tokenised[idx][0].severity)

    merged: list[Finding] = []
    for cluster in clusters:
        head_idx = cluster[0]
        head, _ = tokenised[head_idx]
        if len(cluster) == 1:
            merged.append(head)
            continue
        evidence: list[str] = list(head.evidence_cited)
        seen_evidence = set(evidence)
        origins: list[str] = []
        for idx in cluster:
            f = tokenised[idx][0]
            origins.append(f"{f.claim_id}/{f.persona}")
            for ev in f.evidence_cited:
                if ev not in seen_evidence:
                    seen_evidence.add(ev)
                    evidence.append(ev)
        merged.append(
            replace(head, evidence_cited=evidence, merged_from=origins)
        )

    merged.sort(key=lambda f: (-f.severity, f.claim_id, f.persona))
    return merged


@dataclass
class ClaimReport:
    claim_id: str
    findings: list[Finding] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def max_severity(self) -> int:
        return max((f.severity for f in self.findings), default=0)

    @property
    def severity_band(self) -> str:
        s = self.max_severity
        if s >= 5:
            return "🔴 PAPER-KILLING"
        if s == 4:
            return "🟠 MAJOR REVISION"
        if s == 3:
            return "🟡 SIGNIFICANT"
        if s == 2:
            return "🟢 USEFUL PUSHBACK"
        if s == 1:
            return "⚪ NITPICK"
        return "⚫ NO FINDINGS"

    @property
    def by_persona(self) -> dict[str, list[Finding]]:
        out: dict[str, list[Finding]] = defaultdict(list)
        for f in self.findings:
            out[f.persona].append(f)
        return dict(out)


@dataclass
class Report:
    claim_reports: dict[str, ClaimReport] = field(default_factory=dict)
    total_findings: int = 0
    total_errors: int = 0
    # The list emitted to INBOX.md — deduplicated when dedup is enabled.
    high_severity_findings: list[Finding] = field(default_factory=list)
    # The pre-dedup list, kept for audit / `--no-dedup` parity.
    high_severity_raw: list[Finding] = field(default_factory=list)
    raw_results: list[TaskResult] = field(default_factory=list)
    dedup_enabled: bool = True

    @property
    def claims_ranked(self) -> list[ClaimReport]:
        return sorted(
            self.claim_reports.values(),
            key=lambda r: (-r.max_severity, r.claim_id),
        )

    @property
    def dedup_collapsed(self) -> int:
        """How many findings were folded into a representative by dedup."""
        return len(self.high_severity_raw) - len(self.high_severity_findings)


def aggregate(results: list[TaskResult], *, dedup: bool = True) -> Report:
    rep = Report(raw_results=results, dedup_enabled=dedup)
    for tr in results:
        cr = rep.claim_reports.setdefault(tr.claim_id, ClaimReport(claim_id=tr.claim_id))
        if tr.error:
            cr.errors.append(f"{tr.persona_key}: {tr.error}")
            rep.total_errors += 1
        cr.findings.extend(tr.findings)
        rep.total_findings += len(tr.findings)

    # Sort each claim's findings by severity desc.
    for cr in rep.claim_reports.values():
        cr.findings.sort(key=lambda f: (-f.severity, f.persona, f.title))

    # High-severity = 4 or 5; these become IN- items.
    raw_high = [
        f for cr in rep.claim_reports.values() for f in cr.findings if f.severity >= 4
    ]
    raw_high.sort(key=lambda f: (-f.severity, f.claim_id, f.persona))
    rep.high_severity_raw = raw_high

    if dedup:
        rep.high_severity_findings = cluster_findings(raw_high)
    else:
        rep.high_severity_findings = list(raw_high)
    return rep
