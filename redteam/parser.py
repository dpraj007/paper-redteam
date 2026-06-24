"""Parser for Quill-style research_pm/ artifacts."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Claim:
    id: str
    status: str = ""
    section: str = ""
    claim: str = ""
    backing: str = ""
    needed: str = ""
    if_refuted: str = ""
    raw: str = ""

    @property
    def linked_exp_ids(self) -> list[str]:
        return sorted(set(re.findall(r"EXP-\d{3}", self.backing + " " + self.raw)))

    @property
    def linked_adr_ids(self) -> list[str]:
        return sorted(set(re.findall(r"ADR-\d{3}", self.backing + " " + self.raw)))


@dataclass
class Experiment:
    id: str
    title: str = ""
    status: str = ""
    body: str = ""
    path: Path | None = None


@dataclass
class ProjectContext:
    project_root: Path
    charter: str = ""
    state: str = ""
    roadmap: str = ""
    draft: str = ""
    claims: list[Claim] = field(default_factory=list)
    experiments: dict[str, Experiment] = field(default_factory=dict)
    decisions: dict[str, str] = field(default_factory=dict)
    bug_catalog: str = ""

    def claim_by_id(self, claim_id: str) -> Claim | None:
        for c in self.claims:
            if c.id == claim_id:
                return c
        return None


_CLAIM_HEADER = re.compile(r"^##\s+(CL-\d{3})\s*$", re.MULTILINE)
_BULLET = re.compile(r"^-\s+([a-z_]+):\s*(.+)$", re.MULTILINE)


def parse_claims(claims_md: str) -> list[Claim]:
    """Split a CLAIMS.md file by `## CL-NNN` headers and extract bullet fields."""
    claims: list[Claim] = []
    matches = list(_CLAIM_HEADER.finditer(claims_md))
    for i, m in enumerate(matches):
        claim_id = m.group(1)
        body_start = m.end()
        body_end = matches[i + 1].start() if i + 1 < len(matches) else len(claims_md)
        body = claims_md[body_start:body_end]
        fields = {key: val.strip() for key, val in _BULLET.findall(body)}
        # The "claim" field is the prose assertion in quotes; preserve quotes if present.
        claim_text = fields.get("claim", "").strip().strip('"').strip("'").strip()
        claims.append(
            Claim(
                id=claim_id,
                status=fields.get("status", ""),
                section=fields.get("section", ""),
                claim=claim_text,
                backing=fields.get("backing", ""),
                needed=fields.get("needed", ""),
                if_refuted=fields.get("if_refuted", ""),
                raw=body.strip(),
            )
        )
    return claims


_EXP_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def parse_experiment(path: Path) -> Experiment:
    text = path.read_text(encoding="utf-8")
    fm_match = _EXP_FRONTMATTER.search(text)
    fields = {}
    if fm_match:
        for line in fm_match.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fields[k.strip()] = v.strip()
    exp_id = fields.get("id") or path.stem.split("-")[0] + "-" + path.stem.split("-")[1]
    return Experiment(
        id=exp_id,
        title=fields.get("title", ""),
        status=fields.get("status", ""),
        body=text,
        path=path,
    )


def load_project(project_root: Path) -> ProjectContext:
    """Walk a Quill-style research_pm/ directory and return a ProjectContext."""
    root = project_root.resolve()
    rpm = root / "research_pm"
    if not rpm.is_dir():
        raise FileNotFoundError(f"research_pm/ not found under {root}")

    ctx = ProjectContext(project_root=root)

    def _safe_read(p: Path) -> str:
        return p.read_text(encoding="utf-8") if p.is_file() else ""

    ctx.charter = _safe_read(rpm / "CHARTER.md")
    ctx.state = _safe_read(rpm / "STATE.md")
    ctx.roadmap = _safe_read(rpm / "ROADMAP.md")
    ctx.bug_catalog = _safe_read(rpm / "bug_catalog.md")
    ctx.draft = _safe_read(rpm / "paper" / "draft.md")

    claims_md = _safe_read(rpm / "paper" / "CLAIMS.md")
    ctx.claims = parse_claims(claims_md)

    exp_dir = rpm / "experiments"
    if exp_dir.is_dir():
        for exp_file in sorted(exp_dir.glob("EXP-*.md")):
            exp = parse_experiment(exp_file)
            ctx.experiments[exp.id] = exp

    dec_dir = rpm / "decisions"
    if dec_dir.is_dir():
        for adr_file in sorted(dec_dir.glob("ADR-*.md")):
            adr_id = adr_file.stem.split("-")[0] + "-" + adr_file.stem.split("-")[1]
            ctx.decisions[adr_id] = adr_file.read_text(encoding="utf-8")

    return ctx
