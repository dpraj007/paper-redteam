# Project Ideas — Agents for an AI Research Lab

> Three ideas for things that should exist inside an AI lab where models, infra, and products co-evolve. Each one targets a specific human-attention bottleneck I've personally hit while running research with Claude Code as the primary executor, on top of infrastructure I've already built.

---

## Context: what I'm already running

I run Claude Code as my research executor on top of **Quill** — an opinionated research project-management backbone I built. Quill enforces hypothesis-first experiments (`EXP-NNN`), claims-before-prose (`CL-NNN` → `paper/draft.md` via inline tags), decision logs (`ADR-NNN`), and a two-queue task system (`BL-` for the agent, `IN-` for the human).

For the active research project (CodeMemoryLab — LLM unlearning of deprecated APIs), the pipeline is already 7 stages, most of them automated:

1. **Build / patch** — Claude writes idempotent `scripts/build_*.py` and `scripts/patch_*.py` with cell-sentinel strings (`# --- BL-N23 HELDOUT_SPOT_CHECK_HARD_GATE v1 ---`) so fixes propagate across notebooks safely.
2. **Pre-launch audit** — a Sonnet worker runs a 9-section structured checklist (`NOTEBOOK_AUDIT_PROMPT.md`) and cross-checks against a living 44-bug catalog. Returns `READY` or `HOLD` with blockers.
3. **Upload to Drive** — `gws drive +upload` (idempotent, profile-scoped to NYU account).
4. **Run on Colab** — 🔴 **HUMAN clicks "Run All".** Architecturally banned for the agent.
5. **Live telemetry polling** — notebooks emit JSONL events to Drive; `scripts/poll_telemetry.py` polls every 5 min via the `/loop` skill, auto-stops on `run_done`.
6. **Sync results back** — `scripts/sync_drive_to_local.py` pulls the executed notebook, sha256-compares, validates JSON structure.
7. **Post-run audit** — `notebook-run-auditor` agent reads telemetry + outputs + PM context, returns `PASS / PARTIAL / FAIL / INSUFFICIENT_EVIDENCE / STALE_EVIDENCE / INVALIDATED`.

**Auto-improving debug loop.** When a notebook breaks: human fixes it → Claude writes an idempotent patch script + appends to three permanent artifacts (`NOTEBOOK_PRELAUNCH.md` checklist, `NOTEBOOK_AUDIT_PROMPT.md` "Past incidents", and a Claude-memory bug catalog with 44+ numbered entries). Next pre-launch audit reads all three and explicitly cross-checks the new notebook against every past bug. Lessons compound; regressions get caught.

**vast.ai** is installed (`vastai` v1.0.12) but unused — search works, no API key configured, no SSH/rental wrapper.

The demo substrate is `sample_project/` — a curated, sanitized slice of CodeMemoryLab itself: 5 real `CL-NNN` claims with mixed status, `EXP-006` with its same-day retraction notice, two ADRs (paper-thesis reframe; 64% false-positive forget-set discovery), an in-flight `INBOX.md` with `IN-042`/`IN-043` blocking the final 2×2 grid closure, and a 6-entry slice of the bug catalog.

---

## Idea A — Forge: autonomous research executor on vast.ai

**What it is.** A CLI that closes the last gap in my pipeline: **step 4** (the Colab "Run All" human click). Forge reads `research_pm/`, picks the next `BL-NNN` flagged for compute, searches vast.ai for the cheapest offer matching the experiment's resource manifest (VRAM, GPU class, max $/hr, reliability floor), rents the instance, rsyncs the audited notebook + data, runs it headless via `papermill`, streams telemetry back over SSH (same JSONL schema the existing `/loop` already understands), captures outputs, destroys the instance, and writes the structured result into `EXP-NNN.result:`. Then it triggers the existing `notebook-run-auditor`. If the verdict is `FAIL`, Forge invokes the **debug-retry loop**: the audit's blocker classification routes to the matching bug-catalog entry, an idempotent patch is generated, the catalog is updated with the new incident, and the run is re-dispatched. The retry budget is capped (default 3) and bounded by a dollar ceiling.

**Why it matters.** Today my Colab steps are an `IN-` item — the agent says "human, please go run this," and I block on myself. Roughly 60% of inbox items in CodeMemoryLab are exactly this. Forge converts `IN-` → `BL-` for the entire compute axis. More importantly, Forge wires the auto-improving bug catalog into a *closed loop with execution* — today the catalog only helps pre-launch; tomorrow it helps post-failure-retry, which is where the bugs actually surface. That's the self-reinforcing loop this targets: every failed run permanently sharpens every future run, across every project that shares the catalog.

**Why now.** Three preconditions just landed simultaneously. (1) The Quill PM scaffold gives results a structured home (`EXP-NNN.result:` and `CL-NNN`); without it autonomous execution has nowhere to write back. (2) `papermill` + SSH on vast.ai removes the Colab gate that *architecturally* required a human click. (3) The 44-bug catalog is now large and structured enough to drive retry decisions, not just audit recommendations. A year ago, any one of these missing meant the loop couldn't close.

---

## Idea B — Reviewer-2: adversarial claim-attack agent

**What it is.** A CLI that reads `paper/CLAIMS.md` + `paper/draft.md` + linked `EXP-NNN` files and spawns N adversarial reviewer personas (statistical-power, methodology, related-work, scope-and-overclaim). Each persona independently attacks every `CL-NNN` row, scores its weakness, and proposes a concrete mitigation (more runs, an ablation, a citation gap, a scope tightening). The highest-severity attacks become new `IN-NNN` items in `INBOX.md`. Run it before you submit, not after rejection.

