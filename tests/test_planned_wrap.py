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
INTENT = ("A fixture contract for the planned-wrap suite, with a scope of its own and "
          "enough words to pass the door of the ready profile.")
STARTED = "Task {task}: {operator}, round {round}\n"
R3 = ["2 sketches failed: SC1.1 (a.py:4), SC1.2 (a.py:9)", "1 sketch failed: SC1.2 (a.py:9)",
      "1 sketch failed: SC1.2 (a.py:11)"]
DRAFT = {"test_file": "tests/test_cli.py", "interface": "parse_args(argv) -> Args",
         "tests": [{"name": "t1", "proves": "SC1.1", "intent": "pins parse_args"}],
         "red_proof": {"command": "prove", "summary": "red"}, "questions": []}
DRAFT_BYTES = b"def test_parse_args():\n    assert False\n"
KEPT_AT_GREEN = {"draft": DRAFT, "draft-file": "draft/test_cli.py"}
KEYS = {"state", "task", "operator", "round", "kind", "text", "kept", "progress"}

WRAPPED_LINE = "Run marked for a planned wrap: {contract} unit {unit}, task {task}.\n"
NO_RUN = "Nothing marked: unit {contract}/{unit} has no run.json.\n"
NO_GIT = "Nothing marked: no git repository at {root}.\n"
WRONG_BRANCH = ("Execution did not restart: the run stopped on branch {branch}; "
                "this session is on {current}.\n")
MARK = "wrapped.json"


# --- the scratch repository (the fixture of tests/test_restart.py) -------------------

def _dump(path: Path, doc) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def _unit(uid: str) -> dict:
    return {"unit": "work for " + uid, "id": uid, "confirmed_by": ["po"],
            "done_means": "the work for " + uid + " is done",
            "acceptance_sketch": ["verify the work holds (SC1.1)"]}


def _document(revision: int) -> str:
    def row(text, by="Ann Lee"):
        return f"| 2026-10-07 | {by} | {text} |\n"
    rows = "".join(row(f"r{n}: the text at r{n}") for n in range(1, revision + 1))
    ready = row(f"r{revision + 1}: Ready: contract `{CONTRACT}` validates ready-green, "
                f"derived from r{revision}", by="intake")
    return (f"# {CONTRACT} - A fixture feature\n\n"
            "| Date | Revised By | Changes |\n| :-- | :-- | :-- |\n"
            + rows + ready + "\n## Statement\n\nWords.\n")


def _roster(root: Path) -> None:
    vocab = root / "specs" / "vocabulary"
    vocab.mkdir(parents=True, exist_ok=True)
    (vocab / "intake-seat.yaml").write_text(yaml.safe_dump({
        "term": "intake-seat", "name": "Intake seat",
        "definition": "A human position that answers for a decomposition unit at intake.",
        "kind": "value-set", "values": ["po", "engineer"], "status": "ratified",
        "since": "2026-08-26"}, sort_keys=False), encoding="utf-8")


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, check=True, capture_output=True,
                          encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
    return done.stdout


def commit(root: Path, message: str = "seed") -> None:
    git(root, "add", "-A")
    git(root, "-c", "user.email=t@example.com", "-c", "user.name=t",
        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=no-hooks",
        "commit", "-q", "--allow-empty", "-m", message)


def make_repo(tmp_path: Path, name: str = "repo") -> Path:
    root = tmp_path / name
    root.mkdir()
    (tmp_path / "cwd").mkdir(exist_ok=True)
    (root / ".sdlc").mkdir()
    (root / ".sdlc" / "config.yaml").write_text(
        "kit: fixture\ntest:\n  command: [test.bat]\n", encoding="utf-8")
    _dump(root / "specs" / CONTRACT / "contract.yaml", {
        "id": CONTRACT, "title": "A fixture feature", "intent": INTENT,
        "scope": ["api/", "src/"], "non_goals": ["nothing beyond the scope"],
        "decomposition": [_unit(U), _unit(U2)], "dependencies": [], "entities": [],
        "provenance": {"origin": "human-request"}})
    (root / "docs" / "features").mkdir(parents=True)
    (root / "docs" / "features" / f"{CONTRACT}.md").write_text(_document(5), encoding="utf-8")
    (root / "docs" / "features" / f"{CONTRACT}.design.md").write_text(
        _document(4), encoding="utf-8")
    _roster(root)
    git(root, "init", "-q")
    git(root, "symbolic-ref", "HEAD", f"refs/heads/{BRANCH}")
    commit(root)
    return root


