"""G1.1's lint record, G1.2's model record, G1.3's review record, their
writers and the G1 verdict (ADR 0038).

Contract: g1-requirements-spec. G1's rules read records, in their own
command, and no G1 rule reports through `validate`. This module holds the
writers of a lint record, of a model record and of a review record,
`g1-record lint`, `g1-record model` and `g1-record review`, and the
reader, `g1-check`.

G1 is active for a feature when .sdlc/config.yaml lists `G1` under
`active_gates`, its `g1.exempt` list does not name the feature and the
contract's `provenance.origin` is no escape or maintenance (`g8-escape`,
`g9-maintenance`). A config that stands and cannot be read is no G1 off:
`config_fault` gives its reason, and each command refuses on it. The
`g1.schemas` entries of that file declare the boundary schemas, each
pattern with its linter and its pin. A pattern loses a leading `./`; one
that is absolute, holds `..` or matches no file, by the disk's own case,
makes the declaration unreadable. A schema is in scope when its path
from the root matches one pattern of an entry and one entry of `scope` in
specs/<id>/contract.yaml, each read as `scope_check.matches` reads a scope
entry. A declaration that cannot be read counts as absent for `g1-check`,
and `g1-record lint` refuses it, as it refuses a `g1.schemas` key that is
absent. A linter or a checker that resolves to a file inside the
repository is refused before any tool starts.

`g1-record lint <id>` makes one run for each `g1.schemas` entry that has a
schema in scope, in the declaration's order, and appends one record to
.sdlc/g1/<id>.yaml, a committed file. A run starts the entry's linter once
for each of its schemas; the record holds a list of the runs, each with
the tool, its version, the pin's hash, and each file's hash beside the
number of errors and warnings the tool reported. Every check it makes
comes first, so a refused call writes nothing and starts no tool. Exit 0
when every run reads clean or no schema is in scope, 1 when a file does
not lint clean or a tool is not installed, 2 on a call it cannot use,
including a contract whose scope cannot be read, and when a tool ends on
an error of its own.

specs/components.yaml is the component declaration record, read under
schemas/component-declaration.schema.json: one entry the schema refuses, two entries of one `id`, and a `model` or
`model_config` that leaves the repository make the whole declaration
unreadable. A hard core is in scope when one
of its `paths` and one entry of the contract's `scope` overlap, read from
the two texts alone and never from the files on disk. It is out of scope
only when no path could fall under both entries of each such pair: the
texts cannot tell a file from a folder, and a wildcard crosses a slash,
so each doubt counts the hard core in. Letter case is ignored, and an
entry the kit cannot read plainly counts as overlapping: one with a
doubled slash, a `.` or `..` segment, white space at a segment's end, or
a drive. A link from one folder to another is not seen, since nothing is
read from disk. It has no model when its entry
holds no `model` or the model's file is absent.

`g1-record model <id>` starts the declared checker on the model of each
hard core in scope and appends one record: for each hard core that has a
model, the tool, the model's and the configuration's hashes, and `pass`
or `fail`. `tlc` runs once, inside the model's folder, with a working
folder of its own outside the repository that the call removes; `p`
reads the words of the configuration's file, which must name a test case
with `-tc`, compiles the project and then checks it with those words. The
record binds the hash of the model's folder, not of the model's file
(`folder_hash`). The exit code is the result: 0 passes,
and a code by which the checker says its search found a violation fails.
Every check comes first here too, and nothing is printed or written
before every tool has run. A contract whose scope cannot be read is
refused. Exit 0 when each hard core in scope has a model that passes or
no hard core is in scope, 1 when one has no model, one does not pass or
a checker is not installed, 2 on a call it cannot use, when a tool ends
on an error of its own, and when a configuration cannot be read or
`tlc`'s working folder cannot be made.

G1.3's 11 items, each a number and a name, stand in data/g1-items.yaml.
The revision a contract was derived from is read from the first table of
docs/features/<id>.md, the requirements document, and of
docs/features/<id>.design.md, the design document, when that file is
there: the `Ready:` row with the highest N that names a `derived from
rM` gives it, the lower row winning a tie.

`g1-record review <id>` appends one record of a named person's answers:
the signer's name and seat, the revision each document's `Ready:` row
names, and each of the 11 items as checked, or as unchecked with the
section it concerns. `--by` and `--seat` are each given once, the seat a
value of the ratified `intake-seat` term, and `--checked` and
`--unchecked` name each item once between them. Every check comes first,
so a refused call writes nothing. Exit 0 when the review checks all 11
items, 1 when it leaves one unchecked, 2 on a call it cannot use: a
contract whose scope cannot be read, a name that names no person, a seat
the term does not hold, an item named twice or not at all, or a document
that names no revision. G2.3's review is written by the same code
(`write_review`), after `g2` checks its own gate.

`g1-check <id>` reads the declarations, the last G1.1 record, the last
G1.2 record, the last G1.3 record and the files on disk; it runs no tool
and writes nothing. The files on disk win: a record whose hashes no
longer match counts as absent, and so does a review that names other
revisions than the documents' `Ready:` rows name now. It reports:

  RS101  the record found the linter not installed
  RS102  a schema in scope is recorded with one error or warning, or more
  RS201  a hard core in scope has no model
  RS202  the record found the checker not installed
  RS203  the model of a hard core in scope is recorded as not passing
  RS301  the last review leaves an item unchecked
  RS302  the feature has no requirements document

A condition reads `failed` when one of its rules reports, else `done` when
everything it needs is present and current, else `to do`. Exit 0 when the
three conditions read `done`, 1 when they do not, 2 when the id has no
contract or G1 is not active for the feature. `--json` emits the
note+findings envelope.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from .progress import head_id
from .scope_check import contract_scope, in_any, matches

G1_DIR = Path(".sdlc") / "g1"
COMPONENTS = Path("specs") / "components.yaml"
COMPONENT_SCHEMA = (
    Path(__file__).resolve().parent / "schemas" / "component-declaration.schema.json"
)
ITEMS_PATH = Path(__file__).resolve().parent / "data" / "g1-items.yaml"
FEATURES = Path("docs") / "features"
SEAT_TERM = Path("specs") / "vocabulary" / "intake-seat.yaml"
GATE = "G1"
# the origins of a contract that G1 does not gate
UNGATED = ("g8-escape", "g9-maintenance")
LINT = "G1.1"
MODEL = "G1.2"
REVIEW = "G1.3"
LINTERS = ("spectral", "buf")
TO_DO, DONE, FAILED = "to do", "done", "failed"
PASS, FAIL = "pass", "fail"
PROG = "taskcontract g1-record"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows
COUNTED = (0, 1)  # Spectral's severities for an error and a warning
# the exit codes by which a checker says its search found a violation
VIOLATION = {"tlc": (10, 11, 12, 13, 14), "p": (1,)}
# the extensions of the files a G1.2 record binds, for each checker
MODEL_SUFFIXES = {"tlc": (".tla", ".cfg"), "p": (".p", ".pproj")}
# the trace module TLC writes beside a model during a run
_TRACE = re.compile(r".+_TTrace_[0-9]+\.tla", re.IGNORECASE)

NO_SCHEMA = "G1.1: no boundary schema in scope"
NOT_INSTALLED = "G1.1: {tool} is not installed; install it and pin it in the repository"
NOT_CLEAN = "G1.1: {file} does not lint clean: {tool} reports {n}"
CLEAN = "G1.1: {file} lints clean under {tool}"

NO_HARD_CORE = "G1.2: no hard core in scope"
NO_MODEL = "G1.2: hard core {component} has no model"
NO_CHECKER = "G1.2: {tool} is not installed; install it and pin it in the repository"
NOT_PASSING = "G1.2: the model of {component} does not pass {tool}"
PASSING = "G1.2: the model of {component} passes {tool}"

UNCHECKED = "G1.3: item {n} {item} is unchecked in {section}"
ALL_CHECKED = "G1.3: the review checks all {count} items"
NO_DOCUMENT = (
    "G1.3: no feature document at docs/features/{feature}.md; "
    "write it and run intake again, or add {feature} to g1.exempt"
)

# A feature document's revision table, read as `tree.drift` reads it: a
# pipe after a backslash never splits a cell; a counted row's last cell
# opens on `r<N>:`, and a `Ready:` row names its `rM` by the first
# `derived from rM`, the digits ending at a non-word.
_PIPE = re.compile(r"(?<!\\)\|")
_REVISION = re.compile(r"r([0-9]+):\s*")
_DERIVED = re.compile(r"derived from r([0-9]+)(?!\w)")
# The row's opening word, and the drift mark of a document that has none
# that names a revision; `tree` takes both from here.
READY = "Ready:"
NO_READY = 'no "Ready:" row'


@dataclass(frozen=True)
class Schema:
    """One schema in scope: its path from the root, and the linter, the pin
    and the position of the `g1.schemas` entry that declares it."""

    path: str
    linter: str
    pin: str
    entry: int


@dataclass(frozen=True)
class Finding:
    feature: str
    condition: str
    rule: str
    message: str

    @property
    def line(self) -> str:
        return f"{self.feature}: {self.rule} {self.message}"


@dataclass(frozen=True)
class Review:
    """What the review writer takes from its gate: the condition, the items
    file, the folder of the record file, the command's name in a refusal,
    and the two lines it prints."""

    condition: str
    items: Path
    folder: Path
    prog: str
    unchecked: str
    all_checked: str


class Unreadable(ValueError):
    """A record file or a declaration the writer refuses, with the reason
    it prints."""


class KitFault(Exception):
    """A file of the kit's own that cannot be read, with the line the
    writer prints after its name."""


def _reason(exc: Exception) -> str:
    """Why a file failed, on one line: the system's reason when it gives
    one, else the exception's text."""
    return (
        _one_text_line(getattr(exc, "strerror", None) or str(exc)) or "no reason given"
    )


