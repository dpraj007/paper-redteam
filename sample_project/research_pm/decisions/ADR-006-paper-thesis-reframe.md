---
id: ADR-006
title: Reframe paper thesis from benchmark contribution to open-question evaluation
status: accepted
date: 2026-04-12
affects: paper/draft.md, CL-005, CL-009, MS-12
---

## Context

The original paper scaffold framed the contribution as *"CodeUnlearn-Bench: a 6-level adversarial benchmark for evaluating code-API unlearning."* That framing pre-commits to a positive result (the benchmark is the contribution; the unlearning methods are characters in the play). The researcher articulated a different intent in the 2026-04-10 review: *"The main idea is to demonstrate whether the unlearning + SFT-on-synthetic-data recipe can update models with niche library knowledge — are we on the wrong path?"* That is an open research question, not a settled finding.

The mismatch matters because it changes how reviewers will read negative results. Under the benchmark framing, a recipe that fails reads as "the benchmark is too hard." Under the open-question framing, the same result reads as "the recipe has a verified failure mode" — which is a contribution.

## Decision

Reframe thesis to: *"We stress-test the unlearning + SFT recipe on Bokeh + Pydantic with our 6-level CodeUnlearn-Bench, and let the data speak. We do not pre-commit to a positive or negative conclusion."* `CL-005` is softened from "Fisher-TV achieves deletion" to "Fisher-TV vs GA vs ReLearn under adversarial probing — direction not pre-committed." Negative results become first-class contributions; the §5 Discussion explicitly accommodates both directions.

## Consequences

- All in-flight experiments remain valid; only the narrative scaffold changes.
- `CL-004` (suppression-not-deletion) becomes the central finding regardless of which methods produce it.
- `CL-009` becomes the empirical verdict claim, written as one of three pre-registered hierarchical levels (V-A: insufficient / V-B: insufficient-with-suggestions / V-C: working point identified).
- The §1 introduction is rewritten to lead with the open question, not the benchmark.
- Reviewer expectations shift: a positive recipe finding is no longer the success bar.

## Alternatives considered

- **Keep benchmark framing, downplay recipe results.** Rejected: under-sells the methodological contribution of characterizing the failure mode (representation-vs-decoder dissociation).
- **Frame as pure benchmark + ablation.** Rejected: makes negative recipe results read as benchmark inadequacy.

## Supersession triggers

If a working point for Fisher-TV is discovered later (revisit `CL-005`), `ADR-006`'s framing still holds — the open question simply resolved positively. Supersession only if the negative-result framing itself proves to be misread by reviewers, in which case a follow-up ADR adds explicit "see §5.3 for context on negative-result framing" pointers throughout.
