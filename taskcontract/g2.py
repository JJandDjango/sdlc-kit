"""G2: who it is active for, a unit's checks, the red record and `g2-check`.

Contract: g2-design-architecture. G2 is active for a feature when
.sdlc/config.yaml lists `G2` under `active_gates`, its `g2.exempt` list
does not name the feature and the contract's `provenance.origin` is no
escape or maintenance (`g8-escape`, `g9-maintenance`).

A unit is known by the `id` of its `decomposition` entry. The entry's `unit`
text is a label and is never matched.

A unit's checks are the `SC<n>.<m>` ids in its `acceptance_sketch`. A red
record is the committed proof of a unit's red run. `prove.py --record`
writes it, after a run that holds, to .sdlc/g2/<id>.yaml, a file whose
`records` list only grows and is written as G1's record files are. The
four G2.5 lines are the red run's.

A unit's red record is its last G2.5 record, and it is current while its
test file holds the record's hash. While G2 is active for the feature,
`progress start` and `done` refuse a `green` task with no current one.

`g2-check <id>` reads G2 and writes nothing. G2.1 to G2.4 have no reader
yet and read `to do`. G2.5 reads `failed` while a unit names no check,
`done` when each unit has a red record that is current, or a red record
and is done in the tree, and `to do` else. It never counts for the exit
code: 1 while G2.1 to G2.4 are not all done, 2 when the id has no
contract, the config cannot be read or G2 is not active for the feature.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import g1
from .progress import _find, head_id

G2_DIR = Path(".sdlc") / "g2"
GATE = "G2"
RED = "G2.5"
UNREAD = ("G2.1", "G2.2", "G2.3", "G2.4")  # the conditions with no reader yet
NO_CHECK_RULE = "DA504"

NO_CHECK_NAMED = ("G2.5: {unit} names no check; name each check it delivers in its "
                  "acceptance_sketch")
UNCOVERED = "G2.5: check {check} of {unit} has no test and no manual receipt"
UNDECLARED = "G2.5: {test} passes before the code and is not declared a behavior pin"
UNPROVEN = "G2.5: no mutation makes the behavior pin {test} fail"
NO_RECORD = "{unit} cannot start green: it has no red record; prove its tests red first"
STALE_RECORD = ("{unit} cannot start green: {file} changed after its red record; "
                "prove its tests red again")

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
    """The contract's `decomposition` entry whose `id` is exactly `name`; None
    when there is no contract or no such unit."""
    units = contract.get("decomposition") if contract is not None else None
    if not isinstance(units, list):
        return None
    return next((u for u in units if isinstance(u, dict) and u.get("id") == name), None)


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


def red_record(root: Path, feature_id: str, unit: str) -> dict | None:
    """The unit's last G2.5 record; None when there is none, when the record
    file is absent or cannot be read, or when that record names no file and
    hash."""
    try:
        doc = yaml.safe_load(
            (root / G2_DIR / f"{feature_id}.yaml").read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError):  # a date no calendar holds is a ValueError
        return None
    records = doc.get("records") if isinstance(doc, dict) else None
    if not isinstance(records, list):
        return None
    last = next((r for r in reversed(records) if isinstance(r, dict)
                 and r.get("condition") == RED and r.get("unit") == unit), None)
    if last is None or not all(isinstance(last.get(key), str) for key in ("file", "sha256")):
        return None
    return last


def _current(root: Path, record: dict) -> bool:
    """Whether the record's test file still holds the record's hash."""
    return file_hash(root / record["file"]) == record["sha256"]


def green_refusal(root: Path, feature_id: str, unit: str) -> str | None:
    """The line that refuses a start or a done of the unit's `green` task;
    None when the unit's red record is current, or G2 is not active for the
    feature."""
    contract = read_contract(root, feature_id) or {}
    if not is_active(g1.read_config(root), feature_id, contract):
        return None
    record = red_record(root, feature_id, unit)
    if record is None:
        return NO_RECORD.format(unit=unit)
    if not _current(root, record):
        return STALE_RECORD.format(unit=unit, file=record["file"])
    return None


def read_red(root: Path, feature_id: str, contract: dict) -> tuple[str, list[g1.Finding]]:
    """G2.5's status and its findings, one for each unit that names no check,
    in the contract's order. The tree is built, to read which units are done,
    only when a red record is not current."""
    units = contract.get("decomposition")
    units = [u for u in units if isinstance(u, dict) and isinstance(u.get("id"), str)
             ] if isinstance(units, list) else []
    findings = [g1.Finding(feature_id, RED, NO_CHECK_RULE,
                           NO_CHECK_NAMED.format(unit=u["id"]))
                for u in units if not unit_checks(u)]
    if findings:
        return g1.FAILED, findings
    records = {u["id"]: red_record(root, feature_id, u["id"]) for u in units}
    if not records or None in records.values():
        return g1.TO_DO, []
    changed = [unit for unit, record in records.items() if not _current(root, record)]
    if changed:
        from .tree import build  # tree imports progress, which imports this module

        items, _ = build(root)
        for unit in changed:
            item = _find(items, f"{feature_id}/{unit}")
            if item is None or item.status != g1.DONE:
                return g1.TO_DO, []
    return g1.DONE, []


def main_g2_check(args) -> int:
    """`taskcontract g2-check`: the findings of G2.5, and after them the five
    conditions' statuses. Exit 1: G2.1 to G2.4 have no reader yet, so not all
    of them read `done`; 2 when the id has no contract, the config cannot be
    read or G2 is not active for the feature."""
    root, feature_id = Path(args.root), args.id
    contract = read_contract(root, feature_id)
    if contract is None:
        return _refuse(g1._no_contract(feature_id))
    unread = g1.config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    if not is_active(g1.read_config(root), feature_id, contract):
        return _refuse(f"{feature_id}: G2 is not active")
    status, findings = read_red(root, feature_id, contract)
    statuses = {**dict.fromkeys(UNREAD, g1.TO_DO), RED: status}
    note = ", ".join(f"{condition} {held}" for condition, held in statuses.items())
    if args.as_json:
        print(json.dumps({"note": note, "findings": [asdict(f) for f in findings]}))
    else:
        for finding in findings:
            print(finding.line)
        print(f"{feature_id}: {note}")
    return 1


def _refuse(line: str) -> int:
    print(line, file=sys.stderr)
    return 2
