"""redteam — adversarial reviewer-2 agent for Quill-style research projects.

Reads research_pm/paper/CLAIMS.md + paper/draft.md + linked EXP-NNN files,
spawns N reviewer personas in parallel against each claim, aggregates findings,
writes a structured report, and appends IN-NNN items to INBOX.md for high-severity attacks.
"""

__version__ = "0.1.0"
