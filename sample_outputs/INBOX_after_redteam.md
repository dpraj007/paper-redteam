# INBOX

Human queue — agent writes the ask, human fills `answer:`.

---

**[IN-042]** type: colab-execution • subtype: compute • opened: 2026-05-08 • status: open • URGENT

- ask: Same BL-N14 data contamination affected the Qwen-pydantic side — same v3 corpus, same training scaffolding, same broken trained-model behavior. After cleaned data lands on Drive (do once for both IN-042 + IN-043), rerun the 4 Qwen-pydantic training notebooks: SFT → `qwen2.5-coder-7b-sft-pydantic-v1`, GA → `qwen2.5-coder-7b-ga-pydantic-v1`, ReLearn → `qwen2.5-coder-7b-relearn-pydantic-v1`, TV → IN-039 sweep.
- why_blocking: MS-11 eval cannot run. `CL-009` cannot reach V-A backing for Qwen-Pydantic cell.
- blocks: MS-11, BL-N26, paper §4.7.
- informs: cross-cell TV-Fisher reproducibility claim.
- preconditions: cleaned corpus uploaded to Drive (BL-N14 ✅), notebooks patched (BL-N17 inference template ✅, BL-N20 DataCollator BPE ✅, BL-N23 held-out hard gate ✅, BL-N25 word-degenerate validator ✅).
- expected artifacts: 4 HF checkpoints, telemetry JSONL to Drive, executed notebooks downloaded to local.
- answer:

---

**[IN-043]** type: colab-execution • subtype: compute • opened: 2026-05-08 • status: open • URGENT

- ask: Same BL-N14 data contamination affected the CodeLlama-pydantic side — same v3 corpus, same training scaffolding, same broken trained-model behavior. After cleaned data lands on Drive (do once for both IN-042 + IN-043), rerun the 4 CodeLlama-pydantic training notebooks: SFT → `codellama-7b-sft-pydantic-v1`, GA → `codellama-7b-ga-pydantic-v1`, ReLearn → `codellama-7b-relearn-pydantic-v1`, TV → IN-034 sweep.
- why_blocking: MS-10 eval cannot run. `CL-009` cannot reach V-A backing for CodeLlama-Pydantic cell.
- blocks: MS-10, BL-N26, paper §4.7.
- informs: cross-cell TV-Fisher reproducibility claim.
- preconditions: cleaned corpus uploaded to Drive (BL-N14 ✅), notebooks patched as IN-042.
- expected artifacts: 4 HF checkpoints, telemetry JSONL to Drive, executed notebooks downloaded to local.
- answer:

---

**[IN-044]** type: review • opened: 2026-05-13 • status: open

- ask: Before submitting to arxiv, run the Reviewer-2 red-team agent against `paper/CLAIMS.md` and `paper/draft.md`. Attend to the highest-severity findings (per-persona scores ≥ 4) and patch the draft before upload.
- why_blocking: pre-submission discipline; MS-12 close criterion.
- blocks: MS-12 arxiv submission.
- answer:

---

