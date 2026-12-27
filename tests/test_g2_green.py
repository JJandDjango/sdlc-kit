"""G2.5 suite: green holds for the red record (contract: g2-design-architecture,
unit gd2-green-holds; checks SC1.1 and SC1.2).

run: python -m pytest tests/test_g2_green.py -q

What the unit pins:

- `progress start` and `done` of a unit's `green` task are refused (exit 2,
  nothing written) with no red record, or once the record's test file no longer
  matches the record's hash. No other call is held.
- `g2-check {id}`: the G2 is not active line, the state of G2.5 and G1's
  envelope. Only the G2.5 part of the state line is read, so G2.1 to G2.4 are
  free to read what their own units build.
- the flow execute.md, E2 to E5 and E8, and what qa.js and qa-verifier.js send
  and ask for when the flow says G2 is active.
- a unit is known by its `id` (prove.py's `--unit`, the record, `g2-check`); its
  `unit` text is a label and is never matched.

The fixture repository satisfies G2.1 to G2.4 as the design draws them (no hard
core, both declarations say none, a design review that checks the 7 items), so a
later refusal for those four stands in no test's way. Most calls run in process
on a folder with no git; one test runs this kit's prove.py on a git repository.
The members run under node with a mock `agent`, as tests/test_team.py runs them.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

from conftest import write_seat_roster
from taskcontract.__main__ import main

ROOT = Path(__file__).resolve().parents[1]
PROVE = ROOT / "workflows" / "tools" / "prove.py"
FLOW = ROOT / "skills" / "sdlc" / "flows" / "execute.md"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not on PATH")

ID = "toy-feature"
U, OTHER_U = "u1-greet", "u2-other"
FILE, OTHER_FILE = "tests/test_greet.py", "tests/test_other.py"
RECORD = f".sdlc/g2/{ID}.yaml"
CONFIG = ".sdlc/config.yaml"

GREEN = f"{ID}/{U}/green"

PACKAGE = """def greet(name):
    return "hello"


def shout(word):
    return word.upper()
"""
RED = "test_sc1_1_greets_by_name"
PIN = "test_sc1_2_shout_is_unchanged"
TEST_TEXT = f"""import greeter


def {RED}():
    assert greeter.greet("ana") == "hello ana"


def {PIN}():
    assert greeter.shout("hi") == "HI"
"""
OTHER_TEXT = "def test_sc2_1_other():\n    assert False\n"
MUTATION = {"file": "greeter/__init__.py", "old": "word.upper()", "new": "word.lower()"}

ITEMS = [
    "Why articulated",
    "Alternatives recorded",
    "Consequences name the enforcing artifact",
    "No conflict",
    "Trigger coverage",
    "Structural rules have teeth",
    "Typestate applicability",
]
G1_ITEMS = [
    "Testable",
    "Unambiguous",
    "Traceable",
    "Complete over units",
    "Covers the sketch",
    "Consistent",
    "Respects non-goals",
    "Boundary + error paths",
    "Property-spec applicability",
    "Schema presence",
    "Oracle designation answered",
]

NAMELESS = (
    "G2.5: {unit} names no check; name each check it delivers in its acceptance_sketch"
)


def no_record(unit=U):
    return (
        f"{unit} cannot start green: it has no red record; prove its tests red first\n"
    )


def changed(file=FILE, unit=U):
    return (
        f"{unit} cannot start green: {file} changed after its red record; "
        "prove its tests red again\n"
    )


def sha(text: str) -> str:
    """The record's hash: SHA-256 of the file with CRLF read as LF."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    # A commit starts git's maintenance in the background, whose lock file comes and
    # goes under .git while a snapshot is compared: only the call may write there.
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "maintenance.auto")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "false")


# --- the fixture repository -------------------------------------------------------


def unit(uid: str, *sketch: str) -> dict:
    return {
        "unit": uid,
        "id": uid,
        "confirmed_by": ["po"],
        "done_means": f"the work of {uid} is done",
        "acceptance_sketch": list(sketch),
    }


UNITS = [
    unit(
        U,
        "verify that greet names the person (SC1.1)",
        "verify that shout stays as it is (SC1.2)",
    ),
    unit(OTHER_U, "verify the other thing (SC2.1)"),
]


def document(revision: int) -> str:
    def row(text, by="Ann Lee"):
        return f"| 2026-10-07 | {by} | {text} |\n"

    rows = "".join(row(f"r{n}: the text at r{n}") for n in range(1, revision + 1))
    ready = row(
        f"r{revision + 1}: Ready: contract `{ID}` validates ready-green, "
        f"derived from r{revision}",
        by="intake",
    )
    return (
        f"# {ID} - A fixture feature\n\n| Date | Revised By | Changes |\n| :-- | :-- | :-- |\n"
        + rows
        + ready
        + "\n## Statement\n\nWords.\n"
    )


def design_review() -> dict:
    """A G2.3 record that checks all 7 items at the current revisions."""
    return {
        "condition": "G2.3",
        "at": "2026-12-25T09:00:00Z",
        "head": "3f2a1b0",
        "by": "Ann Lee",
        "seat": "engineer",
        "requirements": "r5",
        "design": "r4",
        "items": [
            {"n": n, "name": name, "checked": True} for n, name in enumerate(ITEMS, 1)
        ],
    }