def call(tmp_path: Path, root: Path, *args: str):
    argv = [sys.executable, str(TASK_PY), *args, "--root", str(root)]
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(tmp_path), "PYTHONUTF8": "1"}
    done = subprocess.run(argv, cwd=tmp_path / "cwd", env=env, capture_output=True,
                          encoding="utf-8", errors="replace", timeout=100,
                          creationflags=NO_WINDOW)
    return done.returncode, done.stdout, done.stderr


def start(tmp_path, root, task="green", operator="developer", unit=UNIT):
    return call(tmp_path, root, "start", "--unit", unit, "--task", task, "--operator", operator)


def end(tmp_path, root, task="green", by=None, unit=UNIT):
    extra = ["--by", by] if by else []
    return call(tmp_path, root, "end", "--unit", unit, "--task", task, *extra)


def fail(tmp_path, root, task="green", reason=None, unit=UNIT, operator=None):
    extra = ["--reason", reason] if reason is not None else []
    extra += ["--operator", operator] if operator else []
    return call(tmp_path, root, "fail", "--unit", unit, "--task", task, *extra)


def stop(tmp_path, root, question="Which exit code?", task="green", operator="developer",
         kind="question", unit=UNIT):
    return call(tmp_path, root, "stop", "--unit", unit, "--task", task, "--operator", operator,
                "--kind", kind, "--question", question)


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
    return {p.relative_to(root).as_posix(): None if p.is_dir() else p.read_bytes()
            for p in root.rglob("*")
            if ".git" not in p.relative_to(root).parts
            or (len(p.relative_to(root).parts) > 1
                and p.relative_to(root).parts[1].startswith("sdlc-"))}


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
    assert keep(tmp_path, root, "draft-file", file=scratch_draft(tmp_path), unit=unit) == (0, "", "")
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
        0, STARTED.format(task="green", operator="Developer", round=2), "")


def marked(tmp_path: Path, root: Path, task: str = "green", unit: str = UNIT) -> None:
    """The wrap marks the run: the one line of a marked run, exit 0, the mark on disk."""
    assert wrap(tmp_path, root, unit) == (
        0, WRAPPED_LINE.format(contract=CONTRACT, unit=unit.split("/")[1], task=task), "")
    assert mark_path(root, unit).is_file()


def third_fail(tmp_path: Path, root: Path) -> None:
    assert start(tmp_path, root, "green", "developer")[0] == 0
    assert fail(tmp_path, root, "green", R3[0], operator="dev-verifier") == (0, "", "")
    assert fail(tmp_path, root, "green", R3[1], operator="dev-verifier") == (0, "", "")
    assert fail(tmp_path, root, "green", R3[2], operator="dev-verifier")[0] == 1


# --- the command: what `task.py wrap` writes and prints ------------------------------

def test_pw1_wrap_marks_a_run_in_flight_prints_one_line_and_writes_only_the_mark(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    before = snapshot(root)
    assert not mark_path(root).exists()
    marked(tmp_path, root, "green")
    after = snapshot(root)
    assert set(after) - set(before) == {f".git/sdlc-run/{UNIT}/{MARK}"}
    assert set(before) <= set(after)
    assert {k: v for k, v in after.items() if k in before} == before, "wrap changes no other file"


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
        "draft", "rounds.json", "run.json", MARK]


def set_run_task(root: Path, task: str, unit: str = UNIT) -> None:
    """Write run.json's `task` by hand: start rewrites it to the new task, so the fixture
    must set it apart from the task file to tell the two sources apart."""
    path = run_dir(root, unit) / "run.json"
    doc = load(path)
    assert "task" in doc, sorted(doc)
    doc["task"] = task
    path.write_text(json.dumps(doc), encoding="utf-8")


