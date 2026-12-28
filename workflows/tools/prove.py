"""Prove a test file red, or prove mutations caught, on an export of the repository.

usage: prove.py --scratch DIR --test PATH [--at REV] [--mutations FILE] [--timeout SECONDS]
       prove.py --scratch DIR --test PATH [--at REV] [--timeout SECONDS]
                --list FILE --unit {contract}/{unit} [--record]

Run from the repository root. PATH is a file from the root (forward slashes,
relative, no `..` part). The script reads the repository's declared test
command from its `.sdlc/config.yaml` (the `taskcontract` beside this script),
exports REV (default HEAD) to DIR/export/, copies the draft DIR/draft/PATH
over export/PATH when that file exists, and runs the commands from the export
root with no shell. The repository's tree and index are never changed and
nothing is written outside DIR, but for the red record of `--record`. The run
is `test.file` with `{file}` replaced by PATH, or `test.command` when no
`file` is declared; a declared `test.build` runs first, before every run. An
`argv[0]` that names a file in the export runs that file, ahead of a program
of the same name on PATH.

Only a pytest command (the word `pytest` in its argv, or `pytest` or `py.test`
as its program) gets `--tb=short`, a junit file and `-p no:cacheprovider`,
and is read test by test: ids are the function name, or `Class::name` in a
class named Test*. Any other command is read by its exit code and last line.

Without --mutations the script proves red. stdout is one compact JSON object:
  ok, scratch, red{summary, red_ok, log, passed?, skipped?, not_assertion?, timeout?}
`red_ok` holds when every pytest test fails on an assertion, or when another
command exits 1; a build that exits non-zero gives red_ok false and a summary
`build: exit N: {last line}`. With --list, a proven behavior pin passes
instead, and `red_ok` also needs no G2.5 line.

With --mutations FILE (a JSON list of {name, file, old, new}; `file` is
relative to the export root) it proves the mutations and not red. It first
runs the unmutated export, which must pass. Each `old` text must match exactly
one place in the file; the loop applies it, runs, records what failed, and
restores the file byte for byte. stdout is
  ok, scratch, mutations: [{name, applied, caught_by, caught_count?, log} |
  {name, applied: false, error}], or "skipped: ..." when the baseline fails.
Each `log` prints relative to the scratch folder; each run's full output is
DIR/logs/<run>.log and the build's is DIR/logs/build.log.

With --list and --unit it proves one unit's red run (G2.5). {unit} is the
unit's `id` in the contract, never its `unit` text. FILE is the test
list, JSON {tests: [{name, checks, pin?: {file, old, new}}], receipts?:
[{check, receipt}]}, and `name` is a test's id without its case part. Two
entries of one name make a list that cannot be read. A test with a `pin` is a
behavior pin: it may pass, and then the pin is applied as its one mutation to
a fresh export of the same commit, in a run logged as pin-<n>, which the pin's
own test must fail. A pin on the --test file is refused. A pin is never proven
when two tests that ran share its id, or when its name is held by tests of
more than one class or module. A pin that fails on an assertion is an ordinary
red test. Each `SC<n>.<m>` in the unit's `acceptance_sketch` needs a test that
ran or a receipt. Under a command that is not pytest, a list with no test
never holds. Each G2.5 line goes to stderr, and stdout is
  ok, scratch, red{as above}, pins: [{name, applied, caught, log} |
  {name, applied: false, caught: false, error}], messages, record
With --record, a run that holds appends the unit's red record to
.sdlc/g2/{contract}.yaml and names it in `record`.

exit: 0 red holds, or every mutation is caught; 1 a check failed; 2 usage, or
a test list, unit or record the call cannot use; 254 git, a build or the test
command never started.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import NamedTuple

# The plugin root goes first, so the taskcontract beside this script wins.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from taskcontract import g2
from taskcontract.declaration import read_test
from taskcontract.g1 import Unreadable, read_config

SPAWN_FAILED = 254
LINE_CAP = 200
IDS_CAP = 8
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows


class SpawnFailed(Exception):
    """git, a build or the test command could not be started at all."""


class Usage(Exception):
    """The command line or a file it names is wrong."""


class Plan(NamedTuple):
    """What every run needs: where it runs, what it runs, how long it may take,
    and what the export is made of."""

    export: Path
    logs: Path
    build: list[str]
    selected: list[str]
    test: str
    timeout: int
    root: Path
    sha: str
    draft: bytes | None


class Listed(NamedTuple):
    """The test list: the checks and the behavior pin under each test's name,
    and the manual receipts as given."""

    checks: dict[str, list[str]]
    pins: dict[str, dict]
    receipts: list[dict]


class Unit(NamedTuple):
    """The unit a test list is of, and the checks its contract gives it."""

    contract: str
    name: str  # the unit's `id`
    checks: list[str]


def clip(line: str) -> str:
    return line if len(line) <= LINE_CAP else line[: LINE_CAP - 3] + "..."


def last_line(text: str) -> str:
    """The last non-empty line, stripped; empty when there is none."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return clip(lines[-1]) if lines else ""


