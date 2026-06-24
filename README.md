# redteam — adversarial reviewer-2 agent

> A pre-submission red-team for research papers. Reads a Quill-style project, spawns four reviewer personas in parallel against every `CL-NNN` claim, and writes the highest-severity attacks back into the project's `INBOX.md` as new `IN-NNN` items.

A focused, single-purpose agent that pressure-tests a research paper's claims *before* submission.

- [`IDEAS.md`](./IDEAS.md) — the three-ideas writeup and rationale for picking this one.
- [`ARCHITECTURE.md`](./ARCHITECTURE.md) — the Quill PM backbone this tool sits on top of, plus the full internal pipeline.
- [`sample_outputs/`](./sample_outputs/) — a real Grok 4.3 run captured at 2026-05-13 01:18, so you can see what the tool produces without setting up an API key.

---

## What it does

`redteam review` reads `<project>/research_pm/`:

- `paper/CLAIMS.md` — the structured claim ledger (one row per assertion)
- `paper/draft.md` — the paper body (with inline `[CL-NNN]` tags and `TODO[CL-NNN]` blocks)
- `experiments/EXP-NNN-*.md` — evidence files linked from each claim's `backing:` field
- `decisions/ADR-NNN-*.md` — methodological decisions
- `bug_catalog.md` — past notebook failure modes (context for methodology)

For every `(claim × persona)` pair, it issues one model call with:
- the **shared context** (paper + claims + linked EXPs + linked ADRs + bug catalog) in the system prompt — automatically prompt-cached on the Anthropic backend
- the **single claim under review** in the user message
- a **persona lens** that focuses the attack:

| Persona | What it attacks |
|---|---|
| `stats` | Sample sizes, CIs, multiple comparisons, pre-registration, bootstrap correctness |
| `methodology` | Experimental design, controls, confounders, threat-model validity |
| `related_work` | Citations, novelty claims, scope vs existing literature |
| `scope` | Claim → evidence gap, generalization scope, hedging adequacy |

Outputs one or more `<finding>` JSON blocks per call with `severity` (1–5), `title`, `attack` (reviewer-style comment), `mitigation` (a concrete next step), and `evidence_cited` (`EXP-NNN` / `ADR-NNN` / `CL-NNN` IDs the attack references).

The aggregator deduplicates, ranks, and writes:

1. A timestamped markdown report under `<project>/outputs/redteam/redteam_<timestamp>.md`.
2. One new `IN-NNN` item in `<project>/research_pm/INBOX.md` per high-severity (sev ≥ 4) finding, with the proposed mitigation pre-filled.

The point is to give your paper a reviewer-2 pass *before* you submit, not after the rejection email.

---

## Demo substrate

`sample_project/` is a sanitized slice of a real, mid-flight research project (CodeMemoryLab — adversarial unlearning of deprecated Bokeh + Pydantic APIs in CodeLlama / Qwen). It ships:

- 5 real `CL-NNN` claims with mixed status (one central finding, one backed-negative, one with substantial nuance, two verdict claims).
- `EXP-006` — a closed-negative experiment with a same-day retraction. Rev1 reported a perfect-looking sweep result; the spot-check revealed the "winner" was model destruction, not unlearning. The retraction notice and rev3 fix are in the file.
- Two ADRs explaining methodological pivots (paper thesis reframe; 64% false-positive forget-set discovery).
- An in-flight `INBOX.md` with two open `IN-` items blocking the project's final 2×2 grid closure.
- A 6-entry bug catalog spanning training-loop, data-contract, inference-template, and cross-notebook-drift failure modes.

The 5 claims are chosen so that a real ICLR reviewer would have non-trivial things to say about each. The demo run produces those attacks live.

---

## Verified live run

A real run captured on **2026-05-13 08:59 UTC** with `x-ai/grok-4.3` via OpenRouter, with semantic dedup enabled:

| Metric | Value |
|---|---|
| Claims reviewed | 5 |
| Personas | 4 |
| API calls (parallel, 8 workers) | 20 |
| Wall clock | 49.2s |
| Findings (total, all severities) | 56 |
| High-severity raw (≥ 4) | 21 |
| **High-severity after dedup** | **10 (11 folded)** |
| Cost (OpenRouter) | ≈ $0.50 |