def test_pw1_the_task_file_wins_over_the_run_records_task_in_the_line_and_the_wrapped_state(
        tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    set_run_task(root, "write-tests")
    assert load(run_dir(root) / "run.json")["task"] == "write-tests"
    assert load(task_file(root))["task"] == "green", "the task file names this unit at green"
    abandoned = state_of(tmp_path, root)
    assert (abandoned["state"], abandoned["task"], abandoned["operator"]) == (
        "abandoned", "green", "developer"), "the task file wins, as today"
    # The line names the task file's task, never run.json's.
    assert wrap(tmp_path, root) == (
        0, WRAPPED_LINE.format(contract=CONTRACT, unit=U, task="green"), "")
    wrapped = state_of(tmp_path, root)
    assert (wrapped["state"], wrapped["task"], wrapped["operator"], wrapped["round"]) == (
        "wrapped", "green", "developer", 2)
    assert wrapped == {**abandoned, "state": "wrapped"}
    # The run record is no source of the wrap's task: it is read, never rewritten.
    assert load(run_dir(root) / "run.json")["task"] == "write-tests"


def test_pw1_the_line_names_the_run_records_task_when_no_task_file_stands(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa")[0] == 0
    assert end(tmp_path, root, "write-tests") == (0, "", "")
    assert not task_file(root).exists()
    marked(tmp_path, root, "write-tests")


def test_pw1_the_line_names_the_run_records_task_when_the_task_file_names_another_unit(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT) == (0, "", "")
    assert start(tmp_path, root, "green", "developer", UNIT2)[0] == 0
    marked(tmp_path, root, "write-tests", UNIT)
    got = state_of(tmp_path, root, UNIT)
    assert (got["state"], got["task"], got["operator"]) == ("wrapped", "write-tests", None)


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


def test_pw1_a_wrap_with_no_run_json_prints_its_line_on_stderr_exits_1_and_writes_nothing(tmp_path):
    root = make_repo(tmp_path)
    before = snapshot(root)
    assert wrap(tmp_path, root) == (1, "", NO_RUN.format(contract=CONTRACT, unit=U))
    assert snapshot(root) == before
    assert not (gitdir(root) / "sdlc-run").exists()


def test_pw1_the_run_of_another_unit_is_no_run_for_the_unit_a_wrap_names(tmp_path):
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    before = snapshot(root)
    assert wrap(tmp_path, root, UNIT) == (1, "", NO_RUN.format(contract=CONTRACT, unit=U))
    assert snapshot(root) == before
    assert not run_dir(root, UNIT).exists()


def test_pw1_a_wrap_with_no_git_repository_prints_its_line_on_stderr_exits_1_and_writes_nothing(
        tmp_path):
    (tmp_path / "cwd").mkdir()
    root = tmp_path / "norepo"
    root.mkdir()
    before = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*"))
    assert wrap(tmp_path, root) == (1, "", NO_GIT.format(root=root))
    assert sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*")) == before
    assert not (root / ".git").exists()


def test_pw1_wrap_with_a_missing_or_bad_unit_is_a_usage_error_and_writes_nothing(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    # The same command with a plain unit is no usage error.
    assert wrap(tmp_path, root)[0] == 0
    held = (run_dir(root) / MARK).read_bytes()
    before = snapshot(root)
    for argv in (["wrap"], ["wrap", "--unit", "c:/u1-work"], ["wrap", "--unit", f"{CONTRACT}/c:"]):
        code, out, err = call(tmp_path, root, *argv)
        assert code == 2 and out == "", (argv, code, out, err)
        assert "usage:" in err, (argv, err)
    assert snapshot(root) == before
    assert (run_dir(root) / MARK).read_bytes() == held


# --- the reader: task.py restart reads the mark --------------------------------------

def test_pw1_a_marked_run_with_no_stop_record_reads_wrapped_with_the_keys_of_abandoned(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    assert state_of(tmp_path, root)["state"] == "abandoned"
    marked(tmp_path, root)
    assert state_of(tmp_path, root) == {
        "state": "wrapped", "task": "green", "operator": "developer", "round": 2,
        "kind": None, "text": None, "kept": KEPT_AT_GREEN, "progress": []}


def test_pw1_a_wrapped_run_reads_as_the_abandoned_run_with_only_the_state_changed(tmp_path):
    root = make_repo(tmp_path)
    for reason in R3[:2]:
        assert fail(tmp_path, root, "green", reason) == (0, "", "")
    assert start(tmp_path, root, "green", "developer")[0] == 0
    assert keep(tmp_path, root, "commit", "3f2a1bc") == (0, "", "")
    abandoned = state_of(tmp_path, root)
    assert abandoned["state"] == "abandoned" and abandoned["progress"], "progress lines stand"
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
        "wrapped", "write-tests", None, 1)


def test_pw1_a_restart_without_go_reads_a_wrapped_run_and_changes_nothing(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    before = snapshot(root)
    assert state_of(tmp_path, root)["state"] == "wrapped"
    assert state_of(tmp_path, root)["state"] == "wrapped"
    assert snapshot(root) == before
    assert mark_path(root).is_file()


@pytest.mark.parametrize("text", ["", "not json", "[]"], ids=["empty", "not-json", "list"])
def test_pw1_a_mark_that_does_not_parse_reads_as_absent_so_the_run_reads_abandoned(tmp_path, text):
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
        tmp_path, kind):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which header declares parse_args?", kind=kind)[0] == 1
    stopped = state_of(tmp_path, root)
    assert stopped == {
        "state": "stopped", "task": "green", "operator": "developer", "round": 1,
        "kind": kind, "text": "Which header declares parse_args?", "kept": KEPT_AT_GREEN,
        "progress": []}
    marked(tmp_path, root, "green")
    assert state_of(tmp_path, root) == stopped


def test_sc3_1_a_stopped_run_with_the_mark_starts_nothing_before_the_answer(tmp_path):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which flag?")[0] == 1
    marked(tmp_path, root, "green")
    before = snapshot(root)
    assert state_of(tmp_path, root)["state"] == "stopped"
    assert snapshot(root) == before, "the read changes nothing: no stop record, no mark removed"
    assert (run_dir(root) / "stop.json").is_file() and mark_path(root).is_file()


@pytest.mark.parametrize("kind", ["question", "error"])
def test_sc3_1_go_on_a_marked_stopped_run_removes_the_stop_record_and_the_mark(tmp_path, kind):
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


def test_sc3_1_after_the_answer_the_restarted_run_reads_abandoned_not_wrapped_or_stopped(tmp_path):
    root = make_repo(tmp_path)
    passes_to_green(tmp_path, root)
    assert stop(tmp_path, root, "Which flag?")[0] == 1
    marked(tmp_path, root, "green")
    assert restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "scratch"))[0] == 0
    assert start(tmp_path, root, "green", "developer")[0] == 0
    got = state_of(tmp_path, root)
    assert (got["state"], got["task"]) == ("abandoned", "green")


# --- SC3.2: a third failed round still waits, then asks if the answer is enough ----

def test_sc3_2_a_third_failed_round_left_by_the_wrap_reads_stopped_of_kind_fail_as_today(tmp_path):
    root = make_repo(tmp_path)
    third_fail(tmp_path, root)
    stopped = state_of(tmp_path, root)
    assert stopped["state"] == "stopped" and stopped["kind"] == "fail"
    assert stopped["round"] == 3 and stopped["text"] == "; ".join(R3)
    marked(tmp_path, root, "green")
    assert state_of(tmp_path, root) == stopped


def test_sc3_2_go_on_a_marked_third_failed_round_removes_both_records_and_gives_the_rounds_as_today(
        tmp_path):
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
        tmp_path, plain_root, "green", "developer")