def red(unit_id=U, file=FILE, text=TEST_TEXT) -> dict:
    """A G2.5 record as the red run writes one, for a test file holding `text`."""
    return {
        "condition": "G2.5",
        "at": "2026-12-25T10:00:00Z",
        "head": "3f2a1b0",
        "unit": unit_id,
        "base": "3f2a1b0",
        "file": file,
        "sha256": sha(text),
        "tests": [{"name": "test_one", "checks": [], "result": "red"}],
        "receipts": [],
    }


class Repo:
    """One repository at <tmp>/repo with G2 active; never the working directory."""

    def __init__(self, tmp: Path):
        self.tmp = tmp
        self.root = tmp / "repo"
        self.root.mkdir()
        write_seat_roster(self.root, values=("po", "engineer"))
        self.config()
        self.contract()
        self.dump("specs/components.yaml", {"version": 1, "components": []})
        self.dump(
            "specs/boundaries.yaml",
            {"version": 1, "trust_boundaries": [], "public_contracts": []},
        )
        self.write(f"docs/features/{ID}.md", document(5))
        self.write(f"docs/features/{ID}.design.md", document(4))
        self.write("greeter/__init__.py", PACKAGE)
        self.write(FILE, TEST_TEXT)
        self.write(OTHER_FILE, OTHER_TEXT)

    def write(self, rel: str, text) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        return path

    def dump(self, rel: str, doc) -> Path:
        return self.write(rel, yaml.safe_dump(doc, sort_keys=False))

    def config(self, gates=("G0", "G2"), exempt=("another-feature",), **extra) -> None:
        python = [sys.executable, "-m", "pytest"]
        self.dump(
            CONFIG,
            {
                "kit": "fixture",
                "active_gates": list(gates),
                "g2": {"exempt": list(exempt)},
                "test": {
                    "command": [*python, "tests", "-q"],
                    "file": [*python, "{file}", "-q"],
                },
                **extra,
            },
        )

    def contract(self, *more: dict, origin="human-request", units=None) -> None:
        self.dump(
            f"specs/{ID}/contract.yaml",
            {
                "id": ID,
                "title": "A fixture feature",
                "intent": "A contract with a scope of its own and enough words to pass the door.",
                "scope": ["greeter/"],
                "non_goals": ["nothing beyond the scope"],
                "decomposition": [*(units or UNITS), *more],
                "dependencies": [],
                "entities": [],
                "provenance": {"origin": origin, "ref": f"docs/features/{ID}.md"},
            },
        )

    def records(self, *red_records: dict, review: bool = True) -> None:
        """The record file: the design review, then the red records given."""
        self.dump(
            RECORD, {"records": [*([design_review()] if review else []), *red_records]}
        )

    def snapshot(self) -> dict:
        return {
            p.relative_to(self.root).as_posix(): None if p.is_dir() else p.read_bytes()
            for p in self.root.rglob("*")
        }


@pytest.fixture
def repo(tmp_path) -> Repo:
    return Repo(tmp_path)


# --- driving the CLI ----------------------------------------------------------------


def cli(capsys, *argv):
    capsys.readouterr()
    try:
        code = main([str(arg) for arg in argv])
    except SystemExit as exc:  # argparse's own exit
        code = exc.code
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def mark(repo: Repo, capsys, action: str, rid: str, *options):
    return cli(capsys, "progress", action, rid, "--root", repo.root, *options)


def refused(repo: Repo, capsys, *lines: str, unit_id=U) -> None:
    """Both calls on the unit's green task are refused with one of `lines` (one
    line is given but where the docstring of the test says why), and write
    nothing."""
    before = repo.snapshot()
    for action in ("start", "done"):
        code, out, err = mark(repo, capsys, action, f"{ID}/{unit_id}/green")
        assert (code, out) == (2, "") and err in lines, (action, code, out, err)
    assert repo.snapshot() == before, "a refused call wrote something"


def goes_through(repo: Repo, capsys, unit_id=U) -> None:
    task = f"{ID}/{unit_id}/green"
    assert mark(repo, capsys, "start", task) == (0, f"{task}: doing\n", "")
    assert mark(repo, capsys, "done", task) == (0, f"{task}: done\n", "")


# === SC1.2: the gate holds the green task ============================================


@pytest.mark.parametrize("held", ["a-review-alone", "another-units-record"])
def test_sc1_2_green_is_refused_while_the_unit_has_no_red_record(repo, capsys, held):
    repo.records(
        *(
            [red(OTHER_U, OTHER_FILE, OTHER_TEXT)]
            if held == "another-units-record"
            else []
        )
    )
    refused(repo, capsys, no_record())