def is_pytest(argv: list[str]) -> bool:
    return "pytest" in argv or Path(argv[0]).stem in ("pytest", "py.test")


def inside_repository(test: str) -> bool:
    """True when `test` is a relative path with no `..` part."""
    if (
        not test
        or PurePosixPath(test).is_absolute()
        or PureWindowsPath(test).is_absolute()
    ):
        return False
    if test.startswith(("/", "\\")):
        return False
    return ".." not in test.replace("\\", "/").split("/")


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, creationflags=NO_WINDOW
        )
    except OSError as err:
        raise SpawnFailed(f"git did not start: {err}") from err


def kind_of(tag: str, first: str) -> str:
    """assertion, error (setup or collection), or the exception's name."""
    if tag == "error":
        return "error"
    if first.startswith(("assert", "AssertionError", "Failed:")):
        return "assertion"
    return first.split(":", 1)[0].split()[0] if first else "failure"


def read_cases(xml: Path) -> list[dict]:
    cases = []
    for case in ET.parse(xml).getroot().iter("testcase"):
        name, cls = (
            case.get("name", "?"),
            (case.get("classname") or "").rsplit(".", 1)[-1],
        )
        item = {
            "id": f"{cls}::{name}" if cls.startswith("Test") else name,
            "home": case.get("classname") or "",
            "outcome": "passed",
            "kind": "",
            "line": "",
        }
        for child in case:
            if child.tag in ("failure", "error"):
                message = (child.get("message") or child.text or "").strip()
                first = message.splitlines()[0] if message else child.tag
                item.update(
                    outcome="failed", kind=kind_of(child.tag, first), line=clip(first)
                )
            elif child.tag == "skipped":
                item["outcome"] = "skipped"
        cases.append(item)
    return cases


def program(first: str, export: Path) -> str | None:
    """The program to start for `first`: a file under the export, else PATH's."""
    if not Path(first).is_absolute():
        try:
            local = (export / first).resolve()
            if local.is_file() and local.is_relative_to(export):
                return str(local)
        except (OSError, ValueError):
            pass
    return shutil.which(first)


def launch(argv: list[str], export: Path, timeout: int) -> dict:
    """Run argv from the export root; return its exit code, merged output and timeout."""
    exe = program(argv[0], export)
    if exe is None:
        raise SpawnFailed(
            f"the test command did not start: {argv[0]} names no program "
            f"and no file in the repository"
        )
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    try:
        done = subprocess.run(
            [exe, *argv[1:]],
            cwd=export,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            creationflags=NO_WINDOW,
        )
    except subprocess.TimeoutExpired as expired:
        return {
            "code": None,
            "timeout": True,
            "text": (expired.stdout or b"").decode("utf-8", "replace"),
        }
    except OSError as err:
        raise SpawnFailed(
            f"the test command did not start: {argv[0]}: {clip(str(err))}"
        ) from err
    return {
        "code": done.returncode,
        "timeout": False,
        "text": done.stdout.decode("utf-8", "replace"),
    }