def _ended(exc: Exception) -> str:
    """What a reader ended on, as `tree` names it: the exception's class
    name and its message, a line break in it read as one space; the class
    name alone when the message cannot be made. It never raises."""
    try:
        message = " ".join(str(exc).splitlines())
    except Exception:
        return type(exc).__name__
    return f"{type(exc).__name__}: {message}"


def read_config(root: Path) -> dict:
    """.sdlc/config.yaml as a mapping; a missing or unreadable file is empty.
    `config_fault` says whether a file that stands can be read."""
    try:
        doc = yaml.safe_load(
            (root / ".sdlc" / "config.yaml").read_text(encoding="utf-8")
        )
    except (
        OSError,
        ValueError,
        yaml.YAMLError,
    ):  # a date no calendar holds is a ValueError
        return {}
    return doc if isinstance(doc, dict) else {}


def _one_text_line(text: str) -> str:
    """The text on one line: each line break one space, the ends cut."""
    return " ".join(part.strip() for part in text.splitlines() if part.strip())


def config_fault(root: Path) -> str | None:
    """Why .sdlc/config.yaml, a file that stands, cannot be read, on one
    line; None when it is absent, which means no gate is active, or can be
    read. It cannot be read when it is not UTF-8, is no YAML or no mapping,
    or holds an `active_gates` that is no list of text, a `g1` that is no
    mapping, or a `g1.exempt` that is no list of text. A file with no key
    reads as before."""
    path = root / ".sdlc" / "config.yaml"
    if not path.is_file():
        return None
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return f"it cannot be read: {_one_text_line(exc.strerror or 'no reason given')}"
    try:
        doc = yaml.safe_load(raw.decode("utf-8"))
    except UnicodeDecodeError:
        return "it is not UTF-8"
    except (
        yaml.YAMLError,
        ValueError,
    ) as exc:  # a date no calendar holds is a ValueError
        problem = getattr(exc, "problem", None) or str(exc)
        mark = getattr(exc, "problem_mark", None)
        where = f" at line {mark.line + 1}" if mark is not None else ""
        return f"it is not valid YAML: {_one_text_line(str(problem))}{where}"
    if not isinstance(doc, dict):  # an empty or comment-only file is YAML null
        return "it is no mapping"
    if "active_gates" in doc and not _text_list(doc["active_gates"]):
        return "active_gates is no list of text"
    section = doc.get("g1")
    if "g1" in doc and not isinstance(section, dict):
        return "g1 is no mapping"
    if (
        isinstance(section, dict)
        and "exempt" in section
        and not _text_list(section["exempt"])
    ):
        return "g1.exempt is no list of text"
    return None


def _text_list(value) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def config_refusal(root: Path, feature_id: str) -> str | None:
    """The line that refuses a call on a config that stands and cannot be
    read; None when it can be read or is absent."""
    fault = config_fault(root)
    if fault is None:
        return None
    return f"{feature_id}: .sdlc/config.yaml cannot be read: {fault}"


def is_active(config: dict, feature_id: str) -> bool:
    """Whether G1 is active for the feature: listed under `active_gates`,
    and the feature not named by `g1.exempt`. A contract born of an escape
    or maintenance is gated by neither: `gated` reads its origin."""
    gates = config.get("active_gates")
    if not isinstance(gates, list) or GATE not in gates:
        return False
    section = config.get("g1")
    exempt = section.get("exempt") if isinstance(section, dict) else None
    return not (isinstance(exempt, list) and feature_id in [str(e) for e in exempt])


def born_ungated(contract) -> bool:
    """Whether a contract's `provenance.origin` is an escape or maintenance,
    which G1 does not gate; a contract that is no mapping, or names another
    origin or none, is gated as the config says."""
    provenance = contract.get("provenance") if isinstance(contract, dict) else None
    return isinstance(provenance, dict) and provenance.get("origin") in UNGATED


def gated(root: Path, config: dict, feature_id: str) -> bool:
    """Whether G1 is an active gate for the feature: `is_active`, and the
    contract at specs/<id>/contract.yaml not born of an escape or
    maintenance. A contract that cannot be read is gated as the config says."""
    if not is_active(config, feature_id):
        return False
    try:
        contract = yaml.safe_load(
            (root / "specs" / feature_id / "contract.yaml").read_text(encoding="utf-8")
        )
    except (
        OSError,
        ValueError,
        yaml.YAMLError,
    ):  # a date no calendar holds is a ValueError
        return True
    return not born_ungated(contract)


def schema_entries(config: dict, root: Path | None = None) -> list[dict] | None:
    """The `g1.schemas` entries; None when the key is absent, which is not
    the empty list. Unreadable with the reason when the key holds no list,
    or one entry is no mapping that holds `paths`, a list of strings,
    `linter`, a string, and `pin`, a string that is not empty: one such
    entry makes the whole declaration unreadable. With the root given, so
    does a pattern that is absolute, holds `..` or matches no file."""
    section = config.get("g1")
    if not isinstance(section, dict) or "schemas" not in section:
        return None
    entries = section["schemas"]
    if not isinstance(entries, list):
        raise Unreadable("it is no list")
    for n, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise Unreadable(f"entry {n} is no mapping")
        paths = entry.get("paths")
        if not isinstance(paths, list) or not all(isinstance(p, str) for p in paths):
            raise Unreadable(f"entry {n} holds no list of paths")
        if not isinstance(entry.get("linter"), str):
            raise Unreadable(f"entry {n} names no linter")
        if not isinstance(entry.get("pin"), str) or not entry["pin"]:
            raise Unreadable(f"entry {n} names no pin")
    if root is not None:
        for n, entry in enumerate(entries, start=1):
            for pattern in entry["paths"]:
                shown = _one_text_line(pattern) or repr(pattern)
                if not _plain_pattern(pattern):
                    raise Unreadable(
                        f"entry {n} holds the pattern {shown}, which is "
                        "absolute or holds .."
                    )
                if not _files(root, pattern):
                    raise Unreadable(
                        f"entry {n} holds the pattern {shown}, which matches no file"
                    )
    return entries


def schemas_in_scope(root: Path, scope: list[str], entries: list[dict]) -> list[Schema]:
    """The files on disk that match a pattern of an entry and the contract's
    scope, ordered by path; a file two entries match belongs to the first."""
    found: dict[str, Schema] = {}
    for n, entry in enumerate(entries):
        pin = entry.get("pin")
        for pattern in entry["paths"]:
            for path in _files(root, str(pattern)):
                if path not in found and in_any(path, scope):
                    found[path] = Schema(
                        path,
                        str(entry.get("linter")),
                        pin if isinstance(pin, str) else "",
                        n,
                    )
    return [found[path] for path in sorted(found)]