Every claim returned 🟠 **MAJOR REVISION**. The dedup pass collapsed 11 near-duplicate attacks into 10 representatives — most often a single missing-citation issue raised independently by multiple personas across adjacent claims (e.g., the TOFU citation gap surfaced by `related_work` on both CL-004 and CL-009). Real attacks Grok 4.3 produced (representative after merge):

- **`CL-004` / methodology — L4 50-sample fine-tune strawman threat.** The recovery-FT threat model is contrived: a real attacker doesn't have exactly 50 deprecated-API exemplars; the +17pp lift is an artifact of an over-powered, non-realistic attacker.
- **`CL-004` / related_work — Recovery FT result recycles TOFU attack.** _Also reported on CL-009/related_work._ The L4 50-sample finding directly replicates Maini et al. 2024 (TOFU) relearning-attack numbers; Related Work remains TODO.
- **`CL-005` / methodology — λ grid too coarse to support null claim.** _Also reported on CL-005/scope, CL-005/stats, CL-009/stats._ The 24-combo sweep never tested the informative λ ≤ 0.05 band; declaring a method-class null on a coarse grid is unsupported.
- **`CL-005` / related_work — Model-editing literature omitted for TV method.** _Also reported on CL-008/related_work._ ROME / MEMIT / MEND already documented decoder-collapse vs. representation-survival; CL-005 reads as rediscovery without engaging the closest prior art.
- **`CL-007` / methodology — Rank orderings driven by degenerate generation.** _Also reported on CL-008/methodology._ The discriminative-power claim hinges on TV-Fisher's 0% L1, but EXP-006 rev3 already showed TV-Fisher's outputs are degenerate; the ranking measures decoder collapse, not unlearning.

Full transcript and post-run `INBOX.md` snapshot in [`sample_outputs/`](./sample_outputs/).

---

## Setup

```powershell
cd Submission
pip install -r requirements.txt
```

`redteam` supports two reasoning backends. Set at least one of:

- **Anthropic — Claude Agent SDK in single-turn / no-tools mode** (preferred when available):
  ```powershell
  $env:ANTHROPIC_API_KEY = "sk-ant-..."
  ```
  Why the SDK and not the raw `messages.create()` endpoint: the SDK transparently handles prompt caching of the heavy shared system prompt (paper + claims ledger + linked EXPs + ADRs + bug catalog) across the 20 persona calls in a single run. Tools are explicitly disabled (`allowed_tools=[]`, `max_turns=1`) — this is *not* using the SDK as an agent, it's using it as a caching-aware reasoning endpoint with the same persona-loop pattern intended for future tool-augmented personas (e.g., a `verifier` persona that re-runs a quoted statistic).
- **OpenRouter (any model OpenRouter exposes — Claude, GPT, Grok, open-weights):**
  ```powershell
  $env:OPENROUTER_API_KEY = "sk-or-..."
  ```

If both are set, the Anthropic backend wins (cheapest + native caching). Override with `--backend openrouter`.

If neither is set, run with `--mock` for an offline demo against canned attacks.

**`.env` files are auto-loaded.** The CLI looks for a `.env` next to the package (`Submission/.env`) and in the current working directory; any keys set there are merged into the environment before backend selection. A template lives at `Submission/.env.example`. Real env vars always win over `.env` values.

---

## Quick start

```powershell
# List the four reviewer personas:
python -m redteam list-personas

# Show the claims that would be reviewed:
python -m redteam list-claims

# Offline demo against canned attacks (no API key needed):
python -m redteam review --mock

# Live review on Anthropic (auto-detected if $env:ANTHROPIC_API_KEY is set):
python -m redteam review

# OpenRouter with Grok 4.3 (the model the verified live run used):
python -m redteam review --backend openrouter --model "x-ai/grok-4.3"

# Single claim, single persona (cheap, fast iteration — ~$0.03):
python -m redteam review --claim CL-005 --persona methodology
```

After a run:
- `sample_project\outputs\redteam\redteam_<ts>.md` — the structured report.
- `sample_project\research_pm\INBOX.md` — appended with one `IN-NNN` per high-severity finding.

---

## CLI reference

