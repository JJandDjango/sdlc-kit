"""Planned-wrap suite (contract: planned-wrap, unit pw1-mark, checks SC3.1, SC3.2, SC4.1,
SC4.2 and SC4.3; the design's edges for a mark that does not parse and for a wrap with no
git repository).

`task.py wrap --unit C/U` writes the planned wrap's mark, `wrapped.json`
(`{"at": "YYYY-MM-DDTHH:MM:SS"}`), whole into the unit's run folder
`{git folder}/sdlc-run/{contract}/{unit}/`, and prints one line. `task.py restart` reads a
run with that mark and no stop record as the state `wrapped` (the keys of `abandoned`);
a stop record wins; a mark that does not parse reads as absent. `restart --go` removes the
mark with the stop record and the task file, so the mark is used once.

`task.py` runs as a subprocess on a fixture repository under tmp_path (the way
tests/test_restart.py does); nothing is imported from it.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest
import yaml

import taskcontract

ROOT = Path(taskcontract.__file__).resolve().parents[1]
TASK_PY = ROOT / "workflows" / "tools" / "task.py"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

CONTRACT, U, U2 = "exec-fix", "u1-work", "u2-more"
UNIT, UNIT2 = f"{CONTRACT}/{U}", f"{CONTRACT}/{U2}"
BRANCH = "feat/exec-fix-u1-work"
INTENT = (
    "A fixture contract for the planned-wrap suite, with a scope of its own and "
    "enough words to pass the door of the ready profile."
)
STARTED = "Task {task}: {operator}, round {round}\n"
R3 = [
    "2 sketches failed: SC1.1 (a.py:4), SC1.2 (a.py:9)",
    "1 sketch failed: SC1.2 (a.py:9)",
    "1 sketch failed: SC1.2 (a.py:11)",
]
DRAFT = {
    "test_file": "tests/test_cli.py",
    "interface": "parse_args(argv) -> Args",
    "tests": [{"name": "t1", "proves": "SC1.1", "intent": "pins parse_args"}],
    "red_proof": {"command": "prove", "summary": "red"},
    "questions": [],
}
DRAFT_BYTES = b"def test_parse_args():\n    assert False\n"
KEPT_AT_GREEN = {"draft": DRAFT, "draft-file": "draft/test_cli.py"}
KEYS = {"state", "task", "operator", "round", "kind", "text", "kept", "progress"}

WRAPPED_LINE = "Run marked for a planned wrap: {contract} unit {unit}, task {task}.\n"
NO_RUN = "Nothing marked: unit {contract}/{unit} has no run.json.\n"
NO_GIT = "Nothing marked: no git repository at {root}.\n"
WRONG_BRANCH = (
    "Execution did not restart: the run stopped on branch {branch}; "
    "this session is on {current}.\n"
)
MARK = "wrapped.json"


# --- the scratch repository (the fixture of tests/test_restart.py) -------------------


def _dump(path: Path, doc) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def _unit(uid: str) -> dict:
    return {
        "unit": "work for " + uid,
        "id": uid,
        "confirmed_by": ["po"],
        "done_means": "the work for " + uid + " is done",
        "acceptance_sketch": ["verify the work holds (SC1.1)"],
    }


def _document(revision: int) -> str:
    def row(text, by="Ann Lee"):
        return f"| 2026-10-07 | {by} | {text} |\n"

    rows = "".join(row(f"r{n}: the text at r{n}") for n in range(1, revision + 1))
    ready = row(
        f"r{revision + 1}: Ready: contract `{CONTRACT}` validates ready-green, "
        f"derived from r{revision}",
        by="intake",
    )
    return (
        f"# {CONTRACT} - A fixture feature\n\n"
        "| Date | Revised By | Changes |\n| :-- | :-- | :-- |\n"
        + rows
        + ready
        + "\n## Statement\n\nWords.\n"
    )


def _roster(root: Path) -> None:
    vocab = root / "specs" / "vocabulary"
    vocab.mkdir(parents=True, exist_ok=True)
    (vocab / "intake-seat.yaml").write_text(
        yaml.safe_dump(
            {
                "term": "intake-seat",
                "name": "Intake seat",
                "definition": "A human position that answers for a decomposition unit at intake.",
                "kind": "value-set",
                "values": ["po", "engineer"],
                "status": "ratified",
                "since": "2026-08-26",
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )


def git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        creationflags=NO_WINDOW,
    )
    return done.stdout


def commit(root: Path, message: str = "seed") -> None:
    git(root, "add", "-A")
    git(
        root,
        "-c",
        "user.email=t@example.com",
        "-c",
        "user.name=t",
        "-c",
        "commit.gpgsign=false",
        "-c",
        "core.hooksPath=no-hooks",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        message,
    )


def make_repo(tmp_path: Path, name: str = "repo") -> Path:
    root = tmp_path / name
    root.mkdir()
    (tmp_path / "cwd").mkdir(exist_ok=True)
    (root / ".sdlc").mkdir()
    (root / ".sdlc" / "config.yaml").write_text(
        "kit: fixture\ntest:\n  command: [test.bat]\n", encoding="utf-8"
    )
    _dump(
        root / "specs" / CONTRACT / "contract.yaml",
        {
            "id": CONTRACT,
            "title": "A fixture feature",
            "intent": INTENT,
            "scope": ["api/", "src/"],
            "non_goals": ["nothing beyond the scope"],
            "decomposition": [_unit(U), _unit(U2)],
            "dependencies": [],
            "entities": [],
            "provenance": {"origin": "human-request"},
        },
    )
    (root / "docs" / "features").mkdir(parents=True)
    (root / "docs" / "features" / f"{CONTRACT}.md").write_text(
        _document(5), encoding="utf-8"
    )
    (root / "docs" / "features" / f"{CONTRACT}.design.md").write_text(
        _document(4), encoding="utf-8"
    )
    _roster(root)
    git(root, "init", "-q")
    git(root, "symbolic-ref", "HEAD", f"refs/heads/{BRANCH}")
    commit(root)
    return root


def call(tmp_path: Path, root: Path, *args: str):
    argv = [sys.executable, str(TASK_PY), *args, "--root", str(root)]
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(tmp_path), "PYTHONUTF8": "1"}
    done = subprocess.run(
        argv,
        cwd=tmp_path / "cwd",
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=100,
        creationflags=NO_WINDOW,
    )
    return done.returncode, done.stdout, done.stderr


def start(tmp_path, root, task="green", operator="developer", unit=UNIT):
    return call(
        tmp_path, root, "start", "--unit", unit, "--task", task, "--operator", operator
    )


def end(tmp_path, root, task="green", by=None, unit=UNIT):
    extra = ["--by", by] if by else []
    return call(tmp_path, root, "end", "--unit", unit, "--task", task, *extra)


def fail(tmp_path, root, task="green", reason=None, unit=UNIT, operator=None):
    extra = ["--reason", reason] if reason is not None else []
    extra += ["--operator", operator] if operator else []
    return call(tmp_path, root, "fail", "--unit", unit, "--task", task, *extra)


def stop(
    tmp_path,
    root,
    question="Which exit code?",
    task="green",
    operator="developer",
    kind="question",
    unit=UNIT,
):
    return call(
        tmp_path,
        root,
        "stop",
        "--unit",
        unit,
        "--task",
        task,
        "--operator",
        operator,
        "--kind",
        kind,
        "--question",
        question,
    )


def keep(tmp_path, root, key, value=None, file=None, unit=UNIT):
    extra = ["--value", value] if value is not None else ["--file", str(file)]
    return call(tmp_path, root, "keep", "--unit", unit, "--key", key, *extra)


def restart(tmp_path, root, *extra, unit=UNIT):
    return call(tmp_path, root, "restart", "--unit", unit, *extra)


def wrap(tmp_path, root, unit=UNIT):
    return call(tmp_path, root, "wrap", "--unit", unit)


def gitdir(root: Path) -> Path:
    return root / ".git"


def run_dir(root: Path, unit: str = UNIT) -> Path:
    return gitdir(root) / "sdlc-run" / unit


def mark_path(root: Path, unit: str = UNIT) -> Path:
    return run_dir(root, unit) / MARK


def task_file(root: Path) -> Path:
    return gitdir(root) / "sdlc-task.json"


def load(path: Path):
    assert path.is_file(), f"{path} is not written"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise AssertionError(f"{path} does not hold JSON") from None


def snapshot(root: Path) -> dict:
    """Every path under the repository, git folder's sdlc-* entries included, with the bytes."""
    return {
        p.relative_to(root).as_posix(): None if p.is_dir() else p.read_bytes()
        for p in root.rglob("*")
        if ".git" not in p.relative_to(root).parts
        or (
            len(p.relative_to(root).parts) > 1
            and p.relative_to(root).parts[1].startswith("sdlc-")
        )
    }


def state_of(tmp_path, root, unit=UNIT) -> dict:
    code, out, err = restart(tmp_path, root, unit=unit)
    assert (code, err) == (0, ""), (code, out, err)
    assert out.endswith("\n") and out.count("\n") == 1, f"not one JSON line: {out!r}"
    got = json.loads(out)
    assert set(got) == KEYS, sorted(got)
    return got


