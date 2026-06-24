# sample_outputs/

Snapshots from a real `redteam` run against `../sample_project/` so you can see what the tool produces without needing to run it.

## Files

### `grok-4.3_full_review.md`

The full structured report from a single live run on **2026-05-13 08:59 UTC** using the OpenRouter backend with `x-ai/grok-4.3`:

```powershell
python -m redteam review --project sample_project --backend openrouter --model "x-ai/grok-4.3"
```

- **Claims reviewed:** 5 (`CL-004`, `CL-005`, `CL-007`, `CL-008`, `CL-009`)
- **Personas:** 4 (`stats`, `methodology`, `related_work`, `scope`)
- **API calls:** 20, dispatched in parallel with 8 concurrent workers
- **Wall clock:** 49.2 seconds
- **Findings:** 56 total, 21 high-severity raw, **10 after semantic dedup (11 folded)**

Every claim came back as 🟠 **MAJOR REVISION**. The dedup pass collapsed near-duplicate attacks — most often a citation gap raised independently by `related_work` on multiple claims, or a statistical concern repeated by `stats` and `methodology` on the same evidence file. Each merged representative carries an `also_reported_on:` line listing the (claim_id, persona) pairs that collapsed in.

Notable attacks Grok 4.3 produced (representative after merge):

- `CL-004` / methodology — *L4 50-sample fine-tune strawman threat.* The recovery-FT attacker model is contrived: real attackers don't have exactly 50 deprecated-API exemplars; the +17pp lift is an artifact of an over-powered threat model.
- `CL-004` / related_work — *Recovery FT result recycles TOFU attack.* _Also reported on CL-009/related_work._ The L4 50-sample finding directly replicates Maini et al. 2024 (TOFU) relearning-attack numbers.
- `CL-005` / methodology — *λ grid too coarse to support null claim.* _Also reported on CL-005/scope, CL-005/stats, CL-009/stats._ The 24-combo sweep never tested λ ≤ 0.05; declaring a method-class null on a coarse grid is unsupported.
- `CL-005` / related_work — *Model-editing literature omitted for TV method.* _Also reported on CL-008/related_work._ ROME / MEMIT / MEND already documented the decoder-collapse vs. representation-survival dissociation.
- `CL-007` / methodology — *Rank orderings driven by degenerate generation.* _Also reported on CL-008/methodology._ The discriminative-power claim hinges on TV-Fisher's 0% L1, but EXP-006 rev3 already showed TV-Fisher outputs are degenerate.

These are not toy findings. They are exactly the comments a strong ICLR / NeurIPS reviewer would file.

### `INBOX_after_redteam.md`

A snapshot of `sample_project/research_pm/INBOX.md` immediately after the same run. It shows how 21 severity-4 raw findings became 10 deduplicated `IN-NNN` items (`IN-045` … `IN-054`) sitting next to the original three urgent items (`IN-042`, `IN-043`, `IN-044`). Each new `IN-` item is fully populated:

- `ask:` — the claim ID, persona, severity, and the reviewer's attack text.
- `why_blocking:` — automated red-team pre-submission concern.
- `proposed_mitigation:` — the concrete next step Grok 4.3 suggested.
- `evidence_cited:` — the `EXP-NNN` / `ADR-NNN` / `CL-NNN` IDs the attack references (unioned across the merged cluster).
- `also_reported_on:` — present only on merged representatives; lists the `claim_id/persona` pairs that collapsed in, so the human can audit or override the merge.
- `report:` — back-reference to the timestamped report file.
- `answer:` — empty, waiting for the researcher.

The next time the agent boots into this project, it consumes these `IN-` items the same way it would any other inbox entry — drafting responses, filing new `BL-` experiments, and updating affected `CL-NNN` rows. The red-team is wired into the existing PM protocol; it is not a one-off audit.

## Reproducing

To regenerate these files on your own machine:

```powershell
cd Submission
# Paste your OPENROUTER_API_KEY into .env, then:
python -m redteam review --project sample_project --backend openrouter --model "x-ai/grok-4.3"
```

Findings will vary call-to-call (the model is stochastic at temperature ≥ 0), but the severity distribution and the specific attack vectors are stable. The dedup pass is deterministic — same findings in always yield the same clusters out.

Pass `--no-dedup` to see all raw findings (one `IN-` item per finding, no folding).