**Why it matters.** Peer-review rejection is the most expensive feedback loop in research — months of latency, three reviewers, asymmetric stakes. A 2-minute simulated attack against a structured claims ledger gives you the same signal at ~$2 of inference. And because the tool consumes `CLAIMS.md` (discrete rows) rather than prose, the attacks are *grounded in specific assertions* rather than vague pattern-matching. This is also the natural counterpart to Forge: Forge generates evidence faster; Reviewer-2 prevents that speed from outrunning your epistemics.

**Why now.** Claims-as-structured-data is rare — most papers don't have a `CL-NNN` ledger. Mine do. That's the substrate that makes simulated review *actually possible*. Combine that with a reasoning-strong model and you get the first real preview of what reviewer responses will look like, before you submit.

---

## Idea C — Bug Catalog as Eval Harness (working name: `regressions`)

**What it is.** Today the 44-bug catalog is consumed by a Sonnet *audit* agent — a reviewer that reads a checklist. `regressions` promotes the catalog from a checklist into a **runnable test suite**. Each catalog entry becomes a deterministic Python check (operates on the notebook JSON or on telemetry from a dry-run cell) plus a soft check (LLM-judge against the bug's described symptom). The pre-launch audit becomes `pytest` over the catalog: every notebook either passes all known-bug tests or comes back with a structured failure report tied to specific bug IDs. New catalog entries auto-generate test stubs; human (or Forge) fills them in. The catalog is portable across projects via a shared registry.

**Why it matters.** A 44-line "past incidents" checklist read by a Sonnet worker is already useful but degrades non-linearly: at 100 bugs, the worker stops attending to entry 73. A test harness scales O(n) in coverage instead of O(n) in attention. It also makes the lessons compound *across projects*: today CodeMemoryLab's catalog is local; with `regressions`, any new Quill project can pull the registry of universal bugs (off-by-one tokenization, missing truncation, `group_by_length` semantics, HF-token re-grant gotchas) on day one. The bug catalog becomes a research-lab-wide asset, not a project asset.

**Why now.** This only makes sense once you actually have a catalog — which only happens once you have a PM backbone with structured audits. I have both. And the catalog has crossed the threshold (~40 entries) where checklist-as-prose stops working and code-as-test starts paying off.

---

## Compute-driven framing (post-refinement)

All three ideas now plug into the same fabric: Forge generates the evidence, Reviewer-2 pressure-tests it before publication, and `regressions` carries lessons forward as executable tests. The compute axis is Forge's home, but the three are designed to be siblings — one productizes execution, one productizes epistemics, one productizes institutional memory.

## Build pick — locked: **Idea B (Reviewer-2 / `redteam`)**

The demo substrate is a sanitized slice of CodeMemoryLab (5 real claims, the famous EXP-006 retraction, two ADRs, an in-flight INBOX, a 6-entry bug catalog). The slice was chosen so a real ICLR reviewer would have non-trivial things to say about each claim — notably, the Eval_01b → Eval_01c HumanEval discrepancy on `CL-008` (Base went 4.3% → 31.1%) and the λ-grid-magnitude attack on `CL-005`. Those attacks aren't toy; they're the ones I'd be afraid of in real peer review.

**What's built:** `redteam`, a Python CLI on top of two backends — the **Claude Agent SDK** (when `ANTHROPIC_API_KEY` is set; auto prompt-caching) and an **OpenRouter** backend via the `openai` SDK (when `OPENROUTER_API_KEY` is set; any OpenRouter-exposed model works). Four reviewer personas (`stats`, `methodology`, `related_work`, `scope`) attack every `CL-NNN` row in parallel. High-severity findings (sev ≥ 4) are written back into `INBOX.md` as new `IN-NNN` items so the next pass of work picks them up through the existing two-queue PM protocol — the red-team is not a one-off audit, it's a continuous discipline lever.

**Verified live.** A real run on 2026-05-13 01:18 UTC with `x-ai/grok-4.3` via OpenRouter: 5 claims × 4 personas = 20 parallel API calls, 55.8s wall clock, 54 findings, 19 high-severity. Every claim returned 🟠 MAJOR REVISION. Grok 4.3 surfaced the missing L4-control arm on `CL-004`, the uncited TOFU/WHP/ROME/MEMIT prior art, the λ ≤ 0.05 grid gap that pre-empts `CL-005`'s "no working point" framing, and the abstract-overclaim scope issue on `CL-009`. Full transcript in [`sample_outputs/grok-4.3_full_review.md`](./sample_outputs/grok-4.3_full_review.md); the post-run `INBOX.md` snapshot is at [`sample_outputs/INBOX_after_redteam.md`](./sample_outputs/INBOX_after_redteam.md).

See [`README.md`](./README.md) for setup and commands, [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the Quill PM backbone this sits on and the internal pipeline.

**Why not Forge or `regressions`?** Forge (vast.ai dispatcher + debug-retry loop) is the most ambitious build but the GPU dispatch isn't reliably finishable in 24h with proper error handling — and the existing CodeMemoryLab pipeline already automates ~6 of the 7 stages, so Forge is largely "replace Colab's human gate" plumbing. `regressions` (bug-catalog-as-tests) has the strongest long-term value but its demo is dry — the payoff is statistical over time, not visceral on screen. Reviewer-2 has the best ratio of demoable signal to 24h scope.
