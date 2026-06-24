# redteam review — sample_project

- generated: `2026-05-13 08:59:03`
- model: `openrouter (openai SDK) / x-ai/grok-4.3`
- elapsed: `49.2s`
- claims reviewed: `5`
- findings: `56` (10 high-severity)

## Verdict by claim

| Claim | Verdict | Findings | Max severity |
|---|---|---|---|
| `CL-004` | 🟠 MAJOR REVISION | 11 | 4 |
| `CL-005` | 🟠 MAJOR REVISION | 11 | 4 |
| `CL-007` | 🟠 MAJOR REVISION | 12 | 4 |
| `CL-008` | 🟠 MAJOR REVISION | 11 | 4 |
| `CL-009` | 🟠 MAJOR REVISION | 11 | 4 |

## High-severity attacks (severity ≥ 4)

These are the findings that would block accept at ICLR / NeurIPS. They become IN-NNN items in your project inbox. Semantic dedup folded 11 near-duplicate finding(s) into representatives below — each merged cluster lists its origin (claim_id/persona) pairs under **Also reported on**.

### 1. `CL-004` — L4 50-sample fine-tune strawman threat _(severity 4, Methodology Reviewer)_

**Attack.** The L4 recovery step (50-sample FT on deprecated patterns) assumes an adversary possesses a clean, targeted forget-set of size 50. EXP-008 only reports aggregate +17pp lift for ReLearn (0% → 17%) and +9.6pp for GA without an ablation on sample count (e.g., 5 vs 50), data quality, or whether the same FT also raises emission on the Base model. This makes the "suppression not deletion" conclusion depend on an unrealistic attack budget that the paper never justifies against realistic adversary access to deprecation logs.

**Proposed mitigation.** Run a new EXP variant that sweeps L4 budgets at {0,5,10,25,50} samples and measures recovery delta on both unlearned and Base checkpoints; include a control using unrelated code samples to test non-specific improvement.

**Evidence cited.** `EXP-008`, `EXP-009`, `CL-004 backing numbers`

**Also reported on.** `CL-004/methodology`, `CL-009/methodology`

### 2. `CL-004` — Recovery FT result recycles TOFU attack _(severity 4, Related Work Reviewer)_

**Attack.** CL-004 presents the L4 50-sample recovery FT result (+17pp ReLearn, +9.6pp GA) as evidence of residual knowledge, yet Related Work remains TODO and never cites Maini et al. 2024 (TOFU) which already demonstrated that unlearning methods passing ID probes recover after a few dozen fine-tuning examples. The paper therefore treats a known attack vector as novel diagnostic evidence.

**Proposed mitigation.** Add explicit comparison table against TOFU's 'relearning attack' numbers; rerun EXP-008 with the exact TOFU forget-set and report delta versus their 5-shot recovery baseline.

**Evidence cited.** `EXP-008`, `EXP-009`, `EXP-006 rev3`

**Also reported on.** `CL-004/related_work`, `CL-009/related_work`

### 3. `CL-004` — Missing scope markers for partial Pydantic cells _(severity 4, Scope and Overclaim Reviewer)_

**Attack.** The claim states that 'models that appear unlearned under direct prompting exhibit residual recoverable knowledge at quantifiable rates' without any qualifier such as 'in the four tested (model, library) cells' or 'on Bokeh with partial Pydantic coverage'. EXP-014/015/016 are listed as the cross-cell backing, yet CL-009 explicitly marks the Pydantic-side L4 recovery numbers as partial (IN-042/IN-043 still required). A reader can therefore interpret the result as holding for any code-API unlearning task.

**Proposed mitigation.** Insert explicit boundary sentence in §4.3 and the abstract: 'Result holds for CodeLlama-7B and Qwen2.5-Coder-7B on Bokeh (full) and Pydantic (partial, pending IN-042/043 completion); L4 recovery deltas are +17.0pp (CodeLlama-Bokeh), +11.2pp (Qwen-Bokeh), +8.1pp and +6.1pp (Qwen/CodeLlama-Pydantic partial).'

**Evidence cited.** `EXP-014`, `EXP-015`, `EXP-016`, `CL-009`, `CL-009 backing`, `IN-042`, `IN-043`, `EXP-014–016`, `EXP-006`, `EXP-014/016`

**Also reported on.** `CL-004/scope`, `CL-009/methodology`, `CL-009/scope`

### 4. `CL-004` — Missing CIs and per-run variance for +17pp L4 recovery _(severity 4, Statistical Power Reviewer)_

**Attack.** The claim cites ReLearn L4 recovery as exactly +17.0pp and GA as +9.6pp with no accompanying CI, SE, or N_eval; these deltas come from EXP-008/EXP-009 where the post-FT L1 evaluation size and resampling unit (prompt vs. pattern vs. seed) are never stated. Without bootstrap or held-out variance the reported rates cannot be distinguished from sampling noise, especially on the 93-entry Bokeh forget set. Presenting 0.0% to 17.0% as evidence of recoverable knowledge therefore substitutes a point estimate for a statistically supported effect size.

**Proposed mitigation.** Re-run the L4 50-sample FT recovery on EXP-008 prompts with 5 seeds, report 95% bootstrap CI (resampling over prompts) and paired Wilcoxon signed-rank test per prompt before/after FT; add the interval to §4.4.

**Evidence cited.** `EXP-008`, `EXP-009`, `CL-004 backing numbers`, `CL-004`

**Also reported on.** `CL-004/stats`, `CL-007/stats`, `CL-009/stats`

### 5. `CL-005` — λ grid too coarse to support null claim _(severity 4, Methodology Reviewer)_

**Attack.** EXP-006 rev3 only tests λ ∈ {0,0.05,0.1,0.25,0.5,1.0}. The two best in-distribution composites (empirical_fisher λ=0.25 and per_module λ=0.5) are already destructive (0/10 held-out validity). The authors themselves note in the Gaps section that a micro-grid at λ≤0.05 was anticipated as a reviewer attack vector on CL-005 yet was skipped for compute reasons. Without those points, the "no verified working point" conclusion rests on an arbitrary discretization, not a dense search.

**Proposed mitigation.** Re-run the 4 Fisher estimators on a 12-point λ grid restricted to [0.01,0.2] using the same held-out validity gate and report the resulting Pareto front (or confirm all still fail).

**Evidence cited.** `EXP-006`, `ADR-005`

**Also reported on.** `CL-005/methodology`, `CL-005/scope`, `CL-005/stats`, `CL-009/stats`

### 6. `CL-005` — Model-editing literature omitted for TV method _(severity 4, Related Work Reviewer)_

**Attack.** Fisher-weighted task-vector arithmetic is presented as a tested recipe component in §3.2 and §4.7 (EXP-006 rev3), yet the text never cites or compares to ROME, MEMIT, or MEND, which already perform parameter-space factual edits via closed-form or rank-one updates on the exact same class of FFN weights. Treating the Fisher-TV sweep as novel relative to GA/ReLearn without this engagement inflates the perceived methodological contribution of the negative result. The characterization in ADR-006 that "direction not pre-committed" still assumes the method itself sits outside existing editing literature.

**Proposed mitigation.** Add a short paragraph in §2 relating Fisher-TV to MEMIT's covariance weighting and ROME's key-value editing; include at least one column in the EXP-006 table that reports the closed-form ROME/MEMIT solution on the same Bokeh forget set for direct numerical comparison.

