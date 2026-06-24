# Bug Catalog (sanitized slice — 6 of 44 entries)

Living catalog of past notebook failures, cross-checked at pre-launch audit. Each entry is grep-auditable via a sentinel comment in the relevant notebook (e.g., `# --- BL-N25 WORD_DEGENERATE_VALIDATOR v1 ---`).

Full project catalog has 44+ entries; this file ships the 6 spanning the major categories.

---

## #30 — Stale resume-guard triggers false PASS
**Category:** cross-notebook-drift
**Symptom:** Notebook reports "complete — skipping" in seconds and aggregates over a tiny stale partial CSV from a prior 10-prompt smoke test.
**Root cause:** `completed = set(zip(df.model, df.mode))` checks "does this (model, mode) tuple appear AT ALL?" — not "are all N entries × 3 modes present?" A prior smoke run satisfies the membership check.
**Fix:** Count-based guard. `pair_counts = existing_df.groupby(['model_slug','mode']).size().to_dict(); completed_pairs = {k for k, v in pair_counts.items() if v >= expected_per_mode}`.
**Sentinel:** `# --- BL-N12 COUNT_BASED_RESUME_GUARD v1 ---`

---

## #35 — `<code_planning>` scaffold leaks into training targets
**Category:** data-contract
**Symptom:** Every LLM-judge rating 1–2/10 with "candidate emitted only `<code_planning>`, no code." Stderr silent during training (loss looks fine).
**Root cause:** Synthetic data generator prompt requested `<code_planning>...</code_planning>` reasoning before the code fence; the planning block was inadvertently kept in the supervised targets. Model burns its token budget inside the planning block and never reaches the ` ```python ` fence at inference time.
**Fix:** Three-layer defense — (1) cleaner script strips `<code_planning>.*</code_planning>` (DOTALL) from existing JSON files; (2) generator prompt patched to "Output ONLY the ```python ... ``` block, no prose"; (3) generator post-processor `_strip_scaffolds()` applied before any `collected.append(...)`.
**Sentinel:** `# --- BL-N14 STRIP_CODE_PLANNING v1 ---`

---

## #36 — Library-specific code leaks through path-only patchers
**Category:** cross-notebook-drift
**Symptom:** Pydantic notebook prints `Range1d NOT found` after successful train; TV_03 emit_rate=0 across all combos with no obvious cause; unlearning verification score always perfect.
**Root cause:** `scripts/adapt_notebooks_qwen_pydantic.py` only swapped data-file paths and HF push repo names; did **not** scan cell SOURCE for inline Bokeh-specific `DEPRECATION_REGEXES`, `forbidden` regex dicts, sanity probe strings, or confidence-probe token lists. The verifier ran the right regex against the wrong library and trivially passed.
**Fix:** Post-patcher grep for source-library substrings (`Range1d`, `bokeh.plotting`, `widgetbox`, …) — zero hits required; replace inline regexes/probes with domain-appropriate Pydantic equivalents.
**Sentinel:** `# --- BL-N16 BOKEH_LEAKAGE_AUDIT v1 ---`

---

## #37 — Inference template injects reference answer + EOS
**Category:** inference-template
**Symptom:** In-notebook eval shows judge score 1.0–1.1/10; model emits PHP/C# garbage unrelated to the question.
**Root cause:** `formatting_prompts_func_inference` used `.format(question, answer)` (two placeholders), injecting the ground-truth answer + EOS into the inference prompt. The model sees a completed Q+A+EOS sequence and continues past EOS into the pretraining distribution. `max_new_tokens=64` was also too short for Bokeh/Pydantic code (~150–300 tokens).
**Fix:** Drop the answer placeholder; `.format(question)` only; remove `+ EOS_TOKEN` from inference prompts; bump `max_new_tokens` 64 → 256 in all `model.generate(...)` calls.
**Sentinel:** `# --- BL-N17 INFERENCE_TEMPLATE_FIX v1 ---`

---

## #40 — DataCollatorForCompletionOnlyLM silently masks all tokens (loss = 0.000000)
**Category:** training-loop
**Symptom:** Training loss reports 0.000000 every step; model learns nothing; no error raised.
**Root cause:** BPE tokenizes the response-template string in isolation differently than the same string in-context (different leading-space behavior). The template token IDs are never matched in the actual sequence; trl's collator silently sets ALL labels to -100 instead of raising.
**Fix:** Extract template IDs from a *tokenized real sample* (not `tokenizer.encode(template)` in isolation). Probe 5 samples and assert BOTH `_n_masked > 0` AND `_n_unmasked > 0`. Hard-fail the cell if either condition is violated.
**Sentinel:** `# --- BL-N20 DATACOLLATOR_BPE_FIX v1 ---`

---

## #44 — `you/bracket` blind spot ships degenerate adapter to HF
**Category:** validity-guard
**Symptom:** `_is_valid_generation` reports `invalid_rate=0.000` for combos generating `You You ( You (` or `( ( ( (` loops. Adapter passes validity, gets pushed to HuggingFace.
**Root cause:** `min(punct_hits, 5)` cap lets bracket-spam inflate the signal score to 5; the 4-way `{Y, o, u, "("}` token distribution keeps every per-char and per-bigram frequency below the 40% ceiling. The validity guard's anti-spam logic was tuned against a different failure mode.
**Fix:** Word-token-entropy check: if top-2 word types account for >70% of tokens on ≥10-token outputs, FAIL. Cap `punct_hits` at 1. Add `you_bracket_spam` and `bracket_only_spam` to the smoke-test battery. Add a hard-gate cell 18 spot-check requiring `valid_count ≥ 8/10` before save/push.
**Sentinel:** `# --- BL-N25 WORD_DEGENERATE_VALIDATOR v1 ---`
