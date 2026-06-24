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