@pytest.mark.parametrize(
    "content",
    [
        None,
        b"records: [unclosed\n",
        b"\xff\xfe\x00 not utf-8",
        b"records: none\n",
        b"- a\n- b\n",
        b"",
    ],
    ids=[
        "absent",
        "not-yaml",
        "not-utf8",
        "records-not-a-list",
        "not-a-mapping",
        "empty",
    ],
)
def test_sc1_2_a_record_file_that_is_absent_or_cannot_be_read_counts_as_no_record(
    repo, capsys, content
):
    """Such a file holds no design review either, so a later refusal for G2.3 may
    stand before message 1; both lines are read as a refusal of this call."""
    if content is not None:
        repo.write(RECORD, content)
    refused(
        repo, capsys, no_record(), f"{U} cannot start: G2.3 has not passed for {ID}\n"
    )


def test_sc1_2_green_goes_through_on_a_current_record_until_the_test_file_changes(
    repo, capsys
):
    repo.records()
    refused(repo, capsys, no_record())
    repo.records(red())
    goes_through(repo, capsys)
    repo.write(FILE, TEST_TEXT + " ")
    refused(repo, capsys, changed())
    repo.write(FILE, TEST_TEXT)
    goes_through(repo, capsys)


def test_sc1_2_the_hash_reads_crlf_as_lf_and_nothing_else(repo, capsys):
    repo.records(red())
    repo.write(FILE, TEST_TEXT.replace('"HI"', '"Hi"').replace("\n", "\r\n"))
    refused(repo, capsys, changed())
    repo.write(FILE, TEST_TEXT.replace("\n", "\r"))
    refused(repo, capsys, changed())
    repo.write(FILE, TEST_TEXT.replace("\n", "\r\n"))
    goes_through(repo, capsys)


def test_sc1_2_a_test_file_that_is_gone_is_refused_as_changed(repo, capsys):
    repo.records(red())
    (repo.root / FILE).unlink()
    refused(repo, capsys, changed())


def test_sc1_2_the_units_last_red_record_wins(repo, capsys):
    older = "tests/test_older.py"
    repo.write(older, "old\n")
    # The older record holds, the newer one does not: the newer one is read.
    repo.records(red(file=older, text="old\n"), red(text="something else\n"))
    refused(repo, capsys, changed())
    # The other way round, and another unit's later record changes nothing.
    repo.records(
        red(text="something else\n"),
        red(file=older, text="old\n"),
        red(OTHER_U, OTHER_FILE, "something else\n"),
    )
    goes_through(repo, capsys)
    repo.write(older, "new\n")
    refused(repo, capsys, changed(older))


def test_sc1_2_each_unit_is_held_to_its_own_record(repo, capsys):
    repo.records(red(OTHER_U, OTHER_FILE, OTHER_TEXT))
    goes_through(repo, capsys, unit_id=OTHER_U)
    refused(repo, capsys, no_record())
    repo.records(red())
    refused(repo, capsys, no_record(OTHER_U), unit_id=OTHER_U)


def pass_g1(repo: Repo) -> None:
    items = [
        {"n": n, "name": name, "checked": True} for n, name in enumerate(G1_ITEMS, 1)
    ]
    repo.dump(
        f".sdlc/g1/{ID}.yaml",
        {
            "records": [
                {
                    "condition": "G1.3",
                    "at": "2026-10-07T14:20:40Z",
                    "head": "8635064",
                    "by": "Ann Lee",
                    "seat": "po",
                    "requirements": "r5",
                    "design": "r4",
                    "items": items,
                }
            ]
        },
    )


def test_sc1_2_g1s_refusal_stands_before_the_red_records(repo, capsys):
    g1_line = f"{U} cannot start: G1 has not passed for {ID}\n"
    repo.config(gates=("G0", "G1", "G2"), g1={"schemas": []})
    repo.records()
    refused(repo, capsys, g1_line)
    pass_g1(repo)
    refused(repo, capsys, no_record())
    repo.records(red(text="something else\n"))
    refused(repo, capsys, changed())
    (repo.root / f".sdlc/g1/{ID}.yaml").unlink()
    refused(repo, capsys, g1_line)


def test_sc1_2_the_configs_own_line_stands_before_the_red_records(repo, capsys):
    repo.records()
    repo.config(gates=("G0", "G1", "G2"), g1={"exempt": "no-list"})
    refused(
        repo,
        capsys,
        f"{U} cannot start: .sdlc/config.yaml cannot be read: "
        "g1.exempt is no list of text\n",
    )
    repo.config()
    refused(repo, capsys, no_record())


def test_sc1_2_no_other_task_and_no_close_of_the_whole_unit_is_held(repo, capsys):
    repo.records()
    refused(repo, capsys, no_record())
    for task, options in [
        ("write-tests", ()),
        ("approve-tests", ("--by", "po")),
        ("prove-red", ()),
        ("approve-commit", ("--by", "po")),
        ("commit", ()),
        ("two-key", ()),
    ]:
        rid = f"{ID}/{U}/{task}"
        assert mark(repo, capsys, "start", rid) == (0, f"{rid}: doing\n", ""), task
        code, out, err = mark(repo, capsys, "done", rid, *options)
        assert (code, err) == (0, "") and out.startswith(f"{rid}: done"), (
            task,
            out,
            err,
        )
    # A block records no start and no done: it stays open.
    assert mark(repo, capsys, "block", GREEN, "--reason", "waits")[0] == 0
    refused(repo, capsys, no_record())
    assert mark(repo, capsys, "done", f"{ID}/{U}") == (0, f"{ID}/{U}: done\n", "")


