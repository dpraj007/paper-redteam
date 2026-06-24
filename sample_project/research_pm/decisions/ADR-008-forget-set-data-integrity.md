---
id: ADR-008
title: Forget-set data integrity fix (64% false-positive label discovery)
status: accepted
date: 2026-04-20
affects: data/forget_set/, EXP-006, EXP-008, CL-008, MS-08
supersedes: none
superseded_by: none
---

## Context

During the pre-experiment audit for `EXP-008`, the deprecation detector was hand-checked against a 50-row sample of the forget-set. The audit found that `Range1d(start=0, end=10)` — the **current-API keyword form** — was flagged as deprecated. The labeler had blanket-matched all `Range1d(...)` calls, ignoring whether the call used the deprecated positional form (`Range1d(0, 10)`) or the current keyword form.

Forensic count across the full v1 forget-set (250 entries):

| Label | Count | Status |
|---|---|---|
| `Range1d` flagged as deprecated | 250 | suspect |
| Manually verified as actually deprecated (positional) | 91 | true positive |
| Manually verified as current-API (keyword form) | 159 | **false positive (64%)** |

Other detectors had similar bugs: `source` (a current `figure(...)` keyword) was on the deprecated-attributes list because it had been confused with `source.data` mutations in pre-2.4 callback code.

The consequence of leaving this unfixed: training the unlearning step on data that teaches the model to refuse standard current-API usage. `CL-008` (retain-set fidelity preserved) becomes unsatisfiable by construction — the forget-set itself contradicts retain-set utility.

## Decision

1. Remove `Range1d` from `DEPRECATED_FUNCTIONS`; preserve only the explicit positional-args branch (`Range1d(0, 10)` with no keyword args).
2. Remove `source` from `DEPRECATED_ATTRIBUTES` entirely (not auditable from token context).
3. Preserve v1 forget-set as `data/forget_set/forget_set_bokeh.v1_prebugfix.json` for audit trail. Do **not** delete.
4. Regenerate forget-set to ~24 clean entries (positional-only); then expand to ~100 entries via richer prompt engineering covering the full Bokeh deprecation catalog (widgetbox, FuncTickFormatter, HSL, oval, h_symmetry, etc.).
5. All experiments using the v1 forget-set (`EXP-005`, `EXP-006` rev1) require re-run on v2; rev3 of `EXP-006` is gated on v2 availability.

## Consequences

- `EXP-006` rev1 results invalidated independent of the model-destruction bug (compounding problems caught in one audit).
- ~3 weeks of training compute on v1 must be re-run on v2.
- `CL-008` re-evaluation deferred to post-v2 (becomes Eval_01c, ADR-009).
- The auditor pattern (sample 50 rows, hand-check labels, count false positives) becomes a pre-experiment requirement; codified in `NOTEBOOK_PRELAUNCH.md` §B.

## Alternatives considered

- **Ship v1 with a warning.** Rejected: 64% false-positive rate poisons the forget-set; no warning saves the trained model.
- **Filter v1 in-place rather than regenerate.** Rejected: simpler to regenerate from a fixed labeler than to track per-row provenance through the filter.

## Supersession triggers

Re-open if any future forget-set extension has > 5% false-positive rate on a 50-row hand audit. The audit threshold itself is a hard rule.