def _pattern(pattern: str) -> str:
    """The pattern as it is read: ends stripped, a backslash a slash, and
    no leading `./`."""
    entry = pattern.strip().replace("\\", "/")
    while entry.startswith("./"):
        entry = entry[2:].lstrip("/")
    return entry


def _plain_pattern(pattern: str) -> bool:
    """Whether the pattern stays under the root: it is no drive and no
    absolute path and holds no `..`."""
    entry = _pattern(pattern)
    return _inside(entry) and not os.path.splitdrive(entry)[0]


def _files(root: Path, pattern: str) -> list[str]:
    """The files under the root that the pattern matches, each as its path
    from the root, by the disk's own case. The walk starts at the root and
    goes only into the folders that lead to the folder the pattern names
    before its first wildcard, and never into `.git`; `matches` decides. A
    pattern that is absolute, holds `..` or that the system refuses matches
    no file."""
    entry = _pattern(pattern)
    if not entry or not _plain_pattern(entry):
        return []
    if entry.endswith("/"):
        base = entry.rstrip("/")
    else:
        cut = min((entry.index(c) for c in "*?[" if c in entry), default=len(entry))
        base = entry[:cut].rpartition("/")[0]
    wanted = [part for part in base.split("/") if part]
    paths = []
    try:
        for folder, names, files in os.walk(root):
            under = Path(folder).relative_to(root).parts
            names[:] = [
                name
                for name in names
                if name != ".git" and _leads_to(wanted, [*under, name])
            ]
            for name in files:
                path = "/".join([*under, name])
                if matches(path, entry):
                    paths.append(path)
    except (OSError, ValueError):  # a path the system refuses names none
        return []
    return paths


def _leads_to(wanted: list[str], folder: list[str]) -> bool:
    """Whether the folder is on the way to the wanted one, is it, or is
    under it."""
    n = min(len(wanted), len(folder))
    return wanted[:n] == folder[:n]


def _inside(path: str) -> bool:
    """Whether a path from the root stays under the root."""
    return (
        not Path(path).is_absolute()
        and not path.startswith("/")
        and ".." not in path.split("/")
    )


def _is_file(path: Path) -> bool:
    """Whether the path names a file on disk; a path the system refuses
    names none."""
    try:
        return path.is_file()
    except (OSError, ValueError):  # a name too long, or one that holds a NUL
        return False


