"""Command-line entry point for redteam."""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

from redteam.aggregator import aggregate
from redteam.parser import load_project
from redteam.personas import PERSONAS
from redteam.runner import MAX_WORKERS, TaskResult, run_review
from redteam.writer import write_report


def _load_dotenv() -> list[Path]:
    """Merge any `.env` files found near the package or CWD into os.environ.

    Existing environment variables win; .env is only used to fill gaps.
    Returns the list of .env files that were loaded.
    """
    pkg_root = Path(__file__).resolve().parent.parent  # Submission/
    candidates = [
        Path.cwd() / ".env",
        pkg_root / ".env",
    ]
    seen: set[Path] = set()
    loaded: list[Path] = []
    for path in candidates:
        path = path.resolve()
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and not os.environ.get(key):
                os.environ[key] = value
        loaded.append(path)
    return loaded


def _format_status_line(done: int, total: int, tr: TaskResult, sev_max: int) -> str:
    bar_width = 18
    filled = int(bar_width * done / max(total, 1))
    bar = "█" * filled + "·" * (bar_width - filled)
    sev = f"sev≤{sev_max}" if sev_max else "no findings"
    err = " ⚠️" if tr.error else ""
    return (
        f"  [{bar}] {done:>2}/{total:>2}  "
        f"{tr.claim_id} × {tr.persona_key:<13} → {len(tr.findings)} finding(s) "
        f"({sev}, {tr.latency_ms} ms){err}"
    )


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="redteam",
        description=(
            "Adversarial reviewer-2 agent for Quill-style research projects. "
            "Spawns 4 reviewer personas in parallel against each claim and writes "
            "a structured report + IN-NNN inbox items for high-severity attacks."
        ),
    )
    p.add_argument(
        "command",
        choices=["review", "list-personas", "list-claims"],
        nargs="?",
        default="review",
        help="What to do (default: review).",
    )
    p.add_argument(
        "--project",
        type=Path,
        default=Path("sample_project"),
        help="Path to a Quill-style project root (contains research_pm/).",
    )
    p.add_argument(
        "--claim",
        action="append",
        default=[],
        help="Restrict to specific CL-NNN ids (repeatable).",
    )
    p.add_argument(
        "--persona",
        action="append",
        default=[],
        choices=[p.key for p in PERSONAS],
        help="Restrict to specific persona keys (repeatable).",
    )
    p.add_argument(
        "--backend",
        choices=["auto", "anthropic", "openrouter"],
        default="auto",
        help=(
            "Reasoning backend. 'auto' (default) prefers ANTHROPIC_API_KEY, "
            "else OPENROUTER_API_KEY."
        ),
    )
    p.add_argument(
        "--model",
        default=None,
        help=(
            "Override the backend's default model id. Examples: "
            "'claude-sonnet-4-6' (Anthropic) or 'anthropic/claude-sonnet-4.5', "
            "'x-ai/grok-3-mini' (OpenRouter)."
        ),
    )
    p.add_argument(
        "--workers",
        type=int,
        default=MAX_WORKERS,
        help=f"Concurrent persona workers (default: {MAX_WORKERS}).",
    )
    p.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Report output directory (default: <project>/outputs/redteam/).",
    )
    p.add_argument(
        "--no-inbox",
        action="store_true",
        help="Skip patching IN-NNN items into INBOX.md.",
    )
    p.add_argument(
        "--mock",
        action="store_true",
        help="Use canned offline findings (no API calls). Designed for the demo.",
    )
    p.add_argument(
        "--no-dedup",
        action="store_true",
        help=(
            "Disable semantic dedup of high-severity findings. Default behavior "
            "clusters near-duplicate attacks across personas/claims and emits one "
            "IN- item per cluster; pass this flag to emit every finding raw."
        ),
    )
    return p


