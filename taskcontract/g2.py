"""G2: who it is active for, a unit's checks, the red record, the design
review and `g2-check`.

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

G2.3's 7 items, each a number and a name, stand in data/g2-items.yaml.
`g2-record review <id>` appends one record of a named person's answers to
the same file. It is G1.3's writer (`g1.write_review`), with its options,
refusals and exit codes.

specs/boundaries.yaml declares the trust boundaries and the public
contracts, each by its paths, and an empty list says none. An entry is in
scope when one of its paths overlaps the contract's scope, by G1.2's rule.
A trust boundary names a threat model, and a public contract a baseline.

While `active_gates` lists `G2`, a `g2` that is no mapping, or a
`g2.exempt` that is no list of text, is a config that cannot be read:
`progress start` and `done`, `g2-check` and `g2-record review` refuse it,
after any fault G1 reads in the file. G1's commands never read `g2`.

The tree reads each condition of an active G2 through the readers here.
While G2 is active for a feature and one of G2.1 to G2.4 does not read
`done` in the tree, `progress start` and `done` refuse its tasks and its
closes. G2.5 never refuses.

`g2-check <id>` reads G2, writes nothing and starts no program but git.
G2.1 reads `done` when specs/components.yaml can be read and no hard core
is in scope, and `to do` else. G2.2 reads `failed` with DA201 for each
public contract in scope with no baseline in `HEAD` (an absolute path
inside the repository is read as its path from the root), and with DA202
when none is declared and none is declared absent. G2.3 reads the last review of
the revisions that the documents' `Ready:` rows name now: `failed` with
DA301 for each item it leaves unchecked, `done` when it checks all 7, and
`to do` with no such review. G2.4 reads `failed` with DA401 for each trust
boundary in scope with no threat model, with DA402 for each of its abuse
cases that names no check of a contract, and with DA403 as DA202 for G2.2.
A `{contract}/{check}` names a folder under specs/ by its exact name,
letter case included, and a `threat_model` that is empty or blank names no
file. With a contract whose scope cannot be read, G2.1 reads `to do`, and so do
G2.2 and G2.4 while their list holds an entry. G2.5 reads `failed` while a
unit names no check, `done` when there is a unit and each one has a red
record that is current, or a red record and is done in the tree, and `to do`
else. It never counts for the exit code: 0 when G2.1 to G2.4 are all done,
1 when they are not, 2 when the id has no contract, the config cannot be
read, G2 is not active for the feature or a reader fails. A declaration or a
threat model that stands and cannot be used counts as absent, and gets a
line on stderr when no reader fails.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from functools import cache
from pathlib import Path
from posixpath import normpath

import yaml
from jsonschema import Draft202012Validator

from . import g1
from .progress import head_id, run_git
from .scope_check import contract_scope

G2_DIR = Path(".sdlc") / "g2"
GATE = "G2"
CORES = "G2.1"
BASELINES = "G2.2"
REVIEW = "G2.3"
THREATS = "G2.4"
RED = "G2.5"
CONDITIONS = (CORES, BASELINES, REVIEW, THREATS, RED)
NO_BASELINE_RULE = "DA201"
NO_CONTRACTS_RULE = "DA202"
UNCHECKED_RULE = "DA301"
NO_MODEL_RULE = "DA401"
NO_CASE_CHECK_RULE = "DA402"
NO_BOUNDARIES_RULE = "DA403"
NO_CHECK_RULE = "DA504"
ITEMS_PATH = Path(__file__).resolve().parent / "data" / "g2-items.yaml"
BOUNDARIES = Path("specs") / "boundaries.yaml"
DECLARATION_SCHEMA = (
    Path(__file__).resolve().parent / "schemas" / "boundary-declaration.schema.json"
)
THREAT_SCHEMA = Path(__file__).resolve().parent / "schemas" / "threat-model.schema.json"
PROG = "taskcontract g2-record"

NO_BASELINE = "G2.2: public contract {contract} has no committed baseline"
NO_CONTRACTS = "G2.2: no public contract is declared; declare each one, or declare none"
UNCHECKED = "G2.3: item {n} {item} is unchecked in {section}"
ALL_CHECKED = "G2.3: the review checks all {count} items"
NO_MODEL = "G2.4: trust boundary {boundary} has no threat model"
NO_CASE_CHECK = "G2.4: abuse case {case} of {boundary} names no check"
NO_BOUNDARIES = "G2.4: no trust boundary is declared; declare each one, or declare none"

UNREADABLE_DECLARATION = "unreadable boundary declaration: {path} ({reason})"
UNREADABLE_MODEL = "unreadable threat model: {path} ({reason})"

NO_CHECK_NAMED = (
    "G2.5: {unit} names no check; name each check it delivers in its acceptance_sketch"
)
UNCOVERED = "G2.5: check {check} of {unit} has no test and no manual receipt"
UNDECLARED = "G2.5: {test} passes before the code and is not declared a behavior pin"
UNPROVEN = "G2.5: no mutation makes the behavior pin {test} fail"
NO_RECORD = "{unit} cannot start green: it has no red record; prove its tests red first"
STALE_RECORD = (
    "{unit} cannot start green: {file} changed after its red record; "
    "prove its tests red again"
)

# A check's whole id: `SC1.1` is not `SC1.10`, and `SC1` alone is none.
_CHECK = re.compile(r"\bSC[0-9]+\.[0-9]+\b")


def _folder_name(contract_id: str) -> bool:
    """Whether the id can be the name of a folder under specs/."""
    return contract_id not in ("", ".", "..") and not any(
        c in contract_id for c in "/\\:"
    )


def read_contract(root: Path, contract_id: str) -> dict | None:
    """The mapping at specs/<id>/contract.yaml; None when the id is no folder's
    name, or the file is absent, cannot be read or holds no mapping."""
    if not _folder_name(contract_id):
        return None
    try:
        doc = yaml.safe_load(
            (root / "specs" / contract_id / "contract.yaml").read_text(encoding="utf-8")
        )
    except Exception:  # whatever the YAML reader ends on: `!!bool maybe` is a KeyError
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
    return list(
        dict.fromkeys(
            check
            for line in sketches
            if isinstance(line, str)
            for check in _CHECK.findall(line)
        )
    )


def is_active(config: dict, feature_id: str, contract: dict) -> bool:
    """Whether G2 is active for the feature: listed under `active_gates`, the
    feature not named by `g2.exempt`, and its contract not born of an escape
    or maintenance."""
    gates = config.get("active_gates")
    if not isinstance(gates, list) or GATE not in gates:
        return False
    section = config.get("g2")
    exempt = section.get("exempt") if isinstance(section, dict) else None
    if isinstance(exempt, list) and feature_id in [as_text(e) for e in exempt]:
        return False
    return not g1.born_ungated(contract)


def as_text(entry) -> str | None:
    """A `g2.exempt` entry as text; None when Python cannot make it, as of an
    integer of more than 4300 digits, so it names no feature."""
    try:
        return str(entry)
    except Exception:  # a ValueError for the integer, a RecursionError for deep nesting
        return None


def config_fault(root: Path) -> str | None:
    """Why .sdlc/config.yaml cannot be read for a command that G2 may gate:
    `g1.config_fault`'s reason, else, while `active_gates` lists `G2`, a `g2`
    that is no mapping or a `g2.exempt` that is no list of text. None when
    there is neither."""
    fault = g1.config_fault(root)
    if fault is not None:
        return fault
    config = g1.read_config(root)
    gates = config.get("active_gates")
    if not isinstance(gates, list) or GATE not in gates or "g2" not in config:
        return None
    section = config["g2"]
    if not isinstance(section, dict):
        return "g2 is no mapping"
    if "exempt" in section and not g1._text_list(section["exempt"]):
        return "g2.exempt is no list of text"
    return None


def config_refusal(root: Path, feature_id: str) -> str | None:
    """The line that refuses a G2 command on a config that stands and cannot
    be read; None when it can be read or is absent."""
    fault = config_fault(root)
    if fault is None:
        return None
    return f"{feature_id}: .sdlc/config.yaml cannot be read: {fault}"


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
    doc["records"].append(
        {
            "condition": RED,
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "head": head_id(root),
            **proof,
        }
    )
    g1._write(path, doc, G2_DIR)
    return shown


def red_record(root: Path, feature_id: str, unit: str) -> dict | None:
    """The unit's last G2.5 record; None when there is none, when the record
    file is absent or cannot be read, or when that record names no file and
    hash."""
    try:
        records = g1._existing(root / G2_DIR / f"{feature_id}.yaml")["records"]
    except g1.Unreadable:
        return None
    last = next(
        (
            r
            for r in reversed(records)
            if isinstance(r, dict)
            and r.get("condition") == RED
            and r.get("unit") == unit
        ),
        None,
    )
    if last is None or not all(
        isinstance(last.get(key), str) for key in ("file", "sha256")
    ):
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


def units_done(contract) -> set[str]:
    """The ids of the units that read `done` under a contract's item in the
    tree."""
    return {
        unit.id[len(contract.id) + 1 :]
        for unit in contract.children
        if unit.level == "unit" and unit.status == g1.DONE
    }


def read_red(
    root: Path, feature_id: str, contract: dict, done: set[str] | None = None
) -> tuple[str, list[g1.Finding]]:
    """G2.5's status and its findings, one for each unit that names no check,
    in the contract's order. Which units are done is `done`, as the tree's
    build in progress reads them; without it the tree is built, and only when
    a red record is not current."""
    units = contract.get("decomposition")
    units = (
        [u for u in units if isinstance(u, dict) and isinstance(u.get("id"), str)]
        if isinstance(units, list)
        else []
    )
    findings = [
        g1.Finding(feature_id, RED, NO_CHECK_RULE, NO_CHECK_NAMED.format(unit=u["id"]))
        for u in units
        if not unit_checks(u)
    ]
    if findings:
        return g1.FAILED, findings
    records = {u["id"]: red_record(root, feature_id, u["id"]) for u in units}
    if not records or None in records.values():
        return g1.TO_DO, []
    changed = [unit for unit, record in records.items() if not _current(root, record)]
    if changed and done is None:
        from .tree import build  # tree imports this module

        items, _ = build(root)
        found = next(
            (
                item
                for item in items
                if item.level == "contract" and item.id == feature_id
            ),
            None,
        )
        done = units_done(found) if found is not None else set()
    if any(unit not in done for unit in changed):
        return g1.TO_DO, []
    return g1.DONE, []


def record_review(
    root: Path,
    feature_id: str,
    by: list[str],
    seat: list[str],
    checked: list[str],
    unchecked: list[str],
) -> int:
    """Append one G2.3 record of a named person's answers: exit 0 when the
    review checks every item, 1 when it leaves one unchecked, 2 when the
    call is refused.

    The contract, the config, the gate and the contract's scope are checked
    here, and the rest by `g1.write_review`. A contract that is no YAML has no
    scope that can be read.
    """
    scope = contract_scope(root, feature_id) if _folder_name(feature_id) else None
    if scope is None:
        return _refuse(g1._no_contract(feature_id))
    unread = config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    contract = read_contract(root, feature_id) or {}
    if not is_active(g1.read_config(root), feature_id, contract):
        return _refuse(_not_active(feature_id))
    if not scope:
        return _refuse(g1._no_scope(feature_id))
    review = g1.Review(REVIEW, ITEMS_PATH, G2_DIR, PROG, UNCHECKED, ALL_CHECKED)
    return g1.write_review(root, feature_id, review, by, seat, checked, unchecked)


def judged_review(root: Path, feature_id: str) -> dict | None:
    """The G2.3 record that is judged: the last one of the current revisions,
    as `read_review` says them. None when there is none, when a document names
    no revision and when the record file cannot be read."""
    try:
        current = g1.derived_from(root, feature_id)
        records = g1._existing(root / G2_DIR / f"{feature_id}.yaml")["records"]
    except g1.Unreadable:
        return None
    return next(
        (
            r
            for r in reversed(records)
            if isinstance(r, dict)
            and r.get("condition") == REVIEW
            and g1._held_revisions(r) == current
        ),
        None,
    )


def read_review(root: Path, feature_id: str) -> tuple[str, list[g1.Finding]]:
    """G2.3's status and its findings, by item number.

    Only a review of the current revisions counts: a G2.3 record whose
    `requirements` and `design` equal, as text, the revisions the documents'
    `Ready:` rows name now, the `design` key absent on both sides when the
    feature holds no design document. The last such record is judged, with no
    falling back to an earlier one. `to do` when there is none, when it holds
    no signed answer for each item, and when a document names no revision or
    the record file cannot be read. Else `failed` with one finding for each
    unchecked item, or `done`. So, unlike at G1.3, a failed review of other
    revisions reads `to do`.
    """
    last = judged_review(root, feature_id)
    names = g1.items(ITEMS_PATH)
    unchecked = g1._unchecked(last, names) if last is not None else None
    if unchecked is None:
        return g1.TO_DO, []
    findings = [
        g1.Finding(
            feature_id,
            REVIEW,
            UNCHECKED_RULE,
            UNCHECKED.format(n=n, item=names[n], section=section),
        )
        for n, section in unchecked
    ]
    return (g1.FAILED if findings else g1.DONE), findings


def read_hard_cores(root: Path, scope: list[str]) -> tuple[str, list[g1.Finding]]:
    """G2.1's status; it has no finding. `done` when specs/components.yaml
    can be read and no hard core is in scope, else `to do`: with a hard core
    in scope, no scope that can be read, or the file absent or unreadable.
    g1.KitFault when the kit's own schema cannot be read."""
    try:
        entries = g1.components(root)
    except g1.KitFault:
        raise
    except Exception:  # however the reader ends, the declaration cannot be read
        return g1.TO_DO, []
    if entries is None or not scope or g1.hard_cores_in_scope(scope, entries):
        return g1.TO_DO, []
    return g1.DONE, []


