# sample_project — CodeMemoryLab (curated slice)

A sanitized slice of a real research project (CodeMemoryLab: CodeLlama adversarial unlearning of deprecated Bokeh + Pydantic APIs) used as the demo substrate for this tool.

This is not the full project. It contains the bits a Reviewer-2 / Forge / regressions tool would actually consume:

- 5 real `CL-NNN` claims with mixed status (backed, backed-negative, partial-with-nuance)
- 1 closed experiment with a famous retraction (`EXP-006-tv-fisher-sweep.md`)
- 2 ADRs explaining methodological pivots
- An in-flight `INBOX.md` (`IN-042`, `IN-043`) blocking on GPU runs
- A 6-entry bug catalog (sanitized from a 44-entry running catalog)
- A stub paper draft with inline `[CL-NNN]` tags and `TODO[CL-NNN]` blocks

The full project is private NYU coursework; this slice ships only the artifacts needed for the demo. Project state is **MS-09 closed; MS-10/MS-11 in flight, blocked on `IN-042`/`IN-043`**.

## Layout

```
sample_project/
└── research_pm/
    ├── CHARTER.md
    ├── STATE.md
    ├── ROADMAP.md
    ├── BACKLOG.md
    ├── INBOX.md
    ├── bug_catalog.md         # sanitized slice of the running 44-entry catalog
    ├── experiments/
    │   └── EXP-006-tv-fisher-sweep.md
    ├── decisions/
    │   ├── ADR-006-paper-thesis-reframe.md
    │   └── ADR-008-forget-set-data-integrity.md
    └── paper/
        ├── CLAIMS.md          # the 5 demo claims
        └── draft.md           # stub with [CL-NNN] tags
```