def run_stage(plan: Plan, label: str) -> dict:
    """Run the build when one is declared, then the selected command, as `label`.

    Returns the stage's facts: built, log, summary, code, timeout, pytest,
    cases and crashed.
    """
    log, pytest = plan.logs / f"{label}.log", is_pytest(plan.selected)
    facts = {
        "built": True,
        "log": log,
        "summary": "",
        "code": None,
        "timeout": False,
        "pytest": pytest,
        "cases": [],
        "crashed": False,
    }
    if plan.build:
        built = launch(plan.build, plan.export, plan.timeout)
        build_log = plan.logs / "build.log"
        build_log.write_text(built["text"], encoding="utf-8")
        if built["timeout"] or built["code"] != 0:
            reason = (
                f"timeout after {plan.timeout}s"
                if built["timeout"]
                else f"exit {built['code']}"
            )
            tail = last_line(built["text"])
            summary = f"build: {reason}: {tail}" if tail else f"build: {reason}"
            return {
                **facts,
                "built": False,
                "log": build_log,
                "summary": summary,
                "code": built["code"],
                "timeout": built["timeout"],
            }
    argv, xml = list(plan.selected), plan.logs / f"{label}.xml"
    if pytest:
        xml.unlink(missing_ok=True)
        argv += ["--tb=short", f"--junitxml={xml}", "-p", "no:cacheprovider"]
    run = launch(argv, plan.export, plan.timeout)
    if run["timeout"]:
        log.write_text(
            run["text"] + f"\nTIMEOUT after {plan.timeout}s\n", encoding="utf-8"
        )
        return {**facts, "timeout": True, "summary": f"timeout after {plan.timeout}s"}
    log.write_text(run["text"], encoding="utf-8")
    facts["code"] = run["code"]
    if pytest:
        line = last_line(run["text"]).strip("= ").strip()
        try:
            facts["cases"] = read_cases(xml) if xml.is_file() else []
        except ET.ParseError:
            facts["cases"] = []
        facts["crashed"] = not facts["cases"]
    else:
        line = last_line(run["text"])
    facts["summary"] = line or f"exit {run['code']}, no output"
    return facts


def passes(run: dict) -> bool:
    """True when the stage built, did not time out, and every test passed or the command exited 0."""
    if not run["built"] or run["timeout"]:
        return False
    if run["pytest"]:
        return bool(run["cases"]) and all(
            c["outcome"] == "passed" for c in run["cases"]
        )
    return run["code"] == 0


def prove_red(plan: Plan, scratch: Path) -> dict:
    return red_facts(run_stage(plan, "red"), scratch)


def red_facts(run: dict, scratch: Path) -> dict:
    """The `red` object of the red stage."""
    out = {"summary": run["summary"], "red_ok": False, "log": rel(run["log"], scratch)}
    if run["built"] and not run["timeout"]:
        if run["pytest"]:
            cases = run["cases"]
            passed = [c["id"] for c in cases if c["outcome"] == "passed"]
            skipped = [c["id"] for c in cases if c["outcome"] == "skipped"]
            bad = [
                {"id": c["id"], "kind": c["kind"], "line": c["line"]}
                for c in cases
                if c["outcome"] == "failed" and c["kind"] != "assertion"
            ]
            out["red_ok"] = bool(cases) and not (
                passed or skipped or bad or run["crashed"]
            )
            for key, value in (
                ("passed", passed),
                ("skipped", skipped),
                ("not_assertion", bad),
            ):
                if value:
                    out[key] = value
        else:
            out["red_ok"] = run["code"] == 1
    if run["timeout"]:
        out["timeout"] = True
    return out


def run_mutated(
    spec: dict, label: str, plan: Plan, kept: Path | None = None
) -> tuple[dict | None, str]:
    """Apply one mutation to the export, run it as `label`, restore. `kept` is a
    file that no mutation may change, however its path is spelled.

    Returns the stage's facts, or None and why the mutation was refused.
    """
    path = (plan.export / spec["file"]).resolve()
    if not path.is_relative_to(plan.export) or not path.is_file():
        return None, f"{spec['file']} is not a file under the export"
    if kept is not None and kept.exists() and path.samefile(kept):
        return None, f"{spec['file']} is the test file"
    original = path.read_bytes()
    text = original.decode("utf-8", "replace")
    matches = text.count(spec["old"])
    if matches != 1:
        return None, f"old matches {matches} places, not 1"
    try:
        path.write_bytes(text.replace(spec["old"], spec["new"], 1).encode("utf-8"))
        return run_stage(plan, label), ""
    finally:
        path.write_bytes(original)