def _force_utf8_stdio() -> None:
    """Windows consoles default to cp1252 which crashes on em-dashes / box chars."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name)
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:  # noqa: BLE001
                pass


def main(argv: list[str] | None = None) -> int:
    _force_utf8_stdio()
    loaded_envs = _load_dotenv()
    args = build_arg_parser().parse_args(argv)
    project = args.project.resolve()
    if not (project / "research_pm").is_dir():
        print(
            f"[redteam] error: no research_pm/ under {project}. "
            f"Pass --project <path>.",
            file=sys.stderr,
        )
        return 2

    ctx = load_project(project)

    if args.command == "list-personas":
        print("Reviewer personas:")
        for p in PERSONAS:
            print(f"  - {p.key:<13} — {p.name}: {p.one_liner}")
        return 0

    if args.command == "list-claims":
        print(f"Claims found in {project / 'research_pm' / 'paper' / 'CLAIMS.md'}:")
        if not ctx.claims:
            print("  (none)")
        for c in ctx.claims:
            print(
                f"  - {c.id:<7} [{c.status:<16}] {c.section:<20} "
                f"linked: {','.join(c.linked_exp_ids) or '-'}"
            )
        return 0

    # command == "review"
    if not ctx.claims:
        print(
            "[redteam] error: no claims found. "
            f"Check {project / 'research_pm' / 'paper' / 'CLAIMS.md'}.",
            file=sys.stderr,
        )
        return 2

    print()
    print(f"  redteam — adversarial pre-submission review")
    print(f"  ────────────────────────────────────────────")
    print(f"  project   {project}")
    print(f"  mode      {'MOCK (offline)' if args.mock else 'LIVE'}")
    if not args.mock:
        print(f"  backend   {args.backend}")
    print(f"  claims    {len(args.claim) or len(ctx.claims)}")
    print(f"  personas  {len(args.persona) or len(PERSONAS)}")
    print(f"  workers   {args.workers}")
    if loaded_envs:
        print(f"  .env      {', '.join(p.as_posix() for p in loaded_envs)}")
    print()
    print(f"  Dispatching reviewer personas...")

    started = time.time()

    def on_progress(done: int, total: int, tr: TaskResult) -> None:
        sev_max = max((f.severity for f in tr.findings), default=0)
        print(_format_status_line(done, total, tr, sev_max), flush=True)

    backend_label = "mock"
    model_label = "mock"

    if args.mock:
        from redteam.mock_responses import mock_run_review

        results = mock_run_review(
            ctx,
            claim_filter=args.claim or None,
            persona_filter=args.persona or None,
            on_progress=on_progress,
        )
    else:
        try:
            results, backend, model_label = run_review(
                ctx,
                claim_filter=args.claim or None,
                persona_filter=args.persona or None,
                backend_choice=args.backend,
                model=args.model,
                max_workers=args.workers,
                on_progress=on_progress,
            )
            backend_label = backend.describe()
        except RuntimeError as exc:
            print(f"\n[redteam] {exc}", file=sys.stderr)
            return 2

    elapsed = time.time() - started
    report = aggregate(results, dedup=not args.no_dedup)

    out_dir = args.out or (project / "outputs" / "redteam")
    report_path, new_inbox_ids = write_report(
        ctx,
        report,
        out_dir=out_dir,
        model=f"{backend_label} / {model_label}",
        elapsed_s=elapsed,
        patch_inbox_flag=not args.no_inbox,
    )

    print()
    print(f"  Verdict")
    print(f"  ────────────────────────────────────────────")
    for cr in report.claims_ranked:
        print(f"  {cr.claim_id:<7} {cr.severity_band:<22} ({len(cr.findings)} findings)")
    print()
    print(f"  Findings           {report.total_findings}")
    if report.dedup_enabled and report.dedup_collapsed > 0:
        print(
            f"  High-severity      {len(report.high_severity_findings)} (≥4) "
            f"— deduped from {len(report.high_severity_raw)} "
            f"({report.dedup_collapsed} folded)"
        )
    else:
        print(
            f"  High-severity      {len(report.high_severity_findings)} (≥4)"
            f"{'  (dedup off)' if not report.dedup_enabled else ''}"
        )
    if report.total_errors:
        print(f"  Errors             {report.total_errors}")
    print(f"  Elapsed            {elapsed:.1f}s")
    print(f"  Backend            {backend_label}")
    print(f"  Model              {model_label}")
    print(f"  Report             {report_path}")
    if new_inbox_ids:
        print(f"  New inbox items    {', '.join(new_inbox_ids)}")
        print(f"    → {(project / 'research_pm' / 'INBOX.md').as_posix()}")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
