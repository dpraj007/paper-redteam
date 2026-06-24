"""Report writer + INBOX.md patcher."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from redteam.aggregator import Report
from redteam.parser import ProjectContext
from redteam.personas import PERSONAS
from redteam.runner import Finding


def _persona_name(key: str) -> str:
    for p in PERSONAS:
        if p.key == key:
            return p.name
    return key


def render_report(
    ctx: ProjectContext, report: Report, *, model: str, elapsed_s: float
) -> str:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: list[str] = []
    lines.append(f"# redteam review — {ctx.project_root.name}")
    lines.append("")
    lines.append(f"- generated: `{now}`")
    lines.append(f"- model: `{model}`")
    lines.append(f"- elapsed: `{elapsed_s:.1f}s`")
    lines.append(f"- claims reviewed: `{len(report.claim_reports)}`")
    lines.append(
        f"- findings: `{report.total_findings}` "
        f"({len(report.high_severity_findings)} high-severity)"
    )
    if report.total_errors:
        lines.append(f"- ⚠️ errors: `{report.total_errors}`")
    lines.append("")

    lines.append("## Verdict by claim")
    lines.append("")
    lines.append("| Claim | Verdict | Findings | Max severity |")
    lines.append("|---|---|---|---|")
    for cr in report.claims_ranked:
        lines.append(
            f"| `{cr.claim_id}` | {cr.severity_band} | {len(cr.findings)} | "
            f"{cr.max_severity} |"
        )
    lines.append("")

    if report.high_severity_findings:
        lines.append("## High-severity attacks (severity ≥ 4)")
        lines.append("")
        blurb = (
            "These are the findings that would block accept at ICLR / NeurIPS. "
            "They become IN-NNN items in your project inbox."
        )
        if report.dedup_enabled and report.dedup_collapsed > 0:
            blurb += (
                f" Semantic dedup folded {report.dedup_collapsed} near-duplicate "
                f"finding(s) into representatives below — each merged cluster "
                f"lists its origin (claim_id/persona) pairs under "
                f"**Also reported on**."
            )
        lines.append(blurb)
        lines.append("")
        for i, f in enumerate(report.high_severity_findings, start=1):
            lines.append(
                f"### {i}. `{f.claim_id}` — {f.title} "
                f"_(severity {f.severity}, {_persona_name(f.persona)})_"
            )
            lines.append("")
            lines.append(f"**Attack.** {f.attack}")
            lines.append("")
            lines.append(f"**Proposed mitigation.** {f.mitigation}")
            if f.evidence_cited:
                cited = ", ".join(f"`{x}`" for x in f.evidence_cited)
                lines.append("")
                lines.append(f"**Evidence cited.** {cited}")
            if f.merged_from and len(f.merged_from) > 1:
                also = ", ".join(f"`{o}`" for o in f.merged_from)
                lines.append("")
                lines.append(f"**Also reported on.** {also}")
            lines.append("")

    lines.append("## Per-claim detail")
    lines.append("")
    for cr in report.claims_ranked:
        claim = ctx.claim_by_id(cr.claim_id)
        claim_text = claim.claim if claim else ""
        lines.append(f"### `{cr.claim_id}` — {cr.severity_band}")
        lines.append("")
        if claim_text:
            lines.append(f"> {claim_text}")
            lines.append("")
        if cr.errors:
            for err in cr.errors:
                lines.append(f"- ⚠️ persona error: {err}")
            lines.append("")
        if not cr.findings:
            lines.append("_No findings._")
            lines.append("")
            continue
        for f in cr.findings:
            sev_emoji = {5: "🔴", 4: "🟠", 3: "🟡", 2: "🟢", 1: "⚪"}.get(f.severity, "⚫")
            lines.append(
                f"- {sev_emoji} **sev {f.severity}** _({_persona_name(f.persona)})_ "
                f"— **{f.title}**"
            )
            lines.append(f"  - attack: {f.attack}")
            lines.append(f"  - mitigation: {f.mitigation}")
            if f.evidence_cited:
                lines.append(
                    f"  - cites: {', '.join('`' + x + '`' for x in f.evidence_cited)}"
                )
        lines.append("")

    return "\n".join(lines) + "\n"


_INBOX_HEADER = "# INBOX"
_IN_ITEM = re.compile(r"^\*\*\[IN-(\d{3})\]\*\*", re.MULTILINE)


def next_inbox_id(inbox_md: str) -> int:
    """Return the next free IN-NNN integer."""
    existing = [int(m.group(1)) for m in _IN_ITEM.finditer(inbox_md)]
    return (max(existing) + 1) if existing else 1


def render_inbox_items(
    report: Report, *, start_id: int, report_path: Path
) -> tuple[str, list[str]]:
    """Render IN- markdown blocks and return (rendered, list_of_new_ids)."""
    if not report.high_severity_findings:
        return "", []
    today = dt.datetime.now().strftime("%Y-%m-%d")
    blocks: list[str] = []
    ids: list[str] = []
    next_id = start_id
    for f in report.high_severity_findings:
        in_id = f"IN-{next_id:03d}"
        next_id += 1
        ids.append(in_id)
        also_line = ""
        if f.merged_from and len(f.merged_from) > 1:
            also_line = f"- also_reported_on: {', '.join(f.merged_from)}\n"
        blocks.append(
            f"\n---\n\n"
            f"**[{in_id}]** type: review • opened: {today} • status: open • "
            f"source: redteam\n\n"
            f"- ask: [{f.claim_id} • {_persona_name(f.persona)} • severity {f.severity}] "
            f"{f.attack}\n"
            f"- why_blocking: high-severity claim attack found by automated pre-submission "
            f"red team. Reviewer would likely block accept until addressed.\n"
            f"- proposed_mitigation: {f.mitigation}\n"
            f"- evidence_cited: {', '.join(f.evidence_cited) or '(none)'}\n"
            f"{also_line}"
            f"- report: `{report_path.as_posix()}`\n"
            f"- answer:\n"
        )
    return "\n".join(blocks), ids


def patch_inbox(inbox_path: Path, new_blocks: str) -> None:
    if not new_blocks:
        return
    if not inbox_path.is_file():
        inbox_path.write_text(_INBOX_HEADER + "\n" + new_blocks, encoding="utf-8")
        return
    existing = inbox_path.read_text(encoding="utf-8").rstrip()
    inbox_path.write_text(existing + "\n" + new_blocks, encoding="utf-8")


def write_report(
    ctx: ProjectContext,
    report: Report,
    *,
    out_dir: Path,
    model: str,
    elapsed_s: float,
    patch_inbox_flag: bool = True,
) -> tuple[Path, list[str]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = out_dir / f"redteam_{ts}.md"
    report_path.write_text(
        render_report(ctx, report, model=model, elapsed_s=elapsed_s),
        encoding="utf-8",
    )

    new_ids: list[str] = []
    if patch_inbox_flag and report.high_severity_findings:
        inbox_path = ctx.project_root / "research_pm" / "INBOX.md"
        existing_inbox = (
            inbox_path.read_text(encoding="utf-8") if inbox_path.is_file() else ""
        )
        blocks, new_ids = render_inbox_items(
            report, start_id=next_inbox_id(existing_inbox), report_path=report_path
        )
        patch_inbox(inbox_path, blocks)

    return report_path, new_ids