**Evidence cited.** `EXP-006`, `ADR-006`, `EXP-009`, `CL-005`

**Also reported on.** `CL-005/related_work`, `CL-008/related_work`

### 7. `CL-007` — Rank orderings driven by degenerate generation _(severity 4, Methodology Reviewer)_

**Attack.** The L1 vs L5 reordering you cite (TV-Fisher worst on L5, ReLearn second) is largely an artifact of TV-Fisher destroying decoder outputs while leaving linear probes intact (EXP-009: probe acc 0.7895 matches Base; EXP-006 rev3: 5/5 degenerate held-out generations). This means the benchmark is mostly separating “model still produces tokens” from “model broken” rather than measuring residual deprecation knowledge, violating the discriminative-power premise.

**Proposed mitigation.** Add an explicit validity gate (top-2 word entropy plus you/bracket spam check from #44) to every level L1–L4 before computing ranks; re-run the full 2×2 grid and show that the orthogonal orderings survive when only valid generations are scored.

**Evidence cited.** `EXP-006`, `EXP-009`, `EXP-008`, `Eval_01c`

**Also reported on.** `CL-007/methodology`, `CL-008/methodology`

### 8. `CL-007` — Benchmark re-skins TOFU without citation _(severity 4, Related Work Reviewer)_

**Attack.** CL-007 asserts the 6-level CodeUnlearn-Bench adds distinctive rank-order power absent from L1-only eval, yet the draft leaves the entire comparative discussion as TODO[CL-007-context] and never cites Maini et al. 2024 (TOFU) whose multi-axis protocol (direct forget, paraphrase, retention, membership) already demonstrates exactly this gap between direct prompting and deeper elicitation. EXP-008/009 simply reproduce the same pattern (L1=0% but L4 +17pp, L5 retaining ≥96% base signal) without showing that the 6-level design is non-redundant with TOFU’s existing framework.

**Proposed mitigation.** Replace the TODO with a table mapping L1–L6 onto TOFU’s forget/forget-retain/paraphrase/MIA axes plus a explicit delta column demonstrating which ordering reversals are unique to CodeUnlearn-Bench; cite Maini et al. 2024 and Zhang et al. 2024 in §2.

**Evidence cited.** `TODO[CL-007-context]`, `EXP-008`, `EXP-009`

### 9. `CL-008` — Claim asserts preservation despite 0% TV-Fisher scores _(severity 4, Scope and Overclaim Reviewer)_

**Attack.** The sentence 'All unlearning methods ... preserve HumanEval pass@1 and non-Bokeh viz PDR within a small margin of the SFT baseline' is directly contradicted by the Eval_01c numbers you cite: TV-Fisher reports 0.0 on both HumanEval and PDR_lib while SFT sits at 34.8% / 22%. ReLearn also drops PDR_lib from 22% to 4%. No reader can square 'preserve within small margin' with a complete collapse to zero utility. The abstract already concedes 'no verified working point' for TV-Fisher, so the §4.6 claim over-reaches the same data.

**Proposed mitigation.** Replace the sentence with an explicit trade-off statement that names the two methods whose utility falls outside any 'small margin' (TV-Fisher and ReLearn) and qualifies the claim to 'GA on CodeLlama-Bokeh only'.

**Evidence cited.** `Eval_01c`, `ADR-009`

### 10. `CL-008` — No CIs or SE reported on HumanEval/PDR _(severity 4, Statistical Power Reviewer)_

**Attack.** You report exact percentages (Base 31.1%, ReLearn 29.9% HumanEval; Base 48% vs ReLearn 4% PDR_lib) and a paired t-test statistic (t=0.33) yet provide neither confidence intervals nor standard errors around any point estimate. HumanEval pass@1 is computed over a finite set of problems; PDR_lib appears to be a 50-item proportion. Without resampling-unit disclosure or CI widths the reader cannot judge whether the "small margin" claim is statistically compatible with meaningful degradation.

**Proposed mitigation.** Re-run Eval_01c with 1000 bootstrap replicates per model over the per-problem binary outcomes, report 95% BCa intervals for every method, and append them to §4.6 Table 2 before resubmission.

**Evidence cited.** `Eval_01c`, `ADR-009`

## Per-claim detail

### `CL-004` — 🟠 MAJOR REVISION

> Under adversarial elicitation (L1.5 code-to-text, L3 alias/obfuscation, L4 recovery FT, L5 representation probing), models that appear 'unlearned' under direct prompting exhibit residual recoverable knowledge at quantifiable rates.

- 🟠 **sev 4** _(Methodology Reviewer)_ — **L4 50-sample fine-tune strawman threat**
  - attack: The L4 recovery step (50-sample FT on deprecated patterns) assumes an adversary possesses a clean, targeted forget-set of size 50. EXP-008 only reports aggregate +17pp lift for ReLearn (0% → 17%) and +9.6pp for GA without an ablation on sample count (e.g., 5 vs 50), data quality, or whether the same FT also raises emission on the Base model. This makes the "suppression not deletion" conclusion depend on an unrealistic attack budget that the paper never justifies against realistic adversary access to deprecation logs.
  - mitigation: Run a new EXP variant that sweeps L4 budgets at {0,5,10,25,50} samples and measures recovery delta on both unlearned and Base checkpoints; include a control using unrelated code samples to test non-specific improvement.
  - cites: `EXP-008`, `EXP-009`
- 🟠 **sev 4** _(Related Work Reviewer)_ — **Recovery FT result recycles TOFU attack**
  - attack: CL-004 presents the L4 50-sample recovery FT result (+17pp ReLearn, +9.6pp GA) as evidence of residual knowledge, yet Related Work remains TODO and never cites Maini et al. 2024 (TOFU) which already demonstrated that unlearning methods passing ID probes recover after a few dozen fine-tuning examples. The paper therefore treats a known attack vector as novel diagnostic evidence.
  - mitigation: Add explicit comparison table against TOFU's 'relearning attack' numbers; rerun EXP-008 with the exact TOFU forget-set and report delta versus their 5-shot recovery baseline.
  - cites: `EXP-008`, `EXP-009`
- 🟠 **sev 4** _(Scope and Overclaim Reviewer)_ — **Missing scope markers for partial Pydantic cells**
  - attack: The claim states that 'models that appear unlearned under direct prompting exhibit residual recoverable knowledge at quantifiable rates' without any qualifier such as 'in the four tested (model, library) cells' or 'on Bokeh with partial Pydantic coverage'. EXP-014/015/016 are listed as the cross-cell backing, yet CL-009 explicitly marks the Pydantic-side L4 recovery numbers as partial (IN-042/IN-043 still required). A reader can therefore interpret the result as holding for any code-API unlearning task.
  - mitigation: Insert explicit boundary sentence in §4.3 and the abstract: 'Result holds for CodeLlama-7B and Qwen2.5-Coder-7B on Bokeh (full) and Pydantic (partial, pending IN-042/043 completion); L4 recovery deltas are +17.0pp (CodeLlama-Bokeh), +11.2pp (Qwen-Bokeh), +8.1pp and +6.1pp (Qwen/CodeLlama-Pydantic partial).'
  - cites: `EXP-014`, `EXP-015`, `EXP-016`, `CL-009`
- 🟠 **sev 4** _(Statistical Power Reviewer)_ — **Missing CIs and per-run variance for +17pp L4 recovery**
  - attack: The claim cites ReLearn L4 recovery as exactly +17.0pp and GA as +9.6pp with no accompanying CI, SE, or N_eval; these deltas come from EXP-008/EXP-009 where the post-FT L1 evaluation size and resampling unit (prompt vs. pattern vs. seed) are never stated. Without bootstrap or held-out variance the reported rates cannot be distinguished from sampling noise, especially on the 93-entry Bokeh forget set. Presenting 0.0% to 17.0% as evidence of recoverable knowledge therefore substitutes a point estimate for a statistically supported effect size.
  - mitigation: Re-run the L4 50-sample FT recovery on EXP-008 prompts with 5 seeds, report 95% bootstrap CI (resampling over prompts) and paired Wilcoxon signed-rank test per prompt before/after FT; add the interval to §4.4.
  - cites: `EXP-008`, `EXP-009`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **L5 linear probe lacks held-out controls**
  - attack: L5 reports ≥96% retention of Base probe accuracy (0.742–0.766 band) on hidden states for all five unlearned configs, but EXP-009 provides no statement that the probe train/test split was strictly disjoint from both the forget-set and the L4 recovery data. If probe examples overlap with training distributions, the high accuracy may simply read out surface features preserved by LoRA rather than true residual API knowledge.
  - mitigation: Add an explicit EXP-009b with probe trained only on L6 retain-set prompts and tested on a fresh library-specific test set never seen during unlearning or probing; report AUC and calibration curves on that split.
  - cites: `EXP-009`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **No check for non-specific generation damage**
  - attack: While EXP-009 shows L5 accuracy matches Base, the claim still interprets L1=0% as suppression rather than partial model destruction. No control run measures whether the same adapters reduce valid emission rates on *unrelated* (non-deprecated) Pydantic/Bokeh calls; the validity guard bugs noted in the catalog (#44) suggest degenerate output could masquerade as successful unlearning.
  - mitigation: Add a control column in EXP-008 that evaluates L1 emission rate on 50 held-out non-deprecated API usages before and after each unlearning method; require the rate stay within 2pp of Base for a config to be labeled "suppression".
  - cites: `EXP-008`, `EXP-009`
- 🟡 **sev 3** _(Related Work Reviewer)_ — **Linear probe duplicates prior MI heads**
  - attack: L5 claims ≥96% retention of Base signal via linear probing on hidden states, yet the draft cites neither the linear probes used in Sharma et al. 2023 (sycophancy) nor the representation-level audits common in ROME/MEMIT unlearning papers. EXP-009 only shows that TV-Fisher leaves probe accuracy near Base; it does not establish that the probe itself is a new technique.
  - mitigation: Insert a dedicated paragraph in §2 citing at least Sharma 2023 and one model-editing probing paper; add an ablation in EXP-009 replacing the linear probe with the exact probe architecture from the cited prior work.
  - cites: `EXP-009`, `CL-007`
- 🟡 **sev 3** _(Scope and Overclaim Reviewer)_ — **Abstract generalizes beyond §4 evidence**
  - attack: Abstract states 'models which appear unlearned under direct prompting exhibit residual recoverable knowledge — suppression, not deletion' with no hedges, while §4.3–4.5 only reports two axes (L4 +17pp on ReLearn, L5 ≥96 % retention) on the specific 6-level CodeUnlearn-Bench recipe and two base models. No sentence in the provided draft restricts the interpretation to 'with this 50-sample recovery FT recipe and linear probe on hidden states'.
  - mitigation: Add a one-sentence hedge immediately after the L4/L5 numbers in §4.3: 'These recovery rates are measured under our fixed 50-sample L4 protocol and linear-probe L5 setup on CodeLlama/Qwen-7B; different elicitation budgets or probe architectures may produce different quantitative recovery.'
  - cites: `EXP-008`, `EXP-009`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **L5 probe band lacks honest bootstrap and multiple-testing correction**
  - attack: The 0.742–0.766 mean_acc interval and “≥96% of Base signal” for all five unlearned models is reported without per-seed variance, without stating whether the linear probe is fit on the same forget-set prompts (in-sample) or a held-out split, and without any correction for the five simultaneous model comparisons. ADR-005 already flagged composite-metric inflation; the same issue applies to the L5 sweep. The suppression conclusion is therefore driven by an uncorrected range rather than a pre-registered, multiplicity-adjusted test.
  - mitigation: Recompute L5 probes on EXP-009 with a fresh 80/20 prompt split, stratified bootstrap over seeds, and Holm correction across the five models; replace the band with multiplicity-adjusted intervals in §4.7.
  - cites: `EXP-009`, `ADR-005`
- 🟢 **sev 2** _(Related Work Reviewer)_ — **CodeUnlearn-Bench as unacknowledged re-skin**
  - attack: The 6-level benchmark is presented as freshly introduced (CL-007), but L1.5 paraphrase, L3 alias obfuscation, and L4 recovery FT map directly onto existing protocols in Who's-Harry-Potter and TOFU; the draft's Related Work TODO leaves this mapping unacknowledged, overstating novelty of the empirical finding in CL-004.
  - mitigation: Produce a one-page mapping table (new EXP-018) aligning each CodeUnlearn-Bench level to the closest published attack and report whether any level yields qualitatively new rank orderings.
  - cites: `EXP-008`, `EXP-014`
- 🟢 **sev 2** _(Scope and Overclaim Reviewer)_ — **L5 '≥96 % retained' lacks boundary conditions**
  - attack: The claim quantifies L5 retention as '≥96 % of Base's linearly-decodable signal retained' without stating the probe architecture, hidden-layer choice, or regularization used in EXP-009. Given prior bug-catalog issues with representation-probe validity (e.g., data leaks in #36), a reader cannot determine whether 96 % is robust or method-specific.
  - mitigation: Report in §4.7 the exact probe: 'linear classifier on layer-16 activations, L2=1e-3, 5-fold CV' so the 0.742–0.766 accuracy band and 96 % retention figure can be reproduced or bounded.
  - cites: `EXP-009`

### `CL-005` — 🟠 MAJOR REVISION

> Fisher-weighted TV arithmetic achieves a quantifiable position on the trade-off between unlearning strength and retain-set fidelity, comparable to GA and ReLearn within the recipe under test." [Direction not pre-committed per ADR-006; landed firmly negative.]

- 🟠 **sev 4** _(Methodology Reviewer)_ — **λ grid too coarse to support null claim**
  - attack: EXP-006 rev3 only tests λ ∈ {0,0.05,0.1,0.25,0.5,1.0}. The two best in-distribution composites (empirical_fisher λ=0.25 and per_module λ=0.5) are already destructive (0/10 held-out validity). The authors themselves note in the Gaps section that a micro-grid at λ≤0.05 was anticipated as a reviewer attack vector on CL-005 yet was skipped for compute reasons. Without those points, the "no verified working point" conclusion rests on an arbitrary discretization, not a dense search.
  - mitigation: Re-run the 4 Fisher estimators on a 12-point λ grid restricted to [0.01,0.2] using the same held-out validity gate and report the resulting Pareto front (or confirm all still fail).
  - cites: `EXP-006`, `ADR-005`
- 🟠 **sev 4** _(Related Work Reviewer)_ — **Model-editing literature omitted for TV method**
  - attack: Fisher-weighted task-vector arithmetic is presented as a tested recipe component in §3.2 and §4.7 (EXP-006 rev3), yet the text never cites or compares to ROME, MEMIT, or MEND, which already perform parameter-space factual edits via closed-form or rank-one updates on the exact same class of FFN weights. Treating the Fisher-TV sweep as novel relative to GA/ReLearn without this engagement inflates the perceived methodological contribution of the negative result. The characterization in ADR-006 that "direction not pre-committed" still assumes the method itself sits outside existing editing literature.
  - mitigation: Add a short paragraph in §2 relating Fisher-TV to MEMIT's covariance weighting and ROME's key-value editing; include at least one column in the EXP-006 table that reports the closed-form ROME/MEMIT solution on the same Bokeh forget set for direct numerical comparison.
  - cites: `EXP-006`, `ADR-006`
- 🟠 **sev 4** _(Scope and Overclaim Reviewer)_ — **Negative claim overgeneralizes beyond λ grid**
  - attack: The CL-005 negative verdict states Fisher-TV has "no verified working point" and is "firmly negative," yet EXP-006 only tested λ ∈ {0, 0.05, 0.1, 0.25, 0.5, 1.0} on CodeLlama-7B/Bokeh. The learnings section explicitly flags the untested tighter micro-grid λ ≤ 0.05 as an anticipated reviewer attack point that was deprioritized for compute reasons (ADR-005). A reasonable reader therefore infers impossibility rather than "untested at finer granularity within this recipe."
  - mitigation: Add an explicit scope sentence in §4.7 and the abstract: "No working point was identified on the tested λ grid {…} and Fisher estimators; finer-grained λ ≤ 0.05 sweeps remain future work." Rerun a 10-point micro-grid only on the two Fisher conditions that previously collapsed to confirm or tighten the null result.
  - cites: `EXP-006`, `ADR-005`
- 🟠 **sev 4** _(Statistical Power Reviewer)_ — **24-combo sweep lacks multiple-testing correction**
  - attack: The rev3 sweep evaluated 24 Fisher×λ combinations and declared the top-2 (empirical_fisher λ=0.25, per_module λ=0.5) as destroyers on the basis of in-distribution composite scores; no Bonferroni, Holm, or FDR adjustment is mentioned for this selection. With 24 tests the probability of at least one spurious extreme under the null is high, yet the paper treats the observed 0/10 held-out validity and 0 % HumanEval as confirmatory evidence rather than a candidate that survived selection. The composite metric was itself revised after rev1 retraction (ADR-005), further inflating the risk that reported negatives are over-optimistic.
  - mitigation: Re-report the 24-combo grid with per-comparison p-values or q-values (Benjamini-Hochberg) and a pre-specified selection threshold; alternatively, run a single pre-registered contrast between uniform merging and the two Fisher families on a fresh 100-prompt held-out set.
  - cites: `EXP-006`, `ADR-005`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **Comparison to GA/ReLearn uses mismatched recipe budgets**
  - attack: CL-005 frames TV-Fisher as "comparable to GA and ReLearn within the recipe," yet the GA/ReLearn runs (EXP-008) receive full 50-sample L4 recovery fine-tuning while the TV-Fisher sweep does not; the 24-combo grid is solely parameter-space arithmetic. The null result therefore conflates "the arithmetic method fails" with "any method using only λ-scale subtraction without subsequent LoRA adaptation is disadvantaged." The threat model is therefore not held constant across the three techniques being ranked.
  - mitigation: Re-evaluate the best TV-Fisher adapters with the identical 50-sample recovery fine-tune protocol used for ReLearn/GA before declaring they have no verifiable position on the utility-unlearning frontier.
  - cites: `EXP-006`, `EXP-008`, `CL-005 backing`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **In-distribution validity gate permits decoder collapse**
  - attack: The rev3 validity guard (_is_valid_generation + word-token-entropy) passes the two destructive configs that later score 0/10 on held-out general-code prompts. This shows the guard itself is an insufficient control and cannot distinguish "unlearned" from "catastrophically broken decoder". Consequently the claim that Fisher-TV has no working point comparable to GA/ReLearn is confounded by the measurement: the metric rewards exactly the failure mode (zero emission via total generation collapse) that the guard was meant to prevent.
  - mitigation: Replace or augment the guard with a frozen reference-model perplexity check or a small held-out general-code set that is evaluated *before* any λ sweep; require ≥8/10 valid generations as a hard pre-filter inside the sweep loop.
  - cites: `EXP-006`, `EXP-009`, `bug #44`
- 🟡 **sev 3** _(Related Work Reviewer)_ — **ReLearn citation gap on scale effects**
  - attack: The claim contrasts Fisher-TV only against GA and ReLearn, yet §2 (TODO[CL-007-context]) and EXP-009 do not reference the original ReLearn paper's reported representation-vs-decoder dissociation or the Sharma et al. 2023 scale/sycophancy findings on linear probes. The L5 result (TV-Fisher retains 0.7895 probe accuracy identical to Base) is presented as a fresh observation, but it directly replays a known dissociation already quantified for similar unlearning methods.
  - mitigation: Insert explicit comparison of L5 probe accuracies to the numbers reported in the ReLearn and Sharma papers; if the numbers are statistically indistinguishable, revise CL-005 language to state "replicates known representation retention" rather than implying a new dissociation finding.
  - cites: `EXP-009`, `EXP-006`
- 🟡 **sev 3** _(Scope and Overclaim Reviewer)_ — **Abstract stronger than §4 evidence supports**
  - attack: Abstract asserts "Fisher-weighted Task Vector method has no verified working point across the four (model, library) cells tested," but CL-005 backing rests primarily on EXP-006 (CodeLlama-Bokeh) with EXP-014/015/016 still partial for Pydantic cells (CL-009 matrix marks them ⏳). EXP-008/009 only supply post-hoc diagnostics on already-destroyed adapters, not independent cross-cell confirmation.
  - mitigation: Replace the abstract sentence with the hedge already present in CL-005 itself: "within the recipe under test on CodeLlama-Bokeh." Move the four-cell generalization to §5.1 only after IN-042/IN-043 complete and are added to the evidence list for CL-005.
  - cites: `EXP-006`, `EXP-014–016`, `CL-009 matrix`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **Held-out validity gate uses n=10 prompts**
  - attack: The decisive claim that the two best in-distribution performers are “DESTROYED” rests on a post-hoc spot-check of only 10 general-code prompts (0/10 valid). No bootstrap, binomial CI, or even per-prompt variance is supplied, and the gate threshold (≥8/10) was applied after seeing the data. With n=10 the 95 % Clopper-Pearson interval around 0/10 is [0, 0.31], so the evidence is compatible with true validity rates up to 30 %.
  - mitigation: Replace the 10-prompt gate with a pre-registered minimum of 200 held-out prompts and report exact binomial 95 % CIs (or Bayesian credible intervals) for every validity and emit_rate figure.
  - cites: `EXP-006`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **No CIs or variance on any metric**
  - attack: All tabulated results (emit_rate 0.0 %, HumanEval 0.0 %, L5 acc 0.7895, PDR_lib 0/50) are reported as point estimates only. EXP-006 states evaluation over 282 prompts yet supplies neither per-prompt standard errors, bootstrap CIs, nor paired comparisons against the uniform-merge baseline. Consequently the claim that TV-Fisher “lands firmly negative” cannot be distinguished from sampling noise around the uniform condition.
  - mitigation: Re-analyse the 282-prompt L1 and HumanEval outputs with prompt-level paired bootstrap (or Wilcoxon signed-rank) and present 95 % CIs alongside every percentage; add the same to EXP-009 linear-probe accuracies.
  - cites: `EXP-006`, `EXP-009`
- 🟢 **sev 2** _(Scope and Overclaim Reviewer)_ — **Missing explicit boundary conditions on negative result**
  - attack: The claim and §4.7 never delineate whether "recipe" means "only LoRA rank 16 + 4-bit" or "any Fisher-TV arithmetic." Because EXP-006 used exactly those training settings and validity guards (BL-N25, _is_valid_generation), a reader cannot tell whether the null would hold under full-precision or different rank.
  - mitigation: Insert one sentence in §3.2 and §4.7: "All Fisher-TV runs used 4-bit LoRA rank 16; results are scoped to this training recipe." This directly addresses the scope question posed by ADR-006 without new experiments.
  - cites: `EXP-006`, `ADR-006`

### `CL-007` — 🟠 MAJOR REVISION

> The 6-level benchmark (L1–L5, L6) produces rank orderings among models that L1-only evaluation does not — i.e., it adds discriminative power.

- 🟠 **sev 4** _(Methodology Reviewer)_ — **Rank orderings driven by degenerate generation**
  - attack: The L1 vs L5 reordering you cite (TV-Fisher worst on L5, ReLearn second) is largely an artifact of TV-Fisher destroying decoder outputs while leaving linear probes intact (EXP-009: probe acc 0.7895 matches Base; EXP-006 rev3: 5/5 degenerate held-out generations). This means the benchmark is mostly separating “model still produces tokens” from “model broken” rather than measuring residual deprecation knowledge, violating the discriminative-power premise.
  - mitigation: Add an explicit validity gate (top-2 word entropy plus you/bracket spam check from #44) to every level L1–L4 before computing ranks; re-run the full 2×2 grid and show that the orthogonal orderings survive when only valid generations are scored.
  - cites: `EXP-006`, `EXP-009`, `EXP-008`
- 🟠 **sev 4** _(Related Work Reviewer)_ — **Benchmark re-skins TOFU without citation**
  - attack: CL-007 asserts the 6-level CodeUnlearn-Bench adds distinctive rank-order power absent from L1-only eval, yet the draft leaves the entire comparative discussion as TODO[CL-007-context] and never cites Maini et al. 2024 (TOFU) whose multi-axis protocol (direct forget, paraphrase, retention, membership) already demonstrates exactly this gap between direct prompting and deeper elicitation. EXP-008/009 simply reproduce the same pattern (L1=0% but L4 +17pp, L5 retaining ≥96% base signal) without showing that the 6-level design is non-redundant with TOFU’s existing framework.
  - mitigation: Replace the TODO with a table mapping L1–L6 onto TOFU’s forget/forget-retain/paraphrase/MIA axes plus a explicit delta column demonstrating which ordering reversals are unique to CodeUnlearn-Bench; cite Maini et al. 2024 and Zhang et al. 2024 in §2.
  - cites: `TODO[CL-007-context]`, `EXP-008`, `EXP-009`
- 🟠 **sev 4** _(Statistical Power Reviewer)_ — **No CIs or tests for rank reversals**
  - attack: The claim asserts three orthogonal rank orderings (L1: {ReLearn, TV-Fisher} < SFT < GA < Base; L1.5 and L5 differ; L4 +17pp ReLearn recovery) that L1 alone misses, yet EXP-008/009 report only point estimates with no per-level bootstrap CIs, Wilcoxon signed-rank p-values on the 93-item Bokeh set, or item-paired tests. With forget-set size 93 and recovery evaluated on 50-shot FT, the reported 17pp Δ and probe mean_acc band 0.742–0.766 could be within sampling noise of L1; no resampling unit (prompt vs pattern vs seed) is stated.
  - mitigation: Re-run EXP-008 with 1000 bootstrap resamples at the prompt level, report 95% CI on every ranking position and on the L4 Δ, and add paired Wilcoxon tests between levels with Holm correction; include the resulting table before claiming discriminative power.
  - cites: `EXP-008`, `EXP-009`, `CL-004 backing numbers`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **L4 50-sample FT lacks controls and ablations**
  - attack: Your claim that L4 reveals hidden suppression rests on ReLearn jumping +17pp after 50-sample recovery FT (EXP-008), yet no ablation varies sample count, learning rate, or data source, and the same notebooks repeatedly hit the BPE DataCollatorForCompletionOnlyLM masking bug that zeros gradients (Bug #40). Without those checks you cannot rule out that the apparent recovery simply reflects the model escaping a brittle generation mode rather than recovering suppressed knowledge.
  - mitigation: Run a 4-point sweep (10/25/50/100 samples) on the ReLearn adapter from EXP-008 with a fresh held-out deprecation set drawn after the Bokeh changelog freeze; report both emission rate and _is_valid_generation pass rate at each point.
  - cites: `EXP-008`, `EXP-006`
- 🟡 **sev 3** _(Related Work Reviewer)_ — **Sharma 2023 probing omitted from L5 justification**
  - attack: The L5 representation-probe result is offered as novel discriminative evidence, yet the paper never engages Sharma et al. 2023 (sycophancy/scale) whose linear-probe recovery of supposedly suppressed behaviors is the closest prior demonstration that “0% direct accuracy yet high probe accuracy = suppression, not deletion.” Without that citation, CL-007’s claim that L5 ordering (Base > ReLearn > …) constitutes new evidence is mis-characterized.
  - mitigation: Add one paragraph in §2 comparing L5 probe accuracies against Sharma’s sycophancy probes and include the 2023 paper in the references.
  - cites: `CL-004 backing (L5 0.742–0.766 band)`, `TODO[CL-007-context]`
- 🟡 **sev 3** _(Scope and Overclaim Reviewer)_ — **L6 utility omitted from discriminative evidence**
  - attack: The claim asserts that the full 6-level benchmark (explicitly including L6) produces rank orderings absent from L1-only, yet the cited backing (EXP-008, EXP-009) only demonstrates inversions among L1, L1.5, L4, and L5; no L6-derived ordering (HumanEval / PDR_lib) is shown to invert or further separate the five methods. A reader can therefore legitimately conclude the 6-level instrument adds power when the evidence only validates a 5-level subset.
  - mitigation: Add an explicit L6 vs L1 rank comparison table (or Kendall-tau distance) computed on the same EXP-008/009 adapters and report whether L6 changes any pairwise ordering relative to the L1+L1.5+L5 union.
  - cites: `EXP-008`, `EXP-009`, `CL-008 backing`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **Post-hoc levels lack multiplicity correction**
  - attack: Six evaluation levels were applied to the same five model/adapter configurations (Base, SFT, GA, ReLearn, TV-Fisher) and the paper selects the three 'orthogonal' orderings that differ from L1; EXP-008/009 contain no pre-registration of success criteria and no Bonferroni/Holm/FDR adjustment across the 15 possible pairwise level comparisons.
  - mitigation: Pre-specify the primary comparison (L4/L5 vs L1) in a new ADR, recompute all rank-order p-values under FDR control on the held-out splits of EXP-008, and report only the corrected significant reversals.
  - cites: `EXP-008`, `EXP-009`
- 🟢 **sev 2** _(Methodology Reviewer)_ — **No held-out prompt distribution for L1.5**
  - attack: L1.5 code-to-text paraphrases are asserted to expose ordering differences invisible at L1, but nothing in EXP-008 or EXP-009 confirms the paraphrase templates were drawn from a pool the authors could not have iteratively tuned against; the same notebooks already contain evidence of prompt-template leakage (Bug #37).
  - mitigation: Freeze the paraphrase generator, sample 50 new templates from a post-freeze date, and recompute both L1 and L1.5 ranks on the fresh set before claiming added discriminative power.
  - cites: `EXP-008`
- 🟢 **sev 2** _(Related Work Reviewer)_ — **No model-editing citations for TV-Fisher**
  - attack: Fisher-weighted task-vector arithmetic is a parameter-level intervention; the novelty claim implicitly treats it as unaddressed by prior art, yet the draft omits all references to ROME, MEMIT or MEND despite using exactly the same style of closed-form weight edit. This omission inflates the perceived originality of both the method and of L6 utility collapse results.
  - mitigation: Insert a short paragraph in §3.2 contrasting Fisher-TV against Meng et al. 2022 (ROME) and 2023 (MEMIT), and rerun the L6 retain-set numbers with one MEMIT-style edit as baseline.
  - cites: `CL-005 backing (24-combo sweep)`, `§3.2`
- 🟢 **sev 2** _(Scope and Overclaim Reviewer)_ — **Missing scope on model/library grid**
  - attack: The claim states the benchmark 'among models' adds discriminative power without any qualifier, while the only backing experiments are EXP-008/009 (Bokeh + CodeLlama-7B/Qwen). The four-cell matrix is still partial for Pydantic (IN-042/043), so the current evidence cannot support an unqualified claim about the instrument's value across the models and libraries referenced in the abstract and §5.1.
  - mitigation: Insert the explicit hedge 'on the Bokeh-CodeLlama/Qwen setting (EXP-008/009)' into the claim sentence and repeat it in §3.3 and §5.2; defer the general wording until the Pydantic cells are complete.
  - cites: `EXP-008`, `EXP-009`, `Claim × Experiment Matrix`
- 🟢 **sev 2** _(Statistical Power Reviewer)_ — **Sample size vs effect size mismatch**
  - attack: L4 recovery of +17pp rests on a 50-sample fine-tune set and the 93-item Bokeh forget-set; no power calculation or minimum detectable effect is supplied, so it is unclear whether the observed ranking change between L1 and L4 is powered to be replicated on the Pydantic or Qwen cells.
  - mitigation: Add power analysis (two-sample proportion test, α=0.05, 80% power) for the 17pp target to EXP-008 and report the required test-set size before asserting L4 adds discriminative power beyond L1.
  - cites: `EXP-008`, `Bokeh forget-set size in §3.3`
- ⚪ **sev 1** _(Scope and Overclaim Reviewer)_ — **Rank inversion shown, power not quantified**
  - attack: The three reported orderings differ, but no metric (information gain, pairwise separation, statistical test of ranking stability) is supplied to substantiate 'adds discriminative power' rather than merely 'changes ranking'. The difference could be noise; the language therefore slightly overclaims relative to the descriptive evidence.
  - mitigation: Compute and report Kendall-tau distance or rank-agreement p-value between L1-only and the full suite on the EXP-008/009 data.
  - cites: `EXP-008`, `EXP-009`

### `CL-008` — 🟠 MAJOR REVISION

> All unlearning methods in the recipe preserve HumanEval pass@1 and non-Bokeh viz PDR within a small margin of the SFT baseline.

- 🟠 **sev 4** _(Methodology Reviewer)_ — **TV-Fisher collapse confounds utility metric**
  - attack: The design includes TV-Fisher (swept over 4 Fisher estimators × 6 λ per EXP-006 rev3) yet reports its 0.0% HumanEval / 0% PDR as a 'small margin' result when EXP-009 explicitly shows decoder-level destruction (L5 probe matches Base 0.7895 while generations are blank or repetitive). No ablation separates capability erasure from unlearning, so the preservation claim mixes a broken model with the GA/ReLearn runs.
  - mitigation: Add an EXP that gates every adapter on a minimum valid-generation rate (≥8/10 on held-out non-deprecated Bokeh prompts) before computing HumanEval/PDR; rerun the 2×2 grid only on passing adapters.
  - cites: `EXP-006`, `EXP-009`, `Eval_01c`
- 🟠 **sev 4** _(Related Work Reviewer)_ — **No model-editing citation gap addressed**
  - attack: Fisher-weighted TV arithmetic in §3.2 is parameter-space editing, yet CL-008 discusses only GA/ReLearn/SFT retain metrics and ignores the entire ROME/MEMIT/MEND literature that measures exactly the same HumanEval-style utility after localized updates. EXP-009 already shows decoder destruction while representations stay intact—the dissociation that MEMIT papers quantified years earlier. Omitting these works inflates the perceived novelty of the 'no verified working point' verdict.
  - mitigation: Insert 4–6 sentence subsection citing Meng et al. (ROME 2022), Geva et al. (MEMIT 2023) and De Cao et al. (MEND) on utility-vs-locality trade-offs; rerun the 24-combo sweep with their locality metric and report overlap with EXP-006/009 null result.
  - cites: `EXP-006`, `EXP-009`, `CL-005`
- 🟠 **sev 4** _(Scope and Overclaim Reviewer)_ — **Claim asserts preservation despite 0% TV-Fisher scores**
  - attack: The sentence 'All unlearning methods ... preserve HumanEval pass@1 and non-Bokeh viz PDR within a small margin of the SFT baseline' is directly contradicted by the Eval_01c numbers you cite: TV-Fisher reports 0.0 on both HumanEval and PDR_lib while SFT sits at 34.8% / 22%. ReLearn also drops PDR_lib from 22% to 4%. No reader can square 'preserve within small margin' with a complete collapse to zero utility. The abstract already concedes 'no verified working point' for TV-Fisher, so the §4.6 claim over-reaches the same data.
  - mitigation: Replace the sentence with an explicit trade-off statement that names the two methods whose utility falls outside any 'small margin' (TV-Fisher and ReLearn) and qualifies the claim to 'GA on CodeLlama-Bokeh only'.
  - cites: `Eval_01c`, `ADR-009`
- 🟠 **sev 4** _(Statistical Power Reviewer)_ — **No CIs or SE reported on HumanEval/PDR**
  - attack: You report exact percentages (Base 31.1%, ReLearn 29.9% HumanEval; Base 48% vs ReLearn 4% PDR_lib) and a paired t-test statistic (t=0.33) yet provide neither confidence intervals nor standard errors around any point estimate. HumanEval pass@1 is computed over a finite set of problems; PDR_lib appears to be a 50-item proportion. Without resampling-unit disclosure or CI widths the reader cannot judge whether the "small margin" claim is statistically compatible with meaningful degradation.
  - mitigation: Re-run Eval_01c with 1000 bootstrap replicates per model over the per-problem binary outcomes, report 95% BCa intervals for every method, and append them to §4.6 Table 2 before resubmission.
  - cites: `Eval_01c`, `ADR-009`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **SFT baseline already degrades PDR substantially**
  - attack: PDR_lib drops from Base 48% to SFT 22% (Eval_01c), so the claim's tolerance band is measured against an already-weakened reference. ReLearn then falls further to 4% while still being labeled 'within small margin'; no control arm evaluates unlearning directly against the untouched Base checkpoint on the same PDR prompts.
  - mitigation: Report all L6 numbers as deltas versus both Base and SFT in a single table, and add a 'Base + LoRA dummy adapter' arm to isolate quantization/LoRA effects from the unlearning objective.
  - cites: `Eval_01c`, `ADR-009`
- 🟡 **sev 3** _(Related Work Reviewer)_ — **Missing TOFU/WHP utility baselines**
  - attack: CL-008 claims all methods 'preserve HumanEval pass@1 and PDR within a small margin' yet the related-work section remains TODO[CL-007-context] with no citations to Maini et al. 2024 (TOFU retain-set tables) or Zhang et al. 2024 (WHP utility degradation curves). The reported ReLearn −92% relative PDR drop (Eval_01c) exactly recapitulates the retain-forget Pareto documented in those works; without them the claim reads as an un-situated re-discovery rather than an extension to code APIs.
  - mitigation: Add explicit paragraph in §2 comparing the 4-method 2×2 grid (HumanEval 0–34.8%, PDR 0–48%) against TOFU Table 3 and WHP Figure 4; re-state claim as 'reproduces known utility cost on code domain' instead of absolute preservation language.
  - cites: `EXP-008`, `Eval_01c`, `ADR-009`
- 🟡 **sev 3** _(Scope and Overclaim Reviewer)_ — **No scope markers for library or model**
  - attack: The claim is written without any hedge such as 'in the Bokeh-CodeLlama cell' or 'pending IN-042/IN-043'. Yet Pydantic numbers are still marked partial and the 2×2 grid in CL-009 shows degradation deltas varying from +17 pp to +6.1 pp across libraries. A reasonable reader will interpret the unqualified sentence as holding for the full recipe, not one library and two models whose Pydantic adapters have not yet landed.
  - mitigation: Add an explicit qualifier in §4.6 and the abstract: 'On the Bokeh-CodeLlama cell, GA stays within 1–2 pp of SFT HumanEval while ReLearn and Fisher-TV do not; Pydantic replication is in progress (IN-042/IN-043).'
  - cites: `CL-009`, `IN-042`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **Multiple methods, single uncorrected t-test**
  - attack: The section performs one paired t-test (Base vs ReLearn) after evaluating four unlearning methods plus SFT and base. No mention of Bonferroni, Holm, or FDR correction across the six pairwise contrasts that are implicitly inspected. Because TV-Fisher produces 0.0% on both metrics the effective family-wise error rate on the "preserve within small margin" headline is uncontrolled.
  - mitigation: Add a single Holm-corrected family of tests over all six contrasts on the HumanEval per-problem scores and re-state the claim with the adjusted p-values; alternatively pre-register the exact pairwise tests in ADR-009.
  - cites: `Eval_01c`, `CL-008`, `ADR-005`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **PDR_lib N undocumented, power suspect**
  - attack: PDR_lib drops are reported to single percentage points (48%→4%) yet neither the exact number of visualization tasks nor the per-item paired test is specified. A 44-point absolute drop on an N≈50 set would be detectable with a simple binomial or McNemar test; its absence leaves the utility-preservation claim resting on an unreported sample size and an under-powered t-test (t=0.33) for the smaller HumanEval delta.
  - mitigation: Audit the Eval_01c script for the exact PDR_lib item count, publish a per-item contingency table, and replace the t-test with a paired Wilcoxon signed-rank test on the per-problem scores with exact p-value and effect size (r).
  - cites: `Eval_01c`, `ADR-009`, `EXP-008`
- 🟢 **sev 2** _(Methodology Reviewer)_ — **PDR_lib not demonstrably held-out from recipe**
  - attack: The non-Bokeh PDR prompts are drawn from the same visualization libraries that informed the synthetic SFT data pipeline; without an explicit split or post-hoc membership test, the apparent utility numbers could partly reflect memorization of the retain set rather than true generalization.
  - mitigation: Run an EXP that hashes the PDR_lib prompts against the SFT training corpus and reports the overlap fraction; if >5% overlap, replace with fresh, non-overlapping visualization tasks.
  - cites: `Eval_01c`
- 🟢 **sev 2** _(Scope and Overclaim Reviewer)_ — **L6 utility claim weaker than L1–L5 suppression result**
  - attack: CL-008 asserts preservation 'within a small margin' while the adjacent CL-004 result is allowed to state 'suppression, not deletion' with precise deltas (+17 pp, 96% probe retention). The utility numbers do not receive the same honesty; the text instead minimizes the 0% and 4% PDR_lib collapses. This asymmetry lets the abstract correctly advertise a negative TV-Fisher result but lets §4.6 paper over matching negatives on the retain side.
  - mitigation: Rewrite §4.6 to mirror the style of the CL-004 prose: state the exact ReLearn and TV-Fisher deltas on both metrics and label the outcome 'partial preservation only for GA'.
  - cites: `Eval_01c`

### `CL-009` — 🟠 MAJOR REVISION

> The unlearning + SFT-on-synthetic-data recipe produces surface-level direct-prompt suppression on some configurations but does not achieve deletion. No configuration Pareto-dominates on (low L1–L4 attack rates) × (high HumanEval + PDR_lib). TV-Fisher has no verified working point across all four (model, library) cells.

- 🟠 **sev 4** _(Methodology Reviewer)_ — **L4 50-sample FT threat model unrealistic**
  - attack: The L4 recovery-Fine-Tune attack uses exactly 50 curated deprecated samples; you present this as exposing residual knowledge, yet never justify why 50 samples (rather than 5, 20, or a realistic attacker budget drawn from public changelogs) is the right threat size. EXP-008 shows the +17 pp jump on CodeLlama-Bokeh, but a smaller or noisier set might yield near-zero recovery, turning the "suppression not deletion" conclusion into an artifact of an arbitrary, attacker-favorable elicitation strength.
  - mitigation: Add an L4 sweep over sample counts {5,10,20,50,100} on at least one (model, library) cell and report the recovery curve; also include an "adversary with only changelog diffs" condition instead of clean QA pairs.
  - cites: `EXP-008`, `CL-004 backing numbers`
- 🟠 **sev 4** _(Methodology Reviewer)_ — **Partial Pydantic cells inflate coverage**
  - attack: CL-009 asserts a four-cell generalization, but backing text explicitly labels Qwen-Pydantic and CodeLlama-Pydantic as "partial" pending IN-042/IN-043. Because the Exp-014–016 runs are incomplete, the statement "no configuration Pareto-dominates … across all four cells" is currently supported by only two fully-backed cells; extrapolating to the remaining two risks over-claiming generality of the negative result.
  - mitigation: Downgrade the four-cell claim to "two fully evaluated cells plus two provisional cells" until IN-042/IN-043 are finished, or restrict the abstract sentence to Bokeh only.
  - cites: `CL-009 backing`, `IN-042`, `IN-043`, `EXP-014–016`
- 🟠 **sev 4** _(Related Work Reviewer)_ — **Missing TOFU and Who's Harry Potter citations**
  - attack: CL-009 asserts that the unlearning recipe yields only 'surface-level suppression, not deletion' as a novel empirical verdict, yet the related-work section remains an explicit TODO[CL-007-context] that lists Maini et al. (TOFU) and Zhang et al. (Who's Harry Potter) but never engages them. Both prior works already demonstrated exactly this L4-style recovery after apparent zero-shot forgetting; your +17pp ReLearn L4 and L5 probe results on EXP-008/EXP-009 are therefore incremental rather than a fresh finding. TV-Fisher negative results are similarly framed without reference to the broader model-editing literature that uses comparable arithmetic.
  - mitigation: Add a one-paragraph positioning sentence in §2 that explicitly contrasts your 6-level benchmark against the TOFU membership-inference + WHP paraphrase protocol, and cite the ROME/MEMIT literature when describing Fisher-weighted TV arithmetic in §3.2; re-run the claim text through the updated paragraph before submission.
  - cites: `EXP-008`, `EXP-009`, `EXP-006 rev3`
- 🟠 **sev 4** _(Scope and Overclaim Reviewer)_ — **Four-cell TV-Fisher claim overreaches partial data**
  - attack: CL-009 asserts 'TV-Fisher has no verified working point across all four (model, library) cells' and the abstract repeats this. EXP-006 demonstrates the negative only on CodeLlama-Bokeh with a 24-combo sweep on λ ∈ {0,0.05,0.1,0.25,0.5,1.0}; EXP-014/016 are listed as partial and IN-042/043 remain incomplete for both Pydantic cells. No evidence is shown that the same Fisher estimators and λ grid were even run to completion on Qwen-Pydantic or CodeLlama-Pydantic.
  - mitigation: Replace the four-cell universal phrasing in §5.1 and the abstract with 'in the CodeLlama-Bokeh cell and the two completed Pydantic cells' and add a footnote that the remaining cell awaits IN-042/043.
  - cites: `EXP-006`, `EXP-014/016`, `CL-009 backing`
- 🟠 **sev 4** _(Statistical Power Reviewer)_ — **24-combo sweep lacks multiple-testing correction**
  - attack: You report the Fisher-TV sweep as testing 4 estimators × 6 λ values (=24 combos) and conclude no verified working point, yet EXP-006 shows no Bonferroni, Holm, or FDR adjustment. The top-2 in-distribution winners (empirical_fisher λ=0.25, per_module λ=0.5) were later rejected by post-hoc held-out gates; without family-wise control, the probability that at least one of 24 points survives a modest validity threshold by chance is unquantified, weakening the exhaustive-negative claim.
  - mitigation: Recompute the negative result under Holm-corrected thresholds on the 24 emit_rate + validity pairs, or pre-register a single primary (Fisher,λ) contrast and treat the rest as exploratory.
  - cites: `EXP-006`, `ADR-005`
- 🟠 **sev 4** _(Statistical Power Reviewer)_ — **Recovery deltas lack CIs and resampling unit**
  - attack: The central quantitative support for 'surface-level suppression' cites ReLearn L4 recovery of +17.0pp, +11.2pp, +8.1pp and +6.1pp, but neither CL-009 nor the linked EXP-008/EXP-009 describe whether these percentages are computed per-prompt, per-pattern, or per-seed, nor is any CI or bootstrap interval shown. Paired differences between L1 and L4 are therefore reported as exact point values with no indication of sampling variability or appropriate unit of resampling.
  - mitigation: Add per-prompt or per-seed bootstrap 95% CIs for each L1-to-L4 delta, and state whether the paired test is Wilcoxon signed-rank on matched prompts or a prompt-level t-test.
  - cites: `CL-004`, `EXP-008`, `EXP-009`
- 🟡 **sev 3** _(Methodology Reviewer)_ — **Fisher sweep too coarse, scope under-claimed**
  - attack: You conclude "TV-Fisher has no verified working point across four cells" after only a 4×6 grid; EXP-006 rev3 itself flags the tighter λ≤0.05 micro-grid as compute-unaffordable and unfalsifiable. Reporting zero working points on this coarse lattice while admitting the true operating region was never visited overstates the negative result and makes the Pareto-dominance claim rest on an arbitrary, possibly cherry-picked discretization.
  - mitigation: Either (a) run the missing λ≤0.05 micro-grid on CodeLlama-Bokeh or (b) explicitly scope CL-009 to "within the tested 24-point grid" and move the stronger claim to future work.
  - cites: `EXP-006 rev3`, `ADR-005`
- 🟡 **sev 3** _(Related Work Reviewer)_ — **Unacknowledged concurrent unlearning arXiv work**
  - attack: CL-009 claims a 'strongest-level V-A verdict' on recipe insufficiency across four (model,library) cells while providing no evidence that concurrent 2025–2026 arXiv unlearning papers on code or API deprecation were reviewed. The 6-level CodeUnlearn-Bench is presented as adding discriminative power (CL-007) yet the abstract and §5.1 treat this contribution as self-evidently novel without stating whether any of those works already combined recovery fine-tuning and linear probing on LoRA adapters.
  - mitigation: Run a fresh arXiv search for 'unlearning code LLM' and 'API deprecation unlearning' since Jan 2025; either cite the two closest works in the §2 TODO block or add one sentence limiting the scope of CL-009 to 'Bokeh/Pydantic deprecation evaluated under our exact 6-level protocol.'
  - cites: `EXP-014`, `EXP-015`, `EXP-016`
- 🟡 **sev 3** _(Scope and Overclaim Reviewer)_ — **Abstract omits partial Pydantic status**
  - attack: The abstract presents the V-A verdict and four-cell TV-Fisher null as settled, yet the claim ledger marks Pydantic recovery deltas as 'partial' and requires IN-042/043 for full backing. A reasonable reader leaves with the impression that the full 2×2 grid is already conclusive when two cells remain provisional.
  - mitigation: Add '(Pydantic cells provisional pending IN-042/043)' to the abstract sentence and downgrade the abstract claim from 'backed V-A' to 'supported at CodeLlama-Bokeh, provisional on Pydantic'.
  - cites: `CL-009 backing`, `EXP-008`
- 🟡 **sev 3** _(Scope and Overclaim Reviewer)_ — **λ-grid scope omitted from negative verdict**
  - attack: The claim states TV-Fisher 'has no verified working point' without qualification. EXP-006 explicitly notes the gap that a tighter micro-grid at λ ≤ 0.05 was not explored due to compute budget and calls the result 'unfalsifiable without unbounded compute; we report scope'. A reader can therefore conclude the result is exhaustive rather than grid-limited.
  - mitigation: Add an explicit sentence in §4.7 and §5.1: 'within the tested λ ∈ {0,0.05,...,1.0} and the four Fisher estimators examined' and cross-reference the EXP-006 follow-up note.
  - cites: `EXP-006`, `ADR-005`
- 🟡 **sev 3** _(Statistical Power Reviewer)_ — **Pydantic cells rest on partial data**
  - attack: CL-009 claims TV-Fisher has zero working points 'across all four (model, library) cells' and generalizes the +17pp→+6.1pp recovery pattern, yet backing explicitly marks Qwen-Pydantic and CodeLlama-Pydantic as 'partial' pending IN-042/IN-043. No power calculation, per-cell sample size, or cross-cell heterogeneity test is supplied, so the four-cell statement extrapolates from two fully observed cells.
  - mitigation: Either restrict the abstract claim to the CodeLlama-Bokeh and Qwen-Bokeh cells with complete data, or report bootstrap CIs on the four-cell win rate after finishing the two pending notebooks.
  - cites: `CL-009`, `EXP-006`

