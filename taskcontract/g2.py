"""G2: who it is active for, a unit's checks and the red record.

Contract: g2-design-architecture. G2 is active for a feature when
.sdlc/config.yaml lists `G2` under `active_gates`, its `g2.exempt` list
does not name the feature and the contract's `provenance.origin` is no
escape or maintenance (`g8-escape`, `g9-maintenance`).

A unit's checks are the `SC<n>.<m>` ids in its `acceptance_sketch`. A red
record is the committed proof of a unit's red run. `prove.py --record`
writes it, after a run that holds, to .sdlc/g2/<id>.yaml, a file whose
`records` list only grows and is written as G1's record files are. The
four G2.5 lines are the red run's.
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import g1
from .progress import head_id

G2_DIR = Path(".sdlc") / "g2"
GATE = "G2"
RED = "G2.5"

NO_CHECK_NAMED = ("G2.5: {unit} names no check; name each check it delivers in its "
                  "acceptance_sketch")
UNCOVERED = "G2.5: check {check} of {unit} has no test and no manual receipt"
UNDECLARED = "G2.5: {test} passes before the code and is not declared a behavior pin"
UNPROVEN = "G2.5: no mutation makes the behavior pin {test} fail"

# A check's whole id: `SC1.1` is not `SC1.10`, and `SC1` alone is none.
_CHECK = re.compile(r"\bSC[0-9]+\.[0-9]+\b")


def read_contract(root: Path, contract_id: str) -> dict | None:
    """The mapping at specs/<id>/contract.yaml; None when the id is no folder's
    name, or the file is absent, cannot be read or holds no mapping."""
    if contract_id in ("", ".", "..") or any(c in contract_id for c in "/\\:"):
        return None
    try:
        doc = yaml.safe_load(
            (root / "specs" / contract_id / "contract.yaml").read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError):  # a date no calendar holds is a ValueError
        return None
    return doc if isinstance(doc, dict) else None


def unit_of(contract: dict | None, name: str) -> dict | None:
    """The contract's `decomposition` entry of exactly that name; None when
    there is no contract or no such unit."""
    units = contract.get("decomposition") if contract is not None else None
    if not isinstance(units, list):
        return None
    return next((u for u in units if isinstance(u, dict) and u.get("unit") == name), None)


def unit_checks(unit: dict) -> list[str]:
    """The checks the unit's `acceptance_sketch` names, each once, as they
    first appear; its `done_means` names none."""
    sketches = unit.get("acceptance_sketch")
    sketches = sketches if isinstance(sketches, list) else []
    return list(dict.fromkeys(check for line in sketches if isinstance(line, str)
                              for check in _CHECK.findall(line)))


def is_active(config: dict, feature_id: str, contract: dict) -> bool:
    """Whether G2 is active for the feature: listed under `active_gates`, the
    feature not named by `g2.exempt`, and its contract not born of an escape
    or maintenance."""
    gates = config.get("active_gates")
    if not isinstance(gates, list) or GATE not in gates:
        return False
    section = config.get("g2")
    exempt = section.get("exempt") if isinstance(section, dict) else None
    if isinstance(exempt, list) and feature_id in [str(e) for e in exempt]:
        return False
    return not g1.born_ungated(contract)


def file_hash(path: Path) -> str | None:
    """The whole SHA-256 of the file with each CRLF read as LF, so a checkout
    on Windows makes no record stale; None when it cannot be read."""
    try:
        return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    except (OSError, ValueError):  # a path that holds a NUL names no file
        return None


def record_red(root: Path, feature_id: str, proof: dict) -> str:
    """Append one G2.5 record, `proof` after its condition, time and head, and
    return the file's path from the root. g1.Unreadable with the reason when
    the file cannot be used, which is then left as it is, or cannot be
    written."""
    path = root / G2_DIR / f"{feature_id}.yaml"
    shown = (G2_DIR / path.name).as_posix()
    try:
        doc = g1._existing(path)
    except g1.Unreadable as exc:
        raise g1.Unreadable(f"unreadable record: {shown} ({exc})") from None
    doc["records"].append({
        "condition": RED,
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "head": head_id(root),
        **proof,
    })
    g1._write(path, doc, G2_DIR)
    return shown