```
redteam [review | list-personas | list-claims] [options]

  --project PATH         Path to a Quill-style project (default: ./sample_project)
  --claim CL-NNN         Restrict to specific claim ids (repeatable)
  --persona KEY          Restrict to specific persona keys (repeatable)
  --backend KIND         auto (default) | anthropic | openrouter
  --model NAME           Override the backend's default model
  --workers N            Concurrent persona workers (default: 8)
  --out PATH             Report directory (default: <project>/outputs/redteam/)
  --no-inbox             Skip patching INBOX.md
  --no-dedup             Disable semantic dedup; emit every finding raw
  --mock                 Use canned offline findings (no API calls)
```

---

## Package layout

```
Submission/
├── README.md             # this file
├── IDEAS.md              # the three-ideas writeup
├── ARCHITECTURE.md       # Quill PM backbone + tool internals
├── requirements.txt
├── .env / .env.example   # paste your API key here
├── redteam/              # the Python package
│   ├── __main__.py       # python -m redteam
│   ├── cli.py            # argparse, progress, summary
│   ├── parser.py         # CLAIMS.md / EXP-NNN / ADR-NNN parser → ProjectContext
│   ├── personas.py       # 4 reviewer personas (lens + base instructions)
│   ├── runner.py         # parallel (claim × persona) dispatch via asyncio
│   ├── backends.py       # AnthropicBackend | OpenRouterBackend
│   ├── aggregator.py     # rank, dedupe, severity bands
│   ├── writer.py         # markdown report + INBOX.md patcher
│   └── mock_responses.py # canned offline findings for --mock
├── sample_project/       # the demo substrate (curated CodeMemoryLab slice)
│   └── research_pm/
│       ├── CHARTER.md
│       ├── STATE.md
│       ├── ROADMAP.md
│       ├── BACKLOG.md
│       ├── INBOX.md
│       ├── bug_catalog.md
│       ├── experiments/
│       ├── decisions/
│       └── paper/
│           ├── CLAIMS.md
│           └── draft.md
└── sample_outputs/       # captured run artifacts (Grok 4.3, 2026-05-13)
    ├── grok-4.3_full_review.md
    ├── INBOX_after_redteam.md
    └── README.md
```

---

## Key design choices

1. **Claims-as-data, not prose.** `redteam` only works because the project keeps `CL-NNN` as discrete rows with explicit `backing:` fields (see [ARCHITECTURE.md](./ARCHITECTURE.md) for how the Quill backbone makes this possible). The four personas each attack the *same row*, not a passage of free text — so attacks ground in specific assertions.
2. **Shared heavy context, light per-call prompt.** The system prompt carries the paper draft, full claims ledger, linked experiments, and ADRs. Each persona call differs only in lens text + the single claim. On the Anthropic backend, the SDK automatically prompt-caches the heavy context across calls.
3. **Two-backend abstraction.** `backends.Backend` exposes a single async `call(system_prompt, user_prompt, model)` method. `AnthropicBackend` uses `claude_agent_sdk.query()`; `OpenRouterBackend` uses `openai.AsyncOpenAI` with `base_url=https://openrouter.ai/api/v1`. Adding a third backend is one file.
4. **Reasoning-only.** Tools are disabled on the Anthropic backend (`allowed_tools=[]`, `permission_mode='bypassPermissions'`), and the OpenRouter backend doesn't expose tools to begin with. The agent reasons over the context and emits structured JSON — nothing else.
5. **High-severity findings go back into the PM.** The point of writing into `INBOX.md` is that the next session of work picks them up via the same two-queue protocol the rest of the project already uses. The red-team is not a one-off audit; it's a continuous discipline lever.
6. **Semantic dedup of high-severity findings.** Parallel personas frequently surface the *same* underlying attack from different lenses — e.g., `methodology` and `related_work` both attacking a missing TOFU/WHP citation across adjacent claims. The aggregator (`aggregator.cluster_findings`) collapses these via a hybrid Jaccard + rare-anchor-token rule (no embeddings, no extra API calls — deterministic and instant). A merged representative keeps the highest-severity finding's text and unions evidence; both the report and the `IN-` item record the collapsed origins under `also_reported_on:` so the audit trail is intact. Pass `--no-dedup` to see the raw output. The CLI summary prints `High-severity N (≥4) — deduped from M (K folded)` when collapses happen.
7. **Personas encode reviewer prior knowledge as a feature, not a leak.** The `related_work` lens explicitly names TOFU, WHP, ROME, MEMIT, MEND because that's the closest prior art to the demo substrate; a real reviewer-2 holds those references in their head. Two consequences: (a) if a paper *already* cites all five, the persona is forced by the severity rubric to return a sev=1 nitpick acknowledging the citations — try it by running against a hand-edited `CLAIMS.md` with citations added; (b) for a *different* research project, the personas should be customized — see ARCHITECTURE.md §3 for the persona-config story.