def _stands(path: Path) -> bool:
    """Whether there is a file or a folder at the path; a path the system
    refuses names none."""
    try:
        return path.exists()
    except (OSError, ValueError):  # a name too long, or one that holds a NUL
        return False


def _load(path: Path):
    """The file's YAML; g1.Unreadable with the reason, however the reading
    ends."""
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        raise g1.Unreadable("it is not UTF-8") from None
    except OSError as exc:
        raise g1.Unreadable(g1._reason(exc)) from None
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        raise g1.Unreadable(
            f"YAML error at line {mark.line + 1}" if mark is not None else "YAML error"
        ) from None
    except Exception as exc:  # `!!bool maybe` is a KeyError; deep nesting recurses
        raise g1.Unreadable(g1._ended(exc)) from None


def _held_to(doc, path: Path) -> None:
    """g1.Unreadable with the reason when the kit's schema at `path` refuses
    the document. A schema that cannot be read raises as its reader does: no
    file of the repository is at fault for it."""
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    try:
        errors = list(Draft202012Validator(schema).iter_errors(doc))
    except (RecursionError, ValueError) as exc:  # a value too deep or too long to show
        raise g1.Unreadable(g1._ended(exc)) from None
    if not errors:
        return
    # a kind that is absent or stands twice is named alone: the library's own
    # words show the whole list
    kind = next((e for e in errors if e.validator in ("contains", "maxContains")), None)
    if kind is not None:
        name = kind.schema["contains"]["properties"]["kind"]["const"]
        raise g1.Unreadable(f"threats: the kind {name} does not stand exactly once")
    where = "/".join(str(part) for part in errors[0].absolute_path)
    raise g1.Unreadable(f"{where}: {errors[0].message}" if where else errors[0].message)


