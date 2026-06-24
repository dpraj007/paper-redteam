# STATE

- **last_tick:** 2026-05-13
- **current_focus:** MS-10 / MS-11 — close the 2×2 (model × library) grid. Bokeh side complete; Pydantic side blocked on `IN-042` and `IN-043` (training notebooks awaiting GPU runs on cleaned v3 corpus after BL-N14 data-contamination fix).
- **urgent inbox:** `IN-042` (Qwen-pydantic retrains), `IN-043` (CodeLlama-pydantic retrains). Both block MS-10/MS-11 eval. Both have all preconditions met (data cleaned, notebooks patched).
- **flags:** Bug catalog at #44 (`you/bracket` blind spot fix shipped in BL-N25). Pre-launch audit prompt updated 2026-05-08.
- **active EXP:** none new. The two retrains land into existing `EXP-014` / `EXP-016` shells.

## Recent

- 2026-05-08 — 2×2 (Bokeh × Pydantic, CodeLlama × Qwen) grid extended; cross-cell evidence backs `CL-009` at level V-A.
- 2026-05-06 — BL-N14 data-contamination root-caused (`<code_planning>` scaffold leakage); cleaner script shipped.
- 2026-04-22 — Eval_01c HumanEval correction lands (`CL-008` re-backed with nuance).
- 2026-04-17 — EXP-006 rev3 closed-negative; `CL-005` set firmly to backed-negative.