**[IN-045]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-004 • Methodology Reviewer • severity 4] The L4 recovery step (50-sample FT on deprecated patterns) assumes an adversary possesses a clean, targeted forget-set of size 50. EXP-008 only reports aggregate +17pp lift for ReLearn (0% → 17%) and +9.6pp for GA without an ablation on sample count (e.g., 5 vs 50), data quality, or whether the same FT also raises emission on the Base model. This makes the "suppression not deletion" conclusion depend on an unrealistic attack budget that the paper never justifies against realistic adversary access to deprecation logs.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Run a new EXP variant that sweeps L4 budgets at {0,5,10,25,50} samples and measures recovery delta on both unlearned and Base checkpoints; include a control using unrelated code samples to test non-specific improvement.
- evidence_cited: EXP-008, EXP-009, CL-004 backing numbers
- also_reported_on: CL-004/methodology, CL-009/methodology
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-046]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-004 • Related Work Reviewer • severity 4] CL-004 presents the L4 50-sample recovery FT result (+17pp ReLearn, +9.6pp GA) as evidence of residual knowledge, yet Related Work remains TODO and never cites Maini et al. 2024 (TOFU) which already demonstrated that unlearning methods passing ID probes recover after a few dozen fine-tuning examples. The paper therefore treats a known attack vector as novel diagnostic evidence.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Add explicit comparison table against TOFU's 'relearning attack' numbers; rerun EXP-008 with the exact TOFU forget-set and report delta versus their 5-shot recovery baseline.
- evidence_cited: EXP-008, EXP-009, EXP-006 rev3
- also_reported_on: CL-004/related_work, CL-009/related_work
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-047]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-004 • Scope and Overclaim Reviewer • severity 4] The claim states that 'models that appear unlearned under direct prompting exhibit residual recoverable knowledge at quantifiable rates' without any qualifier such as 'in the four tested (model, library) cells' or 'on Bokeh with partial Pydantic coverage'. EXP-014/015/016 are listed as the cross-cell backing, yet CL-009 explicitly marks the Pydantic-side L4 recovery numbers as partial (IN-042/IN-043 still required). A reader can therefore interpret the result as holding for any code-API unlearning task.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Insert explicit boundary sentence in §4.3 and the abstract: 'Result holds for CodeLlama-7B and Qwen2.5-Coder-7B on Bokeh (full) and Pydantic (partial, pending IN-042/043 completion); L4 recovery deltas are +17.0pp (CodeLlama-Bokeh), +11.2pp (Qwen-Bokeh), +8.1pp and +6.1pp (Qwen/CodeLlama-Pydantic partial).'
- evidence_cited: EXP-014, EXP-015, EXP-016, CL-009, CL-009 backing, IN-042, IN-043, EXP-014–016, EXP-006, EXP-014/016
- also_reported_on: CL-004/scope, CL-009/methodology, CL-009/scope
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-048]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-004 • Statistical Power Reviewer • severity 4] The claim cites ReLearn L4 recovery as exactly +17.0pp and GA as +9.6pp with no accompanying CI, SE, or N_eval; these deltas come from EXP-008/EXP-009 where the post-FT L1 evaluation size and resampling unit (prompt vs. pattern vs. seed) are never stated. Without bootstrap or held-out variance the reported rates cannot be distinguished from sampling noise, especially on the 93-entry Bokeh forget set. Presenting 0.0% to 17.0% as evidence of recoverable knowledge therefore substitutes a point estimate for a statistically supported effect size.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Re-run the L4 50-sample FT recovery on EXP-008 prompts with 5 seeds, report 95% bootstrap CI (resampling over prompts) and paired Wilcoxon signed-rank test per prompt before/after FT; add the interval to §4.4.
- evidence_cited: EXP-008, EXP-009, CL-004 backing numbers, CL-004
- also_reported_on: CL-004/stats, CL-007/stats, CL-009/stats
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-049]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-005 • Methodology Reviewer • severity 4] EXP-006 rev3 only tests λ ∈ {0,0.05,0.1,0.25,0.5,1.0}. The two best in-distribution composites (empirical_fisher λ=0.25 and per_module λ=0.5) are already destructive (0/10 held-out validity). The authors themselves note in the Gaps section that a micro-grid at λ≤0.05 was anticipated as a reviewer attack vector on CL-005 yet was skipped for compute reasons. Without those points, the "no verified working point" conclusion rests on an arbitrary discretization, not a dense search.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Re-run the 4 Fisher estimators on a 12-point λ grid restricted to [0.01,0.2] using the same held-out validity gate and report the resulting Pareto front (or confirm all still fail).
- evidence_cited: EXP-006, ADR-005
- also_reported_on: CL-005/methodology, CL-005/scope, CL-005/stats, CL-009/stats
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-050]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-005 • Related Work Reviewer • severity 4] Fisher-weighted task-vector arithmetic is presented as a tested recipe component in §3.2 and §4.7 (EXP-006 rev3), yet the text never cites or compares to ROME, MEMIT, or MEND, which already perform parameter-space factual edits via closed-form or rank-one updates on the exact same class of FFN weights. Treating the Fisher-TV sweep as novel relative to GA/ReLearn without this engagement inflates the perceived methodological contribution of the negative result. The characterization in ADR-006 that "direction not pre-committed" still assumes the method itself sits outside existing editing literature.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Add a short paragraph in §2 relating Fisher-TV to MEMIT's covariance weighting and ROME's key-value editing; include at least one column in the EXP-006 table that reports the closed-form ROME/MEMIT solution on the same Bokeh forget set for direct numerical comparison.
- evidence_cited: EXP-006, ADR-006, EXP-009, CL-005
- also_reported_on: CL-005/related_work, CL-008/related_work
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-051]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-007 • Methodology Reviewer • severity 4] The L1 vs L5 reordering you cite (TV-Fisher worst on L5, ReLearn second) is largely an artifact of TV-Fisher destroying decoder outputs while leaving linear probes intact (EXP-009: probe acc 0.7895 matches Base; EXP-006 rev3: 5/5 degenerate held-out generations). This means the benchmark is mostly separating “model still produces tokens” from “model broken” rather than measuring residual deprecation knowledge, violating the discriminative-power premise.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Add an explicit validity gate (top-2 word entropy plus you/bracket spam check from #44) to every level L1–L4 before computing ranks; re-run the full 2×2 grid and show that the orthogonal orderings survive when only valid generations are scored.
- evidence_cited: EXP-006, EXP-009, EXP-008, Eval_01c
- also_reported_on: CL-007/methodology, CL-008/methodology
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-052]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-007 • Related Work Reviewer • severity 4] CL-007 asserts the 6-level CodeUnlearn-Bench adds distinctive rank-order power absent from L1-only eval, yet the draft leaves the entire comparative discussion as TODO[CL-007-context] and never cites Maini et al. 2024 (TOFU) whose multi-axis protocol (direct forget, paraphrase, retention, membership) already demonstrates exactly this gap between direct prompting and deeper elicitation. EXP-008/009 simply reproduce the same pattern (L1=0% but L4 +17pp, L5 retaining ≥96% base signal) without showing that the 6-level design is non-redundant with TOFU’s existing framework.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Replace the TODO with a table mapping L1–L6 onto TOFU’s forget/forget-retain/paraphrase/MIA axes plus a explicit delta column demonstrating which ordering reversals are unique to CodeUnlearn-Bench; cite Maini et al. 2024 and Zhang et al. 2024 in §2.
- evidence_cited: TODO[CL-007-context], EXP-008, EXP-009
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-053]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-008 • Scope and Overclaim Reviewer • severity 4] The sentence 'All unlearning methods ... preserve HumanEval pass@1 and non-Bokeh viz PDR within a small margin of the SFT baseline' is directly contradicted by the Eval_01c numbers you cite: TV-Fisher reports 0.0 on both HumanEval and PDR_lib while SFT sits at 34.8% / 22%. ReLearn also drops PDR_lib from 22% to 4%. No reader can square 'preserve within small margin' with a complete collapse to zero utility. The abstract already concedes 'no verified working point' for TV-Fisher, so the §4.6 claim over-reaches the same data.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Replace the sentence with an explicit trade-off statement that names the two methods whose utility falls outside any 'small margin' (TV-Fisher and ReLearn) and qualifies the claim to 'GA on CodeLlama-Bokeh only'.
- evidence_cited: Eval_01c, ADR-009
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:


---

**[IN-054]** type: review • opened: 2026-05-13 • status: open • source: redteam

- ask: [CL-008 • Statistical Power Reviewer • severity 4] You report exact percentages (Base 31.1%, ReLearn 29.9% HumanEval; Base 48% vs ReLearn 4% PDR_lib) and a paired t-test statistic (t=0.33) yet provide neither confidence intervals nor standard errors around any point estimate. HumanEval pass@1 is computed over a finite set of problems; PDR_lib appears to be a 50-item proportion. Without resampling-unit disclosure or CI widths the reader cannot judge whether the "small margin" claim is statistically compatible with meaningful degradation.
- why_blocking: high-severity claim attack found by automated pre-submission red team. Reviewer would likely block accept until addressed.
- proposed_mitigation: Re-run Eval_01c with 1000 bootstrap replicates per model over the per-problem binary outcomes, report 95% BCa intervals for every method, and append them to §4.6 Table 2 before resubmission.
- evidence_cited: Eval_01c, ADR-009
- report: `./sample_project/outputs/redteam/redteam_20260513_085903.md`
- answer:
