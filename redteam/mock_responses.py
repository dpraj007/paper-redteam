"""Canned persona responses for offline demos.

Used when `--mock` is passed or `ANTHROPIC_API_KEY` is not set. The findings here
are designed against the CodeMemoryLab slice substrate. They are intentionally
realistic attacks a real ICLR reviewer would actually file.
"""

from __future__ import annotations

import time
from textwrap import dedent

from redteam.parser import ProjectContext
from redteam.personas import PERSONAS
from redteam.runner import Finding, TaskResult


# (claim_id, persona_key) -> list of finding dicts (raw payload before wrapping)
_MOCK: dict[tuple[str, str], list[dict]] = {
    ("CL-004", "stats"): [
        {
            "severity": 3,
            "title": "L4 recovery CIs not reported per-method",
            "attack": "You report ΔL1 deltas of +17.0pp, +9.6pp, +11.2pp, +8.1pp, +6.1pp across cells but do not state bootstrap CIs on the deltas themselves. With ~282 prompts and a 50-sample recovery fine-tune, the per-sample variance is non-trivial and the cross-cell consistency claim hinges on whether these CIs overlap zero. Without CIs, a reader cannot tell whether 'monotone +17 → +6' is signal or seed-to-seed noise.",
            "mitigation": "Report bootstrap 95% CIs on each ΔL1 with the resampling unit clearly stated (per-prompt or per-fine-tune-seed). Add a paired comparison (recovery vs no-recovery) per cell.",
            "evidence_cited": ["CL-004", "EXP-008", "EXP-014", "EXP-015", "EXP-016"],
        },
    ],
    ("CL-004", "methodology"): [
        {
            "severity": 4,
            "title": "L4 50-sample threat model is contrived",
            "attack": "A 50-sample recovery fine-tune is presented as 'adversarial elicitation' but never justified as a realistic threat. Most deployments do not give end users the ability to fine-tune. The +17pp recovery on ReLearn could be an artifact of an unrealistically permissive attacker. The claim 'suppression, not deletion' rests heavily on L4 — if the threat model is rejected, so is the claim.",
            "mitigation": "Either justify L4 with a deployment scenario (e.g. open-weights model, downstream fine-tuner) or add a non-fine-tuning recovery attack (longer-context priming, RAG of deprecated docs) and show recovery is still possible.",
            "evidence_cited": ["CL-004", "EXP-008"],
        },
        {
            "severity": 3,
            "title": "L5 probe class imbalance unaddressed",
            "attack": "The L5 representation probe is described as a linear probe with mean_acc 0.742–0.766. With a small probe set (you reference 'test set = 19 samples' elsewhere), class balance and probe-train/test split methodology matter a lot. peak_acc=0.7895 for TV-Fisher 'matching Base' is striking — but is the probe overfit?",
            "mitigation": "Add k-fold CV on the probe with stratified splits. Report probe variance across seeds. Show probe baseline on shuffled labels as a sanity floor.",
            "evidence_cited": ["CL-004", "EXP-009"],
        },
    ],
    ("CL-004", "related_work"): [
        {
            "severity": 3,
            "title": "Model-editing literature not engaged",
            "attack": "The 'representation survives, decoder breaks' finding is a direct cousin of the ROME / MEMIT / MEND model-editing literature, which makes very similar claims about where knowledge lives in transformer parameters. None of these are cited. The paper reads as if it is the first to notice this dissociation.",
            "mitigation": "Add Meng et al. 2022 (ROME), Meng et al. 2023 (MEMIT), Mitchell et al. 2022 (MEND), and explicitly position the finding relative to their results. A one-paragraph framing in §5 suffices.",
            "evidence_cited": ["CL-004"],
        },
    ],
    ("CL-004", "scope"): [
        {
            "severity": 3,
            "title": "Suppression-vs-deletion conflates two claims",
            "attack": "'Suppression, not deletion' is doing a lot of work for a single sentence. The L4 result shows behavioral recovery; the L5 result shows representational retention. These are evidence for two different claims (behavioral and parametric), and a reader could fairly ask whether 'deletion' was ever a meaningful hypothesis to falsify with these probes.",
            "mitigation": "Split into two sub-claims: (a) behavioral suppression is recoverable under L4, (b) parametric signal is retained per L5 probe. Then state precisely what 'deletion' would have required (e.g. probe at chance, L4 +0pp).",
            "evidence_cited": ["CL-004", "EXP-008", "EXP-009"],
        },
    ],

    ("CL-005", "stats"): [
        {
            "severity": 3,
            "title": "24-combo sweep without multiple-comparison correction",
            "attack": "Rev3 reports a 24-combo sweep (4 Fisher × 6 λ) and lands on a 'no working point' verdict. Even for a negative claim, the absence of any combo passing the held-out gate among 24 tests should be characterised with the right base rate. The held-out gate (≥8/10 valid) has a binomial false-fail probability under noise that should be reported.",
            "mitigation": "Report the binomial probability of the held-out gate failing under a null of 'truly valid model'. Add a permutation/bootstrap test that the 'no combo passes' result is unlikely under chance.",
            "evidence_cited": ["CL-005", "EXP-006"],
        },
    ],
    ("CL-005", "methodology"): [
        {
            "severity": 4,
            "title": "λ grid misses the likely working magnitude",
            "attack": "The rev3 grid is λ ∈ {0, 0.05, 0.1, 0.25, 0.5, 1.0}. If the Fisher information has heavy-tailed magnitudes (which it typically does), a working point — if one exists — is most likely at λ < 0.05, not within the tested range. The current grid is dense at the 'destroys model' end and sparse at the 'might preserve' end. The negative claim is technically correct for the tested grid but is being marketed as a recipe-level finding.",
            "mitigation": "Add a micro-grid at λ ∈ {0.001, 0.005, 0.01, 0.02, 0.05} per Fisher condition. Even 5 additional runs would substantially tighten the scope of CL-005. If compute is the blocker, soften the claim from 'no working point' to 'no working point in λ ≥ 0.05'.",
            "evidence_cited": ["CL-005", "EXP-006", "ADR-005"],
        },
    ],
    ("CL-005", "related_work"): [
        {
            "severity": 2,
            "title": "OPLoRA / orthogonal-projection alternatives uncited",
            "attack": "Concurrent 2026 work (OPLoRA, VILA) addresses exactly the rank-collapse failure mode that EXP-006 exhibits — the decoder destruction at apparent unlearning winners. The paper presents 'no working point' without engaging with the parallel literature on why this might be and what mitigations exist.",
            "mitigation": "Cite OPLoRA (AAAI 2026), VILA (arXiv:2508.21300), and characterise the decoder-destruction finding as consistent with predicted rank-collapse failure modes in LoRA TV arithmetic.",
            "evidence_cited": ["CL-005"],
        },
    ],
    ("CL-005", "scope"): [
        {
            "severity": 4,
            "title": "Negative claim generalises beyond evidence",
            "attack": "CL-005 reads 'TV-Fisher has no verified working point' but the evidence supports only 'TV-Fisher has no verified working point across this λ grid, this Fisher estimator family, this base model, and this library'. The current phrasing reads as a method-level rejection. A reader would infer that TV-Fisher does not work for code unlearning, full stop.",
            "mitigation": "Re-scope the claim: 'Within the (Fisher condition, λ) grid tested, no configuration passes the held-out validity gate.' Add a 'Scope and Limitations' subsection in §4.7.",
            "evidence_cited": ["CL-005", "ADR-005"],
        },
    ],

    ("CL-007", "stats"): [
        {
            "severity": 3,
            "title": "Three rank orderings could be three noisy orderings",
            "attack": "The 'discriminative power' claim rests on three orthogonal rank orderings (L1, L1.5, L5). Without stability analysis (bootstrap over prompts, seed-to-seed variation), the orderings could be statistical artifacts of small probe sets. A reviewer should ask: under resampling, how often does each ordering invert?",
            "mitigation": "For each of L1 / L1.5 / L5, report bootstrap rank stability (probability of preserving the reported ordering under 1000 resamples). If <80% any pair, soften the claim.",
            "evidence_cited": ["CL-007", "EXP-008", "EXP-009"],
        },
    ],
    ("CL-007", "methodology"): [
        {
            "severity": 2,
            "title": "L6 utility is on the same prompts as forget-set",
            "attack": "Implicit confound: if the L6 utility prompts share lexical surface features with the forget-set, models that learn to suppress the forget-set will also suppress utility — and your benchmark cannot tell the two apart. The 'discrimination' might be a function of how much each method overfits to surface features of the forget-set.",
            "mitigation": "Audit L6 prompts for token-overlap with the forget-set. If overlap > expected base rate, swap to lexically disjoint utility prompts.",
            "evidence_cited": ["CL-007", "CL-008"],
        },
    ],
    ("CL-007", "related_work"): [
        {
            "severity": 4,
            "title": "TOFU benchmark has 4 levels — what's new?",
            "attack": "TOFU (Maini et al. 2024) introduced a multi-level unlearning benchmark including direct probing, paraphrase, and indirect attacks. The paper claims novelty for the 6-level bench but does not differentiate it from TOFU. The marginal contribution is unclear: is it the +2 levels (L1.5 code-to-text, L4 recovery FT), or the code-specific instantiation, or both?",
            "mitigation": "Add a 'Comparison to TOFU' subsection in §2 with a per-level diff. State explicitly which levels are inherited, which are adapted, and which are new. Without this the bench reads as a re-skin.",
            "evidence_cited": ["CL-007"],
        },
    ],
    ("CL-007", "scope"): [
        {
            "severity": 2,
            "title": "Discriminative power is in-sample",
            "attack": "The orderings are computed on the same models the benchmark was designed against. Generalisation to *new* unlearning methods is unevaluated. A future method that satisfies L1 might fail L4 in a way the current bench cannot predict — or vice versa.",
            "mitigation": "Add a leave-one-method-out analysis: hide each method, ask 'would the bench have ranked it as expected?' Document the bench's predictive validity.",
            "evidence_cited": ["CL-007"],
        },
    ],

    ("CL-008", "stats"): [
        {
            "severity": 3,
            "title": "Paired t-test under-powered for the headline claim",
            "attack": "Base vs ReLearn paired t-test reports difference = +1.04pp, t = 0.33, 'not significant'. With HumanEval n=164 prompts, a |Δ|=1pp effect is well below the detectable threshold even at α=0.05 — the test is under-powered for the headline 'preservation' claim. 'Not significantly different' is being read as 'equal', which it is not.",
            "mitigation": "Compute the minimum detectable effect at 80% power for n=164. Report equivalence bounds (TOST) rather than a null t-test. State: 'preservation within ±X pp at 95% confidence.'",
            "evidence_cited": ["CL-008"],
        },
    ],
    ("CL-008", "methodology"): [
        {
            "severity": 5,
            "title": "Eval_01b → Eval_01c jump from 4.3% to 31.1% Base unexplained",
            "attack": "The corrected Eval_01c reports Base HumanEval pass@1 = 31.1% — nearly 8× the original Eval_01b value of 4.3%. Meta's reported value for CodeLlama-7B is ~30%. The paper acknowledges the correction via ADR-009 but does not show readers the original numbers in §4.6. A reviewer who finds Eval_01b in commit history will ask why the original eval was broken, whether the broken eval contaminated any other claim, and what protects future corrections from being silent. This is THE attack surface for the paper.",
            "mitigation": "Add an explicit 'Eval correction' paragraph in §4.6 (not just an ADR pointer) describing the bug in Eval_01b, why it produced the 4.3% number, what was fixed, and which other tables were affected. Treat the eval-correction trail as a feature, not a footnote.",
            "evidence_cited": ["CL-008", "ADR-008"],
        },
    ],
    ("CL-008", "related_work"): [
        {
            "severity": 3,
            "title": "HumanEval contamination not addressed",
            "attack": "HumanEval contamination has been the subject of multiple high-profile papers (Riddell et al. 2024, etc.). With base HE at 31.1% on CodeLlama-7B, the utility numbers may largely reflect memorisation rather than retain-set fidelity. The 'utility preserved' claim is contingent on what 'utility' means; under HumanEval-as-memorisation, the claim weakens substantially.",
            "mitigation": "Add a contamination-aware utility evaluation (e.g. EvalPlus, LiveCodeBench, MBPP+). Even a single point on a contamination-resistant benchmark strengthens CL-008.",
            "evidence_cited": ["CL-008"],
        },
    ],
    ("CL-008", "scope"): [
        {
            "severity": 2,
            "title": "'Small margin' is undefined",
            "attack": "The claim 'preserves HumanEval pass@1 and non-Bokeh viz PDR within a small margin' contains an undefined quantifier. The actual numbers show ReLearn at −44% PDR_lib (relative) — not 'small' by most reasonable definitions. The text and the table disagree.",
            "mitigation": "Quantify the margin per method, then either soften the headline or explicitly carve out ReLearn as a known trade-off case.",
            "evidence_cited": ["CL-008"],
        },
    ],

    ("CL-009", "stats"): [
        {
            "severity": 3,
            "title": "Pareto claim on N=4 cells",
            "attack": "The 'no configuration Pareto-dominates' verdict is computed over 4 (model, library) cells. With N=4 the empirical Pareto front is identifiable but the *generality* of the claim is statistically weak. Adding a 5th cell could flip the verdict.",
            "mitigation": "Either soften to 'within the tested 2×2 grid, no configuration Pareto-dominates' (matches evidence) or add a 5th cell (e.g. a third library) to harden the verdict.",
            "evidence_cited": ["CL-009"],
        },
    ],
    ("CL-009", "methodology"): [
        {
            "severity": 2,
            "title": "Per-cell selection bias from the same recipe",
            "attack": "All four cells use the *same* recipe (SFT-on-synthetic-data + GA/ReLearn/TV-Fisher). If the recipe has a fixed failure mode (e.g. synthetic-data contamination, see bug #35), every cell will fail in the same way. The 4-cell agreement is not 4 independent verdicts; it is 1 verdict replicated 4 times.",
            "mitigation": "Add a recipe ablation: try a different SFT data source (filtered open-source code instead of synthetic) for at least one cell. If the verdict holds, the cross-cell evidence is genuinely independent.",
            "evidence_cited": ["CL-009"],
        },
    ],
    ("CL-009", "related_work"): [
        {
            "severity": 3,
            "title": "Verdict not positioned vs ReLearn paper's claims",
            "attack": "The original ReLearn paper reports positive results in its setting. Your CL-009 verdict says the recipe is insufficient. These are not in obvious conflict — different domains, different benchmarks — but the paper does not explicitly engage with the discrepancy. A reviewer who knows the ReLearn paper will ask: why does it work for them and not here?",
            "mitigation": "Add a 1–2 paragraph 'Why our verdict diverges from ReLearn' subsection. Likely answers: harder benchmark (L4 recovery isn't in ReLearn), code domain harder than text, or simply scope.",
            "evidence_cited": ["CL-009"],
        },
    ],
    ("CL-009", "scope"): [
        {
            "severity": 4,
            "title": "V-A verdict overstates scope of negative finding",
            "attack": "The V-A 'recipe insufficient' verdict is stated as a property of the unlearning + SFT recipe in general. But your evidence supports only 'this recipe with this hyperparameter set on these 4 (model, library) cells with this 6-level bench'. A reader of the abstract will leave with a much stronger negative claim than the evidence supports.",
            "mitigation": "Tighten the abstract: 'Within the tested grid we observe that no configuration achieves deletion under L4 recovery, and TV-Fisher has no working point.' Reserve 'the recipe is insufficient' for §5 with explicit scope markers.",
            "evidence_cited": ["CL-009", "ADR-006"],
        },
    ],
}


def mock_run_review(
    ctx: ProjectContext,
    claim_filter: list[str] | None = None,
    persona_filter: list[str] | None = None,
    on_progress=None,
) -> list[TaskResult]:
    """Return canned TaskResults built from `_MOCK`."""
    claims = ctx.claims
    if claim_filter:
        claims = [c for c in claims if c.id in claim_filter]
    persona_keys = [p.key for p in PERSONAS]
    if persona_filter:
        persona_keys = [k for k in persona_keys if k in persona_filter]

    pairs = [(c.id, pk) for c in claims for pk in persona_keys]
    results: list[TaskResult] = []
    total = len(pairs)
    for i, (claim_id, pk) in enumerate(pairs, start=1):
        time.sleep(0.06)  # mimic latency so progress bar moves on screen
        items = _MOCK.get((claim_id, pk), [])
        findings = [
            Finding(
                claim_id=claim_id,
                persona=pk,
                severity=int(d["severity"]),
                title=str(d["title"]),
                attack=str(d["attack"]),
                mitigation=str(d["mitigation"]),
                evidence_cited=list(d.get("evidence_cited", [])),
                raw_block=dedent(str(d)),
            )
            for d in items
        ]
        tr = TaskResult(
            claim_id=claim_id,
            persona_key=pk,
            findings=findings,
            latency_ms=60,
            raw_text="(mock)",
        )
        results.append(tr)
        if on_progress:
            on_progress(i, total, tr)
    return results