INACTIVE = {
    "gate-not-active": ({"gates": ("G0",)}, "human-request"),
    "exempt": ({"exempt": ("another-feature", ID)}, "human-request"),
    "born-of-an-escape": ({}, "g8-escape"),
    "born-of-maintenance": ({}, "g9-maintenance"),
}


def deactivate(repo: Repo, case: str) -> None:
    changes, origin = INACTIVE[case]
    repo.config(**changes)
    repo.contract(origin=origin)


@pytest.mark.parametrize("case", list(INACTIVE))
def test_sc1_2_a_feature_g2_is_not_active_for_goes_on_as_today(repo, capsys, case):
    repo.records()
    refused(repo, capsys, no_record())
    deactivate(repo, case)
    goes_through(repo, capsys)


# === SC1.1: the record the red run writes is the one the gate reads ==================


def git(root: Path, *args: str) -> bytes:
    done = subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.com",
            "-c",
            "core.autocrlf=false",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=root,
        capture_output=True,
        timeout=60,
        creationflags=NO_WINDOW,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_sc1_1_green_starts_on_the_record_prove_py_wrote_and_the_commit_holds_it(
    repo, capsys
):
    (repo.root / FILE).unlink()
    (repo.root / OTHER_FILE).unlink()
    repo.write(".gitattributes", "* -text\n")
    repo.write(".gitignore", ".sdlc/progress/\n__pycache__/\n")
    repo.records()
    git(repo.root, "init", "-q")
    git(repo.root, "add", "-A")
    git(repo.root, "commit", "-q", "--no-verify", "-m", "base")
    refused(repo, capsys, no_record())

    scratch = repo.tmp / "scratch"
    draft = scratch / "draft" / FILE
    draft.parent.mkdir(parents=True)
    draft.write_bytes(TEST_TEXT.encode("utf-8"))
    (scratch / "test-list.json").write_text(
        json.dumps(
            {
                "tests": [
                    {
                        "name": RED,
                        "proves": "SC1.1",
                        "intent": "i",
                        "checks": ["SC1.1"],
                    },
                    {
                        "name": PIN,
                        "proves": "SC1.2",
                        "intent": "i",
                        "checks": ["SC1.2"],
                        "pin": MUTATION,
                    },
                ],
                "receipts": [],
            }
        ),
        encoding="utf-8",
    )
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"}
    done = subprocess.run(
        [
            sys.executable,
            str(PROVE),
            "--scratch",
            str(scratch),
            "--test",
            FILE,
            "--list",
            str(scratch / "test-list.json"),
            "--unit",
            f"{ID}/{U}",
            "--record",
        ],
        cwd=repo.root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        creationflags=NO_WINDOW,
    )
    assert done.returncode == 0, done.stdout + done.stderr

    shutil.copyfile(draft, repo.root / FILE)
    goes_through(repo, capsys)

    git(repo.root, "add", FILE, RECORD)
    git(repo.root, "commit", "-q", "--no-verify", "-m", "the unit")
    record = yaml.safe_load(git(repo.root, "show", f"HEAD:{RECORD}"))["records"][-1]
    assert (record["condition"], record["unit"], record["file"]) == ("G2.5", U, FILE)
    assert (
        record["sha256"]
        == hashlib.sha256(git(repo.root, "show", f"HEAD:{FILE}")).hexdigest()
    )
    assert {t["name"]: t["result"] for t in record["tests"]} == {
        RED: "red",
        PIN: "behavior pin",
    }

    repo.write(FILE, TEST_TEXT.replace('"hello ana"', '"hello"'))
    refused(repo, capsys, changed())


# === g2-check: not active, the state of G2.5 and the envelope =========================


def check(repo: Repo, capsys, *extra):
    return cli(capsys, "g2-check", ID, "--root", repo.root, *extra)


def state(repo: Repo, capsys, *findings: str) -> str:
    """The G2.5 state the last line ends on. The fixtures here hold no design
    review, so G2.3 is not done and the exit code is 1."""
    code, out, err = check(repo, capsys)
    assert (code, err) == (1, ""), (code, out, err)
    lines = out.splitlines()
    assert sorted(lines[:-1]) == sorted(findings), out
    found = re.fullmatch(rf"{ID}: G2\.1 .*, G2\.5 (done|failed|to do)", lines[-1])
    assert found, out
    return found[1]


@pytest.mark.parametrize("case", list(INACTIVE))
def test_g2_check_of_a_feature_g2_is_not_active_for_exits_2(repo, capsys, case):
    deactivate(repo, case)
    for extra in ((), ("--json",)):
        assert check(repo, capsys, *extra) == (2, "", f"{ID}: G2 is not active\n"), (
            extra
        )