def mutate(spec: dict, n: int, plan: Plan, scratch: Path) -> dict:
    """Apply one mutation to the export, run, restore; return its record."""
    result = {"name": spec["name"]}
    run, error = run_mutated(spec, f"mutation-{n}", plan)
    if run is None:
        return {**result, "applied": False, "error": error}
    if run["timeout"]:
        caught = ["(timeout)"]
    elif run["pytest"]:
        caught = [c["id"] for c in run["cases"] if c["outcome"] != "passed"]
        if not run["built"]:
            caught = ["(build)"]
    else:
        caught = [] if passes(run) else [plan.test]
    out = {
        **result,
        "applied": True,
        "caught_by": caught[:IDS_CAP] if caught else "not caught",
        "log": rel(run["log"], scratch),
    }
    if caught:
        out["caught_count"] = len(caught)
    return out


def load_mutations(path: str | None) -> list[dict] | None:
    if path is None:
        return None
    try:
        items = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise Usage(f"cannot read the mutations file {path}: {err}") from err
    ok = isinstance(items, list) and all(
        isinstance(i, dict)
        and all(isinstance(i.get(k), str) for k in ("name", "file", "old", "new"))
        and i["old"]
        for i in items
    )
    if not ok:
        raise Usage(
            f"{path} must be a JSON list of {{name, file, old, new}} with a non-empty old"
        )
    return items


def bare(case_id: str) -> str:
    """A test's id without its case part, the name a test list gives it."""
    return case_id.partition("[")[0]


def shared(held: list[dict]) -> bool:
    """True when two of the tests that ran print one id. A test that fails and
    then errors in its teardown is reported twice, and is still one test."""
    ran = [c for c in held if c["outcome"] != "skipped"]
    for case_id in {c["id"] for c in ran}:
        same = [c for c in ran if c["id"] == case_id]
        if (
            len({c["home"] for c in same}) > 1
            or sum(c["kind"] != "error" for c in same) > 1
        ):
            return True
    return False


def prove_pin(name: str, pin: dict, n: int, plan: Plan, scratch: Path) -> dict:
    """Apply a behavior pin's mutation to a fresh export, run, restore; return
    its `pins` entry. The test file is never mutated.

    It is caught only when the run reports a failure of the pin's own test.
    Another test's failure, an error outside the test, a skip and a run that
    times out or never reaches the test catch nothing.
    """
    refused = {"name": name, "applied": False, "caught": False}
    if not place(plan):
        return {**refused, "error": "the export cannot be emptied of an earlier run"}
    run, error = run_mutated(pin, f"pin-{n}", plan, plan.export / plan.test)
    if run is None:
        return {**refused, "error": error}
    caught = any(
        bare(c["id"]) == name and c["outcome"] == "failed" and c["kind"] != "error"
        for c in run["cases"]
    )
    return {
        "name": name,
        "applied": True,
        "caught": caught,
        "log": rel(run["log"], scratch),
    }


def parse_list(doc: object) -> Listed:
    """The test list from its JSON; ValueError with why it is none."""
    if not isinstance(doc, dict) or not isinstance(doc.get("tests"), list):
        raise ValueError("it is no object with a `tests` list")
    receipts = doc.get("receipts", [])
    if not isinstance(receipts, list) or not all(
        isinstance(r, dict) and isinstance(r.get("check"), str) for r in receipts
    ):
        raise ValueError("`receipts` is no list of entries that each name a `check`")
    checks: dict[str, list[str]] = {}
    pins: dict[str, dict] = {}
    for n, test in enumerate(doc["tests"], 1):
        if not isinstance(test, dict) or not isinstance(test.get("name"), str):
            raise ValueError(f"test {n} has no string `name`")
        name, held = test["name"], test.get("checks", [])
        if name in checks:
            raise ValueError(f"two entries name {name}")
        if not isinstance(held, list) or not all(isinstance(c, str) for c in held):
            raise ValueError(f"`checks` of test {n} is no list of strings")
        checks[name] = list(dict.fromkeys(held))
        if "pin" in test:
            pin = test["pin"]
            if not isinstance(pin, dict) or not all(
                isinstance(pin.get(k), str) for k in ("file", "old", "new")
            ):
                raise ValueError(f"`pin` of test {n} needs `file`, `old` and `new`")
            pins[name] = pin
    return Listed(checks, pins, receipts)