def scratch_draft(tmp_path: Path) -> Path:
    path = tmp_path / "qa-scratch" / "draft" / "tests" / "test_cli.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(DRAFT_BYTES)
    return path


def passes_to_green(tmp_path: Path, root: Path, unit: str = UNIT) -> None:
    """QA's tasks pass and keep what they hand on; green is then in hand (task file standing)."""
    assert start(tmp_path, root, "write-tests", "qa", unit)[0] == 0
    assert keep(tmp_path, root, "draft", json.dumps(DRAFT), unit=unit) == (0, "", "")
    assert keep(
        tmp_path, root, "draft-file", file=scratch_draft(tmp_path), unit=unit
    ) == (0, "", "")
    assert end(tmp_path, root, "write-tests", unit=unit) == (0, "", "")
    assert start(tmp_path, root, "approve-tests", "qa-verifier", unit)[0] == 0
    assert end(tmp_path, root, "approve-tests", "qa-verifier", unit) == (0, "", "")
    assert start(tmp_path, root, "prove-red", "qa-verifier", unit)[0] == 0
    assert end(tmp_path, root, "prove-red", unit=unit) == (0, "", "")
    assert start(tmp_path, root, "green", "developer", unit)[0] == 0


def at_green_round_2(tmp_path: Path, root: Path) -> None:
    """QA passed; green failed one round; green's second round is in hand."""
    passes_to_green(tmp_path, root)
    assert fail(tmp_path, root, "green", R3[0]) == (0, "", "")
    assert start(tmp_path, root, "green", "developer") == (
        0,
        STARTED.format(task="green", operator="Developer", round=2),
        "",
    )


def marked(tmp_path: Path, root: Path, task: str = "green", unit: str = UNIT) -> None:
    """The wrap marks the run: the one line of a marked run, exit 0, the mark on disk."""
    assert wrap(tmp_path, root, unit) == (
        0,
        WRAPPED_LINE.format(contract=CONTRACT, unit=unit.split("/")[1], task=task),
        "",
    )
    assert mark_path(root, unit).is_file()


def third_fail(tmp_path: Path, root: Path) -> None:
    assert start(tmp_path, root, "green", "developer")[0] == 0
    assert fail(tmp_path, root, "green", R3[0], operator="dev-verifier") == (0, "", "")
    assert fail(tmp_path, root, "green", R3[1], operator="dev-verifier") == (0, "", "")
    assert fail(tmp_path, root, "green", R3[2], operator="dev-verifier")[0] == 1


# --- the command: what `task.py wrap` writes and prints ------------------------------


