# ROADMAP

## MS-07 — CodeUnlearn-Bench v1 (L1–L5 + L6 utility) ✅

6-level adversarial evaluation framework. Backs `CL-007`.

## MS-08 — Recipe sweep on CodeLlama-Bokeh ✅

GA, ReLearn, TV-Fisher trained and evaluated. Backs `CL-004`, `CL-005`, `CL-008`.

## MS-09 — Cross-model replication on Qwen-Bokeh ✅

Same recipe on Qwen2.5-Coder-7B. Independent confirmation of suppression-not-deletion finding (`CL-004`).

## MS-10 — Cross-library extension: CodeLlama-Pydantic ⏳

Train + evaluate on Pydantic deprecated APIs. **Blocked on `IN-043`** (training runs awaiting GPU dispatch after BL-N14 cleaning).
Backs the 2×2 grid completion for `CL-009`.

## MS-11 — Cross-library extension: Qwen-Pydantic ⏳

Same, for Qwen. **Blocked on `IN-042`.**
Closes the 2×2 grid for `CL-009`.

## MS-12 — Paper finalization ⏸️

Conditioned on MS-10 + MS-11 closing. Reviewer-2 pre-submission attack (see `Submission/IDEAS.md`) recommended before arxiv upload.
