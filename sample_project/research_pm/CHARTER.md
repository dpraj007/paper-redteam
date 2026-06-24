---
version: 0.1
project: codememorylab-slice
parent: Deep_learning_final_project (CodeMemoryLab)
---

# CHARTER

## Research question

Can the unlearning + SFT-on-synthetic-data recipe update code-generating LLMs with niche library knowledge? Specifically: does Fisher-weighted Task Vector arithmetic, gradient ascent (GA), or ReLearn reliably suppress deprecated Bokeh / Pydantic API patterns under adversarial elicitation — without destroying retain-set utility?

## Thesis (post ADR-006 reframe)

We stress-test this recipe on Bokeh + Pydantic with our 6-level CodeUnlearn-Bench and let the data speak. We do **not** pre-commit to a positive or negative conclusion. The interesting question is whether parametric unlearning *survives* adversarial probing or whether it is merely surface suppression.

## File system of record

| File | Purpose |
|---|---|
| `STATE.md` | Live cache: focus, urgent inbox, `last_tick`. |
| `ROADMAP.md` | Milestones `MS-NN`. |
| `BACKLOG.md` | Agent queue (`BL-NNN`). |
| `INBOX.md` | Human queue (`IN-NNN`). |
| `experiments/EXP-NNN-*.md` | Per-experiment records. |
| `decisions/ADR-NNN-*.md` | Methodological decisions. |
| `paper/CLAIMS.md` | Every paper claim (`CL-NNN`) → backing `EXP-NNN` or citation. |
| `paper/draft.md` | The arxiv draft. |
| `bug_catalog.md` | Living catalog of past notebook failures; cross-checked at pre-launch audit. |

## ID scheme

`MS-NN` • `BL-NNN` • `IN-NNN` • `EXP-NNN` • `ADR-NNN` • `CL-NNN`. IDs never reused.

## Behavioral rules

1. **No experiment without a hypothesis.** `EXP-NNN.hypothesis` + `success_criteria` must be filled before any run.
2. **No prose without evidence.** Every assertion in `draft.md` carries `[CL-NNN]`. Unbacked claims stay as `TODO[CL-NNN]` blocks — never prose.
3. **Force ADRs on ambiguity.** Methodological pivots get a numbered ADR.
4. **Negative results are first-class.** Pre-register the negative interpretation so the result is still informative.
5. **Bug catalog is permanent.** Every notebook incident updates `bug_catalog.md` and the pre-launch audit checklist.