def test_g2_check_reads_g2_5_done_when_each_unit_has_a_current_record(repo, capsys):
    assert state(repo, capsys) == "to do"
    repo.records(red(), review=False)
    assert state(repo, capsys) == "to do"
    repo.records(red(), red(OTHER_U, OTHER_FILE, OTHER_TEXT), review=False)
    before = repo.snapshot()
    assert state(repo, capsys) == "done"
    assert repo.snapshot() == before, "g2-check wrote something"
    repo.write(FILE, TEST_TEXT.replace("\n", "\r\n"))
    assert state(repo, capsys) == "done"
    repo.write(FILE, TEST_TEXT + "# more\n")
    assert state(repo, capsys) == "to do"
    (repo.root / FILE).unlink()
    assert state(repo, capsys) == "to do"


def test_g2_check_reads_the_last_record_of_each_unit_and_none_from_an_unreadable_file(
    repo, capsys
):
    other = red(OTHER_U, OTHER_FILE, OTHER_TEXT)
    repo.records(red(text="stale\n"), other, red(), review=False)
    assert state(repo, capsys) == "done"
    repo.records(red(), other, red(text="stale\n"), review=False)
    assert state(repo, capsys) == "to do"
    repo.write(RECORD, "records: [unclosed\n")
    assert state(repo, capsys) == "to do"


def close_by_hand(repo: Repo, capsys, unit_id: str) -> None:
    """`progress done` on the whole unit, with G2 off for the call."""
    repo.config(gates=("G0",))
    rid = f"{ID}/{unit_id}"
    assert mark(repo, capsys, "done", rid) == (0, f"{rid}: done\n", "")
    repo.config()


def test_g2_check_keeps_a_done_unit_done_when_its_test_file_changes(repo, capsys):
    repo.records(red(), red(OTHER_U, OTHER_FILE, OTHER_TEXT), review=False)
    repo.write(OTHER_FILE, "def test_sc2_1_other():\n    assert True\n")
    assert state(repo, capsys) == "to do"
    close_by_hand(repo, capsys, OTHER_U)
    assert state(repo, capsys) == "done"


def test_g2_check_does_not_count_a_done_unit_with_no_record(repo, capsys):
    repo.records(red(), review=False)
    close_by_hand(repo, capsys, OTHER_U)
    assert state(repo, capsys) == "to do"


def nameless(uid: str) -> dict:
    return unit(uid, "verify that the thing works")


def da504(uid: str) -> str:
    return f"{ID}: DA504 " + NAMELESS.format(unit=uid)


def test_g2_check_reads_g2_5_failed_for_each_unit_that_names_no_check(repo, capsys):
    repo.contract(nameless("u3-nameless"), nameless("u4-nameless"))
    assert state(repo, capsys, da504("u3-nameless"), da504("u4-nameless")) == "failed"


def test_g2_check_json_gives_g1s_envelope(repo, capsys):
    repo.records(red(), red(OTHER_U, OTHER_FILE, OTHER_TEXT), review=False)
    for more, rules, status in [
        ((), [], "done"),
        ((nameless("u3-nameless"),), ["u3-nameless"], "failed"),
    ]:
        repo.contract(*more)
        code, out, err = check(repo, capsys, "--json")
        assert (code, err) == (1, ""), (code, out, err)
        answer = json.loads(out)
        assert set(answer) == {"note", "findings"}
        assert answer["findings"] == [
            {
                "feature": ID,
                "condition": "G2.5",
                "rule": "DA504",
                "message": NAMELESS.format(unit=uid),
            }
            for uid in rules
        ]
        assert re.fullmatch(rf"G2\.1 .*, G2\.5 {status}", answer["note"]), answer[
            "note"
        ]


# === a unit is known by its id; its `unit` text is a label ============================

LABEL, OTHER_LABEL = "greet the person by name", "do the other thing"


def labelled(first: str, second: str) -> list[dict]:
    """UNITS with these `unit` texts in place of the ids; the ids stand."""
    return [
        {**one, "unit": text} for one, text in zip(UNITS, (first, second), strict=True)
    ]


def committed(repo: Repo) -> Path:
    """The fixture repository committed with no test file yet, and in the scratch
    folder the draft of the test file and its test list; the draft's path."""
    (repo.root / FILE).unlink()
    (repo.root / OTHER_FILE).unlink()
    repo.write(".gitattributes", "* -text\n")
    repo.write(".gitignore", ".sdlc/progress/\n__pycache__/\n")
    repo.records()
    git(repo.root, "init", "-q")
    git(repo.root, "add", "-A")
    git(repo.root, "commit", "-q", "--no-verify", "-m", "base")
    scratch = repo.tmp / "scratch"
    draft = scratch / "draft" / FILE
    draft.parent.mkdir(parents=True)
    draft.write_bytes(TEST_TEXT.encode("utf-8"))
    (scratch / "test-list.json").write_text(
        json.dumps(
            {
                "tests": [
                    {"name": RED, "checks": ["SC1.1"]},
                    {"name": PIN, "checks": ["SC1.2"], "pin": MUTATION},
                ],
                "receipts": [],
            }
        ),
        encoding="utf-8",
    )
    return draft


