# Architecture

> This document covers (1) the Quill PM backbone the tool sits on top of, (2) the `redteam` tool's internal pipeline, and (3) how the two compose into a continuous discipline loop.

---

## 1. The PM backbone: Quill

`redteam` does not exist in isolation. It is downstream of **Quill** — an opinionated research project-management backbone I built earlier this year (private repo at `~/Desktop/Quill/`). Quill turns a loose research idea into a tracked project where agents drive experiments, claims, decisions, and a paper draft under enforced discipline. It is the substrate that makes structured red-teaming possible.

### Why Quill exists

Every research project drifts. Hypotheses get forgotten. Experiments get re-run without knowing why. Claims in the final paper outrun the evidence. Decisions get re-litigated. Quill makes those failures *structurally expensive*:

- **No experiment without a hypothesis.** `EXP-NNN` files require `hypothesis`, `setup`, and `success_criteria` before any code runs.
- **No prose without evidence.** Every paper assertion carries an inline `[CL-NNN]` tag. Unbacked rows stay as `TODO[CL-NNN]` placeholder blocks — never prose. The claim-to-experiment matrix in `CLAIMS.md` is the single source of truth for "what do we actually know?"
- **No silent pivots.** Methodology changes require an `ADR-NNN` with context, alternatives, decision, and consequences.
- **No stale queues.** Weekly compaction sweeps closed items into `archive/YYYY-QN.md`; stale human asks auto-escalate.

### The file system of record

A Quill project's `research_pm/` directory is canonical state. Six ID families thread through it, never reused:

| ID | Meaning | Owner |
|---|---|---|
| `MS-NN` | Milestone | Agent, on plan |
| `BL-NNN` | Backlog item (agent's queue, `[LOCAL]` only) | Agent |
| `IN-NNN` | Inbox item (human's queue) | Agent writes, human answers |
| `EXP-NNN` | Experiment | Agent, hypothesis-first |
| `ADR-NNN` | Architecture/methodology decision | Agent, on pivot |
| `CL-NNN` | Paper claim | Agent, on evidence |

The two-queue task system is the load-bearing pattern: `BACKLOG.md` is what the agent does autonomously; `INBOX.md` is what needs a human (budget approvals, GPU runs, legal review). When the agent is blocked, it files an `IN-` item and immediately picks the next unblocked `BL-` — the agent never idles.

### The pipeline I have running in production

For my active research project (CodeMemoryLab — adversarial unlearning of deprecated APIs in CodeLlama / Qwen), Quill orchestrates a 7-stage notebook lifecycle, six of which are already automated:

1. **Build / patch.** Idempotent `scripts/build_*.py` and `scripts/patch_*.py` apply cell-by-cell transforms with sentinel comments (`# --- BL-N23 HELDOUT_SPOT_CHECK_HARD_GATE v1 ---`) so fixes propagate across 8 sibling notebooks safely.
2. **Pre-launch audit.** A `notebook-run-auditor` Sonnet sub-agent runs a 9-section structured checklist (`NOTEBOOK_AUDIT_PROMPT.md`) and cross-checks against a living 44-entry bug catalog (`memory/feedback_v2_notebook_bug_catalog.md`). Returns `READY` or `HOLD` with blockers.
3. **Upload to Drive.** `gws drive +upload` with the `gws-nyu` profile active.
4. **Run on Colab.** 🔴 **HUMAN clicks "Run All."** Architecturally banned for the agent — this is the one remaining gap.
5. **Live telemetry polling.** Notebooks emit JSONL events to Drive via `scripts/colab_telemetry.py`; `scripts/poll_telemetry.py` runs on a 5-minute `/loop` and auto-stops on `run_done`.
6. **Sync results back.** `scripts/sync_drive_to_local.py` pulls the executed notebook, sha256-compares, validates JSON structure.
7. **Post-run audit.** `notebook-run-auditor` reads telemetry + outputs + PM context, returns `PASS / PARTIAL / FAIL / INSUFFICIENT_EVIDENCE / STALE_EVIDENCE / INVALIDATED`.

**Auto-improving debug loop.** When a notebook breaks: human fixes it → Claude writes an idempotent patch script → three permanent artifacts get appended (`NOTEBOOK_PRELAUNCH.md` checklist, `NOTEBOOK_AUDIT_PROMPT.md` §3 "Past incidents", and the Claude-memory bug catalog). Next pre-launch audit reads all three and explicitly cross-checks the new notebook against every past bug. The catalog is at 44 entries and growing; every notebook failure ratchets the audit's coverage upward.

Quill is the substrate. `redteam` is one of the first applications built on top.

---

## 2. The `redteam` tool

`redteam` reads any Quill-style project root and runs a four-persona adversarial review against every `CL-NNN` row in `paper/CLAIMS.md`. Each persona attacks the *same row* through a different lens, in parallel, with the heavy shared context (paper draft, full claims ledger, linked EXPs, linked ADRs, bug catalog) carried in the system prompt and prompt-cached automatically by the Anthropic backend.

### Pipeline

```
research_pm/                              redteam (parallel, asyncio.gather)
├── paper/CLAIMS.md      ──┐
├── paper/draft.md       ──┼──► parser.py ──► ProjectContext ──┐
├── experiments/         ──┤                                   │
├── decisions/           ──┘                                   │
└── bug_catalog.md       ──────────────────────────────────────┤
                                                               ▼
                                                       For each (CL × persona):
                                                       ┌────────────────────────────┐
                                                       │  Backend.call(sys, user)   │
                                                       │  ├─ Anthropic (Claude SDK) │
                                                       │  └─ OpenRouter (openai SDK)│
                                                       └─────────────┬──────────────┘
                                                                     ▼
                                                       <finding>{json}</finding>
                                                                     ▼
                                                              extract_findings()
                                                                     ▼
                                                              aggregate() — rank by severity
                                                                     ▼
                                            ┌───────────────────────┴──────────────────────────┐
                                            ▼                                                  ▼
                            outputs/redteam/redteam_<ts>.md              research_pm/INBOX.md (sev ≥ 4 only)
                                  (structured report)                    (one IN-NNN per high-sev finding)
```

### The four personas

Each persona inherits a base instruction set ("You are a senior ML reviewer for ICLR/NeurIPS … output `<finding>{json}</finding>` blocks") and adds one lens:

| Persona | Attack surface |
|---|---|
| `stats` | Sample sizes, CIs, multiple comparisons, pre-registration, honest bootstraps |
| `methodology` | Experimental design, controls, confounders, threat-model validity |
| `related_work` | Citations, novelty claims, scope versus existing literature |
| `scope` | Claim → evidence gap, generalization scope, hedging adequacy |

Each finding is a JSON block with: `severity` (1–5), `title`, `attack` (the reviewer's comment), `mitigation` (a concrete next step), and `evidence_cited` (a list of `EXP-NNN` / `ADR-NNN` / `CL-NNN` IDs the attack references). Severity 4–5 findings are written back into `INBOX.md` as new `IN-NNN` items.

**Persona prompts encode reviewer prior knowledge as a feature.** The `related_work` lens explicitly names TOFU, WHP, ROME, MEMIT, and MEND because that's the closest prior art to the substrate; a real reviewer-2 holds those references in their head. Two implications: (a) the same persona, run on a paper that *does* cite all five, is forced by the severity rubric to return a sev=1 finding acknowledging the citations rather than fabricate a critique — verifiable by running against a hand-edited `CLAIMS.md`; (b) for a different research project the personas must be customised — the persona file (`redteam/personas.py`) is intentionally one short Python module so a project-specific persona pack drops in by edit, not by config. Future work: persona packs scoped per Quill project, loaded by the runner based on `research_pm/PERSONAS.md` if present.

### Semantic deduplication of high-severity findings

Parallel personas frequently surface the *same* underlying attack from different lenses or claims — e.g., `methodology` and `related_work` both attacking a missing TOFU/WHP citation across CL-004 and CL-007 in the captured grok-4.3 run (`sample_outputs/`). Without dedup, a 20-call review produces 19 high-severity findings of which 4 are near-duplicates; the resulting `IN-NNN` queue is noisier than it needs to be, and a human would collapse them on first read.

`aggregator.cluster_findings` runs a deterministic, embedding-free pass on the high-severity subset (sev ≥ 4) immediately before INBOX patching:

1. Tokenise each finding's `title + attack` (lowercase, strip punctuation, drop a minimal stopword list, drop tokens of length ≤ 2).
2. Greedy clustering: a candidate finding joins an existing cluster if it satisfies a **hybrid rule** against the cluster's representative —
   - plain Jaccard similarity ≥ `0.45` (high verbal overlap), OR
   - plain Jaccard ≥ `0.12` AND ≥ `5` shared anchor tokens of length ≥ `4` (the rare-token / citation-name signal).
3. The highest-severity finding becomes the cluster representative. Its `evidence_cited` is unioned across cluster members; the `merged_from: list[str]` field records every `claim_id/persona` pair that collapsed in.
4. The structured report shows `**Also reported on.**` next to merged representatives; the corresponding `IN-NNN` block carries an `also_reported_on:` line so the audit trail is intact and the human can override the merge.

The dedup is conservative on purpose: false-merge is worse than false-singleton, because a missed merge is one extra IN- item but a wrong merge can drop signal. Pass `--no-dedup` to see the raw output; the CLI summary prints `High-severity N (≥4) — deduped from M (K folded)` whenever any folds happen. The two thresholds (`JACCARD_TIGHT`, `ANCHOR_MIN`) are module-level constants in `aggregator.py` and were calibrated against the captured grok-4.3 sample run.

### The two backends

| Backend | When | Auth | Models |
|---|---|---|---|
| `AnthropicBackend` | `ANTHROPIC_API_KEY` set | direct API | `claude-sonnet-4-6`, `claude-opus-4-7`, … |
| `OpenRouterBackend` | `OPENROUTER_API_KEY` set | OpenRouter | `anthropic/claude-sonnet-4.5`, `x-ai/grok-4.3`, `openai/gpt-4o`, any OpenRouter id |

Selection is `auto` by default (Anthropic wins if both keys are set). Override with `--backend openrouter`.

The Anthropic backend uses `claude_agent_sdk.query()` which spawns the Claude Code binary as a subprocess. Tools are disabled (`allowed_tools=[]`, `permission_mode='bypassPermissions'`) and `max_turns=1` — so the call is reasoning-only, not agentic. The SDK is chosen specifically because it transparently prompt-caches the heavy shared system prompt across the 20 persona calls in a single review; a raw `messages.create()` call would require the caller to manage cache breakpoints. The same persona-loop pattern is intended to host tool-augmented personas later (e.g., a `verifier` persona that uses a code-execution tool to re-run a quoted statistic) — at which point the SDK's tool plumbing becomes load-bearing, not vestigial.

The OpenRouter backend uses `openai.AsyncOpenAI` against `https://openrouter.ai/api/v1`. No native prompt caching, but model selection is wide open — including non-Anthropic models like Grok 4.3 (the model used in the live demo run in `sample_outputs/`).

---

## 3. The composition

The whole point of writing `redteam` findings back into `INBOX.md` is that the next session of work picks them up through the existing two-queue protocol. `redteam` is not a one-off audit:

1. Researcher hits MS-12 (paper finalization) → opens `IN-044` ("run red-team before arxiv submission").
2. `redteam review` runs → 19 high-severity findings land as `IN-045` through `IN-063` in `INBOX.md`.
3. Each `IN-` item names the claim, the persona, the severity, the attack, and the proposed mitigation. Some can be answered with a one-line scope softening; others require a new `EXP-NNN` or `ADR-NNN`.
4. The agent picks up each `IN-` item the way it would any other inbox item — drafts the response, files new `BL-` work for any required experiments, updates the affected `CL-NNN` row in `CLAIMS.md`.
5. When all severity-4+ items are resolved (`answer:` field filled, `status: resolved`), MS-12 can close and the paper goes to arxiv.

The red-team becomes a discipline lever, not a tool you remember to run. Future extensions naturally compose on the same substrate:

- **Continuous mode** — re-attack only claims whose backing changed since last run.
- **Reviewer memory** — persist past findings; surface "this attack was filed and resolved; here is what landed."
- **Cross-project priors** — with multiple Quill projects, personas draw on a shared library ("the eval-correction discrepancy pattern has been flagged on 3 prior papers").
- **Rebuttal mode** — after findings land, generate the author's rebuttal for each. The full reviewer-2 ↔ author loop, simulated.

The agentic loop this targets is: **claim → evidence → red-team → mitigation → claim**, run continuously, with the PM substrate keeping every step legible across sessions, collaborators, and tools.