def read_declaration(root: Path) -> dict | None:
    """The mapping at specs/boundaries.yaml; None when the file is absent.
    g1.Unreadable with the reason when the file cannot be read, its schema
    refuses it, an id stands twice in one list, or a threat model or a
    baseline is outside the repository: one such entry makes the whole
    declaration unreadable."""
    path = root / BOUNDARIES
    if not _stands(path):
        return None
    doc = _load(path)
    _held_to(doc, DECLARATION_SCHEMA)
    for key, field in (
        ("trust_boundaries", "threat_model"),
        ("public_contracts", "baseline"),
    ):
        seen: set[str] = set()
        for entry in doc.get(key, []):
            name = entry["id"]
            if name in seen:
                raise g1.Unreadable(f"{key}: {name} is declared more than once")
            seen.add(name)
            if field in entry and g1._outside(root, entry[field]):
                raise g1.Unreadable(
                    f"{key}: {name}: {field} {entry[field]} is outside the repository"
                )
    return doc


def _from_root(root: Path, entry: str) -> str:
    """An absolute path inside the repository as its path from the root, by
    its text first and then by where both resolve to; any other entry as it
    is."""
    if not (entry.startswith("/") or Path(entry).is_absolute()):
        return entry
    base, path = root.absolute(), root.absolute() / entry
    if not path.is_relative_to(base):
        base, path = base.resolve(), path.resolve()
    return path.relative_to(base).as_posix() if path.is_relative_to(base) else entry


