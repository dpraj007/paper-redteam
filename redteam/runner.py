"""Parallel persona invocation against the chosen reasoning backend.

Each (claim × persona) pair becomes a single `Backend.call(...)` with:
- `system_prompt`: BASE_INSTRUCTIONS + persona lens + heavy shared context
  (paper draft, full claims ledger, linked EXPs, linked ADRs, bug catalog).
  On the Anthropic backend the SDK reuses prompt caching automatically when
  the same shared context recurs across calls.
- `user_prompt`: the single claim under review.

The Anthropic backend uses the Claude Agent SDK (subprocess to the Claude Code
binary). The OpenRouter backend uses the openai SDK against
`https://openrouter.ai/api/v1`. See `backends.py` for selection rules.
"""

from __future__ import annotations

import asyncio
import json
import re
import time
from dataclasses import dataclass, field

from redteam.backends import (
    DEFAULT_ANTHROPIC_MODEL,
    DEFAULT_OPENROUTER_MODEL,
    Backend,
    OpenRouterBackend,
    pick_backend,
)
from redteam.parser import Claim, ProjectContext
from redteam.personas import (
    BASE_INSTRUCTIONS,
    PERSONAS,
    Persona,
    build_persona_prompt,
)


# Per-backend default model, exposed for the CLI to display.
DEFAULT_MODEL = DEFAULT_ANTHROPIC_MODEL
MAX_WORKERS = 8


@dataclass
class Finding:
    claim_id: str
    persona: str
    severity: int
    title: str
    attack: str
    mitigation: str
    evidence_cited: list[str] = field(default_factory=list)
    raw_block: str = ""
    # Populated by the dedup pass in aggregator.py. Empty for standalone findings.
    # Format: "CL-NNN/persona_key" for each finding collapsed into this representative.
    merged_from: list[str] = field(default_factory=list)


@dataclass
class TaskResult:
    claim_id: str
    persona_key: str
    findings: list[Finding] = field(default_factory=list)
    error: str | None = None
    latency_ms: int = 0
    raw_text: str = ""


FINDING_BLOCK = re.compile(r"<finding>\s*(\{.*?\})\s*</finding>", re.DOTALL)


def extract_findings(raw_text: str, claim_id: str, persona_key: str) -> list[Finding]:
    out: list[Finding] = []
    for m in FINDING_BLOCK.finditer(raw_text):
        block = m.group(1)
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        try:
            out.append(
                Finding(
                    claim_id=claim_id,
                    persona=persona_key,
                    severity=int(data.get("severity", 0)),
                    title=str(data.get("title", "")).strip(),
                    attack=str(data.get("attack", "")).strip(),
                    mitigation=str(data.get("mitigation", "")).strip(),
                    evidence_cited=[str(x) for x in data.get("evidence_cited", []) or []],
                    raw_block=block,
                )
            )
        except (TypeError, ValueError):
            continue
    return out


def build_shared_context(ctx: ProjectContext, claim: Claim) -> str:
    """Heavy shared context appended to the system prompt for every persona call."""
    linked_exps = [
        ctx.experiments[eid] for eid in claim.linked_exp_ids if eid in ctx.experiments
    ]
    linked_adrs = [
        (aid, ctx.decisions[aid]) for aid in claim.linked_adr_ids if aid in ctx.decisions
    ]

    pieces = [
        "----- PAPER DRAFT -----",
        ctx.draft or "(empty)",
        "",
        "----- FULL CLAIMS LEDGER -----",
        "\n".join(f"## {c.id}\n{c.raw}" for c in ctx.claims),
        "",
    ]
    if linked_exps:
        pieces += ["----- LINKED EXPERIMENTS -----"]
        for exp in linked_exps:
            pieces += [f"### {exp.id} — {exp.title}", exp.body, ""]
    if linked_adrs:
        pieces += ["----- LINKED DECISIONS (ADRs) -----"]
        for aid, body in linked_adrs:
            pieces += [f"### {aid}", body, ""]
    if ctx.bug_catalog:
        pieces += [
            "----- BUG CATALOG (context for methodology) -----",
            ctx.bug_catalog,
        ]
    return "\n".join(pieces)