def sha256_of(path: Path) -> str | None:
    """The whole SHA-256 of the file's bytes on disk; None when it cannot be read."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except (OSError, ValueError):  # a path that holds a NUL names no file
        return None


def last_record(
    root: Path, feature_id: str, condition: str, folder: Path = G1_DIR
) -> dict | None:
    """The last record of the condition in the feature's record file, in the
    gate's folder; a file that is absent or cannot be read counts as no
    record."""
    try:
        doc = yaml.safe_load(
            (root / folder / f"{feature_id}.yaml").read_text(encoding="utf-8")
        )
    except (
        OSError,
        ValueError,
        yaml.YAMLError,
    ):  # a date no calendar holds is a ValueError
        return None
    records = doc.get("records") if isinstance(doc, dict) else None
    if not isinstance(records, list):
        return None
    return next(
        (
            r
            for r in reversed(records)
            if isinstance(r, dict) and r.get("condition") == condition
        ),
        None,
    )


def _matching_run(
    runs: list, schema: Schema, pin_hash: str | None, file_hash: str | None
) -> tuple[dict, dict] | None:
    """The first run that holds the schema's result, with its file entry:
    the run's tool is the entry's linter, its pin the entry's pin with the
    hash given, and its `files` an entry for the schema's path with the
    hash given. An item of any other shape holds no result."""
    for run in runs:
        if not isinstance(run, dict) or run.get("tool") != schema.linter:
            continue
        pin, files = run.get("pin"), run.get("files")
        if not isinstance(pin, dict) or not isinstance(files, list):
            continue
        if pin.get("path") != schema.pin or pin.get("sha256") != pin_hash:
            continue
        for held in files:
            if (
                isinstance(held, dict)
                and isinstance(held.get("path"), str)
                and held["path"] == schema.path
                and held.get("sha256") == file_hash
            ):
                return run, held
    return None


def read_lint(
    root: Path, feature_id: str, scope: list[str], config: dict
) -> tuple[str, list[Finding]]:
    """G1.1's status and its findings, in path order.

    `to do` when `g1.schemas` is absent or cannot be read, or the scope is
    empty because the contract's cannot be read; `done` when no schema is
    in scope. Else each schema in scope is held against the runs of the
    last G1.1 record: it is matched by the first run, in any order, that
    holds the entry's linter and the entry's pin with the pin's hash as it
    stands now, and a file entry with the schema's path and the file's hash
    as it stands now. A file entry whose path is no text, a run that is no
    mapping, and a record with no `runs` list hold no result. A pin's file
    that is absent reads as null on both sides, and null equals null. A
    matched schema reports RS101 when its run found the tool not
    installed, once for the tool, and RS102 when it reported above 0; a
    result whose pin's hash is null is no pinned result, so its schema is
    unmatched. With no report, one unmatched schema reads `to do`.
    """
    try:
        entries = schema_entries(config, root)
    except Unreadable:
        entries = None
    if entries is None or not scope:
        return TO_DO, []
    schemas = schemas_in_scope(root, scope, entries)
    if not schemas:
        return DONE, []
    record = last_record(root, feature_id, LINT) or {}
    runs = record.get("runs") if isinstance(record.get("runs"), list) else []
    findings: list[Finding] = []
    missing: set[str] = set()  # the tools RS101 has named
    unmatched = False
    for schema in schemas:
        pin_hash = sha256_of(root / schema.pin) if schema.pin else None
        found = _matching_run(runs, schema, pin_hash, sha256_of(root / schema.path))
        if found is None:
            unmatched = True
            continue
        run, held = found
        count = held.get("reported")
        if run.get("installed") is False:
            if schema.linter not in missing:
                missing.add(schema.linter)
                findings.append(
                    Finding(
                        feature_id,
                        LINT,
                        "RS101",
                        NOT_INSTALLED.format(tool=schema.linter),
                    )
                )
        elif pin_hash is None or not isinstance(count, int) or isinstance(count, bool):
            unmatched = True
        elif count > 0:
            findings.append(
                Finding(
                    feature_id,
                    LINT,
                    "RS102",
                    NOT_CLEAN.format(file=schema.path, tool=schema.linter, n=count),
                )
            )
    if findings:
        return FAILED, findings
    return (TO_DO if unmatched else DONE), []


def components(root: Path) -> list[dict] | None:
    """The entries of specs/components.yaml; None when the file is absent,
    which is not the empty list. Unreadable with the reason when the file
    is no YAML or the declaration's schema refuses it: one such entry makes
    the whole declaration unreadable. KitFault when the kit's own schema
    cannot be read, which no declaration is at fault for."""
    path = root / COMPONENTS
    if not path.exists():
        return None
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise Unreadable(getattr(exc, "strerror", None) or "cannot be read") from None
    except (
        yaml.YAMLError,
        ValueError,
    ) as exc:  # a date no calendar holds is a ValueError
        mark = getattr(exc, "problem_mark", None)
        raise Unreadable(
            f"YAML error at line {mark.line + 1}" if mark is not None else "YAML error"
        ) from None
    schema = _kit_schema()
    error = next(iter(Draft202012Validator(schema).iter_errors(doc)), None)
    if error is not None:
        where = "/".join(str(part) for part in error.absolute_path)
        raise Unreadable(f"{where}: {error.message}" if where else error.message)
    seen: set[str] = set()
    for entry in doc["components"]:
        name = _one_text_line(str(entry.get("id")))
        if name in seen:
            raise Unreadable(f"component {name} is declared more than once")
        seen.add(name)
        for key in ("model", "model_config"):
            if isinstance(entry.get(key), str) and _outside(root, entry[key]):
                raise Unreadable(
                    f"component {name}: {key} {_one_text_line(entry[key])} "
                    "is outside the repository"
                )
    return doc["components"]


def _kit_schema() -> dict:
    """The component declaration's schema, which ships with the kit; KitFault
    with the line the writer prints when the file cannot be read, is no
    JSON, or is no schema."""
    try:
        schema = json.loads(COMPONENT_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        reason = _one_text_line(exc.message) or "no reason given"
    except (OSError, ValueError) as exc:  # not JSON, or not UTF-8
        reason = _reason(exc)
    else:
        return schema
    raise KitFault(
        f"the kit's schema cannot be read: {COMPONENT_SCHEMA.name} ({reason})"
    )


def _outside(root: Path, path: str) -> bool:
    """Whether the path, joined to the root and resolved, leaves the root: a
    path that is absolute, or climbs out with `..`, outside the repository.
    An absolute path inside it stays inside; a path the system refuses
    leaves nothing."""
    try:
        return not (root / _entry(path)).resolve().is_relative_to(root.resolve())
    except (OSError, ValueError):  # a name that holds a NUL
        return False


def entries_in_scope(scope: list[str], entries: list[dict]) -> list[dict]:
    """The declaration's entries one of whose `paths` overlaps one entry of
    the contract's scope, in the declaration's order. An entry is left out
    only when no path could fall under both entries, for each such pair.
    Letter case is ignored, and an entry the kit cannot read plainly
    counts as overlapping. A link from one folder to another is not seen,
    since nothing is read from disk."""
    return [
        entry
        for entry in entries
        if any(_overlap(path, held) for path in entry["paths"] for held in scope)
    ]


def hard_cores_in_scope(scope: list[str], entries: list[dict]) -> list[dict]:
    """The hard cores among `entries_in_scope`."""
    return entries_in_scope(scope, [entry for entry in entries if entry["hard_core"]])


def _overlap(one: str, other: str) -> bool:
    """Whether two path entries overlap, read from the two texts alone:
    they do not only when no path could fall under both. The texts cannot
    tell a file from a folder, and a wildcard crosses a slash, so each
    doubt counts as an overlap. An entry the kit cannot read plainly
    overlaps every entry, the root among them. Letter case is ignored:
    the two texts are compared casefolded. Two entries with no wildcard
    overlap when they are equal or one is a folder that holds the other;
    an entry with none and one with a wildcard when the first starts with
    the second's text before its first wildcard, or is a folder that
    holds that text; two with a wildcard when that text of one starts
    with the other's. A link from one folder to another is not seen,
    since nothing is read from disk."""
    one, other = _path(one), _path(other)
    if not (_plain(one) and _plain(other)):
        return True
    one, other = one.casefold(), other.casefold()
    a, b = _literal(one), _literal(other)
    if _wild(one) and _wild(other):
        return a.startswith(b) or b.startswith(a)
    if _wild(one):
        return other.startswith(a) or a.startswith(other + "/")
    if _wild(other):
        return one.startswith(b) or b.startswith(one + "/")
    return one == other or one.startswith(other + "/") or other.startswith(one + "/")


def _entry(text: str) -> str:
    return text.strip().replace("\\", "/")


def _path(text: str) -> str:
    """The entry as the overlap rule reads it: with no leading `./` or
    `/` and no trailing `/`, and empty when it names the root."""
    entry = _entry(text)
    while entry.startswith(("./", "/")):
        entry = entry[2:] if entry.startswith("./") else entry[1:]
    entry = entry.rstrip("/")
    return "" if entry == "." else entry


def _plain(entry: str) -> bool:
    """Whether the overlap rule can read the entry from its text: it holds
    no `:`, so no drive, and split on `/` no segment is empty, `.` or
    `..`, or has white space at either end. The root is not plain."""
    return ":" not in entry and all(
        segment not in ("", ".", "..") and segment == segment.strip()
        for segment in entry.split("/")
    )


def _wild(entry: str) -> bool:
    return any(c in entry for c in "*?[")


def _literal(entry: str) -> str:
    """The entry's text before its first wildcard; the whole text when it
    has none."""
    return entry[
        : min((entry.index(c) for c in "*?[" if c in entry), default=len(entry))
    ]


def _has_model(root: Path, core: dict) -> bool:
    """Whether the hard core's entry holds a `model` whose file is on disk;
    a path the system refuses reads as a file that is absent."""
    return "model" in core and _is_file(root / _entry(core["model"]))


def _pins(root: Path, core: dict) -> dict:
    """What a G1.2 record holds of a hard core that has a model, but for the
    result: the component, the tool, the folder of the model with its hash,
    and the configuration with its path and its file's hash, each as it
    stands now."""
    model, config = _entry(core["model"]), core["model_config"]
    folder = model.rpartition("/")[0]
    return {
        "component": core["id"],
        "tool": core["checker"],
        "model_folder": {
            "path": f"{folder}/" if folder else "./",
            "sha256": folder_hash(root / folder if folder else root, core["checker"]),
        },
        "config": {"path": config, "sha256": sha256_of(root / config)},
    }


def folder_hash(folder: Path, tool: str) -> str | None:
    """The SHA-256 of the model's folder: each file under it, subfolders
    too, whose extension is the checker's, by its path from the folder and
    its bytes, in path order. A trace module TLC writes beside the model,
    `<stem>_TTrace_<digits>.tla`, is left out. None when a file or a folder
    cannot be read."""
    suffixes = MODEL_SUFFIXES.get(tool, ())
    found: list[tuple[str, Path]] = []
    try:
        for where, _, names in os.walk(folder, onerror=_raise):
            under = Path(where).relative_to(folder).parts
            for name in names:
                if Path(name).suffix.lower() in suffixes and not _TRACE.fullmatch(name):
                    found.append(("/".join([*under, name]), Path(where) / name))
    except (OSError, ValueError):
        return None
    digest = hashlib.sha256()
    for path, file in sorted(found):
        held = sha256_of(file)
        if held is None:
            return None
        digest.update(f"{path}\0{held}\n".encode("utf-8", errors="surrogatepass"))
    return digest.hexdigest()


def _raise(exc: OSError) -> None:
    raise exc


def read_model(
    root: Path, feature_id: str, scope: list[str]
) -> tuple[str, list[Finding]]:
    """G1.2's status and its findings, in the declaration's order.

    `to do` when specs/components.yaml is absent or cannot be read, or the
    contract holds no scope entry to read a hard core against; `done` when
    no hard core is in scope. Else each hard core in scope reports RS201
    when it has no model, whatever a record holds, and is else held
    against the last G1.2 record: it is matched when the record holds its
    component with the declared checker, the hash of the model's folder
    and the configuration's hash, each as it stands now; an entry of the
    old form, which holds the model's file in place of its folder, is none.
    A configuration's file that is absent reads as null on both sides, and
    null equals null; a model's folder that cannot be read is unmatched. A
    matched hard core reports RS202 when the record found the tool not
    installed, once for the tool, and RS203 when its result is `fail`; a
    result whose configuration's hash is null is no pinned result, and a
    result that is neither `pass` nor `fail` is none, so its hard core is
    unmatched. With no report, one unmatched hard core reads `to do`.
    """
    try:
        entries = components(root)
    except Unreadable:
        entries = None
    if entries is None or not scope:
        return TO_DO, []
    cores = hard_cores_in_scope(scope, entries)
    if not cores:
        return DONE, []
    record = last_record(root, feature_id, MODEL) or {}
    held = record.get("cores") if isinstance(record.get("cores"), list) else []
    findings: list[Finding] = []
    missing: set[str] = set()  # the tools RS202 has named
    unmatched = False
    for core in cores:
        if not _has_model(root, core):
            findings.append(
                Finding(
                    feature_id, MODEL, "RS201", NO_MODEL.format(component=core["id"])
                )
            )
            continue
        pins = _pins(root, core)
        tool = pins["tool"]
        entry = next(
            (
                e
                for e in held
                if isinstance(e, dict)
                and all(e.get(key) == value for key, value in pins.items())
            ),
            None,
        )
        if entry is None or pins["model_folder"]["sha256"] is None:
            unmatched = True
        elif entry.get("installed") is False:
            if tool not in missing:
                missing.add(tool)
                findings.append(
                    Finding(feature_id, MODEL, "RS202", NO_CHECKER.format(tool=tool))
                )
        elif entry.get("installed") is not True or pins["config"]["sha256"] is None:
            unmatched = True
        elif entry.get("result") == FAIL:
            findings.append(
                Finding(
                    feature_id,
                    MODEL,
                    "RS203",
                    NOT_PASSING.format(component=core["id"], tool=tool),
                )
            )
        elif entry.get("result") != PASS:
            unmatched = True
    if findings:
        return FAILED, findings
    return (TO_DO if unmatched else DONE), []


def items(path: Path | None = None) -> dict[int, str]:
    """A review's items, each number with its name, in the file's order: from
    the file given, else G1.3's data/g1-items.yaml."""
    doc = yaml.safe_load((path or ITEMS_PATH).read_text(encoding="utf-8"))
    return {entry["n"]: entry["name"] for entry in doc["items"]}