def load_list(path: str) -> Listed:
    try:
        return parse_list(json.loads(Path(path).read_text(encoding="utf-8")))
    except (OSError, ValueError) as err:
        reason = " ".join(str(err).splitlines())
        raise Usage(f"cannot read the test list {path}: {reason}") from err


def find_unit(root: Path, value: str, record: bool) -> Unit:
    """The unit of the id `{contract}/{unit}`; Usage when there is none, or
    when a record is asked for and G2 is not active for the contract."""
    contract_id, _, name = value.partition("/")
    contract = g2.read_contract(root, contract_id)
    unit = g2.unit_of(contract, name)
    if unit is None:
        raise Usage(f"no unit {name} in specs/{contract_id}/contract.yaml")
    if record and not g2.is_active(read_config(root), contract_id, contract):
        raise Usage(f"{contract_id}: G2 is not active")
    return Unit(contract_id, name, g2.unit_checks(unit))


def record_tests(run: dict, listed: Listed, test: str) -> list[dict]:
    """The `tests` of the record of a run that holds: one entry for each case
    that ran, or one for the file when the command is not pytest."""
    if not run["pytest"]:
        checks = list(dict.fromkeys(c for held in listed.checks.values() for c in held))
        return [{"name": test, "checks": checks, "result": "red"}]
    entries = []
    for case in run["cases"]:
        name = bare(case["id"])
        entry = {
            "name": case["id"],
            "checks": list(listed.checks.get(name, [])),
            "result": "red",
        }
        if case["outcome"] == "passed":  # in a run that holds, only a proven pin passes
            entry.update(result="behavior pin", mutation=dict(listed.pins[name]))
        entries.append(entry)
    return entries


def prove_unit(
    plan: Plan, scratch: Path, listed: Listed, unit: Unit
) -> tuple[dict, dict]:
    """The red run of a unit, each passing behavior pin proven, and coverage.

    Returns the result, its `record` still None, and the red stage's facts.
    """
    run = run_stage(plan, "red")
    red = red_facts(run, scratch)
    pins, undeclared, unproven = [], [], []
    if run["pytest"]:
        cases: dict[str, list[dict]] = {}
        for case in run["cases"]:
            cases.setdefault(bare(case["id"]), []).append(case)
        ran = [
            name
            for name, held in cases.items()
            if any(c["outcome"] != "skipped" for c in held)
        ]
        holds = bool(cases)
        owed, proving = (
            set(),
            [],
        )  # the behavior pins to prove, and those a mutation can
        for name, held in cases.items():
            passed = [c["outcome"] == "passed" for c in held]
            asserted = all(
                c["outcome"] == "failed" and c["kind"] == "assertion" for c in held
            )
            if name not in listed.pins:
                holds = holds and asserted
                if any(passed):
                    undeclared.append(name)
            elif asserted:
                continue  # an ordinary red test
            elif shared(held):  # no mutation can show which of the two it proves
                owed.add(name)
            elif all(passed):
                owed.add(name)
                # Two tests under one name, in different ids, are no one test's cases.
                if len({c["home"] for c in held}) == 1:
                    proving.append(name)
            else:
                holds = False
        for name in (n for n in listed.pins if n in proving):
            pins.append(
                prove_pin(name, listed.pins[name], len(pins) + 1, plan, scratch)
            )
        caught = {p["name"] for p in pins if p["caught"]}
        unproven = [n for n in listed.pins if n in owed and n not in caught]
    else:  # one result for the file: no pin can be shown alone
        ran, unproven = list(listed.checks), list(listed.pins)
        holds = red["red_ok"] and bool(ran)  # a list with no test names none
    covered = {check for name in ran for check in listed.checks.get(name, [])}
    covered.update(
        r["check"]
        for r in listed.receipts
        if isinstance(r.get("receipt"), str) and r["receipt"].strip()
    )
    messages = [
        g2.UNCOVERED.format(check=check, unit=unit.name)
        for check in unit.checks
        if check not in covered
    ]
    messages += [g2.UNDECLARED.format(test=name) for name in undeclared]
    messages += [g2.UNPROVEN.format(test=name) for name in unproven]
    red["red_ok"] = holds and not messages
    return {
        "ok": red["red_ok"],
        "scratch": str(scratch),
        "red": red,
        "pins": pins,
        "messages": messages,
        "record": None,
    }, run