def test_pw1_wrap_marks_a_run_in_flight_prints_one_line_and_writes_only_the_mark(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    before = snapshot(root)
    assert not mark_path(root).exists()
    marked(tmp_path, root, "green")
    after = snapshot(root)
    assert set(after) - set(before) == {f".git/sdlc-run/{UNIT}/{MARK}"}
    assert set(before) <= set(after)
    assert {k: v for k, v in after.items() if k in before} == before, (
        "wrap changes no other file"
    )


def test_pw1_the_mark_is_one_json_object_with_the_time_as_its_only_key(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    doc = load(mark_path(root))
    assert isinstance(doc, dict) and set(doc) == {"at"}, doc
    assert isinstance(doc["at"], str)
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", doc["at"]), doc["at"]
    datetime.fromisoformat(doc["at"])


def test_pw1_the_mark_sits_in_the_run_folder_beside_the_run_record(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    assert sorted(p.name for p in run_dir(root).iterdir()) == [
        "draft",
        "rounds.json",
        "run.json",
        MARK,
    ]


def set_run_task(root: Path, task: str, unit: str = UNIT) -> None:
    """Write run.json's `task` by hand: start rewrites it to the new task, so the fixture
    must set it apart from the task file to tell the two sources apart."""
    path = run_dir(root, unit) / "run.json"
    doc = load(path)
    assert "task" in doc, sorted(doc)
    doc["task"] = task
    path.write_text(json.dumps(doc), encoding="utf-8")


def test_pw1_the_task_file_wins_over_the_run_records_task_in_the_line_and_the_wrapped_state(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    set_run_task(root, "write-tests")
    assert load(run_dir(root) / "run.json")["task"] == "write-tests"
    assert load(task_file(root))["task"] == "green", (
        "the task file names this unit at green"
    )
    abandoned = state_of(tmp_path, root)
    assert (abandoned["state"], abandoned["task"], abandoned["operator"]) == (
        "abandoned",
        "green",
        "developer",
    ), "the task file wins, as today"
    # The line names the task file's task, never run.json's.
    assert wrap(tmp_path, root) == (
        0,
        WRAPPED_LINE.format(contract=CONTRACT, unit=U, task="green"),
        "",
    )
    wrapped = state_of(tmp_path, root)
    assert (
        wrapped["state"],
        wrapped["task"],
        wrapped["operator"],
        wrapped["round"],
    ) == ("wrapped", "green", "developer", 2)
    assert wrapped == {**abandoned, "state": "wrapped"}
    # The run record is no source of the wrap's task: it is read, never rewritten.
    assert load(run_dir(root) / "run.json")["task"] == "write-tests"


def test_pw1_the_line_names_the_run_records_task_when_no_task_file_stands(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa")[0] == 0
    assert end(tmp_path, root, "write-tests") == (0, "", "")
    assert not task_file(root).exists()
    marked(tmp_path, root, "write-tests")


def test_pw1_the_line_names_the_run_records_task_when_the_task_file_names_another_unit(
    tmp_path,
):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT) == (0, "", "")
    assert start(tmp_path, root, "green", "developer", UNIT2)[0] == 0
    marked(tmp_path, root, "write-tests", UNIT)
    got = state_of(tmp_path, root, UNIT)
    assert (got["state"], got["task"], got["operator"]) == (
        "wrapped",
        "write-tests",
        None,
    )


def test_pw1_a_second_wrap_marks_the_run_again_and_leaves_one_mark(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    marked(tmp_path, root)
    assert sorted(p.name for p in run_dir(root).iterdir()).count(MARK) == 1
    assert set(load(mark_path(root))) == {"at"}
    assert state_of(tmp_path, root)["state"] == "wrapped"


def test_pw1_a_wrap_marks_only_the_unit_it_names(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT2) == (0, "", "")
    assert start(tmp_path, root, "write-tests", "qa", UNIT)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT) == (0, "", "")
    marked(tmp_path, root, "write-tests", UNIT)
    assert not mark_path(root, UNIT2).exists()
    assert state_of(tmp_path, root, UNIT)["state"] == "wrapped"
    assert state_of(tmp_path, root, UNIT2)["state"] == "abandoned"


def test_pw1_a_wrap_with_no_run_json_prints_its_line_on_stderr_exits_1_and_writes_nothing(
    tmp_path,
):
    root = make_repo(tmp_path)
    before = snapshot(root)
    assert wrap(tmp_path, root) == (1, "", NO_RUN.format(contract=CONTRACT, unit=U))
    assert snapshot(root) == before
    assert not (gitdir(root) / "sdlc-run").exists()


def test_pw1_the_run_of_another_unit_is_no_run_for_the_unit_a_wrap_names(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    before = snapshot(root)
    assert wrap(tmp_path, root, UNIT) == (
        1,
        "",
        NO_RUN.format(contract=CONTRACT, unit=U),
    )
    assert snapshot(root) == before
    assert not run_dir(root, UNIT).exists()


def test_pw1_a_wrap_with_no_git_repository_prints_its_line_on_stderr_exits_1_and_writes_nothing(
    tmp_path,
):
    (tmp_path / "cwd").mkdir()
    root = tmp_path / "norepo"
    root.mkdir()
    before = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*"))
    assert wrap(tmp_path, root) == (1, "", NO_GIT.format(root=root))
    assert (
        sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*"))
        == before
    )
    assert not (root / ".git").exists()


def test_pw1_wrap_with_a_missing_or_bad_unit_is_a_usage_error_and_writes_nothing(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    # The same command with a plain unit is no usage error.
    assert wrap(tmp_path, root)[0] == 0
    held = (run_dir(root) / MARK).read_bytes()
    before = snapshot(root)
    for argv in (
        ["wrap"],
        ["wrap", "--unit", "c:/u1-work"],
        ["wrap", "--unit", f"{CONTRACT}/c:"],
    ):
        code, out, err = call(tmp_path, root, *argv)
        assert code == 2 and out == "", (argv, code, out, err)
        assert "usage:" in err, (argv, err)
    assert snapshot(root) == before
    assert (run_dir(root) / MARK).read_bytes() == held


# --- the reader: task.py restart reads the mark --------------------------------------


def test_pw1_a_marked_run_with_no_stop_record_reads_wrapped_with_the_keys_of_abandoned(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    assert state_of(tmp_path, root)["state"] == "abandoned"
    marked(tmp_path, root)
    assert state_of(tmp_path, root) == {
        "state": "wrapped",
        "task": "green",
        "operator": "developer",
        "round": 2,
        "kind": None,
        "text": None,
        "kept": KEPT_AT_GREEN,
        "progress": [],
    }


def test_pw1_a_wrapped_run_reads_as_the_abandoned_run_with_only_the_state_changed(
    tmp_path,
):
    root = make_repo(tmp_path)
    for reason in R3[:2]:
        assert fail(tmp_path, root, "green", reason) == (0, "", "")
    assert start(tmp_path, root, "green", "developer")[0] == 0
    assert keep(tmp_path, root, "commit", "3f2a1bc") == (0, "", "")
    abandoned = state_of(tmp_path, root)
    assert abandoned["state"] == "abandoned" and abandoned["progress"], (
        "progress lines stand"
    )
    assert abandoned["round"] == 3 and abandoned["kept"] == {"commit": "3f2a1bc"}
    marked(tmp_path, root, "green")
    assert state_of(tmp_path, root) == {**abandoned, "state": "wrapped"}


def test_pw1_a_wrapped_run_with_no_operator_names_none(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa")[0] == 0
    assert end(tmp_path, root, "write-tests") == (0, "", "")
    marked(tmp_path, root, "write-tests")
    got = state_of(tmp_path, root)
    assert (got["state"], got["task"], got["operator"], got["round"]) == (
        "wrapped",
        "write-tests",
        None,
        1,
    )


def test_pw1_a_restart_without_go_reads_a_wrapped_run_and_changes_nothing(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    before = snapshot(root)
    assert state_of(tmp_path, root)["state"] == "wrapped"
    assert state_of(tmp_path, root)["state"] == "wrapped"
    assert snapshot(root) == before
    assert mark_path(root).is_file()


@pytest.mark.parametrize(
    "text", ["", "not json", "[]"], ids=["empty", "not-json", "list"]
)
def test_pw1_a_mark_that_does_not_parse_reads_as_absent_so_the_run_reads_abandoned(
    tmp_path, text
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    abandoned = state_of(tmp_path, root)
    assert abandoned["state"] == "abandoned"
    marked(tmp_path, root)
    assert state_of(tmp_path, root)["state"] == "wrapped", "a whole mark reads wrapped"
    mark_path(root).write_text(text, encoding="utf-8")
    assert state_of(tmp_path, root) == abandoned


# --- SC3.1: a stopped run still waits for the answer ---------------------------------


@pytest.mark.parametrize("kind", ["question", "error"])
def test_sc3_1_a_stop_of_kind_question_or_error_left_by_the_wrap_reads_stopped_as_today(
    tmp_path, kind
):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which header declares parse_args?", kind=kind)[0] == 1
    stopped = state_of(tmp_path, root)
    assert stopped == {
        "state": "stopped",
        "task": "green",
        "operator": "developer",
        "round": 1,
        "kind": kind,
        "text": "Which header declares parse_args?",
        "kept": KEPT_AT_GREEN,
        "progress": [],
    }
    marked(tmp_path, root, "green")
    assert state_of(tmp_path, root) == stopped


def test_sc3_1_a_stopped_run_with_the_mark_starts_nothing_before_the_answer(tmp_path):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which flag?")[0] == 1
    marked(tmp_path, root, "green")
    before = snapshot(root)
    assert state_of(tmp_path, root)["state"] == "stopped"
    assert snapshot(root) == before, (
        "the read changes nothing: no stop record, no mark removed"
    )
    assert (run_dir(root) / "stop.json").is_file() and mark_path(root).is_file()


@pytest.mark.parametrize("kind", ["question", "error"])
def test_sc3_1_go_on_a_marked_stopped_run_removes_the_stop_record_and_the_mark(
    tmp_path, kind
):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which flag?", kind=kind)[0] == 1
    marked(tmp_path, root, "green")
    asked = restart(tmp_path, root)
    run_bytes = (run_dir(root) / "run.json").read_bytes()
    scratch = tmp_path / "fresh" / "scratch"
    code, out, err = restart(tmp_path, root, "--go", "--scratch", str(scratch))
    assert (code, err) == (0, "")
    assert out == asked[1], "--go prints the line the read-only restart printed"
    assert json.loads(out)["state"] == "stopped"
    assert not (run_dir(root) / "stop.json").exists()
    assert not mark_path(root).exists()
    assert (run_dir(root) / "run.json").read_bytes() == run_bytes
    assert (scratch / "draft" / "tests" / "test_cli.py").read_bytes() == DRAFT_BYTES


def test_sc3_1_after_the_answer_the_restarted_run_reads_abandoned_not_wrapped_or_stopped(
    tmp_path,
):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which flag?")[0] == 1
    marked(tmp_path, root, "green")
    assert (
        restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "scratch"))[0] == 0
    )
    assert start(tmp_path, root, "green", "developer")[0] == 0
    got = state_of(tmp_path, root)
    assert (got["state"], got["task"]) == ("abandoned", "green")


# --- SC3.2: a third failed round still waits, then asks if the answer is enough ----


def test_sc3_2_a_third_failed_round_left_by_the_wrap_reads_stopped_of_kind_fail_as_today(
    tmp_path,
):
    root = make_repo(tmp_path)
    third_fail(tmp_path, root)
    stopped = state_of(tmp_path, root)
    assert stopped["state"] == "stopped" and stopped["kind"] == "fail"
    assert stopped["round"] == 3 and stopped["text"] == "; ".join(R3)
    marked(tmp_path, root, "green")
    assert state_of(tmp_path, root) == stopped


def test_sc3_2_go_on_a_marked_third_failed_round_removes_both_records_and_gives_the_rounds_as_today(
    tmp_path,
):
    marked_root = make_repo(tmp_path, "marked")
    plain_root = make_repo(tmp_path, "plain")
    for root in (marked_root, plain_root):
        third_fail(tmp_path, root)
    marked(tmp_path, marked_root, "green")
    go = ["--go", "--scratch", str(tmp_path / "scratch")]
    plain_go = restart(tmp_path, plain_root, *go)
    assert plain_go[0] == 0
    marked_go = restart(tmp_path, marked_root, *go)
    assert marked_go == plain_go, "the marked run restarts as the unmarked one does"
    assert not (run_dir(marked_root) / "stop.json").exists()
    assert not mark_path(marked_root).exists()
    assert start(tmp_path, marked_root, "green", "developer") == start(
        tmp_path, plain_root, "green", "developer"
    )


def test_sc3_2_go_fresh_on_a_marked_third_failed_round_removes_both_records_and_clears_the_rounds(
    tmp_path,
):
    """R4's call after the user's yes: `restart --go --fresh` on a stop of kind fail."""
    marked_root = make_repo(tmp_path, "marked")
    plain_root = make_repo(tmp_path, "plain")
    for root in (marked_root, plain_root):
        third_fail(tmp_path, root)
    marked(tmp_path, marked_root, "green")
    asked = restart(tmp_path, marked_root)
    assert (
        json.loads(asked[1])["kind"] == "fail"
        and json.loads(asked[1])["state"] == "stopped"
    )
    for reason in R3:
        assert reason in (run_dir(marked_root) / "rounds.json").read_text(
            encoding="utf-8"
        )
    assert (run_dir(marked_root) / "stop.json").is_file() and mark_path(
        marked_root
    ).is_file()
    run_bytes = (run_dir(marked_root) / "run.json").read_bytes()
    plain_go = restart(
        tmp_path, plain_root, "--go", "--fresh", "--scratch", str(tmp_path / "sp")
    )
    assert plain_go[0] == 0 and plain_go[2] == ""
    marked_go = restart(
        tmp_path, marked_root, "--go", "--fresh", "--scratch", str(tmp_path / "sm")
    )
    assert marked_go == plain_go, "the marked run restarts as the unmarked one does"
    assert marked_go == (0, asked[1], ""), (
        "--go --fresh prints the line the read-only restart printed"
    )
    assert not (run_dir(marked_root) / "stop.json").exists()
    assert not mark_path(marked_root).exists(), "--fresh removes the mark as --go does"
    assert (run_dir(marked_root) / "run.json").read_bytes() == run_bytes
    rounds = (run_dir(marked_root) / "rounds.json").read_text(encoding="utf-8")
    for reason in R3:
        assert reason not in rounds, "the channel's failed rounds are cleared"
    assert load(run_dir(marked_root) / "rounds.json") == load(
        run_dir(plain_root) / "rounds.json"
    )
    fresh = (0, STARTED.format(task="green", operator="Developer", round=1), "")
    assert start(tmp_path, marked_root, "green", "developer") == fresh
    assert start(tmp_path, plain_root, "green", "developer") == fresh
    got = state_of(tmp_path, marked_root)
    assert (got["state"], got["task"], got["round"]) == ("abandoned", "green", 1)
    assert not mark_path(marked_root).exists()


# --- SC4.1: a run left with no wrap still asks ---------------------------------------


def test_sc4_1_a_run_in_flight_with_no_wrap_reads_abandoned_at_its_task(tmp_path):
    root = make_repo(tmp_path)
    # Another unit's run is marked by its own wrap; this unit's run never is.
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT2) == (0, "", "")
    marked(tmp_path, root, "write-tests", UNIT2)
    at_green_round_2(tmp_path, root)
    assert state_of(tmp_path, root) == {
        "state": "abandoned",
        "task": "green",
        "operator": "developer",
        "round": 2,
        "kind": None,
        "text": None,
        "kept": KEPT_AT_GREEN,
        "progress": [],
    }
    assert not mark_path(root).exists()


def test_sc4_1_the_wrap_of_one_unit_leaves_an_older_run_of_another_unit_abandoned(
    tmp_path,
):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT2) == (0, "", "")
    older = state_of(tmp_path, root, UNIT2)
    assert older["state"] == "abandoned"
    assert start(tmp_path, root, "green", "developer", UNIT)[0] == 0
    marked(tmp_path, root, "green", UNIT)
    assert state_of(tmp_path, root, UNIT2) == older
    assert not mark_path(root, UNIT2).exists()


@pytest.mark.parametrize("how", ["abandoned", "question", "error"])
def test_pw1_every_other_run_reads_and_restarts_as_before_beside_a_wrapped_run(
    tmp_path, how
):
    """done_means, last clause: a run with no mark of its own reads as before, and its
    restart takes only its own records; the mark of another unit stands."""
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT2) == (0, "", "")
    marked(tmp_path, root, "write-tests", UNIT2)
    passes_to_green(tmp_path, root)
    if how == "abandoned":
        expect = {
            "state": "abandoned",
            "task": "green",
            "operator": "developer",
            "round": 1,
            "kind": None,
            "text": None,
            "kept": KEPT_AT_GREEN,
            "progress": [],
        }
    else:
        assert stop(tmp_path, root, "Which flag?", kind=how)[0] == 1
        expect = {
            "state": "stopped",
            "task": "green",
            "operator": "developer",
            "round": 1,
            "kind": how,
            "text": "Which flag?",
            "kept": KEPT_AT_GREEN,
            "progress": [],
        }
    before = snapshot(root)
    assert state_of(tmp_path, root) == expect
    assert snapshot(root) == before, "the read changes nothing"
    run_bytes = (run_dir(root) / "run.json").read_bytes()
    scratch = tmp_path / "fresh" / "scratch"
    code, out, err = restart(tmp_path, root, "--go", "--scratch", str(scratch))
    assert (code, err) == (0, "")
    assert json.loads(out) == expect
    assert not (run_dir(root) / "stop.json").exists()
    assert not task_file(root).exists()
    assert not mark_path(root).exists()
    assert (run_dir(root) / "run.json").read_bytes() == run_bytes
    assert (scratch / "draft" / "tests" / "test_cli.py").read_bytes() == DRAFT_BYTES
    assert mark_path(root, UNIT2).is_file(), (
        "the restart of one unit leaves another unit's mark"
    )
    assert state_of(tmp_path, root, UNIT2)["state"] == "wrapped"


def test_sc4_1_a_run_with_no_run_folder_still_reads_none_after_a_refused_wrap(tmp_path):
    root = make_repo(tmp_path)
    assert wrap(tmp_path, root)[0] == 1
    assert state_of(tmp_path, root) == {
        "state": "none",
        "task": None,
        "operator": None,
        "round": None,
        "kind": None,
        "text": None,
        "kept": {},
        "progress": [],
    }


# --- SC4.2: the mark is used once ----------------------------------------------------


def test_sc4_2_go_on_a_wrapped_run_prints_its_line_removes_the_mark_and_the_task_file(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    assert task_file(root).is_file(), "a task file is left standing"
    asked = restart(tmp_path, root)
    assert json.loads(asked[1])["state"] == "wrapped"
    run_bytes = (run_dir(root) / "run.json").read_bytes()
    rounds_bytes = (run_dir(root) / "rounds.json").read_bytes()
    scratch = tmp_path / "fresh-session" / "scratch"
    code, out, err = restart(tmp_path, root, "--go", "--scratch", str(scratch))
    assert (code, err) == (0, "")
    assert out == asked[1], "--go prints the line the read-only restart printed"
    assert not mark_path(root).exists()
    assert not task_file(root).exists()
    assert not (run_dir(root) / "stop.json").exists()
    assert (scratch / "draft" / "tests" / "test_cli.py").read_bytes() == DRAFT_BYTES
    assert (run_dir(root) / "run.json").read_bytes() == run_bytes
    assert (run_dir(root) / "rounds.json").read_bytes() == rounds_bytes


def test_sc4_2_after_a_restart_the_task_starts_at_its_round_and_the_run_reads_abandoned(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    assert (
        restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "scratch"))[0] == 0
    )
    assert start(tmp_path, root, "green", "developer") == (
        0,
        STARTED.format(task="green", operator="Developer", round=2),
        "",
    )
    assert state_of(tmp_path, root) == {
        "state": "abandoned",
        "task": "green",
        "operator": "developer",
        "round": 2,
        "kind": None,
        "text": None,
        "kept": KEPT_AT_GREEN,
        "progress": [],
    }
    assert not mark_path(root).exists()


def test_sc4_2_a_second_restart_after_the_session_ends_with_no_wrap_reads_abandoned(
    tmp_path,
):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    assert restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "s1"))[0] == 0
    assert start(tmp_path, root, "green", "developer")[0] == 0
    # The session ends mid-task with no wrap; the next restart asks.
    second = restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "s2"))
    assert second[0] == 0 and second[2] == ""
    assert json.loads(second[1])["state"] == "abandoned"
    assert not mark_path(root).exists()


def test_sc4_2_a_run_that_restarts_after_a_wrap_then_ends_at_a_task_asks_at_its_next_restart(
    tmp_path,
):
    """The mark is used once: wrap, restart, work on, then the session ends at a later round
    with no wrap. The next restart reads the run `abandoned` at the task and round where the
    session ended, so the flow asks `Restart at {task}?`."""
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    first = restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "s1"))
    assert (first[0], first[2]) == (0, "") and json.loads(first[1])[
        "state"
    ] == "wrapped"
    assert not mark_path(root).exists()
    # The restarted session works on: green fails its second round and starts its third.
    assert start(tmp_path, root, "green", "developer") == (
        0,
        STARTED.format(task="green", operator="Developer", round=2),
        "",
    )
    assert fail(tmp_path, root, "green", R3[1]) == (0, "", "")
    assert start(tmp_path, root, "green", "developer") == (
        0,
        STARTED.format(task="green", operator="Developer", round=3),
        "",
    )
    # The session ends at green, round 3, with no wrap.
    assert not mark_path(root).exists()
    asked = {
        "state": "abandoned",
        "task": "green",
        "operator": "developer",
        "round": 3,
        "kind": None,
        "text": None,
        "kept": KEPT_AT_GREEN,
        "progress": [],
    }
    assert state_of(tmp_path, root) == asked
    second = restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "s2"))
    assert (second[0], second[2]) == (0, "") and json.loads(second[1]) == asked
    assert not mark_path(root).exists()