---

## Troubleshooting

**`No findings` on a live run.** The model returned a response but no `<finding>` block was found in the output. Usually one of: rate-limit, output-truncation, or a model that's not following the format (some smaller models on OpenRouter struggle with the structured output requirement). Retry, or fall back to `x-ai/grok-4.3` / `anthropic/claude-sonnet-4.5` which were both tested and reliable.

**`ANTHROPIC_API_KEY not set ... or OPENROUTER_API_KEY`.** Either set one in `.env` / your shell, or run with `--mock` for an offline demo.

**Em-dash crash on Windows console.** Cannot happen — `cli.py` reconfigures stdout to UTF-8 at startup. If you see one, you're probably invoking the package via a stale Python interpreter; ensure `python -m redteam` is the entry point.

**Stale `IN-` items after a test run.** A re-run will append new `IN-NNN` items (numbered after the last existing one). To start fresh, restore `sample_project/research_pm/INBOX.md` to its three-item state (the file ships with `IN-042`, `IN-043`, `IN-044` only) and delete `sample_project/outputs/`.

---

## What this would look like in production

The current build is the smallest thing that demonstrates the loop. Natural extensions in [ARCHITECTURE.md §3](./ARCHITECTURE.md):

- **Continuous mode** — re-attack only claims whose backing changed since last run (diff `CLAIMS.md` + linked EXPs against prior report timestamp).
- **Closed-loop claim updates** — when an `IN-` item is resolved, verify the matching `CL-NNN` row actually changed in `CLAIMS.md` before marking resolved; only then does the audit loop become bidirectional rather than one-way.
- **Reviewer memory** — persist past findings; surface "this attack was filed and resolved; here's what landed."
- **Cross-project priors** — with multiple Quill projects, personas draw on a shared library of past attacks.
- **Author rebuttal mode** — after findings land, generate the *author's* rebuttal for each — the reviewer-2 ↔ author loop, simulated.

### Right surfaces (productization)

The CLI is the right surface for **today** because the artifact under review is a filesystem (`research_pm/` directory with `CLAIMS.md`, EXPs, ADRs) and the consumer of the output is the same agent loop that's already operating on those files. Wrapping that in a web UI would be friction.

The right surface scales with how the findings get consumed:

- **CLI / file-write back to `INBOX.md`** (current) — the agent loop is the consumer. The reviewer-2 findings show up in the same queue the agent already polls. Surface stays out of the way.
- **Slack daemon, on milestone events** — when the PM's `STATE.md` says a milestone is closing (e.g., "MS-12 arxiv submission" — the milestone the demo's `IN-044` blocks), fire redteam automatically and DM the human with the top-3 high-severity findings + a "approve to file as IN-NNN" button. This is where the human-attention bottleneck actually lives: not in *running* the review, but in *deciding* what's worth filing. Slack is right here because it's interrupt-class for a once-per-milestone event.
- **IDE / Cursor inline** — for the moment when a researcher edits `paper/draft.md` and inserts a `[CL-NNN]` tag, run the matching `CL-NNN` review on save and show the top finding as a margin annotation. This is the right surface when the unit of work is a sentence, not a milestone.
- **Web dashboard** — only meaningful with cross-project priors. Use case: "across our 7 Quill projects, the `related_work` persona has filed 3 missing-TOFU-citation findings in the last month; the methodology persona has flagged 5 missing-controls issues across unrelated papers. What's drifting in our lab's process?" Aggregation is a web problem, not a CLI one.

The wrong surface is a standalone "paper grader" web app: it severs the loop. The product only matters if the findings flow back into the same project state the agent is already operating on.

---

## License

Released under the [MIT License](LICENSE).