def no_check(scratch: Path, unit: Unit) -> dict:
    """The result for a unit that names no check, for which nothing runs."""
    red = {"summary": "not run: the unit names no check", "red_ok": False}
    return {
        "ok": False,
        "scratch": str(scratch),
        "red": red,
        "pins": [],
        "messages": [g2.NO_CHECK_NAMED.format(unit=unit.name)],
        "record": None,
    }


def write_record(
    root: Path,
    unit: Unit,
    base: str,
    test: str,
    digest: str | None,
    tests: list[dict],
    receipts: list[dict],
) -> str:
    """Append the unit's red record; return the record file's path."""
    short = (
        git(root, "rev-parse", "--short", base)
        .stdout.decode("utf-8", "replace")
        .strip()
    )
    proof = {
        "unit": unit.name,
        "base": short,
        "file": test,
        "sha256": digest,
        "tests": tests,
        "receipts": receipts,
    }
    try:
        return g2.record_red(root, unit.contract, proof)
    except Unreadable as exc:
        raise Usage(str(exc)) from exc


def rel(path: Path, scratch: Path) -> str:
    """`path` relative to the scratch folder, with forward slashes."""
    return path.relative_to(scratch).as_posix()


def retry_writable(func, path: str, _error) -> None:
    """rmtree's second try, for what a run left read-only, as git leaves its objects."""
    try:
        for target in (os.path.dirname(path), path):
            os.chmod(target, os.stat(target).st_mode | stat.S_IRWXU)
        func(path)
    except (OSError, TypeError):
        pass  # what stays is seen by the caller


def export_commit(root: Path, sha: str, export: Path) -> bool:
    """Recreate `export` from the commit, keeping executable bits. False when
    something that stood there could not be removed."""
    if export.exists():
        shutil.rmtree(export, onerror=retry_writable)
    fresh = not export.is_dir() or not any(export.iterdir())
    export.mkdir(parents=True, exist_ok=True)
    done = git(root, "archive", "--format=tar", sha)
    if done.returncode != 0:
        raise Usage(
            f"git archive failed: {done.stderr.decode('utf-8', 'replace').strip()}"
        )
    with tarfile.open(fileobj=io.BytesIO(done.stdout)) as tar:
        tar.extractall(export, filter="data")
    return fresh


def place(plan: Plan) -> bool:
    """Export the commit afresh and lay the draft over the test file; False as
    export_commit gives it."""
    fresh = export_commit(plan.root, plan.sha, plan.export)
    if plan.draft is not None:
        (plan.export / plan.test).parent.mkdir(parents=True, exist_ok=True)
        (plan.export / plan.test).write_bytes(plan.draft)
    return fresh