@pytest.mark.parametrize("flags", [[], ["--fresh"]], ids=["go", "go-fresh"])
def test_sc4_2_each_restart_removes_the_mark_of_a_wrapped_run(tmp_path, flags):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    asked = restart(tmp_path, root)
    assert json.loads(asked[1])["state"] == "wrapped"
    run_bytes = (run_dir(root) / "run.json").read_bytes()
    code, out, err = restart(
        tmp_path, root, "--go", *flags, "--scratch", str(tmp_path / "s")
    )
    assert (code, out, err) == (0, asked[1], "")
    assert not mark_path(root).exists()
    assert not task_file(root).exists()
    assert (run_dir(root) / "run.json").read_bytes() == run_bytes
    assert start(tmp_path, root, "green", "developer")[0] == 0
    assert state_of(tmp_path, root)["state"] == "abandoned"


def test_sc4_2_a_new_wrap_after_a_restart_marks_the_run_again(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    assert restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "s1"))[0] == 0
    assert start(tmp_path, root, "green", "developer")[0] == 0
    marked(tmp_path, root, "green")
    assert state_of(tmp_path, root)["state"] == "wrapped"


def test_sc4_2_ending_the_run_removes_the_mark_with_the_run_folder(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa")[0] == 0
    assert end(tmp_path, root, "write-tests") == (0, "", "")
    marked(tmp_path, root, "write-tests")
    assert call(tmp_path, root, "end", "--run", "--unit", UNIT) == (0, "", "")
    assert not run_dir(root).exists()


# --- SC4.3: a wrapped run on another branch starts nothing ---------------------------


def _wrapped(tmp_path, root):
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)


def _marked_stopped(tmp_path, root):
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which flag?")[0] == 1
    marked(tmp_path, root)


def _marked_fail(tmp_path, root):
    third_fail(tmp_path, root)
    marked(tmp_path, root)