def red_run(repo: Repo, name: str, *options: str) -> subprocess.CompletedProcess:
    """This kit's prove.py on the draft, for `--unit {contract}/{name}`."""
    scratch = repo.tmp / "scratch"
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"}
    return subprocess.run(
        [
            sys.executable,
            str(PROVE),
            "--scratch",
            str(scratch),
            "--test",
            FILE,
            "--list",
            str(scratch / "test-list.json"),
            "--unit",
            f"{ID}/{name}",
            *options,
        ],
        cwd=repo.root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        creationflags=NO_WINDOW,
    )


def test_sc1_1_a_labelled_unit_is_recorded_under_its_id_and_starts_green(repo, capsys):
    repo.contract(units=labelled(LABEL, OTHER_LABEL))
    draft = committed(repo)
    refused(repo, capsys, no_record())

    done = red_run(repo, U, "--record")
    assert done.returncode == 0, done.stdout + done.stderr
    record = yaml.safe_load((repo.root / RECORD).read_bytes())["records"][-1]
    assert (record["condition"], record["unit"]) == ("G2.5", U)

    shutil.copyfile(draft, repo.root / FILE)
    goes_through(repo, capsys)


def test_prove_py_refuses_a_units_label_as_no_unit(repo):
    repo.contract(units=labelled(LABEL, OTHER_LABEL))
    committed(repo)
    before = (repo.root / RECORD).read_bytes()
    done = red_run(repo, LABEL, "--record")
    assert (done.returncode, done.stdout) == (2, ""), done.stdout + done.stderr
    assert done.stderr.splitlines() == [
        f"prove.py: no unit {LABEL} in specs/{ID}/contract.yaml"
    ]
    assert (repo.root / RECORD).read_bytes() == before


def test_prove_py_names_a_labelled_unit_with_no_check_by_its_id(repo):
    repo.contract({**nameless("u3-nameless"), "unit": "make the thing work"})
    committed(repo)
    done = red_run(repo, "u3-nameless")
    assert done.returncode == 1, done.stdout + done.stderr
    assert NAMELESS.format(unit="u3-nameless") in done.stderr.splitlines(), done.stderr


def test_g2_check_finds_the_record_of_a_labelled_unit_by_its_id(repo, capsys):
    repo.contract(units=labelled(LABEL, OTHER_LABEL))
    repo.records(red(), red(OTHER_U, OTHER_FILE, OTHER_TEXT), review=False)
    assert state(repo, capsys) == "done"


def test_g2_check_never_matches_a_record_to_a_units_label(repo, capsys):
    repo.contract(units=labelled(LABEL, OTHER_LABEL))
    repo.records(red(LABEL), red(OTHER_LABEL, OTHER_FILE, OTHER_TEXT), review=False)
    assert state(repo, capsys) == "to do"


def test_g2_check_keeps_a_done_labelled_unit_done_when_its_test_file_changes(
    repo, capsys
):
    repo.contract(units=labelled(LABEL, OTHER_LABEL))
    repo.records(red(), red(OTHER_U, OTHER_FILE, OTHER_TEXT), review=False)
    repo.write(OTHER_FILE, "def test_sc2_1_other():\n    assert True\n")
    assert state(repo, capsys) == "to do"
    close_by_hand(repo, capsys, OTHER_U)
    assert state(repo, capsys) == "done"


def test_g2_check_needs_a_record_for_each_of_two_units_with_one_label(repo, capsys):
    repo.contract(units=labelled(LABEL, LABEL))
    first, second = red(), red(OTHER_U, OTHER_FILE, OTHER_TEXT)
    for alone in (first, second):
        repo.records(alone, review=False)
        assert state(repo, capsys) == "to do", alone["unit"]
    repo.records(first, second, review=False)
    assert state(repo, capsys) == "done"


def test_g2_check_names_a_labelled_unit_with_no_check_by_its_id(repo, capsys):
    repo.contract({**nameless("u3-nameless"), "unit": "make the thing work"})
    assert state(repo, capsys, da504("u3-nameless")) == "failed"


# === the flow: execute.md, E2 to E5 and E8 ============================================


def flow_steps() -> dict[str, str]:
    block = re.search(
        r"<instructions>\n(.*?)</instructions>",
        FLOW.read_text(encoding="utf-8"),
        re.DOTALL,
    )
    assert block, "the flow's steps stand inside one instructions block"
    steps = {}
    for part in re.split(r"^(?=E\d+\. )", block[1], flags=re.MULTILINE):
        label = re.match(r"(E\d+)\. ", part)
        if label:
            steps[label[1]] = part
    return steps


def args_of(step: str, member: str) -> str:
    found = re.search(r"args `([^`]*)`", step[step.index("{plugin}:" + member + "`") :])
    assert found, f"no args span for {member}"
    return found[1]


def test_flow_e2_runs_g2_check_and_holds_whether_g2_is_active():
    e2 = flow_steps()["E2"]
    assert "`python -m taskcontract g2-check {contract}`" in e2
    assert "G2 is not active" in e2 and "{g2}" in e2


def test_flow_e3_and_e4_tell_qa_and_the_qa_verifier_whether_g2_is_active():
    steps = flow_steps()
    assert '"g2": {g2}' in args_of(steps["E3"], "qa")
    assert '"g2": {g2}' in args_of(steps["E4"], "qa-verifier")