def test_sc3_2_go_fresh_on_a_marked_third_failed_round_removes_both_records_and_clears_the_rounds(
        tmp_path):
    """R4's call after the user's yes: `restart --go --fresh` on a stop of kind fail."""
    marked_root = make_repo(tmp_path, "marked")
    plain_root = make_repo(tmp_path, "plain")
    for root in (marked_root, plain_root):
        third_fail(tmp_path, root)
    marked(tmp_path, marked_root, "green")
    asked = restart(tmp_path, marked_root)
    assert json.loads(asked[1])["kind"] == "fail" and json.loads(asked[1])["state"] == "stopped"
    for reason in R3:
        assert reason in (run_dir(marked_root) / "rounds.json").read_text(encoding="utf-8")
    assert (run_dir(marked_root) / "stop.json").is_file() and mark_path(marked_root).is_file()
    run_bytes = (run_dir(marked_root) / "run.json").read_bytes()
    plain_go = restart(tmp_path, plain_root, "--go", "--fresh", "--scratch", str(tmp_path / "sp"))
    assert plain_go[0] == 0 and plain_go[2] == ""
    marked_go = restart(tmp_path, marked_root, "--go", "--fresh", "--scratch", str(tmp_path / "sm"))
    assert marked_go == plain_go, "the marked run restarts as the unmarked one does"
    assert marked_go == (0, asked[1], ""), "--go --fresh prints the line the read-only restart printed"
    assert not (run_dir(marked_root) / "stop.json").exists()
    assert not mark_path(marked_root).exists(), "--fresh removes the mark as --go does"
    assert (run_dir(marked_root) / "run.json").read_bytes() == run_bytes
    rounds = (run_dir(marked_root) / "rounds.json").read_text(encoding="utf-8")
    for reason in R3:
        assert reason not in rounds, "the channel's failed rounds are cleared"
    assert load(run_dir(marked_root) / "rounds.json") == load(run_dir(plain_root) / "rounds.json")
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
        "state": "abandoned", "task": "green", "operator": "developer", "round": 2,
        "kind": None, "text": None, "kept": KEPT_AT_GREEN, "progress": []}
    assert not mark_path(root).exists()