def _one_line(value: str) -> bool:
    """Whether the text holds no line break, at any place, its ends
    included: `str.splitlines` decides what a line break is."""
    return not value or value.splitlines() == [value]


def _names(value) -> bool:
    """Whether the value is a text on one line that holds a letter or a
    digit: blanks, a dash or a zero-width space name no person and no
    section."""
    return (
        isinstance(value, str)
        and _one_line(value)
        and any(ch.isalnum() for ch in value)
    )


def ready_revision(lines: list[str]) -> int | None:
    """The revision a document's contract was derived from, the one reader
    of a `Ready:` row, which `tree.drift` calls too: of the first table's
    rows that name a `derived from rM`, the one with the highest N gives M,
    the lower row winning a tie. None when the lines hold no table or no
    such row."""
    revision, newest, started = None, -1, False
    for line in lines:
        row = line.strip()
        if not row.startswith("|"):
            if started:  # only the first table is read
                break
            continue
        started = True
        if row.endswith("|") and not row.endswith("\\|"):
            row = row[:-1]
        cells = [cell.strip() for cell in _PIPE.split(row)[1:]]
        cell = cells[-1] if cells else ""
        match = _REVISION.match(cell)
        if match is None or not cell.startswith(READY, match.end()):
            continue
        derived = _DERIVED.search(cell, match.end())
        if derived is not None and int(match.group(1)) >= newest:
            newest, revision = int(match.group(1)), int(derived.group(1))
    return revision