def _committed(root: Path, baseline: str | None) -> bool:
    """Whether `HEAD` holds the baseline, a file or a folder, at its path
    from the root; the working tree is not looked at. The root itself is no
    baseline, and no git, no repository and no commit hold none."""
    if baseline is None:
        return False
    try:
        entry = _from_root(root, g1._entry(baseline))
        if normpath(entry) == ".":
            return False
        result = run_git(root, "cat-file", "-e", f"HEAD:./{entry}")
    except (OSError, ValueError):  # a path that holds a NUL names nothing
        return False
    return result is not None and result.returncode == 0


def read_baselines(
    root: Path, feature_id: str, declaration: dict | None, scope: list[str]
) -> tuple[str, list[g1.Finding]]:
    """G2.2's status and its findings, in the declaration's order. `failed`
    with DA202 with no declaration or no `public_contracts` key; `to do` when
    the list holds an entry and no scope can be read; else `failed` with
    DA201 for each public contract in scope with no committed baseline, or
    `done`."""
    entries = declaration.get("public_contracts") if declaration is not None else None
    if entries is None:
        return g1.FAILED, [
            g1.Finding(feature_id, BASELINES, NO_CONTRACTS_RULE, NO_CONTRACTS)
        ]
    if entries and not scope:
        return g1.TO_DO, []
    findings = [
        g1.Finding(
            feature_id,
            BASELINES,
            NO_BASELINE_RULE,
            NO_BASELINE.format(contract=entry["id"]),
        )
        for entry in g1.entries_in_scope(scope, entries)
        if not _committed(root, entry.get("baseline"))
    ]
    return (g1.FAILED if findings else g1.DONE), findings


