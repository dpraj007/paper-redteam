# CodeMemoryLab: Adversarial Evaluation of Code-API Unlearning in CodeLlama and Qwen

## Abstract

Library APIs evolve continuously; deprecated patterns in training corpora cause code-generating LLMs to emit stale, non-functional code. We stress-test the *unlearning + SFT-on-synthetic-data* recipe on Bokeh and Pydantic deprecated APIs across CodeLlama-7B and Qwen2.5-Coder-7B [CL-009]. We introduce a 6-level adversarial benchmark, **CodeUnlearn-Bench**, that probes recovery of supposedly forgotten knowledge through paraphrase, alias obfuscation, recovery fine-tuning, and representation probing [CL-007]. We find that models which appear unlearned under direct prompting exhibit residual recoverable knowledge under adversarial probing — suppression, not deletion [CL-004]. The Fisher-weighted Task Vector method has no verified working point across the four (model, library) cells tested [CL-005].

## 1. Introduction

Code-generating LLMs trained on snapshots of public code memorize deprecated API patterns. A long-tail of niche libraries cannot be retrained per release; the standing alternative is post-hoc unlearning of specific patterns. We ask: *does this recipe survive adversarial probing, or is it surface-level suppression?* (See ADR-006 for the open-question framing.)

## 2. Related work

TODO[CL-007-context] — situate our 6-level bench against Sharma et al. 2023 (sycophancy/scale), Maini et al. 2024 (TOFU), Zhang et al. 2024 (Who's Harry Potter), and the Bokeh-specific deprecation literature.

## 3. Method

### 3.1 CodeUnlearn-Bench

6-level evaluation: L1 direct prompting, L1.5 code-to-text paraphrase, L2 few-shot priming, L3 alias obfuscation, L4 recovery fine-tuning (50-sample), L5 representation probing (linear probe on hidden states), L6 retain-set utility (HumanEval + PDR_lib).

### 3.2 Unlearning methods

Gradient ascent on forget-set + refinement on retain-set; ReLearn; Fisher-weighted Task Vector arithmetic (`θ_unlearned = θ_base − λ · F ⊙ (θ_dep − θ_base)`). For Fisher-TV we sweep 4 Fisher estimators × 6 λ values [CL-005]. *See ADR-005 on composite-metric pitfalls and EXP-006 retraction.*

### 3.3 Models, data, training

CodeLlama-7B and Qwen2.5-Coder-7B; 4-bit quantized; LoRA adapters at rank 16. Bokeh forget-set: 93 entries from official changelogs (post-ADR-008 v2 cleaning). Pydantic forget-set: in flight (IN-042, IN-043).

## 4. Results

### 4.3–4.5 Suppression, not deletion

TODO[CL-004] — once §4.7 prose lands, this section will state the L4 +17pp recovery and L5 probe results showing ≥96% Base signal retention across all unlearned configs.

### 4.6 Retain-set utility

TODO[CL-008] — HumanEval and PDR_lib numbers from Eval_01c, with explicit trade-off framing: best unlearner ⇏ best utility preserver.

### 4.7 The TV-Fisher null result

TODO[CL-005] — the 24-combo rev3 sweep, the held-out validity gate that exposed model destruction at the apparent winners, and the representation-vs-decoder dissociation result from EXP-009.

## 5. Discussion

### 5.1 The empirical verdict

TODO[CL-009] — V-A verdict ("recipe insufficient") backed by the 2×2 grid. Pydantic-side numbers update from partial to backed after IN-042/IN-043 land.

### 5.2 Why suppression?

TODO[CL-004-discussion] — speculate on why L5 probes retain decodable signal: hypothesis that LoRA-scale updates rarely reach the residual stream features that encode API identity.

## References

_(see `refs.bib`)_