def format_claim_block(claim: Claim) -> str:
    return (
        f"id: {claim.id}\n"
        f"status: {claim.status}\n"
        f"section: {claim.section}\n"
        f'claim: "{claim.claim}"\n'
        f"backing: {claim.backing}\n"
        f"needed: {claim.needed}\n"
        f"if_refuted: {claim.if_refuted}\n"
    )


def _build_system_prompt(persona: Persona, shared_context: str) -> str:
    return BASE_INSTRUCTIONS + "\n\n" + persona.lens + "\n\n" + shared_context


async def _run_one_async(
    backend: Backend,
    ctx: ProjectContext,
    claim: Claim,
    persona: Persona,
    *,
    model: str,
    semaphore: asyncio.Semaphore,
) -> TaskResult:
    user_prompt = build_persona_prompt(persona, format_claim_block(claim))
    system_prompt = _build_system_prompt(persona, build_shared_context(ctx, claim))

    started = time.time()
    async with semaphore:
        result = await backend.call(
            system_prompt=system_prompt, user_prompt=user_prompt, model=model
        )
    raw_text = result.text
    error = result.error
    findings = extract_findings(raw_text, claim.id, persona.key) if not error else []
    return TaskResult(
        claim_id=claim.id,
        persona_key=persona.key,
        findings=findings,
        error=error,
        latency_ms=int((time.time() - started) * 1000),
        raw_text=raw_text,
    )


async def _run_review_async(
    backend: Backend,
    ctx: ProjectContext,
    claims: list[Claim],
    personas: list[Persona],
    *,
    model: str,
    max_workers: int,
    on_progress,
) -> list[TaskResult]:
    semaphore = asyncio.Semaphore(max_workers)
    tasks = [
        _run_one_async(backend, ctx, c, p, model=model, semaphore=semaphore)
        for c in claims
        for p in personas
    ]
    total = len(tasks)
    results: list[TaskResult] = []
    done = 0
    for coro in asyncio.as_completed(tasks):
        tr = await coro
        results.append(tr)
        done += 1
        if on_progress:
            on_progress(done, total, tr)
    return results


def resolve_default_model(backend_choice: str, explicit_model: str | None) -> str:
    if explicit_model:
        return explicit_model
    if backend_choice == "openrouter":
        return DEFAULT_OPENROUTER_MODEL
    return DEFAULT_ANTHROPIC_MODEL


def run_review(
    ctx: ProjectContext,
    claim_filter: list[str] | None = None,
    persona_filter: list[str] | None = None,
    *,
    backend_choice: str = "auto",
    model: str | None = None,
    max_workers: int = MAX_WORKERS,
    on_progress=None,
) -> tuple[list[TaskResult], Backend, str]:
    """Sync entry point: pick backend, dispatch (claim × persona) tasks in parallel.

    Returns (results, backend, resolved_model).
    """
    claims = ctx.claims
    if claim_filter:
        claims = [c for c in claims if c.id in claim_filter]
    personas = PERSONAS
    if persona_filter:
        personas = [p for p in personas if p.key in persona_filter]

    if not claims:
        raise ValueError("No claims to review (after filter).")
    if not personas:
        raise ValueError("No personas to run (after filter).")

    backend = pick_backend(backend_choice)
    # If the user passed an explicit model, honor it; otherwise pick per backend.
    if model:
        resolved_model = model
    elif isinstance(backend, OpenRouterBackend):
        resolved_model = DEFAULT_OPENROUTER_MODEL
    else:
        resolved_model = DEFAULT_ANTHROPIC_MODEL

    results = asyncio.run(
        _run_review_async(
            backend,
            ctx,
            claims,
            personas,
            model=resolved_model,
            max_workers=max_workers,
            on_progress=on_progress,
        )
    )
    return results, backend, resolved_model