def _threat_model(root: Path, boundary: dict) -> dict | None:
    """The threat model of a trust boundary; None when its entry names no
    file, by no `threat_model` or a blank one, or the file is absent.
    g1.Unreadable with the reason when the file cannot be read, its schema
    refuses it or it names another boundary."""
    if not boundary.get("threat_model", "").strip():
        return None
    path = root / g1._entry(boundary["threat_model"])
    if not _stands(path):
        return None
    doc = _load(path)
    _held_to(doc, THREAT_SCHEMA)
    if doc["boundary"] != boundary["id"]:
        raise g1.Unreadable(f"it names another boundary than {boundary['id']}")
    return doc


def _resolves(root: Path, check: str | None) -> bool:
    """Whether the text is `{contract}/{check}` and a unit of the contract at
    specs/<contract>/contract.yaml names the check. A folder under specs/ has
    exactly the contract's name: the disk's entries are compared, since a
    system that ignores letter case opens a file under another."""
    contract_id, _, name = (check or "").partition("/")
    try:
        folders = os.listdir(root / "specs")
    except OSError:
        return False
    if contract_id not in folders:
        return False
    contract = read_contract(root, contract_id)
    units = contract.get("decomposition") if contract is not None else None
    return isinstance(units, list) and any(
        isinstance(unit, dict) and name in unit_checks(unit) for unit in units
    )