def test_sc4_1_the_wrap_of_one_unit_leaves_an_older_run_of_another_unit_abandoned(tmp_path):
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
def test_pw1_every_other_run_reads_and_restarts_as_before_beside_a_wrapped_run(tmp_path, how):
    """done_means, last clause: a run with no mark of its own reads as before, and its
    restart takes only its own records; the mark of another unit stands."""
    root = make_repo(tmp_path)
    assert start(tmp_path, root, "write-tests", "qa", UNIT2)[0] == 0
    assert end(tmp_path, root, "write-tests", unit=UNIT2) == (0, "", "")
    marked(tmp_path, root, "write-tests", UNIT2)
    passes_to_green(tmp_path, root)
    if how == "abandoned":
        expect = {"state": "abandoned", "task": "green", "operator": "developer", "round": 1,
                  "kind": None, "text": None, "kept": KEPT_AT_GREEN, "progress": []}
    else:
        assert stop(tmp_path, root, "Which flag?", kind=how)[0] == 1
        expect = {"state": "stopped", "task": "green", "operator": "developer", "round": 1,
                  "kind": how, "text": "Which flag?", "kept": KEPT_AT_GREEN, "progress": []}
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
    assert mark_path(root, UNIT2).is_file(), "the restart of one unit leaves another unit's mark"
    assert state_of(tmp_path, root, UNIT2)["state"] == "wrapped"


def test_sc4_1_a_run_with_no_run_folder_still_reads_none_after_a_refused_wrap(tmp_path):
    root = make_repo(tmp_path)
    assert wrap(tmp_path, root)[0] == 1
    assert state_of(tmp_path, root) == {
        "state": "none", "task": None, "operator": None, "round": None, "kind": None,
        "text": None, "kept": {}, "progress": []}


# --- SC4.2: the mark is used once ----------------------------------------------------

def test_sc4_2_go_on_a_wrapped_run_prints_its_line_removes_the_mark_and_the_task_file(tmp_path):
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


def test_sc4_2_after_a_restart_the_task_starts_at_its_round_and_the_run_reads_abandoned(tmp_path):
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    assert restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "scratch"))[0] == 0
    assert start(tmp_path, root, "green", "developer") == (
        0, STARTED.format(task="green", operator="Developer", round=2), "")
    assert state_of(tmp_path, root) == {
        "state": "abandoned", "task": "green", "operator": "developer", "round": 2,
        "kind": None, "text": None, "kept": KEPT_AT_GREEN, "progress": []}
    assert not mark_path(root).exists()


def test_sc4_2_a_second_restart_after_the_session_ends_with_no_wrap_reads_abandoned(tmp_path):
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
        tmp_path):
    """The mark is used once: wrap, restart, work on, then the session ends at a later round
    with no wrap. The next restart reads the run `abandoned` at the task and round where the
    session ended, so the flow asks `Restart at {task}?`."""
    root = make_repo(tmp_path)
    at_green_round_2(tmp_path, root)
    marked(tmp_path, root)
    first = restart(tmp_path, root, "--go", "--scratch", str(tmp_path / "s1"))
    assert (first[0], first[2]) == (0, "") and json.loads(first[1])["state"] == "wrapped"
    assert not mark_path(root).exists()
    # The restarted session works on: green fails its second round and starts its third.
    assert start(tmp_path, root, "green", "developer") == (
        0, STARTED.format(task="green", operator="Developer", round=2), "")
    assert fail(tmp_path, root, "green", R3[1]) == (0, "", "")
    assert start(tmp_path, root, "green", "developer") == (
        0, STARTED.format(task="green", operator="Developer", round=3), "")
    # The session ends at green, round 3, with no wrap.
    assert not mark_path(root).exists()
    asked = {"state": "abandoned", "task": "green", "operator": "developer", "round": 3,
             "kind": None, "text": None, "kept": KEPT_AT_GREEN, "progress": []}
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
    code, out, err = restart(tmp_path, root, "--go", *flags, "--scratch", str(tmp_path / "s"))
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


@pytest.mark.parametrize("make", [_wrapped, _marked_stopped, _marked_fail],
                         ids=["wrapped", "marked-stopped", "marked-fail"])
@pytest.mark.parametrize("go", [False, True], ids=["read", "go"])
def test_sc4_3_on_another_branch_the_line_goes_to_stderr_and_the_mark_stands(tmp_path, make, go):
    root = make_repo(tmp_path)
    make(tmp_path, root)
    git(root, "checkout", "-q", "-b", "other")
    before = snapshot(root)
    scratch = tmp_path / "scratch"
    extra = ["--go", "--scratch", str(scratch)] if go else []
    assert restart(tmp_path, root, *extra) == (
        1, "", WRONG_BRANCH.format(branch=BRANCH, current="other"))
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