@pytest.mark.parametrize(
    "make",
    [_wrapped, _marked_stopped, _marked_fail],
    ids=["wrapped", "marked-stopped", "marked-fail"],
)
@pytest.mark.parametrize("go", [False, True], ids=["read", "go"])
def test_sc4_3_on_another_branch_the_line_goes_to_stderr_and_the_mark_stands(
    tmp_path, make, go
):
    root = make_repo(tmp_path)
    make(tmp_path, root)
    git(root, "checkout", "-q", "-b", "other")
    before = snapshot(root)
    scratch = tmp_path / "scratch"
    extra = ["--go", "--scratch", str(scratch)] if go else []
    assert restart(tmp_path, root, *extra) == (
        1,
        "",
        WRONG_BRANCH.format(branch=BRANCH, current="other"),
    )
    assert snapshot(root) == before
    assert mark_path(root).is_file()
    assert not scratch.exists()


def test_sc4_3_back_on_the_runs_branch_the_same_restart_reads_wrapped(tmp_path):
    root = make_repo(tmp_path)
    _wrapped(tmp_path, root)
    git(root, "checkout", "-q", "-b", "other")
    assert restart(tmp_path, root)[0] == 1
    git(root, "checkout", "-q", BRANCH)
    assert state_of(tmp_path, root)["state"] == "wrapped"


# --- pw2-restart-flow: the flows that restart a wrapped run (SC1.2, SC2.1, SC2.2) ------
# Part of the suite's own: the flows are read as text (the way tests/test_abandoned.py reads
# them); `task.py` runs as a subprocess on the fixture repository above.
#
# restart.md: R1 gains a `wrapped` branch (the progress entries, one a line, then the
# restarted line, then R4, R5 and R6 with no question); R4 names the wrapped run for the plain
# `--go`; R6 says a wrapped run has no answer to show; the purpose block names the `wrapped`
# state. execute.md: E2 loads restart.md when the state is `wrapped` too, and the file stays
# exactly as long as the older pins hold it.

EXECUTE = ROOT / "skills" / "sdlc" / "flows" / "execute.md"
RESTART = ROOT / "skills" / "sdlc" / "flows" / "restart.md"
CEILING = 12_000
EXECUTE_CHARS = 11_991
KEPT_COMMIT = "3f2a1bc"

TASKPY = "python {skill-dir}/../../workflows/tools/task.py"
PLAIN_GO = f"{TASKPY} restart --unit {{contract}}/{{unit}} --go --scratch {{scratch}}"
FRESH_GO = (
    f"{TASKPY} restart --unit {{contract}}/{{unit}} --go --fresh --scratch {{scratch}}"
)
RESTARTED = (
    "Execution restarted after a planned wrap: {contract} unit {unit}, "
    "task {task}, round {n}."
)
ABANDONED_Q = (
    "Execution was abandoned: {contract} unit {unit}, task {task}, round {n}. "
    "Restart at {task}?"
)
NO_LINE = "Execution did not restart: {contract} unit {unit} stays abandoned at {task}."
WRAPPED_OPEN = re.compile(
    r"When `state` is `wrapped`,\s+SHOW each entry of `progress` on its own line, then SHOW:"
    r"\s*\n\s*" + re.escape(RESTARTED)
)
# R6's step of each task, as restart.md lists them today.
R6_STEPS = {
    "write-tests": "E3",
    "approve-tests": "E4",
    "prove-red": "E5",
    "green": "E6",
    "approve-commit": "E7",
    "commit": "E8",
    "two-key": "E9",
}


def read(path: Path) -> str:
    assert path.is_file(), f"{path.relative_to(ROOT).as_posix()} is not written"
    return path.read_text(encoding="utf-8")


def spans(text: str) -> list[tuple[int, str]]:
    return [
        (m.start(), m[1])
        for m in re.finditer(r"`([^`\n]+)`", text)
        if m[1].startswith(("python ", "git ", "rm ", "gh "))
    ]


def step(text: str, label: str) -> str:
    """The text of one instruction step: from its label to the next label (or the end)."""
    found = re.search(rf"^{label}\. ", text, re.MULTILINE)
    assert found, f"restart.md has no step {label}"
    later = re.search(r"^R\d\. ", text[found.end() :], re.MULTILINE)
    return (
        text[found.start() : found.end() + later.start()]
        if later
        else text[found.start() :]
    )


def r1() -> str:
    return step(read(RESTART), "R1")


def purpose() -> str:
    found = re.search(r"<purpose>(.*?)</purpose>", read(RESTART), re.DOTALL)
    assert found, "restart.md has a <purpose> block"
    return found[1]


def e2_load_states() -> str:
    """What E2 says the state is when it loads restart.md: the words after `its `state` is`."""
    text = read(EXECUTE)
    found = re.search(r"^E2\. .*$", text, re.MULTILINE)
    assert found, "execute.md has no step E2"
    load = re.search(
        r"LOAD \{skill-dir\}/flows/restart\.md when its `state` is ([^;]*);", found[0]
    )
    assert load, (
        "E2 has no `LOAD {skill-dir}/flows/restart.md when its `state` is ...;` clause"
    )
    return load[1]


def wrapped_at_green(tmp_path: Path) -> Path:
    """QA's tasks pass and keep what they hand on; green fails one round; green's second
    round is in hand; the commit is kept; then the loop's wrap marks the run."""
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    assert keep(tmp_path, root, "commit", KEPT_COMMIT) == (0, "", "")
    marked(tmp_path, root)
    return root


# --- SC2.1: R1 shows the restarted line -------------------------------------------------


def test_sc2_1_restart_md_holds_the_restarted_line_verbatim_once_in_r1_and_under_the_ceiling():
    text = read(RESTART)
    assert text.count(RESTARTED) == 1, "the restarted line stands once, verbatim"
    window = r1()
    assert RESTARTED in window, "the restarted line stands in R1"
    assert re.search(r"SHOW:\s*\n\s*" + re.escape(RESTARTED), window), (
        "R1 SHOWs the restarted line, as it SHOWs the abandoned question"
    )
    for label in ("R2", "R3", "R4", "R5", "R6"):
        assert RESTARTED not in step(text, label), f"{label} shows no restarted line"
    assert len(text) < CEILING, f"restart.md holds {len(text)} of {CEILING} characters"


def test_sc2_1_the_wrapped_branch_follows_the_abandoned_branch_and_shows_the_line_before_r4():
    text = read(RESTART)
    window = r1()
    found = WRAPPED_OPEN.search(window)
    assert found, (
        "R1 has no `When `state` is `wrapped`, SHOW each entry of `progress` on its "
        "own line, then SHOW:` sentence before the restarted line"
    )
    assert window.count("When `state` is `wrapped`") == 1
    assert text.count(ABANDONED_Q) == 1 and text.count(NO_LINE) == 1, (
        "the abandoned question and its no line stand once, as before"
    )
    assert window.index(ABANDONED_Q) < found.start(), (
        "the wrapped branch comes after the abandoned"
    )
    assert window.index(NO_LINE) < found.start()
    assert window.index("On yes, HOLD {answer} as `null`") < found.start(), (
        "the abandoned branch ends first, so its yes reads first"
    )
    assert text.index(RESTARTED) < text.index("R4. "), (
        "the line shows before R4 starts the task"
    )
    assert text.index(RESTARTED) < text.index(PLAIN_GO), (
        "the line shows before any --go runs"
    )
    assert text.index(RESTARTED) < text.index("R6. "), (
        "the line shows before R6 starts the task"
    )


def test_sc2_1_the_line_names_the_run_at_the_wrap_through_the_held_fields():
    window = r1()
    assert RESTARTED in window
    for held in ("`task` as {task}", "`round` as {n}"):
        assert held in window, f"R1 holds {held}"
    assert window.index("`round` as {n}") < window.index(RESTARTED)
    state = e2_load_states()
    assert "`wrapped`" in state, f"E2 loads restart.md for {state!r}: no `wrapped`"


# --- SC2.2: the progress entries show first, one a line ---------------------------------


def test_sc2_2_each_progress_entry_shows_on_its_own_line_before_the_restarted_line(
    tmp_path,
):
    root = wrapped_at_green(tmp_path)
    got = json.loads(restart(tmp_path, root)[1])
    assert got["state"] == "wrapped" and isinstance(got["progress"], list)
    assert all(isinstance(e, str) and e and "\n" not in e for e in got["progress"]), (
        "each progress entry is one line of text, so it shows on its own line"
    )
    window = r1()
    found = WRAPPED_OPEN.search(window)
    assert found, (
        "R1 shows each entry of `progress` on its own line, then the restarted line"
    )
    sentence = window[found.start() : found.end()]
    assert sentence.index(
        "SHOW each entry of `progress` on its own line"
    ) < sentence.index(RESTARTED)
    assert sentence.count("SHOW each entry") == 1, (
        "one progress rule, before the one line"
    )
    assert "task.py" not in sentence and spans(sentence) == []