def test_sc1_1_flow_e5_writes_the_test_list_records_the_run_and_copies_the_draft():
    e5 = flow_steps()["E5"]
    args = args_of(e5, "qa-verifier")
    assert '"g2": {g2}' in args
    assert "{g2}" in e5.replace(args, ""), "E5 writes the list only where G2 is active"
    listing = "{scratch}/test-list.json"
    assert listing in e5 and "receipts" in e5
    assert e5.index(listing) < e5.index("{plugin}:qa-verifier`"), (
        "the list stands before the verifier's run reads it"
    )
    copy = "`cp {scratch}/draft/{testFile} {testFile}`"
    assert e5.count(copy) == 1, "E5 copies the draft with cp, so its bytes stay"
    assert (
        e5.index("Task prove-red: QA verifier")
        < e5.index(copy)
        < e5.index("task.py end")
    )
    assert "READ `{scratch}/draft/{testFile}`" not in e5, (
        "the draft is no longer read and written"
    )


def test_sc1_1_flow_e8_commits_the_red_record_with_the_unit():
    e8 = flow_steps()["E8"]
    record = ".sdlc/g2/{contract}.yaml"
    assert record in e8 and "{g2}" in e8
    assert e8.index(record) < e8.index("git commit")


# === qa.js and qa-verifier.js =========================================================

HARNESS = r"""
const fs = require('fs')
const [file, cfg] = process.argv.slice(2)
const { args, responses } = JSON.parse(fs.readFileSync(cfg, 'utf8'))
const src = fs.readFileSync(file, 'utf8').replace(/^export const meta/m, 'const meta')
const calls = []
let next = 0
const agent = async (prompt, opts) => {
  calls.push({ prompt, opts })
  return next < responses.length ? responses[next++] : null
}
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const run = new AsyncFunction('args', 'agent', 'log', 'phase', src)
run(args, agent, () => {}, () => {})
  .then(result => console.log(JSON.stringify({ result: result === undefined ? null : result, calls })))
  .catch(err => console.log(JSON.stringify({ thrown: String((err && err.stack) || err) })))
"""

BASE = {
    "model": "m-from-args",
    "effort": "e-from-args",
    "agentType": "t-from-args",
    "unit": "u1",
    "contract": "contract-1",
    "repo": "/r",
    "scratch": "/s",
    "pluginRoot": "/p",
}
QA = {
    **BASE,
    "test": {"command": ["run-all.bat"], "file": ["run-one.bat", "{file}"]},
    "wall": {"functional": ["tests/"]},
    "sources": ["specs/contract-1/contract.yaml"],
}
TEST_FILE = "tests/run_x.bat"

RED_PROOF = {
    "command": "prove",
    "summary": "red",
    "every_failure_on_the_missing_behavior": True,
}
PLAIN_DRAFT = {
    "test_file": TEST_FILE,
    "interface": "NOTE-TEXT",
    "tests": [{"name": "t1", "proves": "SC1.1", "intent": "x"}],
    "red_proof": RED_PROOF,
    "details_fixed": [],
    "questions": [],
}
ENTRY = {"name": "t1", "proves": "SC1.1", "intent": "x", "checks": ["SC1.1"]}
PINNED = {
    "name": "t2",
    "proves": "done_means",
    "intent": "y",
    "checks": [],
    "pin": {"file": "src/a.py", "old": "a", "new": "b"},
}
LIST_DRAFT = {
    **PLAIN_DRAFT,
    "tests": [ENTRY, PINNED],
    "receipts": [{"check": "SC3.1", "receipt": "a live run"}],
}

VERIFIER = {**BASE, "testFile": TEST_FILE}
APPROVE = {
    **VERIFIER,
    "task": "approve-tests",
    "contractPath": "specs/c1/contract.yaml",
    "requestPath": "docs/features/c1.md",
    "draft": PLAIN_DRAFT,
}
PROVE_RED = {**VERIFIER, "task": "prove-red", "at": "9f8e7d6"}
APPROVE_REPLY = {
    "sketches": [{"sketch": "S1", "pinned": True, "tests": ["t"]}],
    "done_means_held": True,
    "defects": [],
    "summary": "s",
    "questions": [],
}
PROVE_REPLY = {
    "command": "prove",
    "exit_code": 0,
    "output": "{}",
    "red_summary": "2 failed",
}