def run_all(args: argparse.Namespace) -> tuple[dict, bool]:
    root, scratch = Path.cwd().resolve(), Path(args.scratch).resolve()
    if args.list is not None or args.unit is not None or args.record:
        if args.list is None or args.unit is None:
            raise Usage("--list and --unit go together, and --record needs both")
        if args.mutations is not None:
            raise Usage("--list, --unit and --record do not go with --mutations")
        if "/" not in args.unit:
            raise Usage(f"--unit {args.unit} is not {{contract}}/{{unit}}")
    if not inside_repository(args.test):
        raise Usage(f"--test {args.test} is not a path inside the repository")
    if git(root, "rev-parse", "--git-dir").returncode != 0:
        raise Usage(f"{root} is not a git repository")
    declared = read_test(root)
    if declared is None:
        raise Usage("the repository declares no test command")
    sha = None
    if not args.at.startswith("-"):
        found = git(root, "rev-parse", "--verify", "--quiet", f"{args.at}^{{commit}}")
        sha = (
            found.stdout.decode("utf-8", "replace").strip()
            if found.returncode == 0
            else None
        )
    if not sha:
        raise Usage(f"{args.at} is not a commit in {root}")
    draft = scratch / "draft" / args.test
    if not draft.is_file():
        kind = git(root, "cat-file", "-t", f"{sha}:{args.test}")
        if kind.returncode != 0 or kind.stdout.strip() != b"blob":
            raise Usage(f"no draft at {draft} and no {args.test} at {args.at}")
    specs = load_mutations(args.mutations)
    listed = unit = None
    if args.list is not None:
        listed = load_list(args.list)
        unit = find_unit(root, args.unit, args.record)
        if not unit.checks:
            return no_check(scratch, unit), False
    export, logs = scratch / "export", scratch / "logs"
    selected = (
        [word.replace("{file}", args.test) for word in declared.file]
        if declared.file
        else list(declared.command)
    )
    # The draft is read once, so every export of this call holds the same bytes.
    plan = Plan(
        export,
        logs,
        declared.build,
        selected,
        args.test,
        args.timeout,
        root,
        sha,
        draft.read_bytes() if draft.is_file() else None,
    )
    place(plan)
    logs.mkdir(parents=True, exist_ok=True)
    if unit is not None:
        digest = g2.file_hash(
            export / args.test
        )  # of the file as placed, before it runs
        result, run = prove_unit(plan, scratch, listed, unit)
        if args.record and result["ok"]:
            result["record"] = write_record(
                root,
                unit,
                sha,
                args.test,
                digest,
                record_tests(run, listed, args.test),
                listed.receipts,
            )
        return result, result["ok"]
    if specs is None:
        red = prove_red(plan, scratch)
        return {"ok": red["red_ok"], "scratch": str(scratch), "red": red}, red["red_ok"]
    if not passes(run_stage(plan, "baseline")):
        skipped = f"skipped: the tests do not pass at {args.at}"
        return {"ok": False, "scratch": str(scratch), "mutations": skipped}, False
    records = [mutate(spec, n, plan, scratch) for n, spec in enumerate(specs, 1)]
    holds = all(r["applied"] and r["caught_by"] != "not caught" for r in records)
    return {"ok": holds, "scratch": str(scratch), "mutations": records}, holds


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="prove.py", description="Prove a test file red or its mutations caught."
    )
    parser.add_argument("--scratch", required=True, help="the scratch folder")
    parser.add_argument(
        "--test", required=True, help="the test file's path from the repository root"
    )
    parser.add_argument(
        "--at", default="HEAD", help="the git revision to export (default HEAD)"
    )
    parser.add_argument("--mutations", help="JSON list of {name, file, old, new}")
    parser.add_argument("--list", help="the test list of a unit, JSON")
    parser.add_argument(
        "--unit", help="{contract}/{unit}, the id of the unit the test list is of"
    )
    parser.add_argument(
        "--record",
        action="store_true",
        help="write the red record when the red run holds",
    )
    parser.add_argument(
        "--timeout", type=int, default=600, help="seconds one command may take"
    )
    args = parser.parse_args(argv)
    try:
        result, holds = run_all(args)
    except Usage as err:
        print(f"prove.py: {err}", file=sys.stderr)
        return 2
    except SpawnFailed as err:
        print(f"prove.py: {err}", file=sys.stderr)
        return SPAWN_FAILED
    for message in result.get("messages", []):
        print(message, file=sys.stderr)
    print(json.dumps(result, separators=(",", ":"), ensure_ascii=False))
    return 0 if holds else 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