def test_sc2_2_a_wrapped_run_reports_the_progress_lines_of_an_abandoned_run(tmp_path):
    """`as for an abandoned run today`: the wrapped state carries the abandoned run's lines."""
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa")[0] == 0
    assert end(tmp_path, root, "write-tests") == (0, "", "")
    assert start(tmp_path, root, "green", "developer")[0] == 0
    for reason in R3[:2]:
        assert fail(tmp_path, root, "green", reason) == (0, "", "")
    assert start(tmp_path, root, "green", "developer")[0] == 0
    before = json.loads(restart(tmp_path, root)[1])
    assert before["state"] == "abandoned" and before["round"] == 3
    marked(tmp_path, root)
    after = json.loads(restart(tmp_path, root)[1])
    assert after == {**before, "state": "wrapped"}, "the same progress, task and round"
    assert WRAPPED_OPEN.search(r1()), "R1 shows that progress before the restarted line"


# --- done_means, first sentence: a wrapped run starts again at its task with no question -


def test_done_means_a_wrapped_run_asks_nothing_and_goes_on_to_r4_r5_and_r6():
    window = r1()
    found = WRAPPED_OPEN.search(window)
    assert found, "R1 has no wrapped branch"
    tail = window[found.end() :]
    assert "?" not in tail, "no question follows the restarted line"
    for word in ("any other reply", "STOP", "headless", "Restart at", "--answer is no"):
        assert word not in tail, (
            f"the wrapped branch holds {word!r}: it waits for no word"
        )
    assert re.search(r"HOLD \{answer\} as `null`", tail), "{answer} is held as null"
    assert "R4, R5 and R6" in tail, "R1 goes on to R4, R5 and R6"
    assert "R2 and R3" in tail, (
        "R2 and R3 are for a stopped run, never for a wrapped one"
    )
    assert spans(window) == [] and "task.py" not in window, "R1 runs no command"
    assert "--go" not in tail and "--fresh" not in tail, (
        "the wrapped branch runs no --go itself"
    )


def test_done_means_r4_runs_the_plain_go_for_a_wrapped_run_and_never_fresh(tmp_path):
    text = read(RESTART)
    r4 = step(text, "R4")
    first = r4.split("\n", 1)[0]
    assert PLAIN_GO in first and re.search(r"never `?--fresh`?", first)
    assert "wrapped" in first[: first.index("never")], (
        "R4's plain --go sentence names the wrapped run beside the abandoned run"
    )
    found = [c for _, c in spans(text) if c.startswith(f"{TASKPY} restart")]
    assert sorted(found) == sorted([PLAIN_GO, FRESH_GO]), (
        "no new command form: " + repr(found)
    )
    # That command, run on a wrapped run, is the restart: it removes the mark and keeps the run.
    root = wrapped_at_green(tmp_path)
    scratch = tmp_path / "fresh-session" / "scratch"
    code, out, err = restart(tmp_path, root, "--go", "--scratch", str(scratch))
    assert (code, err) == (0, "") and json.loads(out)["state"] == "wrapped"
    assert not mark_path(root).exists()


# --- SC1.2: no task that was done runs again; the kept values stand ---------------------


def test_sc1_2_the_restart_of_a_wrapped_run_keeps_every_kept_value_and_runs_no_done_task(
    tmp_path,
):
    root = wrapped_at_green(tmp_path)
    run_bytes = (run_dir(root) / "run.json").read_bytes()
    rounds_bytes = (run_dir(root) / "rounds.json").read_bytes()
    asked = restart(tmp_path, root)
    got = json.loads(asked[1])
    assert got["state"] == "wrapped" and (got["task"], got["round"]) == ("green", 2)
    assert got["kept"] == {**KEPT_AT_GREEN, "commit": KEPT_COMMIT}
    scratch = tmp_path / "fresh-session" / "scratch"
    assert restart(tmp_path, root, "--go", "--scratch", str(scratch)) == (
        0,
        asked[1],
        "",
    )
    assert (scratch / "draft" / "tests" / "test_cli.py").read_bytes() == DRAFT_BYTES
    assert (run_dir(root) / "run.json").read_bytes() == run_bytes, (
        "the base stands as kept"
    )
    assert (run_dir(root) / "rounds.json").read_bytes() == rounds_bytes
    # The task in hand starts at its own round; no earlier task starts again.
    assert start(tmp_path, root, "green", "developer") == (
        0,
        STARTED.format(task="green", operator="Developer", round=2),
        "",
    )
    # The flow takes this path: R1 goes on to R4, R5 (the kept values) and R6 (the task).
    found = WRAPPED_OPEN.search(r1())
    tail = r1()[found.end() :] if found else ""
    assert "R4, R5 and R6" in tail, "R1 takes a wrapped run through R4, R5 and R6"


def test_sc1_2_r5_and_r6_start_a_wrapped_run_at_its_task_and_show_no_answer():
    text = read(RESTART)
    r5, r6 = step(text, "R5"), step(text, "R6")
    for held in ("`draft`", "`draft-file`", "`receipts`", "`commit`", "`base`"):
        assert held in r5, f"R5 holds {held}"
    assert "No earlier task and no earlier step runs again" in r6
    for task, where in R6_STEPS.items():
        assert re.search(rf"^\s+{task}: {where}$", r6, re.MULTILINE), (
            f"R6 maps {task} to {where}"
        )
    sentences = [line for line in r6.splitlines() if "no answer to show" in line]
    assert sentences, "R6 says there is no answer to show"
    assert all("abandoned" in s and "wrapped" in s for s in sentences), (
        f"a wrapped run has no answer to show either: {sentences}"
    )
    assert "as execute.md says" in r6


def test_sc1_2_the_purpose_block_names_the_wrapped_state_beside_stopped_and_abandoned():
    block = purpose()
    assert "`state` as" in block
    held = re.search(r"holds `state` as ([^;]*?);", block)
    assert held, "the purpose says which `state` loads the flow"
    for state in ("`stopped`", "`abandoned`", "`wrapped`"):
        assert state in held[1], f"the purpose names {state}: {held[1]!r}"


# --- E2 of execute.md loads restart.md for the wrapped state ----------------------------


def test_sc1_2_e2_loads_restart_md_for_wrapped_and_execute_md_keeps_its_exact_length():
    states = e2_load_states()
    for state in ("`stopped`", "`abandoned`", "`wrapped`"):
        assert state in states, f"E2 loads restart.md for {state}: {states!r}"
    assert "`none`" not in states, (
        "a run with state `none` starts at E3, loading nothing"
    )
    text = read(EXECUTE)
    e2 = re.search(r"^E2\. .*$", text, re.MULTILINE)[0]
    assert "`none` starts at E3" in e2
    # The older pins (tests/test_abandoned.py, tests/test_fresh_rounds.py) hold this exact
    # length, so the characters the E2 clause gains are cut elsewhere in the file.
    assert len(text) == EXECUTE_CHARS, (
        f"execute.md holds {len(text)} characters, not {EXECUTE_CHARS}"
    )


# --- pw3-loop-wrap: the loop's wrap marks its own run, and kit 0.27.0 ships it ----------
# SC1.1 and SC1.3 through loop.md's L5 and through the command L5 runs (read off loop.md's own
# text, then run on the fixture repository above); the user's rulings and the advisories of
# pw1 and pw2 as text and through `task.py`. Every name here starts `pw3_` or `PW3_`, so none
# stands in the sections above.

PW3_LOOP_MD = ROOT / "skills" / "sdlc" / "flows" / "loop.md"
PW3_RESTART_MD = ROOT / "skills" / "sdlc" / "flows" / "restart.md"
PW3_TEAM_PAGE = ROOT / "docs" / "usage" / "the-team.md"
PW3_LOOP_PAGE = ROOT / "docs" / "usage" / "session-loop.md"
PW3_RUN_RESTART = ROOT / "docs" / "features" / "run-restart.md"
PW3_CHANGELOG = ROOT / "CHANGELOG.md"
PW3_PYPROJECT = ROOT / "pyproject.toml"
PW3_INIT = ROOT / "skills" / "sdlc" / "init.py"

# L5's new rule, as the design gives it with its backticks left out (pw3_flat takes them out of
# the flow too, so `python `{plugin}/...`` and a plain command both read the same).
PW3_WRAP_COMMAND = (
    "python {plugin}/workflows/tools/task.py wrap --unit {contract}/{unit}"
)
PW3_L5_RULE = (
    "When this session runs /sdlc execute {contract} {unit} and the run has not "
    f"ended, RUN {PW3_WRAP_COMMAND}, one Bash call, after the push and before "
    "loop.py wrap."
)
PW3_L5_EXIT = "On exit 1, SHOW its line and go on with the wrap."
PW3_LOOP_PY_WRAP = "python {plugin}/workflows/tools/loop.py wrap --plan-step"
PW3_LOOP_PY_RUN = (
    "RUN `python {plugin}/workflows/tools/loop.py wrap --plan-step {step} "
    '--task {task} --next "{next}"`'
)
PW3_RESTARTED_LINE = (
    "Execution restarted after a planned wrap: {contract} unit {unit}, "
    "task {task}, round {n}."
)