def read_threats(
    root: Path,
    feature_id: str,
    declaration: dict | None,
    scope: list[str],
    unread: list[str],
) -> tuple[str, list[g1.Finding]]:
    """G2.4's status and its findings, the boundaries in the declaration's
    order and each one's abuse cases in its file's. `failed` with DA403 with
    no declaration or no `trust_boundaries` key; `to do` when the list holds
    an entry and no scope can be read; else `failed` with DA401 for each
    trust boundary in scope with no threat model and DA402 for each abuse
    case that names no check, or `done`. A threat model that stands and
    cannot be used adds its line to `unread`."""
    entries = declaration.get("trust_boundaries") if declaration is not None else None
    if entries is None:
        return g1.FAILED, [
            g1.Finding(feature_id, THREATS, NO_BOUNDARIES_RULE, NO_BOUNDARIES)
        ]
    if entries and not scope:
        return g1.TO_DO, []
    findings: list[g1.Finding] = []
    for boundary in g1.entries_in_scope(scope, entries):
        try:
            model = _threat_model(root, boundary)
        except g1.Unreadable as exc:
            unread.append(
                UNREADABLE_MODEL.format(path=boundary["threat_model"], reason=exc)
            )
            model = None
        if model is None:
            findings.append(
                g1.Finding(
                    feature_id,
                    THREATS,
                    NO_MODEL_RULE,
                    NO_MODEL.format(boundary=boundary["id"]),
                )
            )
            continue
        findings += [
            g1.Finding(
                feature_id,
                THREATS,
                NO_CASE_CHECK_RULE,
                NO_CASE_CHECK.format(case=case["id"], boundary=boundary["id"]),
            )
            for threat in model["threats"]
            for case in threat.get("abuse_cases", [])
            if not _resolves(root, case.get("check"))
        ]
    return (g1.FAILED if findings else g1.DONE), findings


def main_g2_record(args) -> int:
    """`taskcontract g2-record`: `review` for G2.3, its one kind. The working
    directory is the repository."""
    return record_review(
        Path("."), args.id, args.by, args.seat, args.checked, args.unchecked
    )


def main_g2_check(args) -> int:
    """`taskcontract g2-check`: the findings of G2.2, G2.3, G2.4 and G2.5, and
    after them the five conditions' statuses. Exit 0 when G2.1 to G2.4 all
    read `done`, with `g2-green:` first unless `--json`; 1 when they do not; 2
    when the id has no contract, the config cannot be read, G2 is not active
    for the feature or a reader fails."""
    root, feature_id = Path(args.root), args.id
    contract = read_contract(root, feature_id)
    if contract is None:
        return _refuse(g1._no_contract(feature_id))
    unread = config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    if not is_active(g1.read_config(root), feature_id, contract):
        return _refuse(_not_active(feature_id))
    scope = contract_scope(root, feature_id) or []
    unread: list[str] = []  # the stderr lines, held until each reader has ended

    @cache
    def declaration() -> dict | None:
        try:
            return read_declaration(root)
        except g1.Unreadable as exc:
            unread.append(
                UNREADABLE_DECLARATION.format(path=BOUNDARIES.as_posix(), reason=exc)
            )
            return None

    readers = (
        (CORES, lambda: read_hard_cores(root, scope)),
        (BASELINES, lambda: read_baselines(root, feature_id, declaration(), scope)),
        (REVIEW, lambda: read_review(root, feature_id)),
        (THREATS, lambda: read_threats(root, feature_id, declaration(), scope, unread)),
        (RED, lambda: read_red(root, feature_id, contract)),
    )
    statuses: dict[str, str] = {}
    findings: list[g1.Finding] = []
    for condition, reader in readers:
        try:
            statuses[condition], found = reader()
        except Exception as exc:  # the first reader that fails is the one named
            return _refuse(
                f"{feature_id}: unreadable G2 reading: {condition} ({g1._ended(exc)})"
            )
        findings += found
    # one file that several boundaries name gives each of its lines once, as in the tree
    for line in dict.fromkeys(g1._one_text_line(line) for line in unread):
        print(line, file=sys.stderr)
    note = ", ".join(f"{condition} {held}" for condition, held in statuses.items())
    green = all(
        held == g1.DONE for condition, held in statuses.items() if condition != RED
    )
    if args.as_json:
        print(json.dumps({"note": note, "findings": [asdict(f) for f in findings]}))
    else:
        if green:
            print(f"g2-green: {feature_id}")
        for finding in findings:
            print(finding.line)
        print(f"{feature_id}: {note}")
    return 0 if green else 1


def _not_active(feature_id: str) -> str:
    return f"{feature_id}: G2 is not active"


def _refuse(line: str) -> int:
    print(line, file=sys.stderr)
    return 2