def _ready_revision(path: Path) -> int | None:
    """`ready_revision` of the file's lines; None when the file cannot be
    read as text."""
    try:
        lines = path.read_bytes().decode("utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    return ready_revision(lines)


def derived_from(root: Path, feature_id: str) -> dict[str, str]:
    """The revisions the contract was derived from, each as `r<M>`:
    `requirements` from docs/features/<id>.md and `design` from
    docs/features/<id>.design.md, a key the mapping holds only when that
    file is there. Unreadable with the reason when the requirements
    document is no file, or a document names no revision."""
    found: dict[str, str] = {}
    for key, name in (
        ("requirements", f"{feature_id}.md"),
        ("design", f"{feature_id}.design.md"),
    ):
        shown = (FEATURES / name).as_posix()
        if not (root / FEATURES / name).is_file():
            if key == "design":
                continue
            raise Unreadable(f"no feature document at {shown}")
        revision = _ready_revision(root / FEATURES / name)
        if revision is None:
            raise Unreadable(f'{shown} holds no "Ready:" row that names a revision')
        found[key] = f"r{revision}"
    return found


def _unchecked(record: dict, names: dict[int, str]) -> list[tuple[int, str]] | None:
    """The unchecked items of a well-formed review record, each number
    with its section, ends stripped, by number; None when the record is
    not well formed. A well-formed record holds `by`, a text that names a
    person, and `seat`, a text on one line that is not blank; its `items`
    is a list of one mapping for each item, in any order, whose `n` is an
    int and no bool, whose `name` is the items file's name for that
    number and whose `checked` is a bool; each unchecked entry holds
    `section`, a text that names a section."""
    seat, entries = record.get("seat"), record.get("items")
    if not _names(record.get("by")):
        return None
    if not (isinstance(seat, str) and seat.strip() and _one_line(seat)):
        return None
    if not isinstance(entries, list) or len(entries) != len(names):
        return None
    seen: set[int] = set()
    unchecked: dict[int, str] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            return None
        n, checked = entry.get("n"), entry.get("checked")
        if type(n) is not int or n not in names or n in seen:
            return None
        seen.add(n)
        if entry.get("name") != names[n] or type(checked) is not bool:
            return None
        if not checked:
            if not _names(entry.get("section")):
                return None
            unchecked[n] = entry["section"].strip()
    return sorted(unchecked.items())


def _held_revisions(record: dict) -> dict:
    """The revisions a review record names, keyed as `derived_from` keys
    them."""
    return {key: record[key] for key in ("requirements", "design") if key in record}


def read_review(root: Path, feature_id: str) -> tuple[str, list[Finding]]:
    """G1.3's status and its findings, by item number.

    Only the last G1.3 record counts, with no falling back to an earlier
    one. The documents are read first: where the requirements document
    is no file, the status is `failed` with the one RS302 finding and
    nothing else, whatever the record holds. Else `to do` when there is
    no record or it is not well formed. A well-formed record that leaves
    an item unchecked reports RS301 for
    each, whatever the documents say now. One that checks every item
    reads `done` only when its `requirements` and its `design` equal, as
    text, the revisions the documents' `Ready:` rows name now, the
    `design` key absent on both sides when the feature holds no design
    document; a document that names no revision reads `to do`. The seat
    is held against the roster at the call alone.
    """
    if not (root / FEATURES / f"{feature_id}.md").is_file():
        return FAILED, [
            Finding(feature_id, REVIEW, "RS302", NO_DOCUMENT.format(feature=feature_id))
        ]
    names = items()
    record = last_record(root, feature_id, REVIEW)
    unchecked = _unchecked(record, names) if record is not None else None
    if unchecked is None:
        return TO_DO, []
    if unchecked:
        return FAILED, [
            Finding(
                feature_id,
                REVIEW,
                "RS301",
                UNCHECKED.format(n=n, item=names[n], section=section),
            )
            for n, section in unchecked
        ]
    try:
        current = derived_from(root, feature_id)
    except Unreadable:
        return TO_DO, []
    return (DONE if _held_revisions(record) == current else TO_DO), []


def main_g1_check(args) -> int:
    """`taskcontract g1-check`: the findings of G1.1, then G1.2's and then
    G1.3's, and after them the three conditions' statuses. Exit 0 when all
    three read `done`, 1 when they do not, 2 when the id has no contract,
    G1 is not active for the feature, the config cannot be read or a reader
    fails."""
    root, feature_id = Path(args.root), args.id
    scope = contract_scope(root, feature_id)
    if scope is None:
        return _refuse(_no_contract(feature_id))
    unread = config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    config = read_config(root)
    if not gated(root, config, feature_id):
        return _refuse(_not_active(feature_id))
    readers = (
        (LINT, lambda: read_lint(root, feature_id, scope, config)),
        (MODEL, lambda: read_model(root, feature_id, scope)),
        (REVIEW, lambda: read_review(root, feature_id)),
    )
    statuses: dict[str, str] = {}
    findings: list[Finding] = []
    for condition, reader in readers:
        try:
            statuses[condition], found = reader()
        except Exception as exc:  # the first reader that fails is the one named
            return _refuse(
                f"{feature_id}: unreadable G1 reading: {condition} ({_ended(exc)})"
            )
        findings += found
    note = ", ".join(f"{condition} {status}" for condition, status in statuses.items())
    green = all(status == DONE for status in statuses.values())
    if args.as_json:
        print(json.dumps({"note": note, "findings": [asdict(f) for f in findings]}))
    elif green:
        print(f"g1-green: {feature_id}")
    else:
        for finding in findings:
            print(finding.line)
        print(f"{feature_id}: {note}")
    return 0 if green else 1


def main_g1_record(args) -> int:
    """`taskcontract g1-record`: `lint` for G1.1, `model` for G1.2 and
    `review` for G1.3. The working directory is the repository."""
    if args.kind == "model":
        return record_model(Path("."), args.id)
    if args.kind == "review":
        return record_review(
            Path("."), args.id, args.by, args.seat, args.checked, args.unchecked
        )
    return record_lint(Path("."), args.id)


def record_lint(root: Path, feature_id: str) -> int:
    """Run each linter the schemas in scope call for and append one G1.1
    record: exit 0 when every file lints clean or no schema is in scope, 1
    when a file does not or a tool is not installed, 2 when the call is
    refused or a tool ends on an error of its own.

    The contract, the gate, the contract's scope, the declaration, the
    schemas, the linters' names and the record file are checked in that
    order before a tool starts, not even for its version, and nothing is
    printed or written before every run has finished, so a call that exits
    2 writes nothing. One run is made for each `g1.schemas` entry that has
    a schema in scope, in the declaration's order. A tool that did not
    start is recorded as not installed for that run alone; one that
    started and ended on its own error gives no result for the call.
    """
    try:
        scope = contract_scope(root, feature_id)
    except (
        ValueError
    ):  # a contract that is not UTF-8, or holds a date no calendar holds
        scope = []
    if scope is None:
        return _refuse(_no_contract(feature_id))
    unread = config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    config = read_config(root)
    if not gated(root, config, feature_id):
        return _refuse(_not_active(feature_id))
    if not scope:
        return _refuse(_no_scope(feature_id))
    try:
        entries = schema_entries(config, root)
    except Unreadable as exc:
        return _refuse(f"{feature_id}: g1.schemas cannot be read: {exc}")
    if entries is None:
        return _refuse(f"{feature_id}: no g1.schemas in .sdlc/config.yaml")
    for n, entry in enumerate(entries, start=1):  # no call can carry a NUL
        if "\0" in entry["pin"]:
            return _refuse(
                f"{feature_id}: g1.schemas cannot be read: entry {n} "
                "names a pin that holds a NUL character"
            )
    schemas = schemas_in_scope(root, scope, entries)
    if not schemas:
        print(NO_SCHEMA)
        return 0
    runs = [
        [schema for schema in schemas if schema.entry == n]
        for n in sorted({schema.entry for schema in schemas})
    ]
    unknown = next(
        (run[0].linter for run in runs if run[0].linter not in LINTERS), None
    )
    if unknown is not None:
        return _refuse(
            f"{feature_id}: g1.schemas names a linter the kit does not know: {unknown}"
        )
    for run in runs:
        inside = _inside_root(root, run[0].linter)
        if inside is not None:
            return _refuse(
                f"{feature_id}: {run[0].linter} resolves inside the repository: {inside}"
            )
    path = root / G1_DIR / f"{feature_id}.yaml"
    try:
        doc = _existing(path)
    except Unreadable as exc:
        return _refuse(
            f"{PROG}: unreadable record: {(G1_DIR / path.name).as_posix()} ({exc})"
        )
    held, results = [], []
    for run in runs:
        tool, pin = run[0].linter, run[0].pin
        try:
            result = _lint_run(root, tool, pin, run)
        except NoResult as exc:
            for text in exc.args:
                print(text, file=sys.stderr)
            return 2
        results.append(result)
        held.append(
            {
                "tool": tool,
                "tool_version": result[0] if result else None,
                "installed": result is not None,
                "pin": {"path": pin, "sha256": sha256_of(root / pin) if pin else None},
                "files": [
                    {
                        "path": schema.path,
                        "sha256": sha256_of(root / schema.path),
                        "reported": result[1][n] if result else None,
                    }
                    for n, schema in enumerate(run)
                ],
            }
        )
    doc["records"].append(
        {
            "condition": LINT,
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "head": head_id(root),
            "runs": held,
        }
    )
    try:
        _write(path, doc)
    except Unreadable as exc:
        return _refuse(f"{PROG}: {exc}")
    named: set[str] = set()  # the tools the not-installed line has named
    for run, result in zip(runs, results, strict=True):
        tool = run[0].linter
        if result is None:
            if tool not in named:
                named.add(tool)
                print(NOT_INSTALLED.format(tool=tool))
            continue
        for schema, count in zip(run, result[1], strict=True):
            line = CLEAN if count == 0 else NOT_CLEAN
            print(line.format(file=schema.path, tool=tool, n=count))
    print(f"recorded: {(G1_DIR / path.name).as_posix()}")
    green = all(result is not None and not any(result[1]) for result in results)
    return 0 if green else 1


def _lint_run(
    root: Path, tool: str, pin: str, run: list[Schema]
) -> tuple[str, list[int]] | None:
    """One run: the tool's version and the count for each file of the run,
    in path order. None when the tool is not found or did not start, with
    no more file linted. NoResult with the tool's text when the tool
    started and ended on an error of its own."""
    program = shutil.which(tool)
    started = _start([program, "--version"], root) if program is not None else None
    if started is None:
        return None
    counts = []
    for schema in run:
        result = _start(_argv(program, tool, schema.path, pin), root)
        if result is None:  # the tool did not start: recorded as not installed
            return None
        count = COUNTS[tool](result)
        if count is None:
            raise NoResult(*_tool_lines(result))
        counts.append(count)
    return started.stdout.strip(), counts


def _argv(program: str, tool: str, file: str, pin: str) -> list[str]:
    """The linter's call for one file, started by the path `shutil.which`
    returned. Spectral is quiet, so a clean run prints a JSON array alone,
    and fails from a warning up."""
    if tool == "buf":
        return [
            program,
            "lint",
            "--config",
            pin,
            "--path",
            file,
            "--error-format",
            "json",
        ]
    return [
        program,
        "lint",
        file,
        "--ruleset",
        pin,
        "--format",
        "json",
        "--quiet",
        "--fail-severity",
        "warn",
    ]


def _start(argv: list[str], folder: Path) -> subprocess.CompletedProcess | None:
    """One tool call inside the folder, its output captured, with no window
    and no time limit; None when the tool cannot start."""
    try:
        return subprocess.run(
            argv,
            cwd=folder,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW,
        )
    except OSError:
        return None


def _spectral_count(result: subprocess.CompletedProcess) -> int | None:
    """The rows that are an error or a warning; None when Spectral ended on
    an error of its own, printed no JSON array, or exited 1 with no such
    row: a file is clean only on exit 0."""
    if result.returncode not in (0, 1):
        return None
    try:
        rows = json.loads(result.stdout)
    except ValueError:
        return None
    if not isinstance(rows, list):
        return None
    count = sum(
        1 for row in rows if isinstance(row, dict) and row.get("severity") in COUNTED
    )
    return None if result.returncode == 1 and count == 0 else count


def _buf_count(result: subprocess.CompletedProcess) -> int | None:
    """The stdout lines that are a JSON object; None when buf ended on an
    error with no such line."""
    count = 0
    for line in (result.stdout or "").splitlines():
        try:
            count += isinstance(json.loads(line), dict)
        except ValueError:
            continue
    return None if result.returncode != 0 and count == 0 else count


COUNTS = {"spectral": _spectral_count, "buf": _buf_count}


class NoResult(Exception):
    """A checker that started and gave no result, with the lines the writer
    prints to stderr."""


def record_model(root: Path, feature_id: str) -> int:
    """Check the model of each hard core in scope and append one G1.2
    record: exit 0 when every hard core in scope has a model that passes
    or none is in scope, 1 when one has no model, one does not pass or a
    checker is not installed, 2 when the call is refused or a tool ends
    on an error of its own.

    The contract, the gate, the contract's scope, the declaration, the
    hard cores and the record file are checked in that order before a
    tool starts, and nothing is printed or written before every tool has
    run, so a call that exits 2 writes nothing. A contract whose scope
    cannot be read, or holds no entry, is refused. A hard core with no
    model gets its line and no entry: the rule reads the declaration. A
    checker is found by its bare name, with no version call; one that is
    not found or did not start is recorded as not installed, and one that
    started and ended on its own error gives no result, as does a hard
    core whose configuration P cannot read or whose working folder TLC
    cannot get. Each file is hashed before its tool starts.
    """
    scope = contract_scope(root, feature_id)
    if scope is None:
        return _refuse(_no_contract(feature_id))
    unread = config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    if not gated(root, read_config(root), feature_id):
        return _refuse(_not_active(feature_id))
    if not scope:
        return _refuse(_no_scope(feature_id))
    try:
        entries = components(root)
    except Unreadable as exc:
        return _refuse(f"{feature_id}: {COMPONENTS.as_posix()} cannot be read: {exc}")
    except KitFault as exc:
        return _refuse(f"{PROG}: {exc}")
    if entries is None:
        return _refuse(
            f"{feature_id}: no component declaration at {COMPONENTS.as_posix()}"
        )
    for entry in entries:  # no call can carry a NUL
        for key in ("model", "model_config"):
            if isinstance(entry.get(key), str) and "\0" in entry[key]:
                return _refuse(
                    f"{feature_id}: {COMPONENTS.as_posix()} cannot be read: "
                    f"component {_one_text_line(str(entry['id']))}: {key} "
                    "holds a NUL character"
                )
    cores = hard_cores_in_scope(scope, entries)
    if not cores:
        print(NO_HARD_CORE)
        return 0
    refused = _refused_core(root, feature_id, cores)
    if refused is not None:
        return _refuse(refused)
    path = root / G1_DIR / f"{feature_id}.yaml"
    try:
        doc = _existing(path)
    except Unreadable as exc:
        return _refuse(
            f"{PROG}: unreadable record: {(G1_DIR / path.name).as_posix()} ({exc})"
        )
    programs: dict[str, str | None] = {}  # each tool's path; None when not installed
    named: set[str] = set()  # the tools the not-installed line has named
    lines, held, green = [], [], True
    for core in cores:
        if not _has_model(root, core):
            lines.append(NO_MODEL.format(component=core["id"]))
            green = False
            continue
        pins = _pins(root, core)
        component, tool = pins["component"], pins["tool"]
        if tool not in programs:
            programs[tool] = shutil.which(tool)
        result = None
        if programs[tool] is not None:
            try:
                result = CHECKS[tool](programs[tool], root, core, feature_id)
            except NoResult as exc:
                for text in exc.args:
                    print(text, file=sys.stderr)
                return 2
            if result is None:  # the tool did not start: recorded as not installed
                programs[tool] = None
        held.append({**pins, "installed": result is not None, "result": result})
        if result is None and tool not in named:
            named.add(tool)
            lines.append(NO_CHECKER.format(tool=tool))
        elif result is not None:
            line = PASSING if result == PASS else NOT_PASSING
            lines.append(line.format(component=component, tool=tool))
        green = green and result == PASS
    if held:
        doc["records"].append(
            {
                "condition": MODEL,
                "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "head": head_id(root),
                "cores": [
                    {
                        key: entry[key]
                        for key in (
                            "component",
                            "tool",
                            "installed",
                            "model_folder",
                            "config",
                            "result",
                        )
                    }
                    for entry in held
                ],
            }
        )
        try:
            _write(path, doc)
        except Unreadable as exc:
            return _refuse(f"{PROG}: {exc}")
    for line in lines:
        print(line)
    if held:
        print(f"recorded: {(G1_DIR / path.name).as_posix()}")
    return 0 if green else 1


def _inside_root(root: Path, tool: str) -> str | None:
    """Where the tool's name resolves inside the repository, as a path from
    the root with forward slashes; None when the tool is not found or its
    real path lies outside. The lookup is the one that starts the tool."""
    program = shutil.which(tool)
    if program is None:
        return None
    try:
        real, base = Path(program).resolve(), root.resolve()
        return real.relative_to(base).as_posix() if real.is_relative_to(base) else None
    except (OSError, ValueError):
        return None


def _refused_core(root: Path, feature_id: str, cores: list[dict]) -> str | None:
    """The line that refuses a model call before any tool starts: a checker
    that resolves inside the repository, or the configuration of a P model
    that names no test case. The cores are read in order, only those with a
    model, and a configuration P cannot read is left to its run."""
    named: set[str] = set()
    for core in cores:
        if not _has_model(root, core):
            continue
        tool = core["checker"]
        if tool not in named:
            named.add(tool)
            inside = _inside_root(root, tool)
            if inside is not None:
                return f"{feature_id}: {tool} resolves inside the repository: {inside}"
        if tool == "p":
            try:
                words = (
                    (root / core["model_config"]).read_text(encoding="utf-8").split()
                )
            except (OSError, UnicodeDecodeError):
                continue
            if any("\0" in word for word in words):
                continue  # P cannot read it either: left to its run
            if "-tc" not in words[:-1]:
                return (
                    f"{feature_id}: the configuration of {core['id']} names no "
                    f"test case: {core['model_config']}"
                )
    return None


def _tlc(program: str, root: Path, core: dict, feature_id: str) -> str | None:
    """One TLC run inside the model's folder, the model by its file name and
    the configuration by its absolute path. TLC names its working folder
    from the clock, so each run gets a fresh `-metadir` outside the
    repository, removed on every path. A folder that cannot be made gives
    no result, and TLC does not start. None when TLC cannot start."""
    model = root / _entry(core["model"])
    try:
        metadir = tempfile.mkdtemp(prefix="taskcontract-g1-")
    except OSError as exc:
        raise NoResult(
            f"{feature_id}: no working folder for the model of {core['id']}: "
            f"{exc.strerror or 'it cannot be made'}"
        ) from None
    try:
        result = _start(
            [
                program,
                "-metadir",
                metadir,
                "-config",
                os.path.abspath(root / core["model_config"]),
                model.name,
            ],
            model.parent,
        )
    finally:
        shutil.rmtree(metadir, ignore_errors=True)
    return None if result is None else _verdict("tlc", result)


def _p(program: str, root: Path, core: dict, feature_id: str) -> str | None:
    """P's two calls inside the model's folder: the project compiled, then
    checked with the words of the configuration's file, which are read
    before P starts. A configuration that cannot be read gives no result
    with no call made; a compile that does not exit 0 gives no result,
    and no check follows. None when P cannot start."""
    model = root / _entry(core["model"])
    unread = NoResult(
        f"{feature_id}: the configuration of {core['id']} cannot be "
        f"read: {core['model_config']}"
    )
    try:
        words = (root / core["model_config"]).read_text(encoding="utf-8").split()
    except (OSError, UnicodeDecodeError):
        raise unread from None
    if any("\0" in word for word in words):  # no call can carry a NUL
        raise unread
    built = _start([program, "compile", "--pproj", model.name], model.parent)
    if built is None:
        return None
    if built.returncode != 0:
        raise NoResult(*_tool_lines(built))
    result = _start([program, "check", *words], model.parent)
    return None if result is None else _verdict("p", result)


def _verdict(tool: str, result: subprocess.CompletedProcess) -> str:
    """The result by the exit code: 0 passes, and a code by which the
    checker says its search found a violation fails. NoResult with the
    tool's lines for any other code: an error of the tool's own."""
    if result.returncode == 0:
        return PASS
    if result.returncode in VIOLATION[tool]:
        return FAIL
    raise NoResult(*_tool_lines(result))


def _tool_lines(result: subprocess.CompletedProcess) -> list[str]:
    """What the tool printed, its stderr first, each stream that is not blank."""
    return [
        text.rstrip("\n")
        for text in (result.stderr, result.stdout)
        if text and text.strip()
    ]


CHECKS = {"tlc": _tlc, "p": _p}


class Refused(Exception):
    """A review call the writer cannot use, with the words its one line
    prints after the feature's id."""


def record_review(
    root: Path,
    feature_id: str,
    by: list[str],
    seat: list[str],
    checked: list[str],
    unchecked: list[str],
) -> int:
    """Append one G1.3 record of a named person's answers: exit 0 when the
    review checks every item, 1 when it leaves one unchecked, 2 when the
    call is refused.

    Each option comes as the list of its values, so a repeat is seen. The
    contract, the gate and the contract's scope are checked here, and the
    rest by `write_review`.
    """
    try:
        scope = contract_scope(root, feature_id)
    except UnicodeDecodeError:  # a contract that is not UTF-8 has no scope to read
        scope = []
    if scope is None:
        return _refuse(_no_contract(feature_id))
    unread = config_refusal(root, feature_id)
    if unread is not None:
        return _refuse(unread)
    if not gated(root, read_config(root), feature_id):
        return _refuse(_not_active(feature_id))
    if not scope:
        return _refuse(_no_scope(feature_id))
    return write_review(
        root,
        feature_id,
        Review(REVIEW, ITEMS_PATH, G1_DIR, PROG, UNCHECKED, ALL_CHECKED),
        by,
        seat,
        checked,
        unchecked,
    )


def write_review(
    root: Path,
    feature_id: str,
    review: Review,
    by: list[str],
    seat: list[str],
    checked: list[str],
    unchecked: list[str],
) -> int:
    """The writer that G1.3 and G2.3 share, for a call whose contract, gate
    and scope are checked: exit 0, 1 or 2 as `record_review` says.

    The signer, the seat, the items, the documents' revisions and the
    record file are checked in that order, and nothing is written before
    every check has passed, so a call that exits 2 writes nothing. The
    record holds the revision each document's `Ready:` row names at the
    call, and no `design` when the feature holds no design document.
    """
    try:
        names = items(review.items)
    except (OSError, ValueError, yaml.YAMLError, KeyError, TypeError) as exc:
        return _refuse(
            f"{review.prog}: the kit's items cannot be read: "
            f"{review.items.name} ({_reason(exc)})"
        )
    try:
        signer = _signer(by)
        sat = _seat(root, seat)
        sections = _answers(checked, unchecked, names)
        revisions = derived_from(root, feature_id)
    except (Refused, Unreadable) as exc:
        return _refuse(f"{feature_id}: {exc}")
    path = root / review.folder / f"{feature_id}.yaml"
    shown = (review.folder / path.name).as_posix()
    try:
        doc = _existing(path)
    except Unreadable as exc:
        return _refuse(f"{review.prog}: unreadable record: {shown} ({exc})")
    doc["records"].append(
        {
            "condition": review.condition,
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "head": head_id(root),
            "by": signer,
            "seat": sat,
            **revisions,
            "items": [
                {
                    "n": n,
                    "name": name,
                    "checked": n not in sections,
                    **({"section": sections[n]} if n in sections else {}),
                }
                for n, name in names.items()
            ],
        }
    )
    try:
        _write(path, doc, review.folder)
    except Unreadable as exc:
        return _refuse(f"{review.prog}: {exc}")
    for n in sorted(sections):
        print(review.unchecked.format(n=n, item=names[n], section=sections[n]))
    if not sections:
        print(review.all_checked.format(count=len(names)))
    print(f"recorded: {shown}")
    return 1 if sections else 0


def _once(option: str, values: list[str]) -> str:
    """The option's one value; Refused when it is absent or repeated, even
    twice with the same value."""
    if len(values) != 1:
        raise Refused(f"{option} is given {len(values)} times; a review takes it once")
    return values[0]


def _signer(by: list[str]) -> str:
    """The signer's name, outer blanks cut; Refused for a name that holds
    a line break, or no letter and no digit."""
    name = _once("--by", by)
    if not _names(name):
        raise Refused(f"--by {ascii(name)} names no person")
    return name.strip()


def _seat(root: Path, seat: list[str]) -> str:
    """The signer's seat as given; Refused when it does not equal, to the
    letter, one value of the ratified `intake-seat` term. A term's file
    that is absent, not UTF-8, no YAML mapping or not ratified gives no
    term. `values` that is no list holds no seat, and neither does a
    value that is no text; an empty seat is never one."""
    given = _once("--seat", seat)
    try:
        term = yaml.safe_load((root / SEAT_TERM).read_text(encoding="utf-8"))
    except (
        OSError,
        ValueError,
        yaml.YAMLError,
    ):  # a date no calendar holds is a ValueError
        term = None
    if not isinstance(term, dict) or term.get("status") != "ratified":
        raise Refused(f"no ratified intake-seat term at {SEAT_TERM.as_posix()}")
    values = term.get("values")
    seats = (
        [v for v in values if isinstance(v, str)] if isinstance(values, list) else []
    )
    if not given or not _one_line(given) or given not in seats:
        raise Refused(
            f"--seat {ascii(given)} is no value of the ratified intake-seat term"
        )
    return given


def _answers(
    checked: list[str], unchecked: list[str], names: dict[int, str]
) -> dict[int, str]:
    """Each unchecked item's section by its number, ends stripped; an item
    the mapping does not hold is checked. Refused unless the two options
    name every item once between them. `--checked` is one list, cut at
    each comma, and `--unchecked` one `<n>=<section>` pair, cut at its
    first `=` alone. An item number is one of the items file's numbers as
    plain digits, blanks around it aside: no number is parsed, so `01`,
    `+1` and a fullwidth digit name none. No section is held against a
    document's headings."""
    numbers = {str(n): n for n in names}
    last = max(names)
    if len(checked) > 1:
        raise Refused(
            f"--checked is given {len(checked)} times; a review takes one list"
        )
    named: list[int] = []
    sections: dict[int, str] = {}
    for value in checked:
        if not _one_line(value):
            raise Refused(f"--checked {ascii(value)} holds a line break")
        for element in value.split(","):
            if element.strip() not in numbers:
                raise Refused(
                    f"--checked holds {ascii(element)}, which is no item "
                    f"number from 1 to {last}"
                )
            named.append(numbers[element.strip()])
    for pair in unchecked:
        left, cut, right = pair.partition("=")
        if not _one_line(pair) or not cut or left.strip() not in numbers:
            raise Refused(
                f"--unchecked {ascii(pair)} is no <n>=<section> pair on one "
                f"line with an item number from 1 to {last}"
            )
        if not _names(right):
            raise Refused(f"--unchecked {ascii(pair)} names no section")
        named.append(numbers[left.strip()])
        sections[numbers[left.strip()]] = right.strip()
    twice = [n for n in names if named.count(n) > 1]
    absent = [n for n in names if n not in named]
    if twice or absent:
        problem = (
            f"item {twice[0]} is named more than once"
            if twice
            else f"item {absent[0]} is not named"
        )
        raise Refused(f"{problem}; a review names each of the {len(names)} items once")
    return sections


def _existing(path: Path) -> dict:
    """The record file's mapping as read, every record kept; an absent file
    is empty; Unreadable with the reason for one that cannot be used."""
    if not path.exists():
        return {"records": []}
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise Unreadable(getattr(exc, "strerror", None) or "cannot be read") from None
    except (
        yaml.YAMLError,
        ValueError,
    ) as exc:  # a date no calendar holds is a ValueError
        mark = getattr(exc, "problem_mark", None)
        raise Unreadable(
            f"YAML error at line {mark.line + 1}" if mark is not None else "YAML error"
        ) from None
    except Exception as exc:  # `!!bool maybe` is a KeyError; deep nesting recurses
        raise Unreadable(_ended(exc)) from None
    if not isinstance(doc, dict):
        raise Unreadable("not a mapping")
    if not isinstance(doc.get("records"), list):
        raise Unreadable("records is not a list")
    return doc


def _write(path: Path, doc: dict, folder: Path = G1_DIR) -> None:
    """The record file and its folder, UTF-8 with LF on every platform. The
    folder is committed, so it gets no `.gitignore`. The text is made whole
    before the folder or the file is touched; Unreadable with the reason
    for a record that cannot be written, which names it in the gate's
    folder."""
    try:
        data = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True).encode("utf-8")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except (OSError, ValueError) as exc:
        raise Unreadable(
            f"the record cannot be written: "
            f"{(folder / path.name).as_posix()} ({_reason(exc)})"
        ) from None


def _no_contract(feature_id: str) -> str:
    return f"{feature_id}: no contract at specs/{feature_id}/contract.yaml"


def _no_scope(feature_id: str) -> str:
    return (
        f"{feature_id}: the contract's scope cannot be read at "
        f"specs/{feature_id}/contract.yaml"
    )


def _not_active(feature_id: str) -> str:
    return f"{feature_id}: G1 is not active"


def _refuse(line: str) -> int:
    print(line, file=sys.stderr)
    return 2