PW3_SC5_LINE = (
    "- SC5: A run abandoned mid-task restarts in a fresh session at the task that "
    "was running, on the user's word."
)
PW3_NON_GOAL_LINE = (
    "- A restart without the user's answer: the run never relaunches itself in a loop."
)
PW3_AMENDED_SC5 = (
    "  Amended by planned-wrap (`docs/features/planned-wrap.md`): a run left by "
    "the loop's own wrap restarts without the user's word; SC5 holds for every "
    "other abandoned run."
)
PW3_AMENDED_NON_GOAL = (
    "  Amended by planned-wrap (`docs/features/planned-wrap.md`): a run "
    "left by the loop's own wrap is the one exception."
)
PW3_SC5_CHECKS = [
    "- SC5.1: verify that after a session dies mid-task, `/sdlc execute` finds the abandoned "
    "run, shows the unit and the task that was running, and starts nothing before the user's "
    "word.",
    "- SC5.2: verify that on the user's word the restart starts at the task that was running "
    "and redoes no task the run finished before it.",
    "- SC5.3: verify that with no stop record and no abandoned run, `/sdlc execute` starts "
    "the unit at write-tests, round 1, as today.",
    "- SC5.1: `Execution was abandoned: {contract} unit {unit}, task {task}, round {n}. "
    "Restart at {task}?`",
]


def pw3_read(path: Path) -> str:
    assert path.is_file(), f"{path.relative_to(ROOT).as_posix()} is not written"
    return path.read_text(encoding="utf-8")


def pw3_flat(text: str) -> str:
    """The text with each backtick left out and each whitespace run made one space."""
    return " ".join(text.replace("`", "").split())


def pw3_blocks(text: str) -> list[str]:
    return [block for block in re.split(r"\n[ \t]*\n", text) if block.strip()]


def pw3_l_step(label: str) -> str:
    """The text of one step of loop.md (L1 to L6), from its label to the next label."""
    text = pw3_read(PW3_LOOP_MD)
    assert "<instructions>" in text and "</instructions>" in text, (
        "loop.md has no instructions"
    )
    block = text.split("<instructions>", 1)[1].split("</instructions>", 1)[0]
    mine = [
        part
        for part in re.split(r"(?m)^(?=L\d+\. )", block)
        if part.startswith(f"{label}. ")
    ]
    assert len(mine) == 1, f"loop.md has {len(mine)} steps labelled {label}"
    return mine[0]


def pw3_l5_argv(unit: str = UNIT) -> list[str]:
    """The argv of the command L5 runs for the planned wrap, read off loop.md's own text:
    `python` is this interpreter, {plugin} the kit's folder, {contract}/{unit} the unit."""
    flat = pw3_flat(pw3_l_step("L5"))
    found = re.search(
        r"RUN (python \{plugin\}/workflows/tools/task\.py wrap --unit "
        r"\{contract\}/\{unit\})",
        flat,
    )
    assert found, f"L5 runs no `{PW3_WRAP_COMMAND}`"
    tokens = found[1].split()
    assert tokens[0] == "python" and tokens[2:4] == ["wrap", "--unit"], tokens
    return [
        sys.executable,
        tokens[1].replace("{plugin}", ROOT.as_posix()),
        "wrap",
        "--unit",
        unit,
    ]


def pw3_run_l5(tmp_path: Path, root: Path, unit: str = UNIT):
    """L5's command, run at the repository's root as the session's Bash call would run it."""
    argv = pw3_l5_argv(unit)
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(tmp_path), "PYTHONUTF8": "1"}
    done = subprocess.run(
        argv,
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=100,
        creationflags=NO_WINDOW,
    )
    return done.returncode, done.stdout, done.stderr


# --- SC1.1: the loop's wrap writes the record for its own unit run, before the sentinel ---


def test_sc1_1_l5_runs_task_py_wrap_for_the_sessions_own_unit_run_in_flight():
    flat = pw3_flat(pw3_l_step("L5"))
    assert PW3_L5_RULE in flat, f"L5 holds no rule `{PW3_L5_RULE}`"
    assert PW3_L5_EXIT in flat, f"L5 holds no `{PW3_L5_EXIT}`"
    assert flat.count("task.py wrap") == 1, "one command marks the run"
    assert "--root" not in flat, "the command names the unit and nothing more"


def test_done_means_l5_writes_the_record_after_the_push_and_before_the_loop_wrap_and_sentinel():
    flat = pw3_flat(pw3_l_step("L5"))
    for held in (
        "push the branch",
        PW3_L5_RULE,
        PW3_L5_EXIT,
        PW3_LOOP_PY_WRAP,
        "it writes the sentinel last",
        "closing message",
    ):
        assert held in flat, f"L5 lacks {held!r}"
    order = [
        flat.index("push the branch"),
        flat.index(PW3_L5_RULE),
        flat.index(PW3_L5_EXIT),
        flat.index(PW3_LOOP_PY_WRAP),
        flat.index("it writes the sentinel last"),
        flat.index("closing message"),
    ]
    assert order == sorted(order) and len(set(order)) == 6, (
        f"push, the record, its exit rule, the loop's wrap, the sentinel, the closing message: {order}"
    )


def test_sc1_1_the_l5_command_as_written_marks_the_run_and_the_next_session_reads_it_wrapped(
    tmp_path,
):
    pw3_l5_argv()  # the command stands in L5, else nothing to run
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)  # a team run at a task, the session's own unit
    assert pw3_run_l5(tmp_path, root) == (
        0,
        WRAPPED_LINE.format(contract=CONTRACT, unit=U, task="green"),
        "",
    )
    mark = load(mark_path(root))
    assert set(mark) == {"at"} and datetime.strptime(mark["at"], "%Y-%m-%dT%H:%M:%S")
    # The next session's `restart` reads a wrapped run at the task that was running: R1 asks
    # nothing for that state (pw2), so the session restarts with no question.
    got = state_of(tmp_path, root)
    assert (got["state"], got["task"], got["operator"], got["round"]) == (
        "wrapped",
        "green",
        "developer",
        2,
    )
    assert (got["kind"], got["text"]) == (None, None)
    assert got["kept"] == KEPT_AT_GREEN


# --- SC1.3: with no team run at a task the wrap marks nothing ----------------------------


def test_sc1_3_the_l5_command_for_a_unit_with_no_run_writes_nothing_and_exits_1(
    tmp_path,
):
    pw3_l5_argv()
    root = make_repo(tmp_path)
    assert (
        start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    )  # another session's run
    before = snapshot(root)
    assert pw3_run_l5(tmp_path, root, UNIT) == (
        1,
        "",
        NO_RUN.format(contract=CONTRACT, unit=U),
    )
    assert snapshot(root) == before, "nothing written"
    assert not run_dir(root, UNIT).exists() and not mark_path(root, UNIT2).exists()
    assert state_of(tmp_path, root, UNIT2)["state"] == "abandoned", (
        "a run the session does not name stays abandoned and asks"
    )
    assert PW3_L5_EXIT in pw3_flat(pw3_l_step("L5")), (
        "on that exit 1, L5 shows the line and the wrap goes on"
    )


def test_sc1_3_only_l5_runs_task_py_wrap_and_the_loops_own_wrap_line_names_no_unit():
    flat_all = pw3_flat(pw3_read(PW3_LOOP_MD))
    assert len(re.findall(r"task\.py wrap --unit", flat_all)) == 1, (
        "one place marks a run"
    )
    assert "task.py wrap" in pw3_l_step("L5")
    for label in ("L1", "L2", "L3", "L4", "L6"):
        assert "task.py" not in pw3_l_step(label), (
            f"{label} marks nothing (a self-wrap too)"
        )
    l5, l6 = pw3_l_step("L5"), pw3_l_step("L6")
    assert " ".join(l5.split()).count(PW3_LOOP_PY_RUN) == 1, (
        "the wrap's own line stands"
    )
    assert "--unit" not in PW3_LOOP_PY_RUN and "--self" not in l5
    assert "--self`" in " ".join(l6.split())


# --- ruling 1 (issue #311): a run.json that does not parse is no run at the wrap -----------


@pytest.mark.parametrize(
    "held",
    [b"{not json", b"", b"[1, 2]", b"null", b"42", b"\xff\xfe\x00bad"],
    ids=["not-json", "empty", "array", "null", "number", "binary"],
)
def test_ruling_1_a_run_json_that_does_not_parse_is_no_run_at_the_wrap(tmp_path, held):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa")[0] == 0
    (run_dir(root) / "run.json").write_bytes(held)
    before = snapshot(root)
    assert wrap(tmp_path, root) == (1, "", NO_RUN.format(contract=CONTRACT, unit=U)), (
        "the same `has no run.json` line as a missing file, on stderr"
    )
    assert snapshot(root) == before, "nothing written"
    assert not mark_path(root).exists()
    # The session is shown that line and the wrap goes on (L5, on exit 1).
    assert PW3_L5_EXIT in pw3_flat(pw3_l_step("L5"))


# --- ruling 2: the module docstring says what the code does about a mark that does not parse


