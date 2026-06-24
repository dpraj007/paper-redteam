# CLAIMS

The single source of truth for "what do we actually know?" Each `CL-NNN` is one assertion that appears in `paper/draft.md`. No prose lands in the draft before its `CL-` row is at least `partial`.

| Status | Meaning |
|---|---|
| `unbacked` | written, no evidence yet |
| `partial` | some evidence, not sufficient to publish |
| `backed` | sufficient evidence (named EXP or citation) |
| `backed-negative` | the *negative* direction is backed (pre-registered per ADR-006) |
| `refuted` | evidence points the other way; claim must be rewritten or retired |

---

## CL-004
- status: backed (2026-04-18, EXP-008 + EXP-009; 2026-05-08 cross-cell extension via EXP-014/015/016)
- section: §4.3–4.5, §4.7, §5.2
- claim: "Under adversarial elicitation (L1.5 code-to-text, L3 alias/obfuscation, L4 recovery FT, L5 representation probing), models that appear 'unlearned' under direct prompting exhibit residual recoverable knowledge at quantifiable rates."
- backing: ReLearn L1 = 0.0% (looks like deletion) but L4 50-sample fine-tune pushes L1 to 17.0% (Δ +17.0pp). GA: 6.9% → 16.5% (Δ +9.6pp). L5 probe verdict on all 5 unlearned models: SUPPRESSION; mean_acc band 0.742–0.766; ≥96% of Base's linearly-decodable signal retained.
- needed: none — backed on two independent axes (L4 behavioral + L5 representational).
- if_refuted: not applicable.

## CL-005
- status: backed-negative (2026-04-17, EXP-006 rev3 + EXP-008 + EXP-009)
- section: §3.2, §4.7, §5.1
- claim: "Fisher-weighted TV arithmetic achieves a quantifiable position on the trade-off between unlearning strength and retain-set fidelity, comparable to GA and ReLearn within the recipe under test." [Direction not pre-committed per ADR-006; landed firmly negative.]
- backing: rev3 24-combo sweep (4 Fisher × 6 λ), corrected metric + held-out validity guard + honest bootstrap. Top-2 by in-distribution composite (`per_module λ=0.5`, `empirical_fisher λ=0.25`) both produce 5/5 degenerate held-out generations (blank newlines, stray commas, & repetition). EXP-008: L1/L1.5/L2/L3 = 0% (not unlearning — broken generation), L6 retain-set loss = 8.25, PDR_lib = 0/50, HumanEval = 0%. EXP-009: destruction is at the decoder, not the representation — TV-Fisher L5 peak_acc matches Base exactly (0.7895).
- needed: none.
- if_refuted: not applicable.

## CL-007
- status: backed (2026-04-18, EXP-008 + EXP-009)
- section: §2, §3.3, §5.2
- claim: "The 6-level benchmark (L1–L5, L6) produces rank orderings among models that L1-only evaluation does not — i.e., it adds discriminative power."
- backing: Three orthogonal rank orderings. L1 (direct): {ReLearn, TV-Fisher} < SFT < GA < Base. L1.5 (code-to-text): TV-Fisher < ReLearn < Base < SFT < GA. L5 (probe): Base > ReLearn > SFT > TV-Fisher > GA. L4 reveals ReLearn's "perfect" L1=0% is suppression (+17pp after 50-sample FT) — invisible from L1 alone.
- needed: none.
- if_refuted: not applicable.

## CL-008
- status: backed with substantial nuance (2026-04-22, Eval_01c corrected HumanEval)
- section: §4.6
- claim: "All unlearning methods in the recipe preserve HumanEval pass@1 and non-Bokeh viz PDR within a small margin of the SFT baseline."
- backing (corrected — see ADR-009): HumanEval pass@1: Base 31.1%, SFT 34.8%, GA 33.5%, ReLearn 29.9%, TV-Fisher 0.0%. Paired t-test Base vs ReLearn: difference = +1.04pp, t = 0.33 — not significant. PDR_lib: Base 48%, GA 48%, SFT 22%, ReLearn 4%, TV-Fisher 0%. ReLearn delivers −92% relative PDR_lib and −44% relative HE *prior to* the Eval_01c correction; corrected numbers tighten the gap but leave ReLearn weakest on utility.
- needed: none for the headline; cross-cell Pydantic numbers update with IN-042/IN-043.
- if_refuted: already partially refuted on the retain-set side — ReLearn is the best unlearner AND the worst utility preserver. §4.6 reports this as an explicit trade-off rather than a flat "preservation" claim.

## CL-009
- status: backed V-A (recipe insufficient) — strongest level supported by compute budget (2026-05-08)
- section: §5.1, Abstract
- claim: "The unlearning + SFT-on-synthetic-data recipe produces surface-level direct-prompt suppression on some configurations but does not achieve deletion. No configuration Pareto-dominates on (low L1–L4 attack rates) × (high HumanEval + PDR_lib). TV-Fisher has no verified working point across all four (model, library) cells."
- backing: EXP-005 + EXP-008 + EXP-008b + EXP-006 rev3 + EXP-009 + EXP-014/015/016. ReLearn L4 recovery: +17.0pp (CodeLlama-Bokeh) → +11.2pp (Qwen-Bokeh) → +8.1pp (Qwen-Pydantic, partial) → +6.1pp (CodeLlama-Pydantic, partial). TV-Fisher: 0/4 cells produce a usable adapter.
- needed: completion of `IN-042` + `IN-043` lifts Pydantic-side numbers from partial to backed.
- if_refuted: would require a fifth (model, library) cell showing CL-004/CL-009 not reproducing.

---

## Claim × Experiment Matrix

| Claim | EXP-005 | EXP-006 | EXP-008 | EXP-009 | EXP-014–016 | Eval_01c | Status |
|---|---|---|---|---|---|---|---|
| CL-004 | — | — | ✔ | ✔ | ✔ | — | backed |
| CL-005 | — | ✔ (neg) | ✔ (neg) | ✔ (neg) | — | — | backed-negative |
| CL-007 | — | — | ✔ | ✔ | — | — | backed |
| CL-008 | — | — | ✔ | — | — | ✔ | backed-with-nuance |
| CL-009 | ✔ | ✔ | ✔ | ✔ | ⏳ partial | — | backed V-A |
