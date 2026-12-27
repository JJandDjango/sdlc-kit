"""Scaffold a task-contract skeleton - the F11 `new <id>` subcommand (ADR 0016).

The skeleton is deliberately red: `intent: TODO` trips TC007 until a real
intent is authored, so a freshly scaffolded contract can never pass the
G0.1 gate vacuously. The id pattern comes from the schema - single source
of truth, never duplicated here.

`entities` is named in one comment line and never set (ADR 0030): a
default `[]` would declare "no glossary terms" on the author's behalf and
so restore silence by default, the alternative that ADR rejects. The field
stays the author's to write, and TC017 names it at ready until they do.
The draft verdict is unchanged: TC007 only.

Where G1 is an active gate for the id and `docs/features/<id>.md` is no
file, `new` writes nothing and refuses: a contract with no requirements
document behind it cannot pass G1.
"""

from __future__ import annotations

import re
from pathlib import Path

from . import g1
from .checker import load_schema

TEMPLATE = """\
# Task contract - G0 definition-of-ready (ADR 0005 fields, ADR 0006 encoding).
# Fill every TODO, then loop to green:
#   python -m taskcontract validate {path} --profile ready
# Contracts are immutable to implementers once ready (write-surface rule, ADR 0010).

id: {task_id}

# 40-1200 chars, outcome terms: what is true after this task that is not true now.
intent: TODO

# Paths / modules this task may touch (>=1).
scope:
  - TODO

# What this task deliberately does not do (>=1).
non_goals:
  - TODO

# Smallest separately-verifiable pieces; 1-3 sketch criteria each.
# id is required and unique within the contract; depends_on (optional) names
# the ids this unit comes after - the graph must stay acyclic (ADR 0024).
decomposition:
  - unit: TODO
    id: unit-1
    done_means: TODO
    acceptance_sketch:
      - TODO

# [] when none; else {{ref: <task-id>, status: resolved}} or
# {{ref: <task-id>, status: blocked, blocked_by: <blocker>}} - blocked parks the
# contract as draft; ready requires every dependency resolved.
dependencies: []

# entities (required at ready): the glossary terms this task operates on, or []

# origin: human-request | g8-escape | g9-maintenance; g8-escape requires ref
# (the incident the escape converges from).
provenance:
  origin: {origin}
"""

ORIGINS = ("human-request", "g8-escape", "g9-maintenance")


def scaffold(
    task_id: str,
    root: Path | str = ".",
    schema_doc: dict | None = None,
    origin: str = "human-request",
) -> Path:
    """Write specs/<id>/contract.yaml under root; refuse bad ids and clobbers,
    a config that stands and cannot be read, and, for a human request, a
    feature G1 gates that has no feature document. A contract born of an
    escape or maintenance is gated by no G1."""
    doc = schema_doc or load_schema()
    pattern = doc["properties"]["id"]["pattern"]
    if not re.fullmatch(pattern, task_id):
        raise ValueError(f"id {task_id!r} must match {pattern}")
    path = Path(root) / "specs" / task_id / "contract.yaml"
    if path.exists():
        raise FileExistsError(
            f"{path} already exists (contracts are never overwritten)"
        )
    fault = g1.config_fault(Path(root))
    if fault is not None:
        raise ValueError(f".sdlc/config.yaml cannot be read: {fault}")
    if (
        origin not in g1.UNGATED
        and g1.is_active(g1.read_config(Path(root)), task_id)
        and not (Path(root) / g1.FEATURES / f"{task_id}.md").is_file()
    ):
        raise ValueError(
            f"no feature document for {task_id}, and G1 is active for it; "
            f"write docs/features/{task_id}.md, or add {task_id} to g1.exempt"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        TEMPLATE.format(task_id=task_id, path=path.as_posix(), origin=origin),
        encoding="utf-8",
    )
    return path