def run_member(tmp_path: Path, name: str, args: dict, reply=None) -> dict:
    """Run workflows/NAME.js under node with a mock agent: its result and the
    one agent call."""
    (tmp_path / "harness.js").write_text(HARNESS, encoding="utf-8")
    (tmp_path / "cfg.json").write_text(
        json.dumps({"args": args, "responses": [reply]}), encoding="utf-8"
    )
    done = subprocess.run(
        [
            NODE,
            str(tmp_path / "harness.js"),
            str(ROOT / "workflows" / f"{name}.js"),
            str(tmp_path / "cfg.json"),
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        creationflags=NO_WINDOW,
    )
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert "thrown" not in out, out["thrown"]
    assert len(out["calls"]) == 1, out
    return {"result": out["result"], **out["calls"][0]}


def without(doc: dict, key: str) -> dict:
    return {k: v for k, v in doc.items() if k != key}


@needs_node
def test_sc1_1_qa_asks_for_the_test_list_in_its_draft_when_g2_is_active(tmp_path):
    run = run_member(tmp_path, "qa", {**QA, "g2": True}, LIST_DRAFT)
    valid = jsonschema.Draft7Validator(run["opts"]["schema"]).is_valid
    assert valid(LIST_DRAFT)
    assert valid({**LIST_DRAFT, "tests": [ENTRY], "receipts": []}), "a pin is optional"
    wrong = {
        "no checks": {**LIST_DRAFT, "tests": [without(ENTRY, "checks")]},
        "checks is no list": {**LIST_DRAFT, "tests": [{**ENTRY, "checks": "SC1.1"}]},
        "no proves": {**LIST_DRAFT, "tests": [without(ENTRY, "proves")]},
        **{
            f"a pin with no {key}": {
                **LIST_DRAFT,
                "tests": [{**PINNED, "pin": without(PINNED["pin"], key)}],
            }
            for key in ("file", "old", "new")
        },
        "no receipts": without(LIST_DRAFT, "receipts"),
        "a receipt with no check": {
            **LIST_DRAFT,
            "receipts": [{"receipt": "a live run"}],
        },
        "a receipt with no text": {**LIST_DRAFT, "receipts": [{"check": "SC3.1"}]},
    }
    assert [name for name, doc in wrong.items() if valid(doc)] == []
    assert run["result"]["draft"] == LIST_DRAFT
    # The list the Orchestrator writes from this draft is one prove.py reads.
    spec = importlib.util.spec_from_file_location("g2_green_prove", PROVE)
    prove = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prove)
    read = prove.parse_list(
        {"tests": LIST_DRAFT["tests"], "receipts": LIST_DRAFT["receipts"]}
    )
    assert read.checks == {"t1": ["SC1.1"], "t2": []} and read.pins == {
        "t2": PINNED["pin"]
    }


@needs_node
def test_qa_proves_its_draft_against_a_test_list_only_when_g2_is_active(tmp_path):
    active = run_member(tmp_path, "qa", {**QA, "g2": True})["prompt"]
    for words in (
        "behavior pin",
        "manual receipt",
        "bare name",
        "--list /s/draft/test-list.json --unit contract-1/u1",
    ):
        assert words in active, words
    assert "--unit contract-1/u1 --record" not in active, "QA records nothing"
    off = run_member(tmp_path, "qa", {**QA, "g2": False}, PLAIN_DRAFT)
    absent = run_member(tmp_path, "qa", QA)
    assert off["prompt"] == absent["prompt"]
    assert "behavior pin" not in off["prompt"] and "--list" not in off["prompt"]
    assert jsonschema.Draft7Validator(off["opts"]["schema"]).is_valid(PLAIN_DRAFT)


@needs_node
def test_qa_verifier_is_told_a_declared_behavior_pin_is_no_defect_when_g2_is_active(
    tmp_path,
):
    active = run_member(tmp_path, "qa-verifier", {**APPROVE, "g2": True}, APPROVE_REPLY)
    assert "behavior pin" in active["prompt"]
    assert active["result"]["verdict"] == "PASS"
    off = run_member(tmp_path, "qa-verifier", {**APPROVE, "g2": False}, APPROVE_REPLY)[
        "prompt"
    ]
    assert off == run_member(tmp_path, "qa-verifier", APPROVE, APPROVE_REPLY)["prompt"]
    assert "behavior pin" not in off


def prove_commands(prompt: str) -> list[str]:
    return re.findall(r"^python \S*prove\.py .*$", prompt, re.MULTILINE)


@needs_node
def test_sc1_1_qa_verifier_records_the_red_run_at_prove_red_when_g2_is_active(tmp_path):
    active = run_member(tmp_path, "qa-verifier", {**PROVE_RED, "g2": True}, PROVE_REPLY)
    commands = prove_commands(active["prompt"])
    assert len(commands) == 1, active["prompt"]
    words = shlex.split(commands[0])[2:]
    assert words.count("--record") == 1, commands[0]
    words.remove("--record")
    assert dict(zip(words[::2], words[1::2], strict=False)) == {
        "--scratch": "/s",
        "--test": TEST_FILE,
        "--at": "9f8e7d6",
        "--list": "/s/test-list.json",
        "--unit": "contract-1/u1",
    }
    assert active["result"]["verdict"] == "PASS"
    failing = run_member(
        tmp_path,
        "qa-verifier",
        {**PROVE_RED, "g2": True},
        {**PROVE_REPLY, "exit_code": 1},
    )["result"]
    assert failing["verdict"] == "FAIL"
    off = run_member(tmp_path, "qa-verifier", {**PROVE_RED, "g2": False}, PROVE_REPLY)[
        "prompt"
    ]
    assert prove_commands(off) == [
        f"python /p/workflows/tools/prove.py --scratch /s --test {TEST_FILE} --at 9f8e7d6"
    ]
    assert off == run_member(tmp_path, "qa-verifier", PROVE_RED, PROVE_REPLY)["prompt"]