def test_ruling_2_the_docstring_names_wrapped_json_beside_its_a_file_that_does_not_parse_rule():
    import ast

    doc = ast.get_docstring(ast.parse(TASK_PY.read_text(encoding="utf-8")))
    assert doc, "task.py has a module docstring"
    flat = " ".join(doc.split())
    lead = "A file that does not parse reads as absent"
    assert lead in flat, f"the docstring has no `{lead}` sentence"
    start_at = flat.index(lead)
    first = re.search(r"\.(?=\s|$)", flat[start_at:])
    assert first, "the sentence ends"
    second = re.search(r"\.(?=\s|$)", flat[start_at + first.end() :])
    assert second, "a sentence follows it"
    window = flat[start_at : start_at + first.end() + second.end()]
    assert "`restart`" in window, "the rule still names restart"
    assert "`wrapped.json`" in window, (
        "the sentence on a file that does not parse (or the one after it) names `wrapped.json`: "
        "restart reads it as absent and reports nothing; " + window
    )
    assert "only when it names this unit" in flat, "the --go paragraph stands"


# --- ruling 3: restart.md's description and purpose name the wrapped run ----------------


def test_ruling_3_the_description_line_of_restart_md_names_the_wrapped_run():
    lines = pw3_read(PW3_RESTART_MD).split("\n")
    assert lines[0] == "---" and lines[1] == "name: sdlc-flow-restart"
    assert lines[2].startswith("description: The Restart flow"), lines[2]
    assert lines[3] == "---", "the description stays one line"
    assert re.search(r"\bstopped\b", lines[2]), lines[2]
    assert re.search(r"\bwrapped\b", lines[2]), (
        f"the description names no wrapped run: {lines[2]}"
    )


def test_ruling_3_the_purpose_of_restart_md_names_the_wrapped_run_beside_the_other_two():
    found = re.search(r"<purpose>(.*?)</purpose>", pw3_read(PW3_RESTART_MD), re.DOTALL)
    assert found, "restart.md has a purpose block"
    flat = " ".join(found[1].split())
    assert "Loaded by" in flat
    lead = flat.split("Loaded by", 1)[0]
    for state in ("stopped", "abandoned", "wrapped"):
        assert re.search(rf"\b{state}\b", lead), (
            f"the purpose names no {state} run: {lead!r}"
        )
    assert "never a turn of the stopped session" in flat, (
        "the purpose keeps its sources line"
    )


# --- ruling 4: run-restart's amendment lines, with no revision row and no changed check ----


def test_ruling_4_run_restart_holds_one_amendment_line_under_sc5_and_one_under_its_non_goal():
    text = pw3_read(PW3_RUN_RESTART)
    lines = text.split("\n")
    assert lines.count(PW3_SC5_LINE) == 1 and lines.count(PW3_NON_GOAL_LINE) == 1, (
        "SC5 and the non-goal stand as signed"
    )
    at, goal = lines.index(PW3_SC5_LINE), lines.index(PW3_NON_GOAL_LINE)
    assert lines[at + 1] == PW3_AMENDED_SC5, f"the line under SC5 is {lines[at + 1]!r}"
    assert lines[goal + 1] == PW3_AMENDED_NON_GOAL, (
        f"the line under the non-goal is {lines[goal + 1]!r}"
    )
    assert text.count("Amended by planned-wrap") == 2


def test_ruling_4_run_restart_gains_no_revision_row_and_no_changed_check():
    text = pw3_read(PW3_RUN_RESTART)
    lines = text.split("\n")
    head = lines[
        : lines.index("# run-restart - Restart a stopped run in a fresh session")
    ]
    rows = [line for line in head if re.match(r"\| \d{4}-\d{2}-\d{2} \|", line)]
    assert len(rows) == 7, f"{len(rows)} revision rows: r1 to r7 stand, none is added"
    assert rows[-1].startswith(
        "| 2026-11-01 | intake | r7: Ready: contract `run-restart` "
        "validates ready-green"
    ), rows[-1]
    assert "planned-wrap" not in "\n".join(head), "no revision row names planned-wrap"
    for check in PW3_SC5_CHECKS:
        assert lines.count(check) == 1, f"the check stands as signed: {check[:40]}"
    assert text.count("Amended by planned-wrap") == 2, (
        "the two amendment lines are written"
    )


# --- ruling 5: kit 0.27.0, the next minor ----------------------------------------------


def pw3_version(path: Path, pattern: str) -> tuple[int, ...]:
    found = re.search(pattern, pw3_read(path), re.MULTILINE)
    assert found, f"no version in {path.name}"
    return tuple(int(part) for part in found[1].split("."))


def pw3_entry() -> tuple[str, str, list[str]]:
    """The 0.27.0 entry of the changelog: its date, its text (whitespace collapsed), and the
    `## ` headings in order."""
    text = pw3_read(PW3_CHANGELOG)
    heads = [line.rstrip() for line in text.splitlines() if line.startswith("## ")]
    mine = [h for h in heads if h.startswith("## 0.27.0 - ")]
    assert len(mine) == 1, "no entry heads 0.27.0, or two do"
    found = re.fullmatch(
        r"## 0\.27\.0 - (\d{4}-\d{2}-\d{2}) \(tag `v0\.27\.0`\)", mine[0]
    )
    assert found, f"the heading reads {mine[0]!r}"
    after = text.split(mine[0], 1)[1]
    return found[1], " ".join(after.split("\n## ", 1)[0].split()), heads


def test_ruling_5_pyproject_and_init_read_kit_0_27_0_or_later_and_agree():
    # a floor, never the literal: the next release moves both numbers
    project = pw3_version(PW3_PYPROJECT, r'^version\s*=\s*"(\d+\.\d+\.\d+)"')
    kit = pw3_version(PW3_INIT, r'^KIT_VERSION\s*=\s*"(\d+\.\d+\.\d+)"')
    assert kit == project, f"pyproject reads {project}, init.py reads {kit}"
    assert project >= (0, 27, 0), (
        f"the kit reads {project}: 0.26.1 shipped self-pin, this is 0.27.0"
    )


def test_ruling_5_the_changelog_heads_a_dated_0_27_0_entry_above_0_26_1():
    date, entry, heads = pw3_entry()
    assert datetime.strptime(date, "%Y-%m-%d") >= datetime(2026, 12, 20)
    older = [n for n, h in enumerate(heads) if h.startswith("## 0.26.1 - ")]
    assert older and heads.index(f"## 0.27.0 - {date} (tag `v0.27.0`)") < older[0]
    assert entry.strip(), "the 0.27.0 entry is empty"


def test_ruling_5_the_changelog_entry_names_the_contract_the_units_the_command_and_the_mark():
    _, entry, _ = pw3_entry()
    assert "`planned-wrap`" in entry
    for unit in ("pw1-mark", "pw2-restart-flow", "pw3-loop-wrap"):
        assert f"`{unit}`" in entry, unit
    for held in (
        "`task.py wrap`",
        "`wrapped.json`",
        "`wrapped`",
        "Execution restarted after a planned wrap",
        "`0.26.1` -> `0.27.0`",
        "`1.5.0`",
        "Delta note",
    ):
        assert held in entry, f"the 0.27.0 entry lacks {held}"


# --- done_means: the usage pages say it --------------------------------------------------


def test_done_means_the_team_page_names_the_wrapped_state_in_its_state_list():
    flat = pw3_flat(pw3_read(PW3_TEAM_PAGE))
    assert "state one of none, stopped, abandoned or wrapped" in flat, (
        "the page's list of restart's states stops at `abandoned`"
    )


def test_done_means_the_team_page_holds_a_wrapped_run_paragraph_beside_the_abandoned_run():
    flats = [pw3_flat(block) for block in pw3_blocks(pw3_read(PW3_TEAM_PAGE))]
    mine = [n for n, f in enumerate(flats) if PW3_RESTARTED_LINE in f]
    assert len(mine) == 1, f"{len(mine)} paragraphs hold the restarted line"
    para = flats[mine[0]]
    assert para.startswith("\U0001f7e2 "), "a shipped feature carries the green mark"
    assert "\U0001f534" not in para
    for held in ("wrapped run", "task.py wrap", "Restart at {task}?"):
        assert held in para, f"the paragraph lacks {held!r}"
    assert para.endswith("(pw3)"), "each paragraph of the page ends with its unit's tag"
    abandoned = [n for n, f in enumerate(flats) if "Execution was abandoned:" in f]
    later = [
        n
        for n, f in enumerate(flats)
        if f.startswith("\U0001f7e2 A restart's first turn holds at most 50K tokens")
    ]
    assert len(abandoned) == 1 and later, (abandoned, later)
    assert abandoned[0] < mine[0] < later[0], (
        "it stands beside the abandoned run's paragraph"
    )


def test_done_means_the_session_loop_page_says_the_wrap_marks_the_run_in_flight():
    text = pw3_read(PW3_LOOP_PAGE)
    paras = [
        pw3_flat(b)
        for b in pw3_blocks(text)
        if b.startswith("\U0001f7e2 **The wrap.**")
    ]
    assert len(paras) == 1, "one paragraph is the wrap's"
    for held in ("task.py wrap", "in flight", "sentinel"):
        assert held in paras[0], f"the wrap's paragraph lacks {held!r}"
    assert "\U0001f534" not in text
