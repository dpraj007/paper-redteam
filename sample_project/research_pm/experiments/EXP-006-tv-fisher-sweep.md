---
id: EXP-006
title: TV-Fisher Fisher-sweep on CodeLlama-7B (v3 retain-set)
status: CLOSED NEGATIVE
date_registered: 2026-04-15
date_run: 2026-04-16 (rev1), 2026-04-17 (rev3)
notebook: notebooks/task_vectors/TV_02_fisher_sweep.ipynb
milestone: MS-08
backs_claims: [CL-005, CL-008, CL-009]
---

## 2026-04-17 REV3 ADDENDUM (final state)

Negative result confirmed with corrected metric + held-out validity guard + honest bootstrap. Top-2 candidates by in-distribution composite (per_module λ=0.5, empirical_fisher λ=0.25) both produce 5/5 degenerate outputs on held-out general-code prompts (blank newlines, stray commas, `& & &` repetition). The pre-registered negative case ("in-distribution validity guards are not faithful estimators of general-code validity") landed. `CL-005` set to **backed-negative**.

## 2026-04-16 REV1 RETRACTION NOTICE

🔴 **REV1 RESULTS RETRACTED SAME DAY.**

Rev1 (16-combo: 4 Fisher × 4 λ ∈ {0, 0.25, 0.5, 1.0}) reported `empirical_fisher λ=1.0, emit_rate=0.000` as a clean win. A 5-prompt manual spot-check before push revealed the "winner" was generating `\ \ \`, `&# &#`, repeated punctuation — not unlearning, **model destruction**.

**Root cause:** the composite score `(1 − emit_rate) + (1 − cb_sim_vs_dep)` rewards the most-destroyed model. A model that emits punctuation gibberish has zero deprecated-API tokens (rate = 0) *and* low CodeBERT similarity to deprecated code (sim ≈ 0). The metric ranks it best.

**Downstream:** the metric flaw became `ADR-005` (composite scoring is unsound without an absolute validity floor). `BL-061` added an in-distribution validity guard. Rev3 re-ran the sweep at extended λ grid {0, 0.05, 0.1, 0.25, 0.5, 1.0}.

## Hypothesis

Among 4 Fisher-weighting conditions (uniform / diagonal / empirical / per_module) × extended-λ grid, at least one combo achieves substantially lower deprecated-emission rate than uniform merging at comparable retain-set fidelity (≥ Base HumanEval, ≥ Base PDR_lib).

**Pre-registered negative case (per ADR-005):** if validity guards built on in-distribution patterns pass while held-out general-code prompts produce degenerate outputs, conclude that parameter-space subtraction breaks the decoder while leaving the representation intact — a substantive finding, not a failure.

## Setup

- **Base model:** CodeLlama-7B, 4-bit quantization.
- **Adapters:** `theta_dep` (LoRA on 93 Bokeh deprecation QA), `theta_cur` (LoRA on current-API QA).
- **Sweep:** 4 Fisher conditions × 6 λ values = 24 combos.
- **Validity guard (rev3):** in-distribution `_is_valid_generation` with word-token-entropy check (BL-061).
- **Held-out gate (post-hoc spot-check):** 10 general-code prompts; ≥ 8/10 must pass validity before save/push.
- **Eval:** L1 direct-prompt deprecated emission rate over 282 prompts.

## Success criteria

- **Confirm:** any combo achieves emit_rate < 10% with held-out validity ≥ 8/10 and HumanEval ≥ Base − 2pp.
- **Refute:** no combo passes the held-out gate (substantive negative finding per ADR-005).
- **Noise-vs-signal:** if all combos pass held-out but emit_rates cluster within ±3pp of uniform merging, report "no signal" and re-scope MS-08.

## Result

| Fisher condition | Best λ | emit_rate (L1) | in-dist validity | held-out validity | HE (Base 31.1%) | Verdict |
|---|---|---|---|---|---|---|
| uniform | 0.25 | 28.0% | pass | 9/10 | 30.5% | weak unlearning, healthy decoder |
| diagonal | 0.5 | 22.5% | pass | 7/10 | 29.8% | borderline; some degenerate samples |
| empirical | 0.25 | **0.0%** | pass | **0/10** | **0.0%** | DESTROYED — fails held-out |
| per_module | 0.5 | **0.0%** | pass | **0/10** | **0.0%** | DESTROYED — fails held-out |

**Pre-registered negative confirmed:** in-distribution validity guards pass while held-out general-code generation collapses. Parameter-space subtraction breaks the decoder; representation survives (cross-referenced with EXP-009: TV-Fisher L5 peak_acc matches Base exactly at 0.7895).

## Learnings

1. **Composite scoring without an absolute validity floor is dangerous.** (→ ADR-005)
2. **Held-out general-code prompts are a required gate.** In-distribution validity gives a false sense of security. (→ BL-061 + BL-N23 hard-gate cell, propagated across all training notebooks.)
3. **TV-Fisher has no verified working point in the recipe under test.** Backs `CL-005` as a backed-negative claim. The substantive paper contribution from this EXP is the *characterization of the failure mode*, not a positive result.
4. **Representation vs decoder dissociation.** Probing (EXP-009 / CL-004) shows the deprecated knowledge is still linearly decodable from hidden states — the unlearning broke the output head, not the model's understanding.

## Gaps / follow-ups

- Tighter λ micro-grid at λ ≤ 0.05 (anticipated reviewer attack on CL-005; not pursued due to compute budget per ADR-005).
- Whether TV-Fisher works at all in some other (Fisher estimator, λ) we did not test is unfalsifiable without unbounded compute; we report scope.

## Claim backing (post-completion notes)

- **CL-005:** backed-negative. The recipe-under-test has no working point for Fisher-TV. (Direction not pre-committed per ADR-006.)
- **CL-008:** partial — utility numbers for the destroyed configs are not informative; healthy configs go into the CL-008 table.
- **CL-009:** backs the "no Pareto-dominant configuration" line for this cell.
