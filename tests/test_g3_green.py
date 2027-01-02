"""`green` holds for a current clean run of G3 (g3-implementation, unit
gi3-green-holds; checks SC2.1, SC2.2 and SC2.3).

Each test works on its own copy of one small git repository, made once for each
worker: a contract of three units, `.sdlc/config.yaml` with G3 active and one
short Python program, `tool.py`, that stands for every tool. The program writes
a line to a log outside the repository each time it starts, and its words say
what it does: `say=TEXT` prints, `exit=N` sets the exit code, `append=PATH`
and `write=PATH` change a file while it runs, `mkdir=PATH` makes a folder.

Only the command line is driven. `taskcontract.g3` is never imported.
"""

from __future__ import annotations

import contextlib
import hashlib
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from taskcontract.__main__ import main

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows
ID = "toy-feature"
OTHER_ID = "other-feature"
CONDITIONS = ("G3.1", "G3.2", "G3.3")
RECORD = f".sdlc/g3/{ID}.yaml"
CONFIG = ".sdlc/config.yaml"
PROGRESS = f".sdlc/progress/{ID}.yaml"
STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
KEYS = ["condition", "at", "head", "unit", "result", "base", "statuses"]
KEYS += ["messages", "commands", "files"]
ALL_DONE = "G3.1 done, G3.2 done, G3.3 done"

APP = "VALUE = 1\n"
APP2 = "VALUE = 2\n"
MOD = "def f():\n    return 1\n"
OTHER = "OTHER = 1\n"

TOOL = """\
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
with open(here.parent / "log.jsonl", "a", encoding="utf-8") as log:
    log.write(json.dumps(sys.argv[1:]) + chr(10))
code = 0
for word in sys.argv[1:]:
    key, _, value = word.partition("=")
    if key == "say":
        print(value, flush=True)
    elif key == "exit":
        code = int(value)
    elif key == "append":
        with open(here / value, "ab") as out:
            out.write(b"# written during the run" + bytes([10]))
    elif key == "write":
        (here / value).write_bytes(b"LATE = 1" + bytes([10]))
    elif key == "mkdir":
        (here / value).mkdir(parents=True, exist_ok=True)
sys.exit(code)
"""


def command(*words: str) -> list[str]:
    return [sys.executable, "-S", "tool.py", *(words or ("verify",))]


def entry(verify=None, tool="fmt", version=None, ask=None, **more) -> dict:
    """One condition's declaration: `version` is the pin's, `ask` reads it."""
    pin = {"tool": tool, "files": ["fmt.toml"]}
    if version is not None:
        pin["version"] = version
    declared = {"verify": verify or command(), "pin": pin, **more}
    if ask is not None:
        declared["version"] = ask
    return declared


def block(code=("*.py",), **entries) -> dict:
    """A `g3` block whose three conditions share one command, but for those
    given as `one`, `two` and `three`; `code` None leaves the key out."""
    declared = {} if code is None else {"code": list(code)}
    for condition, name in zip(CONDITIONS, ("one", "two", "three"), strict=True):
        declared[condition] = entries.get(name, entry())
    return declared


def asking() -> dict:
    """A clean block whose first condition asks its tool for a version."""
    ask = command("ask", "say=fmt 1.0")
    return block(one=entry(version="1.0", ask=ask))


USUAL = object()
NULL = object()  # the `g3` key with no value


def config_text(gates=("G3",), g3=USUAL, **extra) -> str:
    """`gates` or `g3` None leaves its key out."""
    document = {"kit": "fixture"}
    if gates is not None:
        document["active_gates"] = list(gates)
    document.update(extra)
    if g3 is NULL:
        document["g3"] = None
    elif g3 is not None:
        document["g3"] = block() if g3 is USUAL else g3
    return yaml.safe_dump(document, sort_keys=False)


def sha(text: str) -> str:
    """The record's hash: SHA-256 of the file with CRLF read as LF."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def contract_text(contract_id: str, origin="human-request") -> str:
    units = [
        {
            "unit": label,
            "id": uid,
            "confirmed_by": ["po"],
            "done_means": f"the work of {uid} is done",
            "acceptance_sketch": [f"verify the thing of {uid} ({check})"],
        }
        for label, uid, check in (
            ("first-label", "u1", "SC1.1"),
            ("tenth-label", "u10", "SC1.2"),
            ("second-label", "u2", "SC2.1"),
        )
    ]
    return yaml.safe_dump(
        {
            "id": contract_id,
            "title": "A fixture feature",
            "intent": "A contract with a scope of its own and enough words to pass.",
            "scope": ["pkg/"],
            "non_goals": ["nothing beyond the scope"],
            "decomposition": units,
            "dependencies": [],
            "entities": [],
            "provenance": {"origin": origin, "ref": f"docs/features/{contract_id}.md"},
        },
        sort_keys=False,
    )


def write(root: Path, rel: str, text) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))


def run_git(root: Path, *args: str, env=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=root,
        env=env,
        capture_output=True,
        timeout=60,
        creationflags=NO_WINDOW,
    )


def git_ok(root: Path, *args: str, env=None) -> str:
    done = run_git(root, *args, env=env)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.decode("utf-8").strip()


@pytest.fixture(scope="session")
def template(tmp_path_factory) -> Path:
    home = tmp_path_factory.mktemp("g3-green")
    root = home / "repo"
    root.mkdir()
    (home / "gitconfig").write_bytes(b"")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = str(home / "gitconfig")
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    write(root, "tool.py", TOOL)
    write(root, "app.py", APP)
    write(root, "pkg/mod.py", MOD)
    write(root, "pkg/other.py", OTHER)
    write(root, "docs/page.md", "a page\n")
    write(root, ".gitignore", "ignored*\n__pycache__/\n")
    write(root, CONFIG, config_text())
    write(root, f"specs/{ID}/contract.yaml", contract_text(ID))
    git_ok(root, "init", "-q", "--template=", env=env)  # fewer files to copy
    with open(root / ".git" / "config", "a", encoding="utf-8") as settings:
        settings.write(
            "[user]\n\tname = t\n\temail = t@example.com\n"
            "[core]\n\tautocrlf = false\n"
            "[commit]\n\tgpgsign = false\n"
            "[gc]\n\tauto = 0\n"
            "[maintenance]\n\tauto = false\n"
        )
    git_ok(root, "add", "-A", env=env)
    git_ok(root, "commit", "-q", "--no-verify", "-m", "base", env=env)
    return root


class Repo:
    def __init__(self, root: Path, tmp: Path, monkeypatch, capture):
        self.root = root
        self.tmp = tmp
        self.monkeypatch = monkeypatch
        self.capture = capture
        self.log = tmp / "log.jsonl"
        self.elsewhere = tmp / "elsewhere"
        self.elsewhere.mkdir()

    # --- files and git

    def write(self, rel: str, text) -> None:
        write(self.root, rel, text)

    def read(self, rel: str) -> str:
        return (self.root / rel).read_bytes().decode("utf-8")

    def config(self, *args, **kwargs) -> None:
        self.write(CONFIG, config_text(*args, **kwargs))

    def git(self, *args: str) -> str:
        return git_ok(self.root, *args)

    def head(self) -> str:
        return self.git("rev-parse", "--short", "HEAD")

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--no-verify", "-m", "more")
        return self.head()

    def snapshot(self) -> dict:
        """Every file and folder of the repository but git's own."""
        return {
            p.relative_to(self.root).as_posix(): None if p.is_dir() else p.read_bytes()
            for p in self.root.rglob("*")
            if p.relative_to(self.root).parts[0] != ".git"
        }

    def records(self) -> list[dict]:
        assert (self.root / RECORD).is_file(), f"{RECORD} is not there"
        return yaml.safe_load(self.read(RECORD))["records"]

    def put_records(self, *records: dict) -> None:
        self.write(RECORD, yaml.safe_dump({"records": list(records)}, sort_keys=False))

    def seed(self, *steps: tuple) -> None:
        """A progress file by hand: (item under the contract, state, head); a
        head of None leaves the key out."""
        records = []
        for item, state, head in steps:
            record = {"item": f"{ID}/{item}", "state": state}
            record["at"] = "2026-12-27T09:00:00Z"
            if head is not None:
                record["head"] = head
            records.append(record)
        self.write(".sdlc/progress/.gitignore", "*\n")
        self.write(PROGRESS, yaml.safe_dump({"records": records}, sort_keys=False))

    def starts(self) -> list[list[str]]:
        """The words of each start of the tool, in order."""
        if not self.log.exists():
            return []
        return [json.loads(x) for x in self.log.read_text("utf-8").splitlines()]

    # --- the command line

    def call(self, cwd: Path, *argv) -> tuple[int, list[str], list[str]]:
        self.monkeypatch.chdir(cwd)
        self.capture.readouterr()
        try:
            code = main([str(a) for a in argv])
        except SystemExit as stop:  # argparse refused the words
            code = stop.code
        out, err = self.capture.readouterr()
        return (
            code,
            out.decode("utf-8", "replace").splitlines(),
            err.decode("utf-8", "replace").splitlines(),
        )

    def check(self, *options):
        return self.call(self.root, "g3-check", *options)

    def check_unit(self, unit="u1", *options):
        return self.check("--unit", f"{ID}/{unit}", *options)

    def run_unit(self, unit="u1", code=0) -> list[str]:
        """`g3-check --unit --record` that ends with `code`: its stdout."""
        got, out, err = self.check_unit(unit, "--record")
        assert (got, err) == (code, []), (got, out, err)
        assert out[-1] == f"recorded: {RECORD}", out
        return out

    def mark(self, action: str, item: str, *options):
        argv = ("progress", action, f"{ID}/{item}", "--root", self.root, *options)
        return self.call(self.elsewhere, *argv)

    def start(self, unit="u1") -> None:
        task = f"{unit}/write-tests"
        assert self.mark("start", task) == (0, [f"{ID}/{task}: doing"], [])

    def passes(self, action: str, item: str, *options) -> None:
        code, out, err = self.mark(action, item, *options)
        state = {"start": "doing", "done": "done", "block": "blocked"}[action]
        assert (code, err) == (0, []), (action, item, code, out, err)
        assert out[0].startswith(f"{ID}/{item}: {state}"), out

    def green(self, unit="u1") -> None:
        task = f"{unit}/green"
        assert self.mark("done", task) == (0, [f"{ID}/{task}: done"], [])

    def held(self, line: str, unit="u1", why="") -> None:
        """A done of the unit's `green` is refused with `line`, nothing written."""
        before = self.snapshot()
        got = self.mark("done", f"{unit}/green")
        assert got == (2, [], [line]), (why, got)
        assert self.snapshot() == before, ("a refused done wrote something", why)

    def held_unread(self, unit="u1") -> str:
        """Refused because the change cannot be read: the reason."""
        before = self.snapshot()
        code, out, err = self.mark("done", f"{unit}/green")
        start = f"{unit} cannot finish green: its change cannot be read: "
        assert (code, out, len(err)) == (2, [], 1), (code, out, err)
        assert err[0].startswith(start), err
        assert self.snapshot() == before, "a refused done wrote something"
        return err[0][len(start) :]

    def refused(self, line: str, *options) -> None:
        """`g3-check` is refused with `line`: no command starts, nothing written."""
        before, starts = self.snapshot(), self.starts()
        got = self.check(*options)
        assert got == (2, [], [line]), (options, got)
        assert self.starts() == starts, "a declared command started"
        assert self.snapshot() == before, "a refused call wrote something"

    def tags(self) -> dict[str, str]:
        """The status that the tree prints for each item."""
        code, out, _ = self.call(self.elsewhere, "tree", "--root", self.root)
        assert code == 0, out
        rows = (re.match(r" *(\S+)(?: .*?)? \[([^\]]*)\]", line) for line in out)
        return {row[1]: row[2] for row in rows if row}


@pytest.fixture
def repo(template, tmp_path, monkeypatch, capsysbinary) -> Repo:
    for name in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(name)
    (tmp_path / "gitconfig").write_bytes(b"")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    root = tmp_path / "repo"
    shutil.copytree(template, root)
    return Repo(root, tmp_path, monkeypatch, capsysbinary)


def no_run(unit="u1") -> str:
    return (
        f"{unit} cannot finish green: it has no clean run; "
        "run g3-check and fix what it shows"
    )


def changed(file: str, unit="u1") -> str:
    return (
        f"{unit} cannot finish green: {file} changed after its clean run; "
        "run g3-check again"
    )


def unread(reason: str, unit="u1") -> str:
    return f"{ID}/{unit}: its change cannot be read: {reason}"


def system_reason(repo: Repo) -> str:
    """The system's words for why git cannot start."""
    try:
        run_git(repo.root, "--version")
    except OSError as error:
        assert error.strerror
        return error.strerror
    raise AssertionError("git started")


def no_git_on_path(repo: Repo) -> None:
    empty = repo.tmp / "empty-path"
    empty.mkdir(exist_ok=True)
    repo.monkeypatch.setenv("PATH", str(empty))


# === SC2.1: green waits for a clean run ==============================================


def test_sc2_1_green_is_refused_with_no_clean_run_and_recorded_after_one(repo):
    repo.start()
    repo.write("app.py", APP2)

    repo.held(no_run())
    repo.run_unit()
    repo.green()
    assert repo.tags()[f"{ID}/u1/green"] == "done"
    repo.green()  # a second done is judged like the first one


def test_sc2_1_only_the_done_of_a_green_task_is_held(repo):
    repo.held(no_run())

    repo.passes("start", "u1/green")
    repo.passes("block", "u1/green", "--reason", "waits")
    for task in ("write-tests", "prove-red", "commit", "two-key"):
        repo.passes("start", f"u1/{task}")
        repo.passes("done", f"u1/{task}")
    for task in ("approve-tests", "approve-commit"):
        repo.passes("done", f"u1/{task}", "--by", "po")
    repo.held(no_run())
    repo.passes("done", "u1")
    assert repo.call(repo.elsewhere, "progress", "done", ID, "--root", repo.root) == (
        0,
        [f"{ID}: done"],
        [],
    )


def test_sc2_1_a_clean_run_of_another_unit_or_contract_is_not_this_units(repo):
    repo.run_unit("u10")  # an id that starts with this unit's id

    repo.held(no_run("u1"), "u1")
    repo.held(no_run("u2"), "u2")
    repo.green("u10")

    (repo.root / RECORD).rename(repo.root / f".sdlc/g3/{OTHER_ID}.yaml")
    repo.held(no_run("u10"), "u10")


def test_sc2_1_the_units_last_record_of_g3_is_the_one_that_counts(repo):
    repo.run_unit()
    clean = repo.records()[-1]
    failed = {**clean, "result": "failed"}
    other_unit = {**failed, "unit": "u10"}
    other_condition = {**failed, "condition": "G2.5"}

    repo.put_records(clean, failed)
    repo.held(no_run())
    repo.put_records(failed, {**clean, "condition": "G2.5"})
    repo.held(no_run())
    repo.put_records(failed, {**clean, "unit": "u10"})
    repo.held(no_run())
    repo.put_records(failed, clean)
    repo.green()
    repo.put_records(clean, other_unit, other_condition)
    repo.green()
    stale = {**clean, "files": {"app.py": "0" * 64}}
    repo.put_records(clean, stale)  # an older record that fits does not count
    repo.held(changed("app.py"))
    repo.put_records(stale, clean)
    repo.green()


def test_sc2_1_a_record_that_proves_no_clean_run_gives_message_6(repo):
    """The unit changed no code, so a build that reads a fault as no change, or a
    name such as HEAD as the base, would let each of these end `green`."""
    repo.run_unit()
    good = repo.records()[-1]
    head = repo.head()
    assert good["files"] == {}
    repo.green()

    def without(key: str) -> dict:
        return {k: v for k, v in good.items() if k != key}

    records = {
        f"no {key}": without(key)
        for key in ("condition", "unit", "result", "base", "files")
    }
    for base in (
        "no commit",
        "HEAD",
        f"{head}~0",
        "--output=pwned",
        "ABCDEF12",
        "abc",
        "a" * 65,
        "main",
        f"{head}\n",
        "",
        None,
    ):
        records[f"base {base!r}"] = {**good, "base": base}
    for key in ("condition", "unit", "result"):
        for value in (None, ""):
            records[f"{key} {value!r}"] = {**good, key: value}
    zero = "0" * 64
    for files in (
        None,
        [],
        "app.py",
        {"app.py": 5},
        {5: None},
        # A text that is no hash, on a file that stands (ruling 19).
        {"app.py": "abc"},
        {"app.py": ""},
        {"app.py": "A" * 64},
        {"app.py": "g" * 64},
        {"app.py": zero[1:]},
        {"app.py": zero + "0"},
        {"app.py": zero + "\n"},
        # The first entry is sound and the second is not.
        {"app.py": None, "pkg/mod.py": "abc"},
        {"app.py": zero, "pkg/mod.py": 5},
        {"app.py": None, 5: None},
    ):
        records[f"files {files!r}"] = {**good, "files": files}
    for condition in ("G3.1", "g3"):
        records[f"condition {condition!r}"] = {**good, "condition": condition}
    for result in ("passed", "Clean", True):
        records[f"result {result!r}"] = {**good, "result": result}
    for unit in ("first-label", f"{ID}/u1"):
        records[f"unit {unit!r}"] = {**good, "unit": unit}

    for why, record in records.items():
        repo.put_records(record)
        repo.held(no_run(), why=why)

    for content in (
        b"records: [unclosed\n",
        b"- a\n",
        b"records: none\n",
        b"records: []\n",
        b"records:\n",
        b"records: [null]\n",
        b"records: [5]\n",
        b"other: 1\n",
        b"null\n",
        b"",
        b"\xff\xfe\x00 not utf-8",
    ):
        repo.write(RECORD, content)
        repo.held(no_run(), why=content)

    (repo.root / RECORD).unlink()
    repo.held(no_run(), why="no record file")
    (repo.root / RECORD).mkdir()
    repo.held(no_run(), why="a folder where the file belongs")

    assert list(repo.tmp.rglob("pwned*")) == []
    (repo.root / RECORD).rmdir()
    repo.put_records(good)
    repo.green()


def test_sc2_1_with_no_clean_run_an_unreadable_change_still_gives_message_6(repo):
    """The record is looked for first, and the change is read after it."""
    repo.run_unit()
    good = repo.records()[-1]
    no_git_on_path(repo)
    repo.held_unread()  # with a clean record the change is read, and cannot be

    for why, records in {
        "the last record failed": [good, {**good, "result": "failed"}],
        "a base that is no commit id": [{**good, "base": "no commit"}],
        "a value that is no hash": [{**good, "files": {"app.py": "abc"}}],
        "another unit's record": [{**good, "unit": "u10"}],
    }.items():
        repo.put_records(*records)
        repo.held(no_run(), why=why)
    for content in (b"records: [unclosed\n", b"records: []\n", b""):
        repo.write(RECORD, content)
        repo.held(no_run(), why=content)
    (repo.root / RECORD).unlink()
    repo.held(no_run(), why="no record file")
    repo.seed(("u1/write-tests", "doing", "no commit"))
    repo.held(no_run(), why="no record file, and progress holds no usable base")


@pytest.mark.parametrize(
    "g3, statuses",
    [
        ({"code": ["*.py"]}, ["to do"] * 3),
        (
            {"G3.1": entry(), "G3.2": {"none": "no analyzer"}},
            ["done", "done", "to do"],
        ),
        ({"G3.1": {}, "G3.2": entry(), "G3.3": entry()}, ["to do", "done", "done"]),
        (None, ["to do"] * 3),
    ],
    ids=["no-command-at-all", "one-condition-to-do", "an-empty-entry", "no-block"],
)
def test_sc2_1_a_run_with_a_condition_to_do_is_no_clean_run(repo, g3, statuses):
    repo.config(g3=g3)

    repo.run_unit(code=1)

    record = repo.records()[-1]
    assert record["result"] == "failed"
    assert record["statuses"] == dict(zip(CONDITIONS, statuses, strict=True))
    repo.held(no_run())


def test_sc2_1_a_failed_run_after_a_clean_one_voids_it(repo):
    repo.run_unit()
    repo.green()

    repo.config(g3=block(two=entry(command("lint", "exit=1"))))
    repo.run_unit(code=1)
    repo.held(no_run())

    repo.config()
    repo.run_unit()
    repo.green()


# === SC2.2: a change after the clean run voids it ====================================


def added(repo: Repo, how: str) -> str:
    new = "pkg/fresh/new.py"  # in a folder that git does not track yet
    repo.write(new, "NEW = 1\n")
    if how == "staged":
        repo.git("add", new)
    if how == "committed":
        repo.commit()
    return new


def edited(repo: Repo, how: str) -> str:
    repo.write("pkg/mod.py", MOD + "# more\n")
    if how == "staged":
        repo.git("add", "pkg/mod.py")
    if how == "committed":
        repo.commit()
    return "pkg/mod.py"


def deleted(repo: Repo, how: str) -> str:
    if how == "unstaged":
        (repo.root / "pkg/mod.py").unlink()
    else:
        repo.git("rm", "-q", "pkg/mod.py")
    if how == "committed":
        repo.commit()
    return "pkg/mod.py"


def renamed(repo: Repo, how: str) -> str:
    repo.git("mv", "pkg/mod.py", "pkg/renamed.py")
    if how == "committed":
        repo.commit()
    return "pkg/mod.py"  # it stands before pkg/renamed.py


def rewritten(repo: Repo, how: str) -> str:
    """app.py, which the clean run holds as changed."""
    if how == "again":
        repo.write("app.py", "VALUE = 3\n")
    elif how == "put-back":
        repo.write("app.py", APP)
    elif how == "lone-cr":
        repo.write("app.py", "VALUE = 2\r")
    else:
        (repo.root / "app.py").unlink()
    return "app.py"


@pytest.mark.parametrize(
    "change, how",
    [
        (added, "untracked"),
        (added, "staged"),
        (added, "committed"),
        (edited, "unstaged"),
        (edited, "staged"),
        (edited, "committed"),
        (deleted, "unstaged"),
        (deleted, "staged"),
        (deleted, "committed"),
        (renamed, "staged"),
        (renamed, "committed"),
        (rewritten, "again"),
        (rewritten, "put-back"),
        (rewritten, "deleted"),
        (rewritten, "lone-cr"),
    ],
    ids=lambda v: getattr(v, "__name__", v),
)
def test_sc2_2_a_code_file_changed_after_the_clean_run_is_refused_by_name(
    repo, change, how
):
    repo.start()
    repo.write("app.py", APP2)
    repo.run_unit()

    file = change(repo, how)

    repo.held(changed(file))
    repo.run_unit()
    repo.green()


@pytest.mark.parametrize(
    "files, first",
    [
        (["app.py", "Zed.py", "pkg/mod.py"], "Zed.py"),
        (["pkg/mod.py", "pkg-x.py"], "pkg-x.py"),
        (["zz.py", "pkg/mod.py"], "pkg/mod.py"),
    ],
    ids=["upper-case-first", "a-dash-before-a-slash", "an-added-and-a-changed"],
)
def test_sc2_2_message_7_names_the_first_path_in_plain_text_order(repo, files, first):
    repo.run_unit()

    for file in files:
        repo.write(file, "CHANGED = 1\n")

    repo.held(changed(first))


@pytest.mark.parametrize(
    "new, first",
    [("zz.py", "app.py"), ("Zed.py", "Zed.py")],
    ids=["the-put-back-one-first", "the-added-one-first"],
)
def test_sc2_2_a_put_back_file_takes_its_place_in_the_text_order(repo, new, first):
    repo.write("app.py", APP2)
    repo.run_unit()

    repo.write("app.py", APP)  # no longer in the change
    repo.write(new, "NEW = 1\n")

    repo.held(changed(first))


def put(repo: Repo, file: str, text) -> None:
    """Write the file, or delete it where `text` is None."""
    if text is None:
        (repo.root / file).unlink()
    else:
        repo.write(file, text)


@pytest.mark.parametrize(
    "file, at_run, later",
    [
        ("pkg/mod.py", None, MOD),
        ("pkg/mod.py", None, "BACK = 1\n"),
        ("pkg/new.py", "NEW = 1\n", None),
    ],
    ids=["deleted-then-restored", "deleted-then-recreated", "added-then-removed"],
)
def test_sc2_2_a_file_new_or_gone_at_the_run_is_named_when_that_changes(
    repo, file, at_run, later
):
    put(repo, file, at_run)
    repo.run_unit()
    repo.green()

    put(repo, file, later)

    repo.held(changed(file))


@pytest.mark.parametrize(
    "app, other",
    [("VALUE = 3\n", None), (None, "OTHER = 3\n")],
    ids=["a-changed-before-a-deleted", "a-deleted-before-a-changed"],
)
def test_sc2_2_a_deleted_file_and_a_changed_one_are_named_in_text_order(
    repo, app, other
):
    repo.write("app.py", APP2)
    repo.write("pkg/other.py", "OTHER = 2\n")
    repo.run_unit()

    put(repo, "app.py", app)
    put(repo, "pkg/other.py", other)

    repo.held(changed("app.py"))


def test_sc2_2_a_crlf_checkout_that_git_does_not_report_is_no_change(repo):
    """Git says whether a file differs from the base (ruling 20): under
    core.autocrlf, a checkout with CRLF line ends differs in no file."""
    repo.git("config", "core.autocrlf", "true")
    (repo.root / "pkg/mod.py").unlink()
    repo.git("checkout", "--", "pkg/mod.py")
    assert (repo.root / "pkg/mod.py").read_bytes() == MOD.replace("\n", "\r\n").encode()
    repo.write("app.py", APP2)

    repo.run_unit()

    assert repo.records()[-1]["files"] == {"app.py": sha(APP2)}
    repo.green()


def test_sc2_2_a_crlf_rewrite_of_a_file_outside_the_change_is_named(repo):
    """Git says whether a file differs from the base (ruling 20)."""
    repo.write("app.py", APP2)
    repo.run_unit()
    repo.green()

    repo.write("pkg/mod.py", MOD.replace("\n", "\r\n"))  # committed with LF

    repo.held(changed("pkg/mod.py"))
    repo.run_unit()
    assert repo.records()[-1]["files"]["pkg/mod.py"] == sha(MOD)
    repo.green()


def test_sc2_2_the_same_files_committed_after_the_run_still_pass(repo):
    repo.start()
    repo.write("app.py", APP2)
    repo.write("pkg/new.py", "NEW = 1\n")
    (repo.root / "pkg/mod.py").unlink()
    repo.run_unit()

    repo.git("add", "-A")
    repo.green()
    repo.commit()
    repo.green()


def test_sc2_2_a_change_to_what_is_no_code_leaves_the_record_current(repo):
    repo.start()
    repo.write("app.py", APP2)
    repo.run_unit()

    repo.write("docs/page.md", "another page\n")
    repo.write("plan.md", "a plan\n")
    repo.write(f".sdlc/g2/{ID}.yaml", "records: []\n")
    repo.write("ignored_new.py", "IGNORED = 1\n")
    os.utime(repo.root / "app.py", (1_000_000_000, 1_000_000_000))
    os.utime(repo.root / "pkg/mod.py", (1_000_000_000, 1_000_000_000))
    repo.run_unit("u2")  # the record file grows
    repo.commit()

    repo.green()
    repo.write("pkg/mod.py", MOD + "# more\n")
    repo.held(changed("pkg/mod.py"))


@pytest.mark.parametrize("first", ["\n", "\r\n"], ids=["lf-run", "crlf-run"])
def test_sc2_2_crlf_in_a_file_reads_as_lf(repo, first):
    second = "\r\n" if first == "\n" else "\n"
    text = "VALUE = 2\nMORE = 3\n"
    repo.write("app.py", text.replace("\n", first))
    repo.run_unit()
    assert repo.records()[-1]["files"] == {"app.py": sha(text)}

    repo.write("app.py", text.replace("\n", second))

    repo.green()


def test_sc2_2_a_unit_that_changed_no_code_has_no_files_and_passes(repo):
    repo.write("docs/page.md", "another page\n")

    repo.run_unit()

    assert repo.records()[-1]["files"] == {}
    repo.green()
    repo.write("pkg/new.py", "NEW = 1\n")
    repo.held(changed("pkg/new.py"))


def test_sc2_2_a_later_units_change_leaves_a_done_unit_done(repo):
    repo.start()
    repo.write("app.py", APP2)
    repo.run_unit()
    repo.green()
    repo.passes("done", "u1")
    repo.commit()

    repo.start("u2")
    repo.write("app.py", "VALUE = 3\n")

    tags = repo.tags()
    assert (tags[f"{ID}/u1"], tags[f"{ID}/u1/green"]) == ("done", "done")
    repo.held(changed("app.py"))  # a second done is judged like the first one
    (repo.root / RECORD).unlink()
    repo.held(no_run())
    tags = repo.tags()
    assert (tags[f"{ID}/u1"], tags[f"{ID}/u1/green"]) == ("done", "done")


def test_sc2_2_a_unit_done_before_g3_went_active_stays_done(repo):
    repo.config(gates=())
    repo.green()
    repo.passes("done", "u1")
    repo.write("app.py", APP2)
    before = repo.tags()
    assert (before[f"{ID}/u1"], before[f"{ID}/u1/green"]) == ("done", "done")

    repo.config()

    tags = repo.tags()
    assert (tags[f"{ID}/u1"], tags[f"{ID}/u1/green"]) == ("done", "done")
    repo.held(no_run())
    tags = repo.tags()
    assert (tags[f"{ID}/u1"], tags[f"{ID}/u1/green"]) == ("done", "done")


# === SC2.3: today's refusals stand, and `green` ends as today ========================

DESIGN_ITEMS = [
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
RED_FILE = "tests/test_greet.py"
RED_TEXT = "def test_one():\n    assert False\n"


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
        f"# {ID} - A fixture feature\n\n| Date | Revised By | Changes |\n"
        "| :-- | :-- | :-- |\n" + rows + ready + "\n## Statement\n\nWords.\n"
    )


def review(condition: str, seat: str, names: list[str]) -> dict:
    return {
        "condition": condition,
        "at": "2026-12-25T09:00:00Z",
        "head": "3f2a1b0",
        "by": "Ann Lee",
        "seat": seat,
        "requirements": "r5",
        "design": "r4",
        "items": [
            {"n": n, "name": name, "checked": True} for n, name in enumerate(names, 1)
        ],
    }


def g2_records(*, design=True, red=True, text=RED_TEXT) -> str:
    records = [review("G2.3", "engineer", DESIGN_ITEMS)] if design else []
    if red:
        records.append(
            {
                "condition": "G2.5",
                "at": "2026-12-25T10:00:00Z",
                "head": "3f2a1b0",
                "unit": "u1",
                "base": "3f2a1b0",
                "file": RED_FILE,
                "sha256": sha(text),
                "tests": [{"name": "test_one", "checks": [], "result": "red"}],
                "receipts": [],
            }
        )
    return yaml.safe_dump({"records": records}, sort_keys=False)


def every_gate(repo: Repo, g3=USUAL, g1_exempt=("x",)) -> None:
    repo.config(
        gates=("G0", "G1", "G2", "G3"),
        g3=g3,
        g1={"schemas": [], "exempt": g1_exempt},
        g2={"exempt": ["another-feature"]},
        test={"command": ["t"], "file": ["t", "{file}"]},
    )


def passes_g1_and_g2(repo: Repo) -> None:
    every_gate(repo, g1_exempt=["x"])
    repo.write(
        "specs/vocabulary/intake-seat.yaml",
        yaml.safe_dump(
            {
                "term": "intake-seat",
                "name": "Intake seat",
                "definition": "A human position that answers for a unit at intake.",
                "kind": "value-set",
                "values": ["po", "engineer"],
                "status": "ratified",
                "since": "2026-08-26",
            },
            sort_keys=False,
        ),
    )
    repo.write("specs/components.yaml", "version: 1\ncomponents: []\n")
    repo.write(
        "specs/boundaries.yaml",
        "version: 1\ntrust_boundaries: []\npublic_contracts: []\n",
    )
    repo.write(f"docs/features/{ID}.md", document(5))
    repo.write(f"docs/features/{ID}.design.md", document(4))
    repo.write(RED_FILE, RED_TEXT)
    repo.write(f".sdlc/g2/{ID}.yaml", g2_records())
    repo.write(
        f".sdlc/g1/{ID}.yaml",
        yaml.safe_dump({"records": [review("G1.3", "po", G1_ITEMS)]}, sort_keys=False),
    )


UNREADABLE = re.compile(
    re.escape(f"taskcontract progress: unreadable progress: {PROGRESS} (") + r".+\)"
)


@pytest.mark.parametrize(
    "fault",
    [
        "unknown-id",
        "wrong-kind",
        "g1-block",
        "g1",
        "g2.3",
        "no-red-record",
        "changed-red-file",
        "by-on-a-task",
        "unreadable-progress",
    ],
)
def test_sc2_3_each_refusal_of_today_stands_first_in_the_same_words(repo, fault):
    passes_g1_and_g2(repo)
    repo.run_unit()
    clean = (repo.root / RECORD).read_bytes()
    repo.write("app.py", APP2)  # the clean record is stale
    item, options, line = "u1/green", (), None
    g1_record = repo.read(f".sdlc/g1/{ID}.yaml")
    if fault == "unknown-id":
        item = "u1/review"
        line = f"no node '{ID}/{item}' - print the tree to list every node id"
    elif fault == "wrong-kind":
        item = "u1/SC1.1"
        line = (
            f"taskcontract progress: '{ID}/{item}' is a check, not a task, unit or "
            "contract - done takes a task, unit or contract id"
        )
    elif fault == "g1-block":
        every_gate(repo, g1_exempt="no-list")
        line = (
            "u1 cannot start: .sdlc/config.yaml cannot be read: "
            "g1.exempt is no list of text"
        )
    elif fault == "g1":
        (repo.root / f".sdlc/g1/{ID}.yaml").unlink()
        line = f"u1 cannot start: G1 has not passed for {ID}"
    elif fault == "g2.3":
        repo.write(f".sdlc/g2/{ID}.yaml", g2_records(design=False))
        line = f"u1 cannot start: G2.3 has not passed for {ID}"
    elif fault == "no-red-record":
        repo.write(f".sdlc/g2/{ID}.yaml", g2_records(red=False))
        line = "u1 cannot start green: it has no red record; prove its tests red first"
    elif fault == "changed-red-file":
        repo.write(f".sdlc/g2/{ID}.yaml", g2_records(text="something else\n"))
        line = (
            f"u1 cannot start green: {RED_FILE} changed after its red record; "
            "prove its tests red again"
        )
    elif fault == "by-on-a-task":
        options = ("--by", "po")
        line = (
            f"taskcontract progress: '{ID}/u1/green' is not an approval - "
            "only approve-tests and approve-commit take --by"
        )
    else:
        repo.write(PROGRESS, "records: [unclosed\n")

    # Neither message 7 nor, with no record, message 6 comes before it.
    for why in ("a stale clean record", "no record"):
        before = repo.snapshot()
        code, out, err = repo.mark("done", item, *options)

        assert (code, out, len(err)) == (2, [], 1), (why, code, out, err)
        assert err[0] == line if line else UNREADABLE.fullmatch(err[0]), (why, err)
        assert repo.snapshot() == before, why
        (repo.root / RECORD).unlink(missing_ok=True)

    every_gate(repo)
    repo.write(f".sdlc/g1/{ID}.yaml", g1_record)
    repo.write(f".sdlc/g2/{ID}.yaml", g2_records())
    (repo.root / PROGRESS).unlink(missing_ok=True)
    repo.held(no_run())
    repo.write(RECORD, clean)
    repo.held(changed("app.py"))


@pytest.mark.parametrize(
    "text, fault",
    [
        ("", "it is no mapping"),
        ("null\n", "it is no mapping"),
        ("a: [1\n", "it is not valid YAML: "),
        ("active_gates:\n", "active_gates is no list of text"),
        ("active_gates: G3\n", "active_gates is no list of text"),
    ],
    ids=["empty", "null", "not-yaml", "active-gates-null", "active-gates-text"],
)
def test_sc2_3_a_config_file_that_cannot_be_read_gives_todays_line_first(
    repo, text, fault
):
    repo.write(CONFIG, text)
    before = repo.snapshot()
    start = "u1 cannot start: .sdlc/config.yaml cannot be read: "

    code, out, err = repo.mark("done", "u1/green")

    assert (code, out, len(err)) == (2, [], 1), (code, out, err)
    assert err[0].startswith(start + fault), err
    assert repo.snapshot() == before
    named = err[0].removeprefix(start)
    line = f"g3-check: .sdlc/config.yaml cannot be read: {named}"
    repo.refused(line, "--unit", f"{ID}/u1")
    repo.config()
    repo.held(no_run())


G3_FAULTS = [  # each with the fault it names
    ("g3 is no mapping", 5),
    # A key with no value is a fault, and not a key that is absent.
    ("g3 is no mapping", NULL),
    ("g3.exempt is no list of text", {"exempt": None}),
    ("g3.code is no list of text", {"code": None}),
    ("g3.G3.1 is no mapping", {"G3.1": None}),
    ("g3.G3.1 declares none beside other keys", {"G3.1": {"none": "r", "x": 1}}),
    ("g3.G3.1.fix is no command", {"G3.1": entry(fix="x {file}")}),
    ("g3.G3.1.version is no command", {"G3.1": entry(ask="x")}),
    ("g3.G3.1.pin.version is no text", {"G3.1": entry(version=1.1)}),
    ("g3.G3.1.left_out is no list of paths", {"G3.1": entry(left_out="tests/")}),
    # An exempt value that is no list of text exempts nothing, though it names us.
    ("g3.exempt is no list of text", {"exempt": ID}),
    ("g3.exempt is no list of text", {"exempt": {ID: "r"}}),
    ("g3.exempt is no list of text", {"exempt": [ID, 1]}),
    ("g3.code is no list of text", {"code": "*.py"}),
    ("g3.G3.1 is no mapping", {"G3.1": 5}),
    ("g3.G3.2.verify is no command", {"G3.2": {"verify": []}}),
    ("g3.G3.1.fix names no {file}", {"G3.1": entry(fix=["x"])}),
    ("g3.G3.3 names no pin", {"G3.3": {"verify": ["x"]}}),
    # A readable exempt list that names others exempts nothing here.
    ("g3.G3.1 is no mapping", {"exempt": ["another", f"{ID}-2"], "G3.1": 5}),
]


def config_line(fault: str) -> str:
    return f"u1 cannot finish green: .sdlc/config.yaml cannot be read: {fault}"


def test_sc2_3_a_g3_block_that_cannot_be_used_refuses_the_done_of_green_alone(repo):
    repo.run_unit()  # a clean run does not stand in the place of the config's line
    for fault, g3 in G3_FAULTS:
        repo.config(g3=g3)
        repo.held(config_line(fault), why=g3)
    repo.config()
    repo.write("app.py", APP2)
    repo.held(changed("app.py"))
    repo.config(g3=5)  # in the place of message 7 too
    repo.held(config_line("g3 is no mapping"))

    repo.passes("start", "u1/green")
    repo.passes("block", "u1/green", "--reason", "waits")
    repo.passes("start", "u1/write-tests")
    repo.passes("done", "u1/write-tests")
    repo.passes("done", "u2")


def test_sc2_3_g3_check_of_a_unit_names_a_g3_block_that_cannot_be_used(repo):
    for fault, g3 in G3_FAULTS:
        repo.config(g3=g3)
        line = f"g3-check: .sdlc/config.yaml cannot be read: {fault}"
        repo.refused(line, "--unit", f"{ID}/u1", "--record")


def test_sc2_3_a_g3_config_fault_stands_after_todays_refusals(repo):
    passes_g1_and_g2(repo)
    every_gate(repo, g3=5, g1_exempt="no-list")
    repo.held(
        "u1 cannot start: .sdlc/config.yaml cannot be read: "
        "g1.exempt is no list of text"
    )
    every_gate(repo, g3=5)
    repo.write(f".sdlc/g2/{ID}.yaml", g2_records(red=False))
    repo.held("u1 cannot start green: it has no red record; prove its tests red first")
    repo.write(f".sdlc/g2/{ID}.yaml", g2_records())
    repo.write(PROGRESS, "records: [unclosed\n")
    code, out, err = repo.mark("done", "u1/green")
    assert (code, out, len(err)) == (2, [], 1) and UNREADABLE.fullmatch(err[0]), err
    (repo.root / PROGRESS).unlink()

    repo.held(config_line("g3 is no mapping"))


def git_starts(repo: Repo, item: str) -> list[str]:
    """The git commands that one `done`, which goes through, starts."""
    trace = repo.tmp / "trace"
    trace.unlink(missing_ok=True)
    repo.monkeypatch.setenv("GIT_TRACE", str(trace))
    repo.passes("done", item)
    repo.monkeypatch.delenv("GIT_TRACE")
    lines = trace.read_text("utf-8", errors="replace").splitlines()
    return [x.split("trace: built-in: ")[1] for x in lines if "trace: built-in: " in x]


NOT_HELD = {
    "exempt": {"g3": {**block(), "exempt": ["another", ID]}},
    "exempt-named-first": {"g3": {**block(), "exempt": [ID, "another"]}},
    "exempt-with-an-entry-that-cannot-be-used": {
        "g3": {"exempt": [ID], "G3.1": 5, "code": 5}
    },
    "exempt-and-born-of-an-escape": {
        "g3": {**block(), "exempt": [ID]},
        "origin": "g8-escape",
    },
    "gate-not-listed": {"gates": ("G0",)},
    "gate-not-listed-and-a-block-that-is-no-mapping": {"gates": ("G0",), "g3": 5},
    "no-block-and-no-gate": {"gates": (), "g3": None},
    "no-active-gates-key": {"gates": None},
    "no-config-file": {"absent": True},
}


@pytest.mark.parametrize("case", NOT_HELD)
def test_sc2_3_green_ends_as_today_where_g3_is_not_active(repo, case):
    changes = dict(NOT_HELD[case])
    origin = changes.pop("origin", "human-request")
    repo.write(f"specs/{ID}/contract.yaml", contract_text(ID, origin))
    if changes.pop("absent", False):
        (repo.root / CONFIG).unlink()
    else:
        repo.config(**changes)

    today = git_starts(repo, "u1/write-tests")
    assert today, "the trace holds no start of git"
    assert git_starts(repo, "u1/green") == today
    with repo.monkeypatch.context() as patch:
        patch.setenv("PATH", str(repo.tmp / "no-such-folder"))
        repo.green()

    repo.config()  # the gate listed, the exemption gone, the block usable
    repo.held(no_run())


@pytest.mark.parametrize(
    "names",
    [[f"{ID}-2", "another"], ["toy", "feature", "another"], []],
    ids=["a-longer-id", "parts-of-the-id", "an-empty-list"],
)
def test_sc2_3_g3_holds_a_feature_that_g3_exempt_does_not_name(repo, names):
    """G1's and G2's lists name the feature, and G3's reading is its own."""
    repo.config(
        gates=("G3", "G0"),
        g3={**block(), "exempt": names},
        g1={"schemas": [], "exempt": [ID]},
        g2={"exempt": [ID]},
    )

    repo.held(no_run())
    assert repo.check_unit() == (0, [f"g3-green: {ID}/u1", ALL_DONE], [])
    repo.run_unit()
    repo.green()


@pytest.mark.parametrize("origin", ["g8-escape", "g9-maintenance"])
def test_sc2_3_g3_holds_a_contract_born_of_an_escape_or_of_maintenance(repo, origin):
    repo.write(f"specs/{ID}/contract.yaml", contract_text(ID, origin))

    repo.held(no_run())
    repo.run_unit()
    repo.green()


# === the base of a unit's change =====================================================


def test_sc2_2_the_base_is_the_last_start_of_write_tests_and_the_record_keeps_it(repo):
    repo.start()  # an earlier start, which the later one wins over
    repo.write("app.py", APP2)
    repo.commit()
    repo.start()
    base = repo.head()
    repo.write("pkg/mod.py", MOD + "# after the start\n")
    repo.commit()
    repo.passes("start", "u1/prove-red")  # a later record of another task
    repo.passes("done", "u1/write-tests")  # a done is no start
    repo.passes("block", "u1/write-tests", "--reason", "waits")
    repo.start("u10")  # another unit
    repo.write("pkg/other.py", "OTHER = 2\n")
    repo.commit()

    repo.run_unit()

    record = repo.records()[-1]
    assert (record["base"], record["head"]) == (base, repo.head())
    assert record["files"] == {
        "pkg/mod.py": sha(MOD + "# after the start\n"),
        "pkg/other.py": sha("OTHER = 2\n"),
    }
    repo.start()  # a new start after the run does not move the record's base
    repo.green()
    repo.write("pkg/mod.py", MOD)
    repo.held(changed("pkg/mod.py"))


@pytest.mark.parametrize(
    "item, state",
    [("u1/write-tests", "done"), ("u1", "done"), ("u1/green", "blocked")],
    ids=["a-done-of-write-tests", "the-unit-itself", "another-task"],
)
def test_sc2_2_with_no_start_the_base_is_the_units_first_record(repo, item, state):
    before = repo.head()
    repo.write("app.py", APP2)
    base = repo.commit()
    repo.write("pkg/mod.py", MOD + "# one\n")
    between = repo.commit()
    repo.write("pkg/other.py", "OTHER = 2\n")
    repo.commit()
    repo.seed(
        ("u10/write-tests", "doing", before),  # another unit, whose id starts so
        ("u10", "done", before),
        (item, state, base),
        ("u1/write-tests", "done", between),  # a done is no start
    )

    repo.run_unit()

    record = repo.records()[-1]
    assert record["base"] == base
    assert sorted(record["files"]) == ["pkg/mod.py", "pkg/other.py"]


@pytest.mark.parametrize("progress", ["no-file", "an-empty-list", "another-unit"])
def test_sc2_2_with_no_record_of_the_unit_the_base_is_head(repo, progress):
    before = repo.head()
    repo.write("app.py", APP2)
    head = repo.commit()
    if progress == "an-empty-list":
        repo.seed()
    elif progress == "another-unit":
        repo.seed(("u10/write-tests", "doing", before))
    repo.write("pkg/mod.py", MOD + "# not committed\n")

    repo.run_unit()

    record = repo.records()[-1]
    assert (record["base"], record["head"]) == (head, head)
    assert record["files"] == {"pkg/mod.py": sha(MOD + "# not committed\n")}


# === what the change holds ===========================================================


def test_sc2_2_the_change_is_each_file_that_differs_whatever_git_is_set_to(repo):
    for name in ("staged", "old", "gone", "back", "same", "returned"):
        repo.write(f"pkg/{name}.py", f"NAME = '{name}'\n")
    repo.write("ignored_kept.py", "KEPT = 1\n")
    repo.git("add", "-f", "ignored_kept.py")
    repo.commit()
    repo.start()

    repo.write("pkg/mod.py", "COMMITTED = 1\n")
    repo.write("pkg/returned.py", "RETURNED = 1\n")
    repo.git("rm", "-q", "pkg/gone.py")
    repo.commit()
    # Committed since the base and put back: no difference from the base.
    repo.write("pkg/returned.py", "NAME = 'returned'\n")
    repo.write("pkg/staged.py", "STAGED = 1\n")
    repo.git("add", "pkg/staged.py")
    repo.git("mv", "pkg/old.py", "pkg/moved.py")
    repo.write("pkg/back.py", "BACK = 2\n")
    repo.git("add", "pkg/back.py")
    repo.write("pkg/back.py", "NAME = 'back'\n")  # the tree holds the base's text
    repo.write("app.py", APP2)
    repo.write("ignored_kept.py", "KEPT = 2\n")
    repo.write("ignored_new.py", "IGNORED = 1\n")
    # Git ignores these two by its other two lists.
    repo.write(".git/info/exclude", "local_only.py\n")
    repo.write("local_only.py", "LOCAL = 1\n")
    users = repo.tmp / "users-excludes"
    users.write_bytes(b"users_only.py\n")
    repo.write("users_only.py", "USERS = 1\n")
    accented = f"pkg/{chr(233)} two words.py"
    repo.write(accented, "UNTRACKED = 1\n")
    repo.write("pkg/raw.py", bytes([255, 0, 13, 10, 65, 13]))  # no UTF-8
    os.utime(repo.root / "pkg/same.py", (1_000_000_000, 1_000_000_000))
    with open(repo.root / ".git" / "config", "a", encoding="utf-8") as settings:
        settings.write(
            "[diff]\n\tnoprefix = true\n\trenames = copies\n\trelative = true\n"
            "\texternal = no-such-external-diff\n\tautoRefreshIndex = false\n"
            f"[core]\n\tquotePath = true\n\texcludesFile = {users.as_posix()}\n"
            "[status]\n\tshowUntrackedFiles = no\n"
            "[color]\n\tui = always\n"
        )

    repo.run_unit()

    assert repo.records()[-1]["files"] == {
        "app.py": sha(APP2),
        "ignored_kept.py": sha("KEPT = 2\n"),
        "pkg/gone.py": None,
        "pkg/mod.py": sha("COMMITTED = 1\n"),
        "pkg/moved.py": sha("NAME = 'old'\n"),
        "pkg/old.py": None,
        "pkg/raw.py": hashlib.sha256(bytes([255, 0, 10, 65, 13])).hexdigest(),
        "pkg/staged.py": sha("STAGED = 1\n"),
        accented: sha("UNTRACKED = 1\n"),
    }
    repo.green()


def test_sc2_2_code_is_what_an_entry_of_the_code_list_matches(repo):
    # `docs`, `page.md` and `Other*` match nothing here, as in a contract's scope.
    code = ["pkg/", "app*", "notes.txt", ".sdlc/hooks/", "docs", "page.md", "Other*"]
    repo.config(g3=block(code=code))
    repo.write("app.py", APP2)
    repo.write("app.txt", "text\n")
    repo.write("notes.txt", "notes\n")
    repo.write("pkg/deep/notes.md", "notes\n")
    repo.write(".sdlc/hooks/check.py", "HOOK = 1\n")  # listed, so it counts
    repo.write("other.py", "NOT = 1\n")
    repo.write("docs/page.md", "another page\n")

    repo.run_unit()

    assert sorted(repo.records()[-1]["files"]) == [
        ".sdlc/hooks/check.py",
        "app.py",
        "app.txt",
        "notes.txt",
        "pkg/deep/notes.md",
    ]
    repo.write("other.py", "NOT = 2\n")
    repo.green()
    repo.write("pkg/deep/notes.md", "other notes\n")
    repo.held(changed("pkg/deep/notes.md"))
    repo.write(".sdlc/hooks/check.py", "HOOK = 2\n")
    repo.held(changed(".sdlc/hooks/check.py"))


@pytest.mark.parametrize("code", [None, []], ids=["no-code-key", "an-empty-list"])
def test_sc2_2_with_no_code_list_each_file_but_those_under_sdlc_counts(repo, code):
    repo.config(g3=block(code=code))  # the config differs from the base too
    repo.write("docs/page.md", "another page\n")
    repo.write("notes.txt", "notes\n")
    repo.write(".sdlc-notes.txt", "not under .sdlc/\n")
    repo.write(f".sdlc/g2/{ID}.yaml", "records: []\n")

    repo.run_unit()

    counted = [".sdlc-notes.txt", "docs/page.md", "notes.txt"]
    assert sorted(repo.records()[-1]["files"]) == counted
    repo.write(f".sdlc/g2/{ID}.yaml", "records: [1]\n")
    repo.run_unit("u2")  # the record file grows
    repo.green()
    repo.write("docs/page.md", "a third page\n")
    repo.held(changed("docs/page.md"))


@pytest.mark.parametrize("g3", [None, {}], ids=["no-block", "an-empty-block"])
def test_sc2_2_with_no_g3_block_each_file_but_those_under_sdlc_counts(repo, g3):
    """The .NET profile's repository declares no list, and message 7 comes."""
    repo.config(g3=block(code=None))
    repo.run_unit()
    repo.config(g3=g3)  # a change under .sdlc/ alone
    repo.green()

    repo.write("docs/page.md", "another page\n")

    repo.held(changed("docs/page.md"))
    repo.run_unit(code=1)  # with nothing declared each condition is to do
    assert repo.records()[-1]["files"] == {"docs/page.md": sha("another page\n")}
    repo.held(no_run())


@pytest.mark.parametrize("which", ["verify", "version"])
def test_sc2_2_the_change_is_read_before_the_first_command_starts(repo, which):
    words = ("append=app.py", "write=late.py")
    if which == "verify":
        repo.config(g3=block(one=entry(command("verify", *words))))
    else:
        ask = command("ask", "say=fmt 1.0", *words)
        repo.config(g3=block(one=entry(version="1.0", ask=ask)))
    repo.write("app.py", APP2)

    repo.run_unit()

    assert repo.records()[-1]["files"] == {"app.py": sha(APP2)}
    repo.held(changed("app.py"))
    repo.write("app.py", APP2)
    repo.held(changed("late.py"))  # written during the run


# === the record ======================================================================


def test_sc2_1_the_record_of_a_clean_run_holds_the_designs_keys_in_order(repo):
    ask = command("ask", "say=fmt 1.2.3 (built 9.9)")
    first = command("z-first")
    second = command("a-second")
    repo.config(
        g3=block(
            one=entry(first, tool="alpha", ask=ask),
            two=entry(second, tool="beta", version="1.2.3", ask=ask),
            three=entry(first, tool="gamma", version="1.2.3", ask=ask),
        )
    )
    repo.start()
    base = repo.head()
    repo.write("app.py", APP2)
    repo.commit()
    (repo.root / "pkg/mod.py").unlink()

    repo.run_unit()

    (record,) = repo.records()
    assert list(record) == KEYS
    assert STAMP.fullmatch(record["at"]), record["at"]
    assert record == {
        "condition": "G3",
        "at": record["at"],
        "head": repo.head(),
        "unit": "u1",
        "result": "clean",
        "base": base,
        "statuses": dict.fromkeys(CONDITIONS, "done"),
        "messages": [],
        "commands": [
            {
                "command": " ".join(first),
                "conditions": ["G3.1", "G3.3"],
                "tool": "alpha",  # the first's pin names no version
            },
            {
                "command": " ".join(second),
                "conditions": ["G3.2"],
                "tool": "beta",
                "version": "1.2.3",
            },
        ],
        "files": {"app.py": sha(APP2), "pkg/mod.py": None},
    }
    assert list(record["statuses"]) == list(CONDITIONS)
    assert [list(c) for c in record["commands"]] == [
        ["command", "conditions", "tool"],
        ["command", "conditions", "tool", "version"],
    ]


def test_sc2_1_the_record_of_a_failed_run_holds_its_messages_as_printed(repo):
    shared = command("shared", "say=the output", "exit=1")
    absent = ["no-such-tool-g3"]
    old = entry(shared, version="2.0", ask=command("ask", "say=fmt 1.0"))
    repo.config(
        g3=block(
            one=old,
            two=entry(shared, tool="lint", left_out=[{"path": "ge\nn/"}]),
            three={"none": ""},
        )
    )
    repo.write("app.py", APP2)

    out = repo.run_unit(code=1)

    record = repo.records()[-1]
    assert list(record) == KEYS
    assert (record["base"], record["head"]) == (repo.head(), repo.head())
    assert record["files"] == {"app.py": sha(APP2)}
    messages = [
        "G3.1: fmt is at version 1.0, and its pin says 2.0",
        "G3.2: ge n/ is left out with no reason",
        f"G3.2: {' '.join(shared)} failed",
        "G3.3: none is declared with no reason",
    ]
    assert out[:-3] == messages
    assert out[-3:-1] == ["the output", "G3.1 failed, G3.2 failed, G3.3 failed"]
    assert (record["result"], record["messages"]) == ("failed", messages)
    assert record["statuses"] == dict.fromkeys(CONDITIONS, "failed")
    assert record["commands"] == [
        {"command": " ".join(shared), "conditions": ["G3.2"], "tool": "lint"}
    ]

    repo.config(g3={"G3.1": {"none": "no formatter"}, "G3.2": entry(absent)})
    repo.run_unit(code=1)

    record = repo.records()[-1]
    assert record["messages"] == [
        f"G3.2: {absent[0]} failed",
        "G3.3: no command is declared; declare one, or declare none with a reason",
    ]
    assert record["commands"] == []  # no verify command started
    assert record["statuses"] == {"G3.1": "done", "G3.2": "failed", "G3.3": "to do"}
    assert record["result"] == "failed"


def test_sc2_1_each_run_appends_one_record_and_keeps_those_before_it(repo):
    before = repo.snapshot()
    repo.run_unit()
    after = repo.snapshot()
    assert sorted(set(after) - set(before)) == [".sdlc/g3", RECORD]
    assert {k: after[k] for k in before} == before, "a run changed another file"
    ignored = run_git(repo.root, "check-ignore", "-q", RECORD).returncode
    assert ignored == 1, "git ignores the record, which is to be committed"
    first = (repo.root / RECORD).read_bytes()

    repo.config(g3=block(one=entry(command("lint", "exit=1"))))
    repo.run_unit(code=1)
    repo.run_unit("u10", code=1)

    assert (repo.root / RECORD).read_bytes().startswith(first)
    assert [(r["unit"], r["result"]) for r in repo.records()] == [
        ("u1", "clean"),
        ("u1", "failed"),
        ("u10", "failed"),
    ]


def test_sc2_1_the_units_form_prints_as_the_first_form_and_records_on_request(repo):
    repo.config(g3=block(two={"none": "no analyzer"}))
    head = ["G3.2: declared none: no analyzer", ALL_DONE]
    before = repo.snapshot()

    assert repo.check_unit() == (0, [f"g3-green: {ID}/u1", *head], [])
    assert repo.snapshot() == before, "without --record the run wrote something"
    assert repo.run_unit() == [f"g3-green: {ID}/u1", *head, f"recorded: {RECORD}"]
    record = repo.records()[-1]
    assert (record["result"], record["messages"]) == ("clean", [])
    repo.green()  # a condition declared none reads done
    before = repo.snapshot()
    assert repo.check_unit() == (0, [f"g3-green: {ID}/u1", *head], [])
    assert repo.snapshot() == before, "without --record the run wrote something"

    trace = repo.tmp / "trace"
    repo.monkeypatch.setenv("GIT_TRACE", str(trace))
    assert repo.check() == (0, ["g3-green: the whole tree", *head], [])
    assert not trace.exists(), "g3-check with no option started git"
    no_git_on_path(repo)
    assert repo.check() == (0, ["g3-green: the whole tree", *head], [])


def test_sc2_1_the_units_form_of_a_failed_run_exits_1_with_and_without_a_record(repo):
    failing = command("lint", "say=the one error", "exit=1")
    repo.config(g3=block(two=entry(failing)))
    lines = [
        f"G3.2: {' '.join(failing)} failed",
        "the one error",
        "G3.1 done, G3.2 failed, G3.3 done",
    ]
    before = repo.snapshot()

    assert repo.check_unit() == (1, lines, [])
    assert repo.snapshot() == before, "without --record the run wrote something"
    assert repo.run_unit(code=1) == [*lines, f"recorded: {RECORD}"]

    # Declared none, failed and to do together: the first form's lines.
    none = {"none": "no formatter"}
    repo.config(g3={"code": ["*.py"], "G3.1": none, "G3.2": entry(failing)})
    whole = repo.check()
    assert (whole[0], len(whole[1])) == (1, 5), whole
    assert repo.check_unit() == whole
    assert repo.run_unit(code=1) == [*whole[1], f"recorded: {RECORD}"]


@pytest.mark.parametrize("ends", [0, 1], ids=["a-clean-run", "a-failed-run"])
def test_sc2_1_a_record_that_cannot_be_written_exits_2_after_the_report(repo, ends):
    words = command("verify", f"mkdir={RECORD}", f"exit={ends}")
    repo.config(g3=block(two={"none": "r"}, three={"none": "r"}, one=entry(words)))
    first = f"G3.1: {' '.join(words)} failed" if ends else f"g3-green: {ID}/u1"
    last = f"G3.1 {'failed' if ends else 'done'}, G3.2 done, G3.3 done"
    none = ["G3.2: declared none: r", "G3.3: declared none: r"]

    code, out, err = repo.check_unit("u1", "--record")

    start = f"{ID}: the record cannot be written: {RECORD} ("
    assert (code, len(err)) == (2, 1), (code, out, err)
    assert err[0].startswith(start) and err[0].endswith(")"), err
    assert len(err[0]) > len(start) + 1
    assert out == [first, *none, last]  # and no `recorded:` line


# === the refusals of g3-check ========================================================


def test_sc2_1_the_refusals_of_g3_check_stand_in_their_order(repo):
    unit = ("--unit", f"{ID}/u1", "--record")
    repo.seed(("u1/write-tests", "doing", "no commit"))
    repo.write(RECORD, "records: [unclosed\n")
    repo.config(g3=5)

    repo.refused("g3-check: --record needs --unit", "--record")
    repo.refused(
        "g3-check: --unit takes CONTRACT/UNIT, not 'u1'", "--unit", "u1", "--record"
    )
    # An empty value is a value: neither the first form nor the line above.
    empty = "g3-check: --unit takes CONTRACT/UNIT, not ''"
    repo.refused(empty, "--unit", "", "--record")
    repo.refused(
        "nothing: no contract at specs/nothing/contract.yaml",
        "--unit",
        "nothing/u1",
        "--record",
    )
    no_unit = f"{ID}: no unit u9 in specs/{ID}/contract.yaml"
    repo.refused(no_unit, "--unit", f"{ID}/u9", "--record")
    repo.refused("g3-check: .sdlc/config.yaml cannot be read: g3 is no mapping", *unit)
    # The config's line comes first where G3 is not active too.
    faulty = "g3-check: .sdlc/config.yaml cannot be read: g3.G3.1 is no mapping"
    repo.config(g3={"exempt": [ID], "G3.1": 5})
    repo.refused(faulty, *unit)
    repo.refused(faulty, "--unit", f"{ID}/u1")
    repo.config(gates=("G0",), g3={"G3.1": 5})
    repo.refused(faulty, *unit)
    # The contract and the unit come before whether G3 is active.
    for gates, g3 in ((("G3",), {**asking(), "exempt": [ID]}), (("G0",), asking())):
        repo.config(gates=gates, g3=g3)
        repo.refused(
            "nothing: no contract at specs/nothing/contract.yaml",
            "--unit",
            "nothing/u1",
        )
        repo.refused(no_unit, "--unit", f"{ID}/u9")
        repo.refused(f"{ID}: G3 is not active", *unit)
    repo.config(g3=asking())
    repo.refused(unread("its base 'no commit' is no commit id"), *unit)
    repo.seed(("u1/write-tests", "doing", repo.head()))

    before = repo.snapshot()
    code, out, err = repo.check(*unit)
    start = f"{ID}: unreadable record: {RECORD} ("
    assert (code, out, len(err)) == (2, [], 1), (code, out, err)
    assert err[0].startswith(start) and err[0].endswith(")"), err
    assert (repo.snapshot(), repo.starts()) == (before, [])


@pytest.mark.parametrize(
    "value, line",
    [
        ("", "g3-check: --unit takes CONTRACT/UNIT, not ''"),
        ("u1", "g3-check: --unit takes CONTRACT/UNIT, not 'u1'"),
        ("/u1", "g3-check: --unit takes CONTRACT/UNIT, not '/u1'"),
        (f"{ID}/", f"g3-check: --unit takes CONTRACT/UNIT, not '{ID}/'"),
        ("/", "g3-check: --unit takes CONTRACT/UNIT, not '/'"),
        (f"{ID}/u1/green", f"{ID}: no unit u1/green in specs/{ID}/contract.yaml"),
        (f"{ID}/first-label", f"{ID}: no unit first-label in specs/{ID}/contract.yaml"),
    ],
    ids=[
        "empty",
        "no-slash",
        "no-contract-part",
        "no-unit-part",
        "a-slash",
        "deeper",
        "label",
    ],
)
def test_sc2_1_g3_check_takes_a_unit_by_contract_and_id(repo, value, line):
    repo.refused(line, "--unit", value)


@pytest.mark.parametrize(
    "case",
    ["no-config", "no-active-gates", "empty-list", "gate-not-listed", "exempt"],
)
def test_sc2_3_g3_check_of_a_unit_is_refused_where_g3_is_not_active(repo, case):
    if case == "no-config":
        (repo.root / CONFIG).unlink()
    elif case == "no-active-gates":
        repo.config(gates=None)
    elif case == "empty-list":
        repo.config(gates=())
    elif case == "gate-not-listed":
        repo.config(gates=("G0", "G2"))
    else:
        repo.config(g3={**block(), "exempt": ["another", ID, "one-more"]})

    repo.refused(f"{ID}: G3 is not active", "--unit", f"{ID}/u1")
    repo.refused(f"{ID}: G3 is not active", "--unit", f"{ID}/u1", "--record")
    if case != "no-config":  # the first form needs no active G3
        assert repo.check() == (0, ["g3-green: the whole tree", ALL_DONE], [])


@pytest.mark.parametrize(
    "content",
    [
        b"records: [unclosed\n",
        b"- a\n",
        b"records: none\n",
        b"\xff\xfe\x00 not utf-8",
        None,
    ],
    ids=["not-yaml", "a-list", "records-no-list", "not-utf8", "a-folder"],
)
def test_sc2_1_a_record_file_that_cannot_be_read_is_left_as_it_is(repo, content):
    if content is None:  # a folder where the file belongs
        (repo.root / RECORD).mkdir(parents=True)
    else:
        repo.write(RECORD, content)
    before = repo.snapshot()

    code, out, err = repo.check_unit("u1", "--record")

    start = f"{ID}: unreadable record: {RECORD} ("
    assert (code, out, len(err)) == (2, [], 1), (code, out, err)
    assert err[0].startswith(start) and err[0].endswith(")"), err
    assert len(err[0]) > len(start) + 1
    assert (repo.snapshot(), repo.starts()) == (before, [])
    assert repo.check_unit() == (0, [f"g3-green: {ID}/u1", ALL_DONE], [])


def test_sc2_1_a_record_file_with_an_empty_list_takes_the_first_record(repo):
    repo.write(RECORD, "records: []\n")
    repo.held(no_run())

    repo.run_unit()

    assert [(r["unit"], r["result"]) for r in repo.records()] == [("u1", "clean")]
    repo.green()


def test_sc2_1_a_commit_id_of_digits_alone_is_recorded_as_text(repo):
    """YAML reads bare digits as a number, which is no commit id."""
    for n in range(2000):  # about one commit in 27 has such a short id
        found = repo.git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", str(n))
        if found[:7].isdigit():
            break
    repo.git("reset", "-q", "--soft", found)
    head = repo.head()
    assert head.isdigit(), head
    repo.write("app.py", APP2)

    repo.run_unit()

    record = repo.records()[-1]
    assert (record["base"], record["head"]) == (head, head)
    repo.green()


# === a change that cannot be read is never a pass ====================================


@pytest.mark.parametrize("width", ["shortest", "full"])
def test_sc2_1_a_commit_id_of_any_length_git_takes_is_a_base(repo, width):
    full = repo.git("rev-parse", "HEAD")
    base = full
    if width == "shortest":  # 4 digits, unless two objects start alike
        base = next(
            full[:n]
            for n in range(4, len(full))
            if not run_git(
                repo.root, "rev-parse", "--verify", "-q", f"{full[:n]}^{{commit}}"
            ).returncode
        )
    repo.write("app.py", APP2)
    repo.commit()
    repo.seed(("u1/write-tests", "doing", base))

    repo.run_unit()

    record = repo.records()[-1]
    assert record["files"] == {"app.py": sha(APP2)}
    repo.put_records({**record, "base": base})
    repo.green()


def test_sc2_1_a_base_of_64_digits_is_a_commit_id_that_git_is_asked_for(repo):
    repo.run_unit()
    base = "a" * 64  # this repository holds no such commit

    repo.put_records({**repo.records()[-1], "base": base})
    assert "is no commit id" not in repo.held_unread()  # and not message 6

    repo.seed(("u1/write-tests", "doing", base))
    code, out, err = repo.check_unit()
    assert (code, out, len(err)) == (2, [], 1), (code, out, err)
    assert err[0].startswith(unread("")), err
    assert "is no commit id" not in err[0]


@pytest.mark.parametrize(
    "steps, base",
    [
        ([("u1/write-tests", "doing", "no commit")], "no commit"),
        ([("u1/write-tests", "doing", None)], ""),
        ([("u1/green", "blocked", None), ("u1/two-key", "doing", "GOOD")], ""),
        (
            [("u1/write-tests", "doing", "GOOD"), ("u1/write-tests", "doing", None)],
            "",
        ),
        ([("u1/write-tests", "doing", "HEAD")], "HEAD"),
        ([("u1/write-tests", "doing", "main")], "main"),
        ([("u1/write-tests", "doing", "abcd1234~0")], "abcd1234~0"),
        ([("u1/write-tests", "doing", "--output=pwned")], "--output=pwned"),
        ([("u1/write-tests", "doing", "ABCD1234")], "ABCD1234"),
        ([("u1/write-tests", "doing", "abc")], "abc"),
        ([("u1/write-tests", "doing", "a" * 65)], "a" * 65),
        (
            [
                ("u1/write-tests", "doing", "GOOD"),
                ("u1/write-tests", "doing", "no commit"),
            ],
            "no commit",
        ),
    ],
    ids=[
        "no-commit",
        "no-head",
        "first-record-with-no-head",
        "last-start-with-no-head",
        "a-name",
        "a-lower-case-name",
        "a-suffix",
        "an-option",
        "upper-case",
        "three-digits",
        "too-long",
        "no-fall-back-to-a-good-one",
    ],
)
def test_sc2_1_a_base_that_is_no_commit_id_refuses_the_unit_run(repo, steps, base):
    good = repo.head()
    repo.seed(*((i, s, good if h == "GOOD" else h) for i, s, h in steps))
    line = unread(f"its base '{base}' is no commit id")

    repo.refused(line, "--unit", f"{ID}/u1")
    repo.refused(line, "--unit", f"{ID}/u1", "--record")
    assert list(repo.tmp.rglob("pwned*")) == []


@pytest.mark.parametrize(
    "fault", ["base-not-held", "no-git", "corrupt-index", "no-repository"]
)
def test_sc2_1_a_change_that_git_cannot_read_is_never_a_pass(repo, fault):
    """The clean record holds no file, so a build that reads a git fault as an
    empty change would let `green` end."""
    repo.config(g3=asking())  # no version command starts either
    repo.start()
    repo.run_unit()
    assert repo.records()[-1]["files"] == {}

    expected = None
    if fault == "base-not-held":
        repo.seed(("u1/write-tests", "doing", "deadbeefdead"))
        repo.put_records({**repo.records()[-1], "base": "deadbeefdead"})
    elif fault == "no-git":
        no_git_on_path(repo)
        expected = system_reason(repo)
    elif fault == "corrupt-index":
        (repo.root / ".git" / "index").write_bytes(b"not an index of git" * 8)
        said = run_git(repo.root, "status").stderr.decode("utf-8", "replace")
        assert len(said.splitlines()) > 1, said
        expected = said.splitlines()[0].strip()
    else:
        (repo.root / ".git").rename(repo.tmp / "moved-git")

    reasons = [repo.held_unread()]
    before, starts = repo.snapshot(), repo.starts()
    for options in ((), ("--record",)):
        code, out, err = repo.check_unit("u1", *options)
        assert (code, out, len(err)) == (2, [], 1), (code, out, err)
        assert err[0].startswith(unread("")), err
        reasons.append(err[0][len(unread("")) :])
    assert (repo.snapshot(), repo.starts()) == (before, starts)

    for reason in reasons:
        assert reason.strip(), "no reason follows"
        if fault == "no-git":
            assert expected in reason, reason
        elif fault == "corrupt-index":
            assert reason == expected


@pytest.mark.parametrize(
    "content",
    ["records: [unclosed\n", "", "null\n", "records:\n"],
    ids=["not-yaml", "empty", "null", "records-null"],
)
def test_sc2_1_an_unreadable_progress_file_leaves_the_change_unread(repo, content):
    repo.write(PROGRESS, content)
    code, out, err = repo.mark("done", "u1/green")
    assert (code, out, len(err)) == (2, [], 1) and UNREADABLE.fullmatch(err[0]), err
    words = err[0].removeprefix("taskcontract progress: ")

    repo.refused(unread(words), "--unit", f"{ID}/u1")
    repo.refused(unread(words), "--unit", f"{ID}/u1", "--record")


# === more of what the change holds, and of a change that cannot be read ================


def kept(repo: Repo) -> dict:
    """The kit's own files, for a test whose tree holds what cannot be read."""
    found = (repo.root / ".sdlc").rglob("*")
    return {p.as_posix(): p.read_bytes() for p in found if p.is_file()}


def unit_reasons(repo: Repo) -> list[str]:
    """`g3-check --unit`, with and without `--record`, is refused before any
    command: the reason of each."""
    before, starts = kept(repo), repo.starts()
    reasons = []
    for options in ((), ("--record",)):
        code, out, err = repo.check_unit("u1", *options)
        assert (code, out, len(err)) == (2, [], 1), (options, code, out, err)
        assert err[0].startswith(unread("")), err
        reasons.append(err[0][len(unread("")) :])
    assert (kept(repo), repo.starts()) == (before, starts), "it ran or it wrote"
    return reasons


def done_reason(repo: Repo) -> str:
    """A done of `green` is refused because the change cannot be read."""
    before = kept(repo)
    code, out, err = repo.mark("done", "u1/green")
    start = "u1 cannot finish green: its change cannot be read: "
    assert (code, out, len(err)) == (2, [], 1), (code, out, err)
    assert err[0].startswith(start), err
    assert kept(repo) == before, "a refused done wrote something"
    return err[0][len(start) :]


@pytest.mark.parametrize("fault", ["no-git", "no-repository", "no-commit"])
def test_sc2_1_with_no_record_of_the_unit_a_git_with_no_head_gives_the_reason(
    repo, fault
):
    repo.config(g3=asking())  # no version command starts either
    if fault == "no-git":
        no_git_on_path(repo)
    else:
        (repo.root / ".git").rename(repo.tmp / "moved-git")
    if fault == "no-commit":
        repo.git("init", "-q", "--template=")

    reasons = unit_reasons(repo)

    for reason in reasons:
        if fault != "no-commit":
            assert "is no commit id" not in reason, reason
        if fault == "no-git":
            assert system_reason(repo) in reason, reason
        elif fault == "no-repository":
            said = run_git(repo.root, "rev-parse", "--short", "HEAD").stderr
            assert reason == said.decode("utf-8", "replace").splitlines()[0].strip()
        else:  # a repository with no commit: its words are not pinned
            assert reason.strip(), reason


@pytest.mark.parametrize("fault", ["not-utf8", "a-folder"])
def test_sc2_1_a_progress_file_that_is_no_text_or_no_file_refuses_the_unit_run(
    repo, fault
):
    repo.config(g3=asking())
    if fault == "a-folder":
        (repo.root / PROGRESS).mkdir(parents=True)
    else:
        repo.write(PROGRESS, b"records: \xff\xfe\n")

    start = f"unreadable progress: {PROGRESS} ("
    for reason in unit_reasons(repo):
        assert reason.startswith(start) and reason.endswith(")"), reason
        assert len(reason) > len(start) + 1, reason


@pytest.mark.parametrize("abbrev", [None, "12"], ids=["gits-own", "core-abbrev-12"])
def test_sc2_1_head_and_base_are_the_short_ids_that_git_prints(repo, abbrev):
    if abbrev:
        repo.git("config", "core.abbrev", abbrev)
    full = repo.git("rev-parse", "HEAD")
    base = repo.head()
    repo.write("app.py", APP2)
    repo.commit()
    repo.seed(("u1/write-tests", "doing", full))  # the whole id, by hand

    repo.run_unit()

    record = repo.records()[-1]
    assert (record["base"], record["head"]) == (base, repo.head())
    assert len(record["base"]) == (int(abbrev) if abbrev else len(base)) < len(full)
    repo.green()


@pytest.mark.parametrize(
    "shape", ["a-comment-first", "a-key-first", "a-comment-inside"]
)
def test_sc2_1_the_records_that_stand_keep_their_bytes(repo, shape):
    """A file that ends on the kit's list is added to, not written again."""
    repo.run_unit()
    written = (repo.root / RECORD).read_bytes()
    if shape == "a-comment-first":
        standing = b"# kept by hand\n" + written
    elif shape == "a-key-first":
        standing = b"note:    kept by hand\n" + written
    else:
        standing = written.replace(b"records:\n", b"records:\n# kept by hand\n")
        assert standing != written
    repo.write(RECORD, standing)

    repo.run_unit("u2")

    assert (repo.root / RECORD).read_bytes().startswith(standing)
    assert [r["unit"] for r in repo.records()] == ["u1", "u2"]


@pytest.mark.parametrize("shape", ["a-list-in-brackets", "a-key-after-records"])
def test_sc2_1_a_record_file_of_another_shape_is_written_whole_with_the_same_data(
    repo, shape
):
    repo.run_unit()
    first = repo.records()[-1]
    if shape == "a-list-in-brackets":
        repo.write(RECORD, f"records: [{json.dumps(first)}]\n")
    else:
        document = {"records": [first], "note": "kept by hand"}
        repo.write(RECORD, yaml.safe_dump(document, sort_keys=False))

    repo.run_unit("u2")

    document = yaml.safe_load(repo.read(RECORD))
    assert document["records"][0] == first
    assert [r["unit"] for r in document["records"]] == ["u1", "u2"]
    if shape == "a-key-after-records":
        assert document["note"] == "kept by hand"
    repo.green("u2")


def test_sc2_2_a_users_fsmonitor_hook_does_not_change_the_list(repo):
    hook = repo.root / ".git" / "fsmonitor.sh"
    hook.write_bytes(b"#!/bin/sh\nprintf 'token\\000'\n")  # "nothing changed"
    hook.chmod(0o755)
    repo.git("config", "core.fsmonitor", ".git/fsmonitor.sh")
    repo.git("config", "core.fsmonitorHookVersion", "2")

    def hidden(file: str, text: str) -> None:
        for _ in range(2):  # git now takes the hook's word
            repo.git("status", "--porcelain")
        repo.write(file, text)
        assert file not in repo.git("diff", "--name-only", "HEAD"), "the hook is idle"

    hidden("app.py", "VALUE = 2222\n")
    repo.run_unit()
    assert repo.records()[-1]["files"] == {"app.py": sha("VALUE = 2222\n")}
    repo.green()

    hidden("pkg/mod.py", "HIDDEN = 1\n")
    repo.held(changed("pkg/mod.py"))


def commit_in(folder: Path) -> str:
    """An empty commit in a repository inside this one: its whole id."""
    who = ("-c", "user.name=t", "-c", "user.email=t@example.com")
    who += ("-c", "commit.gpgsign=false")
    git_ok(folder, *who, "commit", "-q", "--allow-empty", "--no-verify", "-m", "more")
    return git_ok(folder, "rev-parse", "HEAD")


def test_sc2_2_a_users_ignore_submodules_setting_does_not_change_the_list(repo):
    sub = repo.root / "sub"
    sub.mkdir()
    git_ok(sub, "init", "-q", "--template=")
    link = f"160000,{commit_in(sub)},sub"
    repo.git("update-index", "--add", "--cacheinfo", link)
    repo.git("commit", "-q", "--no-verify", "-m", "a submodule")
    repo.config(g3=block(code=["*.py", "sub"]))
    repo.git("config", "diff.ignoreSubmodules", "all")
    repo.start()
    commit_in(sub)
    assert repo.git("diff", "--name-only", "HEAD", "--", "sub") == ""

    repo.run_unit()

    assert repo.records()[-1]["files"] == {"sub": None}
    repo.green()
    commit_in(sub)  # a later change inside it gives no message 7
    repo.green()


def test_sc2_2_a_diff_order_file_that_is_absent_does_not_stop_the_read(repo):
    absent = (repo.tmp / "no-such-order").as_posix()
    repo.git("config", "diff.orderFile", absent)
    repo.write("app.py", APP2)
    assert run_git(repo.root, "diff", "--name-only", "HEAD").returncode != 0

    repo.run_unit()

    assert repo.records()[-1]["files"] == {"app.py": sha(APP2)}
    repo.green()


def test_sc2_2_an_untracked_repository_inside_this_one_is_left_out(repo):
    repo.config(g3=block(code=None))  # no list: whatever git lists would count
    repo.write("app.py", APP2)
    repo.run_unit()

    repo.git("worktree", "add", "-q", "--detach", "wt", "HEAD")
    (repo.root / "inner").mkdir()
    git_ok(repo.root / "inner", "init", "-q", "--template=")
    repo.write("inner/y.py", "Y = 1\n")
    listed = repo.git("ls-files", "--others", "--exclude-standard").splitlines()
    assert {"inner/", "wt/"} <= set(listed), listed

    repo.green()
    repo.run_unit()
    assert repo.records()[-1]["files"] == {"app.py": sha(APP2)}
    repo.write("wt/pkg/mod.py", "IN_THE_WORKTREE = 1\n")
    repo.green()


def test_sc2_2_paths_are_from_the_kits_root_inside_a_larger_repository(repo):
    outer = repo.tmp / "outer"
    outer.mkdir()
    shutil.move(repo.root, outer / "kit")
    repo.root = outer / "kit"
    shutil.move(repo.root / ".git", outer / ".git")
    write(outer, "outer.py", "OUTER = 1\n")
    git_ok(outer, "add", "-A")
    git_ok(outer, "commit", "-q", "--no-verify", "-m", "nested")
    repo.start()
    repo.write("app.py", APP2)
    repo.write("pkg/new.py", "NEW = 1\n")
    (repo.root / "pkg/mod.py").unlink()
    repo.git("rm", "-q", "--cached", "pkg/other.py")  # it keeps the base's text
    write(outer, "outer.py", "OUTER = 2\n")
    write(outer, "loose.py", "LOOSE = 1\n")

    repo.run_unit()

    assert repo.records()[-1]["files"] == {
        "app.py": sha(APP2),
        "pkg/mod.py": None,
        "pkg/new.py": sha("NEW = 1\n"),
    }
    write(outer, "outer.py", "OUTER = 3\n")
    write(outer, "loose_too.py", "LOOSE = 2\n")
    repo.green()
    repo.write("pkg/other.py", "OTHER = 2\n")
    repo.held(changed("pkg/other.py"))


def pass_over(repo: Repo, file: str) -> None:
    """Put the file on git's ignore list of this clone."""
    repo.write(".git/info/exclude", f"{file}\n")


@pytest.mark.parametrize("ignored", [False, True], ids=["listed", "ignored"])
def test_sc2_2_a_file_dropped_from_the_index_with_the_bases_text_is_no_change(
    repo, ignored
):
    repo.run_unit()
    if ignored:
        pass_over(repo, "pkg/mod.py")
    repo.git("rm", "-q", "--cached", "pkg/mod.py")

    repo.green()
    repo.run_unit()
    assert repo.records()[-1]["files"] == {}
    repo.write("pkg/mod.py", "NEW_TEXT = 1\n")
    repo.held(changed("pkg/mod.py"))


@pytest.mark.parametrize("ignored", [False, True], ids=["listed", "ignored"])
def test_sc2_2_a_file_dropped_from_the_index_with_new_text_is_read_from_the_tree(
    repo, ignored
):
    repo.write("pkg/mod.py", "NEW_TEXT = 1\n")
    if ignored:
        pass_over(repo, "pkg/mod.py")
    repo.git("rm", "-q", "--cached", "pkg/mod.py")

    repo.run_unit()

    assert repo.records()[-1]["files"] == {"pkg/mod.py": sha("NEW_TEXT = 1\n")}
    repo.green()
    repo.write("pkg/mod.py", "NEWER_TEXT = 1\n")
    repo.held(changed("pkg/mod.py"))


@pytest.mark.parametrize(
    "autocrlf, files",
    [("true", {}), ("false", {"pkg/mod.py": sha(MOD)})],
    ids=["autocrlf-true", "autocrlf-false"],
)
def test_sc2_2_git_says_whether_a_dropped_file_differs_from_the_base(
    repo, autocrlf, files
):
    repo.git("config", "core.autocrlf", autocrlf)
    repo.write("pkg/mod.py", MOD.replace("\n", "\r\n"))
    repo.git("rm", "-q", "--cached", "-f", "pkg/mod.py")

    repo.run_unit()

    assert repo.records()[-1]["files"] == files
    repo.green()


@pytest.mark.parametrize(
    "filemode, files",
    [("true", {"pkg/mod.py": sha(MOD)}), ("false", {})],
    ids=["filemode-true", "filemode-false"],
)
def test_sc2_2_core_filemode_stays_as_the_user_has_it(repo, filemode, files):
    repo.git("update-index", "--chmod=+x", "pkg/mod.py")  # the file stays 644
    repo.git("commit", "-q", "--no-verify", "-m", "a mode")
    repo.git("config", "core.filemode", filemode)

    repo.run_unit()

    assert repo.records()[-1]["files"] == files
    repo.green()


@pytest.mark.parametrize("mark", ["--assume-unchanged", "--skip-worktree"])
def test_sc2_2_a_file_that_git_is_told_to_pass_over_is_not_seen(repo, mark):
    repo.git("update-index", mark, "pkg/mod.py")
    repo.write("pkg/mod.py", "UNSEEN = 1\n")

    repo.run_unit()

    assert repo.records()[-1]["files"] == {}
    repo.green()


@pytest.mark.parametrize(
    "code, also",
    [
        (["*"], [CONFIG]),
        (["*.py", ".sdlc/"], [CONFIG]),
        (["*.py", ".sdlc/g3/", RECORD], []),
    ],
    ids=["each-file", "the-sdlc-folder", "the-record-by-name"],
)
def test_sc2_2_files_under_sdlc_g3_never_count_whatever_the_code_list_holds(
    repo, code, also
):
    repo.config(g3=block(code=code))  # the config differs from the base too
    repo.write("app.py", APP2)
    repo.write(f".sdlc/g3/{OTHER_ID}.yaml", "records: []\n")
    repo.write(".sdlc/g3/deep/x.py", "X = 1\n")
    repo.write(".sdlc/g3-notes.py", "NOT_UNDER_G3 = 1\n")

    repo.run_unit()

    counted = sorted([".sdlc/g3-notes.py", "app.py", *also])
    assert sorted(repo.records()[-1]["files"]) == counted
    repo.green()  # the record itself came after the files were read
    repo.run_unit("u2")
    repo.write(f".sdlc/g3/{OTHER_ID}.yaml", "records: [1]\n")
    repo.green()


NAMED_IN = ["the-index"]
if sys.platform.startswith("linux"):  # no other system takes such a name on disk
    NAMED_IN.append("the-disk")


@pytest.mark.parametrize("where", NAMED_IN)
def test_sc2_1_a_file_name_that_is_not_utf8_leaves_the_change_unread(repo, where):
    ask = command("ask", "say=fmt 1.0")
    one = entry(version="1.0", ask=ask)
    repo.config(g3=block(code=["app.py"], one=one))  # no entry matches the name
    repo.run_unit()
    good = repo.records()[-1]

    if where == "the-disk":
        with open(os.fsencode(repo.root) + b"/z\xff.py", "wb") as out:
            out.write(b"Z = 1\n")
    else:
        blob = repo.git("rev-parse", "HEAD:app.py").encode()
        subprocess.run(
            ["git", "update-index", "--add", "--index-info"],
            cwd=repo.root,
            input=b"100644 " + blob + b"\tz\xff.py\n",
            check=True,
            capture_output=True,
            timeout=60,
            creationflags=NO_WINDOW,
        )
        repo.git("commit", "-q", "--no-verify", "-m", "a raw name")
        said = run_git(repo.root, "diff", "--name-only", "-z", "HEAD").stdout
        assert b"\xff" in said, said
        repo.put_records({**good, "base": repo.head()})

    assert done_reason(repo).strip()
    for reason in unit_reasons(repo):
        assert reason.strip()


@contextlib.contextmanager
def unreadable(path: Path):
    """A file that stands, and that no one else can read."""
    if sys.platform == "win32":
        import msvcrt

        with open(path, "r+b") as held:
            msvcrt.locking(held.fileno(), msvcrt.LK_NBLCK, 1)
            try:
                yield
            finally:
                held.seek(0)
                msvcrt.locking(held.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        if os.geteuid() == 0:
            pytest.skip("root reads a file of mode 0")
        path.chmod(0)
        try:
            yield
        finally:
            path.chmod(0o644)


def test_sc2_1_a_file_of_the_change_that_cannot_be_read_is_not_taken_as_deleted(repo):
    repo.config(g3=asking())
    repo.run_unit()
    repo.write("pkg/new.py", "NEW = 1\n")

    with unreadable(repo.root / "pkg/new.py"):
        with pytest.raises(OSError):
            (repo.root / "pkg/new.py").read_bytes()
        assert "pkg/new.py" in repo.git("ls-files", "--others", "--exclude-standard")

        assert done_reason(repo).strip()
        for reason in unit_reasons(repo):
            assert reason.strip()


def git_warnings(repo: Repo) -> list[str]:
    """The `warning:` lines of the untracked listing, which must end on exit 0."""
    listed = run_git(
        repo.root,
        "ls-files",
        "--others",
        "--exclude-standard",
        env={**os.environ, "LC_ALL": "C"},
    )
    said = listed.stderr.decode("utf-8", "replace").splitlines()
    warnings = [x.strip() for x in said if x.startswith("warning:")]
    assert listed.returncode == 0 and warnings, (listed.returncode, said)
    return warnings


def acl(path: Path, *words: str) -> None:
    done = subprocess.run(
        ["icacls", str(path), *words],
        capture_output=True,
        timeout=60,
        creationflags=NO_WINDOW,
    )
    assert done.returncode == 0, (words, done.stdout, done.stderr)


@contextlib.contextmanager
def closed_folder(repo: Repo):
    """An untracked folder that git cannot open, since its listing is denied, so
    that git warns and goes on. Yields the warnings, once git is seen to end on
    exit 0 with them."""
    folder = repo.root / "closed"
    folder.mkdir()
    (folder / "x.py").write_bytes(b"X = 1\n")
    if sys.platform == "win32":
        user = f"{os.environ['USERDOMAIN']}\\{os.environ['USERNAME']}"
        acl(folder, "/deny", f"{user}:(RD)")
        try:
            yield git_warnings(repo)
        finally:
            acl(folder, "/remove:d", user)
    else:
        if os.geteuid() == 0:
            pytest.skip("root opens a folder of mode 0")
        folder.chmod(0)
        try:
            yield git_warnings(repo)
        finally:
            folder.chmod(0o755)


def test_sc2_1_a_warning_of_the_untracked_list_leaves_the_change_unread(repo):
    repo.config(g3=asking())
    repo.run_unit()

    with closed_folder(repo) as warnings:
        assert done_reason(repo) == warnings[0]
        assert unit_reasons(repo) == [warnings[0]] * 2


def untracked_lists_locale(trace: Path) -> list[str | None]:
    """The LC_ALL of each start of git that lists the untracked files."""
    text = trace.read_text("utf-8", errors="replace")
    events = [json.loads(line) for line in text.splitlines()]
    lists = [
        e["sid"] for e in events if e["event"] == "start" and "--others" in e["argv"]
    ]
    said = {
        e["sid"]: e["value"]
        for e in events
        if e["event"] == "def_param" and e["param"] == "LC_ALL"
    }
    return [said.get(sid) for sid in lists]


def test_sc2_1_the_untracked_list_is_asked_for_with_lc_all_c(repo):
    """So that a warning starts with `warning:` whatever the user's locale."""
    repo.run_unit()
    trace = repo.tmp / "trace2"
    repo.monkeypatch.setenv("LC_ALL", "fr_FR.UTF-8")
    repo.monkeypatch.setenv("GIT_TRACE2_EVENT", str(trace))
    repo.monkeypatch.setenv("GIT_TRACE2_ENV_VARS", "LC_ALL")

    for read in (repo.green, repo.check_unit):
        trace.unlink(missing_ok=True)
        read()
        locales = untracked_lists_locale(trace)
        assert locales and set(locales) == {"C"}, locales


@pytest.mark.parametrize("source", ["a-warning-of-git-diff", "gits-own-trace"])
def test_sc2_2_other_words_of_git_on_stderr_are_no_failure(repo, source):
    repo.write("app.py", APP2)
    if source == "a-warning-of-git-diff":
        repo.git("config", "core.autocrlf", "true")  # git warns of LF in app.py
        done = run_git(repo.root, "diff", "--name-only", "HEAD")
        assert done.returncode == 0 and b"warning:" in done.stderr, done.stderr
    else:
        repo.monkeypatch.setenv("GIT_TRACE", "1")  # lines that are no warning

    repo.run_unit()

    assert repo.records()[-1]["files"] == {"app.py": sha(APP2)}
    repo.green()


# === each git call of the read, failing alone ========================================

INJECTED = "fatal: injected: this one call of git fails"
SAY_AND_END = f"import sys; sys.stderr.write({INJECTED + chr(10)!r}); sys.exit(128)"
EACH_FORM = ["done", "unit", "record"]


@contextlib.contextmanager
def failing_git(repo: Repo, fails):
    """Each call of git whose words `fails` takes ends with exit 128 and the line
    INJECTED on stderr, and each other program starts as it is. Yields the words
    of the calls that failed."""
    failed: list[list[str]] = []

    class Popen(subprocess.Popen):
        def __init__(self, args, *rest, **options):
            if isinstance(args, (list, tuple)):
                words = [os.fsdecode(word) for word in args]
                if Path(words[0]).stem.lower() == "git" and fails(words[1:]):
                    failed.append(words[1:])
                    args = [sys.executable, "-S", "-c", SAY_AND_END]
            super().__init__(args, *rest, **options)

    with repo.monkeypatch.context() as patch:
        patch.setattr(subprocess, "Popen", Popen)
        yield failed


def names(rev: str):
    """A `rev-parse` of the commit, and of no path in it."""

    def fails(words: list[str]) -> bool:
        named = any(w.startswith(rev) and ":" not in w for w in words)
        return "rev-parse" in words and named

    return fails


def diffs(words: list[str]) -> bool:
    return bool({"diff", "diff-index", "diff-tree", "diff-files"} & set(words))


def lists_untracked(words: list[str]) -> bool:
    return {"ls-files", "--others", "--exclude-standard"} <= set(words)


def lists_a_path(words: list[str]) -> bool:
    return "ls-files" in words and "--exclude-standard" not in words


def hashes_a_file(words: list[str]) -> bool:
    return "hash-object" in words


def reads_the_bases_copy(words: list[str]) -> bool:
    if "rev-parse" in words:
        return any(":" in word for word in words)
    return bool({"ls-tree", "cat-file", "show"} & set(words))


def refused_for_that_call(repo: Repo, fails, made_by: list[str], file: str) -> None:
    """The done of `green` and both forms of the unit run, each with the calls
    that `fails` takes failing: refused with that call's line, no command started
    and nothing written. A form that never makes the call ends as it does with
    no fault, and the forms in `made_by` must make it."""
    done = f"u1 cannot finish green: its change cannot be read: {INJECTED}"
    passed = [f"g3-green: {ID}/u1", ALL_DONE]
    recorded = [*passed, f"recorded: {RECORD}"]
    forms = {
        "done": ((), done, (2, [], [changed(file)])),
        "unit": ((), unread(INJECTED), (0, passed, [])),
        "record": (("--record",), unread(INJECTED), (0, recorded, [])),
    }
    for form, (options, line, without) in forms.items():
        before, starts = kept(repo), repo.starts()
        with failing_git(repo, fails) as failed:
            if form == "done":
                got = repo.mark("done", "u1/green")
            else:
                got = repo.check_unit("u1", *options)
        if failed:
            assert got == (2, [], [line]), (form, failed, got)
            after = (kept(repo), repo.starts())
            assert after == (before, starts), (form, "it ran or it wrote")
        else:
            assert form not in made_by, (form, "the call was not made", got)
            assert got == without, (form, got)


def test_sc2_1_a_diff_that_git_cannot_make_is_never_a_pass(repo):
    """The loose object of the base's tree is gone: `git diff` fails, while
    `rev-parse` and `ls-files --others` answer as they should."""
    repo.config(g3=asking())  # no version command starts either
    repo.start()
    repo.run_unit()
    repo.write("app.py", APP2)
    tree = repo.git("rev-parse", "HEAD^{tree}")
    lost = repo.root / ".git" / "objects" / tree[:2] / tree[2:]
    lost.chmod(0o644)
    lost.unlink()
    for words, fails in (
        (("rev-parse", "--short", "--verify", "HEAD^{commit}"), False),
        (("ls-files", "--others", "--exclude-standard"), False),
        (("diff", "--name-only", "HEAD"), True),
    ):
        assert bool(run_git(repo.root, *words).returncode) == fails, words

    for reason in [done_reason(repo), *unit_reasons(repo)]:
        assert reason.startswith(("error: ", "fatal: ")), reason  # git's own line


def test_sc2_1_an_untracked_list_that_fails_is_never_a_pass(repo):
    repo.config(g3=asking())
    repo.start()
    repo.run_unit()
    repo.write("pkg/new.py", "NEW = 1\n")  # the untracked list alone shows it

    refused_for_that_call(repo, lists_untracked, EACH_FORM, "pkg/new.py")


CALLS = {  # the call: how its words are found, and the forms that must make it
    "the-base-id": (None, ["record"]),
    "head-for-the-record": (names("HEAD"), ["record"]),
    "head-as-the-base": (names("HEAD"), ["unit", "record"]),
    "the-diff": (diffs, EACH_FORM),
    "a-dropped-files-listing": (lists_a_path, []),
    "a-dropped-files-hash": (hashes_a_file, []),
    "a-dropped-files-copy-in-the-base": (reads_the_bases_copy, []),
}


@pytest.mark.parametrize("call", CALLS)
def test_sc2_1_a_git_call_of_the_read_that_fails_alone_gives_its_line(repo, call):
    fails, made_by = CALLS[call]
    repo.config(g3=asking())
    if call != "head-as-the-base":
        repo.start()
    fails = fails or names(repo.head())  # the base
    repo.run_unit()
    repo.write("docs/page.md", "another page\n")
    repo.commit()  # HEAD moves past the base
    file = "app.py"
    if call.startswith("a-dropped"):
        file = "pkg/mod.py"
        repo.git("rm", "-q", "--cached", file)
    repo.write(file, "CHANGED = 1\n")

    refused_for_that_call(repo, fails, made_by, file)


def nth(n: int):
    """The call of git that comes after `n` others."""
    count = itertools.count()
    return lambda words: next(count) == n


def test_sc2_1_no_git_call_of_the_read_goes_unchecked(repo):
    """Whatever the build starts: each call of git that a refused done, or a run
    without `--record`, makes is failed in its turn."""
    repo.config(g3=asking())
    repo.start()
    repo.run_unit()
    repo.git("rm", "-q", "--cached", "pkg/mod.py")  # it takes calls of its own
    repo.write("pkg/mod.py", "CHANGED = 1\n")
    done = f"u1 cannot finish green: its change cannot be read: {INJECTED}"
    refused = (2, [], [changed("pkg/mod.py")])
    passed = (0, [f"g3-green: {ID}/u1", ALL_DONE], [])

    for run, without, line in (
        (lambda: repo.mark("done", "u1/green"), refused, done),
        (repo.check_unit, passed, unread(INJECTED)),
    ):
        calls: list[list[str]] = []
        with failing_git(repo, calls.append):  # it takes none: they are listed
            assert run() == without
        assert calls, "no call of git"
        for n, words in enumerate(calls):
            before, starts = kept(repo), repo.starts()
            with failing_git(repo, nth(n)):
                got = run()
            assert got == (2, [], [line]), (words, got)
            after = (kept(repo), repo.starts())
            assert after == (before, starts), (words, "it ran or it wrote")


# === a path that git names and Python does not find, and a dropped file's listing =====

PASS_ON = """\
import json, os, subprocess, sys
words, gone, name, warning = json.loads(sys.argv[1])
hidden = getattr(subprocess, "CREATE_NO_WINDOW", 0)
done = subprocess.run(words, capture_output=True, creationflags=hidden)
if gone and os.path.exists(gone):
    os.remove(gone)
added = name + (chr(0) if "-z" in words else chr(10)) if name else ""
sys.stdout.buffer.write(done.stdout + added.encode())
sys.stderr.buffer.write(done.stderr + warning.encode())
sys.exit(done.returncode)
"""


@contextlib.contextmanager
def answering_git(repo: Repo, answers, gone="", adds="", warning=""):
    """Each call of git whose words `answers` takes runs as it is, and then:
    the file `gone` is removed, or the path `adds` joins its answer, so that the
    answer names a file which is not there; `warning` joins its stderr. Yields
    the words of those calls."""
    answered: list[list[str]] = []

    class Popen(subprocess.Popen):
        def __init__(self, args, *rest, **options):
            if isinstance(args, (list, tuple)):
                words = [os.fsdecode(word) for word in args]
                if Path(words[0]).stem.lower() == "git" and answers(words[1:]):
                    answered.append(words[1:])
                    plan = json.dumps([words, str(gone), adds, warning])
                    args = [sys.executable, "-S", "-c", PASS_ON, plan]
            super().__init__(args, *rest, **options)

    with repo.monkeypatch.context() as patch:
        patch.setattr(subprocess, "Popen", Popen)
        yield answered


def lists_the_dropped(words: list[str]) -> bool:
    """`git ls-files --others -- pkg/mod.py`."""
    named = any("mod.py" in word for word in words)
    return named and {"ls-files", "--others"} <= set(words)


GONE = {  # the path, and the call of git whose answer names it
    "an-untracked-name": ("pkg/new.py", lists_untracked),
    "a-changed-name": ("pkg/mod.py", diffs),
    "a-dropped-file": ("pkg/mod.py", lists_untracked),
    "a-dropped-and-ignored-file": ("pkg/mod.py", lists_the_dropped),
}


@pytest.mark.parametrize("case", GONE)
def test_sc2_1_a_path_that_git_names_and_python_does_not_find_is_not_deleted(
    repo, case
):
    """Git's answer names the path and nothing stands there for Python, as with a
    path past the system's limit. `null` would hide each later change to it. The
    ignored file is never there for Python: git's listing of its path says that
    it stands."""
    file, names_it = GONE[case]
    never_there = case == "a-dropped-and-ignored-file"
    repo.config(g3=asking())  # no version command starts either
    repo.run_unit()
    if case.startswith("a-dropped"):
        repo.git("rm", "-q", "--cached", file)
    if never_there:
        pass_over(repo, file)
        (repo.root / file).unlink()

    for options in (None, (), ("--record",)):  # None: the done of `green`
        if not never_there:
            repo.write(file, "CHANGED = 1\n")
        stand_in = {"adds": file} if never_there else {"gone": repo.root / file}
        before, starts = kept(repo), repo.starts()
        with answering_git(repo, names_it, **stand_in) as answered:
            if options is None:
                got = repo.mark("done", "u1/green")
            else:
                got = repo.check_unit("u1", *options)
        start = unread("")
        if options is None:
            start = "u1 cannot finish green: its change cannot be read: "
        code, out, err = got
        assert (code, out, len(err)) == (2, [], 1), (options, answered, got)
        assert err[0].startswith(start), (options, err)
        assert err[0][len(start) :].strip(), (options, "no reason follows")
        assert (kept(repo), repo.starts()) == (before, starts), (options, "it wrote")


@pytest.mark.parametrize("ignored", [False, True], ids=["listed", "ignored"])
def test_sc2_1_a_warning_of_a_dropped_files_listing_leaves_the_change_unread(
    repo, ignored
):
    warning = "warning: could not open directory 'pkg/': Permission denied"
    repo.config(g3=asking())
    repo.run_unit()
    if ignored:
        pass_over(repo, "pkg/mod.py")
    repo.git("rm", "-q", "--cached", "pkg/mod.py")
    repo.write("pkg/mod.py", "CHANGED = 1\n")

    for options in (None, (), ("--record",)):  # None: the done of `green`
        line = unread(warning)
        if options is None:
            line = f"u1 cannot finish green: its change cannot be read: {warning}"
        before, starts = kept(repo), repo.starts()
        says = warning + "\n"
        with answering_git(repo, lists_the_dropped, warning=says) as answered:
            if options is None:
                got = repo.mark("done", "u1/green")
            else:
                got = repo.check_unit("u1", *options)
        assert got == (2, [], [line]), (options, answered, got)
        assert (kept(repo), repo.starts()) == (before, starts), (options, "it wrote")


@pytest.mark.parametrize("ignored", [False, True], ids=["listed", "ignored"])
def test_sc2_1_each_listing_of_a_dropped_file_is_asked_for_with_lc_all_c(repo, ignored):
    repo.run_unit()
    if ignored:
        pass_over(repo, "pkg/mod.py")
    repo.git("rm", "-q", "--cached", "pkg/mod.py")  # it keeps the base's text
    trace = repo.tmp / "trace2"
    repo.monkeypatch.setenv("LC_ALL", "fr_FR.UTF-8")
    repo.monkeypatch.setenv("GIT_TRACE2_EVENT", str(trace))
    repo.monkeypatch.setenv("GIT_TRACE2_ENV_VARS", "LC_ALL")

    for read in (repo.green, repo.check_unit):
        trace.unlink(missing_ok=True)
        read()
        locales = untracked_lists_locale(trace)  # the whole list, and the file's
        assert len(locales) > 1 and set(locales) == {"C"}, locales


# === a dropped file and a deleted one, each behavior alone ===========================


@pytest.mark.parametrize("stands", ["heads-text", "the-bases-text"])
def test_sc2_2_a_dropped_file_is_compared_with_the_bases_copy_not_heads(repo, stands):
    """A commit after the base makes the two copies differ."""
    committed = "COMMITTED = 1\n"
    repo.start()
    repo.write("pkg/mod.py", committed)
    repo.commit()
    if stands == "the-bases-text":
        repo.write("pkg/mod.py", MOD)
    repo.git("rm", "-q", "--cached", "pkg/mod.py")

    repo.run_unit()

    files = {"pkg/mod.py": sha(committed)} if stands == "heads-text" else {}
    assert repo.records()[-1]["files"] == files
    repo.green()


@pytest.mark.parametrize("stands", ["the-bases-text", "new-text"])
def test_sc2_2_each_dropped_file_is_listed_by_its_path_not_the_first_alone(
    repo, stands
):
    """Git's ignore list holds all three, so the listing of its own path is all
    that says that each one stands."""
    texts = {"app.py": APP, "pkg/mod.py": MOD, "pkg/other.py": OTHER}
    repo.write(".git/info/exclude", "".join(f"{file}\n" for file in texts))
    if stands == "new-text":
        texts = {file: f"NEW = '{file}'\n" for file in texts}
        for file, text in texts.items():
            repo.write(file, text)
    repo.git("rm", "-q", "--cached", *texts)

    repo.run_unit()

    if stands == "new-text":
        files = {file: sha(text) for file, text in texts.items()}
        assert repo.records()[-1]["files"] == files
        repo.green()
        return
    assert repo.records()[-1]["files"] == {}
    repo.green()
    for file, text in texts.items():
        repo.write(file, "LATER = 1\n")
        repo.held(changed(file))
        repo.write(file, text)


IN_ITS_PLACE = {  # what stands where git reports a file deleted: the other files
    "a-folder-with-an-ignored-file": {},
    "a-folder-with-an-untracked-file": {"pkg/mod.py/new.py": "NEW = 1\n"},
    "the-other-case-of-its-name": {"pkg/Mod.py": MOD},
    "a-file-of-a-repository-of-its-own": {},
}


@pytest.mark.parametrize("case", IN_ITS_PLACE)
def test_sc2_2_a_deleted_path_is_null_whatever_stands_in_its_place(repo, case):
    """Git reports the path deleted and no listing names it. On a system that
    takes `Mod.py` for `mod.py`, and in a folder that became a repository, Python
    still finds a file there."""
    file = "pkg/mod.py"
    if case == "a-file-of-a-repository-of-its-own":
        file = "sub/mod.py"  # the one file of its folder that git tracks
        repo.write(file, MOD)
        repo.commit()
    repo.start()
    if case == "a-file-of-a-repository-of-its-own":
        repo.git("rm", "-q", "--cached", file)
        git_ok(repo.root / "sub", "init", "-q", "--template=")
    elif case == "the-other-case-of-its-name":
        repo.git("mv", file, "pkg/Mod.py")
    else:
        (repo.root / file).unlink()
        inside = "ignored.py" if "ignored" in case else "new.py"
        repo.write(f"{file}/{inside}", "NEW = 1\n")
    said = repo.git("diff", "--name-status", "--no-renames", "HEAD", "--")
    assert f"D\t{file}" in said.splitlines(), said

    repo.run_unit()

    others = {name: sha(text) for name, text in IN_ITS_PLACE[case].items()}
    assert repo.records()[-1]["files"] == {file: None, **others}
    repo.green()


# === a path past 260 characters, on Windows ==========================================

WINDOWS = pytest.mark.skipif(sys.platform != "win32", reason="Windows' path limit")
# Past 260 characters from any root. The long name stands in a folder that git
# opens, so git says nothing about it; the long folder is one that git cannot open.
LONG = "x" * 240 + ".py"
DEEP = "/".join(["d" * 60] * 5) + "/x.py"
OLD_TEXT = "OLD = 1\n"
NEW_TEXT = "NEW = 22\n"
LATER_TEXT = "LATER = 333\n"


def extended(path: Path) -> str:
    """The form of a path that Windows takes at any length."""
    return "\\\\?\\" + str(path)


@pytest.fixture
def long_repo(repo):
    """core.longpaths is false here, whatever the user's own setting."""
    repo.git("config", "core.longpaths", "false")
    assert min(len(str(repo.root / rel)) for rel in (LONG, DEEP)) > 260
    yield repo
    shutil.rmtree(extended(repo.root / DEEP.split("/")[0]), ignore_errors=True)
    with contextlib.suppress(OSError):
        os.remove(extended(repo.root / LONG))


def put_long(repo: Repo, text: str, rel: str = LONG) -> None:
    path = Path(extended(repo.root / rel))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def long_git(repo: Repo, *args: str) -> None:
    repo.git("-c", "core.longpaths=true", *args)


def commit_long(repo: Repo, rel: str = LONG) -> None:
    long_git(repo, "add", "--", rel)
    long_git(repo, "commit", "-q", "--no-verify", "-m", "a long path")


def python_opens(repo: Repo, rel: str) -> bool:
    """Whether Python opens the long path by its plain name: a setting of
    Windows."""
    try:
        (repo.root / rel).read_bytes()
    except OSError:
        return False
    return True


def held_by_the_long_file(repo: Repo, rel: str = LONG) -> None:
    """The long file holds NEW_TEXT and is in the change. Where Python opens it,
    a run records its hash and a later edit gives message 7. Where not, the
    change cannot be read, before the edit and after it. `green` never ends on
    the edit."""
    if python_opens(repo, rel):
        repo.run_unit()
        assert repo.records()[-1]["files"] == {rel: sha(NEW_TEXT)}
        repo.green()
        put_long(repo, LATER_TEXT, rel)
        repo.held(changed(rel))
        return
    for text in (NEW_TEXT, LATER_TEXT):
        put_long(repo, text, rel)
        assert done_reason(repo).strip()
        for reason in unit_reasons(repo):
            assert reason.strip()


@WINDOWS
@pytest.mark.parametrize(
    "case, rel",
    [
        ("untracked", LONG),
        ("added", LONG),
        ("committed", LONG),
        ("added", DEEP),
    ],
    ids=["untracked", "in-the-index", "committed", "in-a-long-folder"],
)
def test_sc2_2_a_new_code_file_past_260_characters_is_in_the_change(
    long_repo, case, rel
):
    repo = long_repo
    repo.start()
    repo.run_unit()  # a clean run from before the file
    put_long(repo, NEW_TEXT, rel)
    if case == "added":
        long_git(repo, "add", "--", rel)
    elif case == "committed":
        commit_long(repo, rel)

    held_by_the_long_file(repo, rel)


@WINDOWS
def test_sc2_2_a_tracked_file_past_260_characters_is_not_deleted_while_it_stands(
    long_repo,
):
    repo = long_repo
    put_long(repo, OLD_TEXT)
    commit_long(repo)  # it stands at the base
    repo.start()

    repo.run_unit()

    assert repo.records()[-1]["files"] == {}
    repo.green()
    put_long(repo, NEW_TEXT)
    held_by_the_long_file(repo)


@WINDOWS
@pytest.mark.parametrize("stands", ["the-bases-text", "new-text"])
def test_sc2_2_a_dropped_file_past_260_characters_is_read_from_the_tree(
    long_repo, stands
):
    repo = long_repo
    put_long(repo, OLD_TEXT)
    commit_long(repo)
    repo.start()
    repo.run_unit()
    if stands == "new-text":
        put_long(repo, NEW_TEXT)
    long_git(repo, "rm", "-q", "--cached", "--", LONG)

    if stands == "new-text":
        held_by_the_long_file(repo)
    elif python_opens(repo, LONG):
        repo.run_unit()
        assert repo.records()[-1]["files"] == {}
        repo.green()
        put_long(repo, LATER_TEXT)
        repo.held(changed(LONG))
    else:
        assert done_reason(repo).strip()
        for reason in unit_reasons(repo):
            assert reason.strip()


def long_paths_settings(trace: Path) -> list[tuple[list[str], str | None]]:
    """Each start of git: its words and the core.longpaths it ended up with."""
    text = trace.read_text("utf-8", errors="replace")
    events = [json.loads(line) for line in text.splitlines()]
    said = {
        e["sid"]: e["value"]
        for e in events
        if e["event"] == "def_param" and e["param"].lower() == "core.longpaths"
    }  # the last value that git read is the one in force
    return [(e["argv"], said.get(e["sid"])) for e in events if e["event"] == "start"]


@WINDOWS
def test_sc2_2_each_git_call_of_the_read_sets_core_longpaths(long_repo):
    repo = long_repo
    repo.start()
    repo.run_unit()
    repo.git("rm", "-q", "--cached", "pkg/mod.py")  # it takes calls of its own
    repo.write("pkg/mod.py", "CHANGED = 1\n")
    trace = repo.tmp / "trace2"
    repo.monkeypatch.setenv("GIT_TRACE2_EVENT", str(trace))
    repo.monkeypatch.setenv("GIT_TRACE2_CONFIG_PARAMS", "core.longpaths")

    for read in (
        lambda: repo.held(changed("pkg/mod.py")),
        repo.check_unit,
        repo.run_unit,
    ):
        trace.unlink(missing_ok=True)
        read()
        calls = long_paths_settings(trace)
        assert calls, "no call of git"
        unset = [words for words, value in calls if value != "true"]
        assert not unset, unset


# === more dropped paths than one command line holds ==================================

# 200 paths of 337 characters, no part of one past 255. All of them together, and any
# 100 of them, pass the 32,767 characters of a command line on Windows.
FOLDER = "m" * 100
MANY = [f"{FOLDER}/{n:03}{'f' * 230}.py" for n in range(200)]


def test_sc2_2_dropped_paths_past_a_command_line_are_each_asked_about(repo):
    """Two files stand, the first and the last dropped path in git's order. Git
    ignores both, so the listing of its own path is all that says that each one
    stands. The 200 between them never stand on the disk, and their folder
    stands."""
    first, last = f"{FOLDER}/a.py", f"{FOLDER}/z.py"
    paths = [first, *MANY, last]
    blob = repo.git("rev-parse", "HEAD:app.py")
    subprocess.run(
        ["git", "-c", "core.longpaths=true", "update-index", "--add", "--index-info"],
        cwd=repo.root,
        input="".join(f"100644 {blob}\t{path}\n" for path in paths).encode(),
        check=True,
        capture_output=True,
        timeout=60,
        creationflags=NO_WINDOW,
    )
    long_git(repo, "commit", "-q", "--no-verify", "-m", "many long paths")
    repo.start()
    long_git(repo, "rm", "-r", "-q", "--cached", FOLDER)
    texts = {first: "NEW = 'first'\n", last: "NEW = 'last'\n"}
    for file, text in texts.items():
        repo.write(file, text)
    repo.write(".git/info/exclude", f"{first}\n{last}\n")
    trace = repo.tmp / "trace2"
    repo.monkeypatch.setenv("GIT_TRACE2_EVENT", str(trace))

    repo.run_unit()

    repo.monkeypatch.delenv("GIT_TRACE2_EVENT")
    hashes = {file: sha(text) for file, text in texts.items()}
    assert repo.records()[-1]["files"] == {**dict.fromkeys(MANY), **hashes}
    events = map(json.loads, trace.read_text("utf-8", errors="replace").splitlines())
    asked = [
        word
        for e in events
        if e["event"] == "start" and "--others" in e["argv"]
        for word in e["argv"]
    ]
    unasked = [path for path in paths if not any(w.endswith(path) for w in asked)]
    assert not unasked, (len(unasked), unasked[:2])
    repo.green()
    repo.write(last, "LATER = 1\n")
    repo.held(changed(last))


# === a folder that is gone from under a standing one ==================================

# Git's words, under LC_ALL=C, for a path it is asked about in such a folder.
GONE_FOLDER = "warning: could not open directory '{}/': No such file or directory"


def remove_folder(repo: Repo, folder: str) -> None:
    """A folder under `pkg/`, which stands, is removed with its files. Git, asked
    about one of them, warns that the folder is gone and ends on exit 0."""
    shutil.rmtree(repo.root / folder)
    listed = run_git(
        repo.root,
        "ls-files",
        "--others",
        "--",
        f"{folder}/x.py",
        env={**os.environ, "LC_ALL": "C"},
    )
    said = listed.stderr.decode("utf-8", "replace").splitlines()
    assert (listed.returncode, said) == (0, [GONE_FOLDER.format(folder)]), said


@pytest.mark.parametrize(
    "folder, committed",
    [("pkg/o'neil é", False), ("pkg/sub", True)],
    ids=["in-the-tree-with-a-quote-in-its-name", "committed"],
)
def test_sc2_1_a_unit_that_removes_a_folder_under_a_standing_one_ends_green(
    repo, folder, committed
):
    files = [f"{folder}/x.py", f"{folder}/y.py"]
    for file in files:
        repo.write(file, "X = 1\n")
    repo.commit()
    repo.start()
    remove_folder(repo, folder)
    if committed:
        repo.commit()

    repo.run_unit()

    assert repo.records()[-1]["result"] == "clean"
    assert repo.records()[-1]["files"] == dict.fromkeys(files)
    repo.green()


@pytest.mark.parametrize(
    "other",
    [
        "warning: could not open directory 'pkg/': Permission denied",
        "warning: could not stat 'pkg/sub/x.py': No such file or directory",
    ],
    ids=["permission-denied", "another-text"],
)
def test_sc2_1_another_warning_after_a_gone_folders_line_still_refuses(repo, other):
    """Git's own line for the gone folder comes first in the call's stderr."""
    repo.config(g3=asking())  # no version command starts either
    repo.write("pkg/sub/x.py", "X = 1\n")
    repo.commit()
    repo.start()
    remove_folder(repo, "pkg/sub")
    repo.run_unit()
    says = f"{other}\nwarning: and one more\n"

    def lists_the_gone(words: list[str]) -> bool:
        asks = {"ls-files", "--others"} <= set(words)
        return asks and any(word.endswith("pkg/sub/x.py") for word in words)

    for options in (None, (), ("--record",)):  # None: the done of `green`
        line = unread(other)
        if options is None:
            line = f"u1 cannot finish green: its change cannot be read: {other}"
        before, starts = kept(repo), repo.starts()
        with answering_git(repo, lists_the_gone, warning=says) as answered:
            if options is None:
                got = repo.mark("done", "u1/green")
            else:
                got = repo.check_unit("u1", *options)
        assert got == (2, [], [line]), (options, answered, got)
        assert (kept(repo), repo.starts()) == (before, starts), (options, "it wrote")


def test_sc2_1_a_gone_folder_in_the_list_of_all_untracked_files_still_refuses(repo):
    """The one exception is for the listing of the dropped paths."""
    repo.config(g3=asking())
    repo.write("pkg/sub/x.py", "X = 1\n")
    repo.commit()
    repo.start()
    remove_folder(repo, "pkg/sub")
    repo.run_unit()
    warning = GONE_FOLDER.format("pkg/sub")

    for options in (None, (), ("--record",)):  # None: the done of `green`
        line = unread(warning)
        if options is None:
            line = f"u1 cannot finish green: its change cannot be read: {warning}"
        before, starts = kept(repo), repo.starts()
        says = warning + "\n"
        with answering_git(repo, lists_untracked, warning=says) as answered:
            if options is None:
                got = repo.mark("done", "u1/green")
            else:
                got = repo.check_unit("u1", *options)
        assert got == (2, [], [line]), (options, answered, got)
        assert (kept(repo), repo.starts()) == (before, starts), (options, "it wrote")


def test_sc2_2_with_a_folder_gone_a_dropped_file_that_stands_is_still_read(repo):
    """One dropped file before the gone folder in git's order and one after it,
    both ignored, so the listing of its own path is all that says it stands."""
    repo.write("pkg/a_sub/x.py", "X = 1\n")
    repo.commit()
    repo.start()
    texts = {"app.py": "NEW = 'app'\n", "pkg/mod.py": "NEW = 'mod'\n"}
    repo.write(".git/info/exclude", "".join(f"{file}\n" for file in texts))
    repo.git("rm", "-q", "--cached", *texts)
    for file, text in texts.items():
        repo.write(file, text)
    remove_folder(repo, "pkg/a_sub")

    repo.run_unit()

    hashes = {file: sha(text) for file, text in texts.items()}
    assert repo.records()[-1]["files"] == {**hashes, "pkg/a_sub/x.py": None}
    repo.green()
    repo.write("pkg/mod.py", "LATER = 1\n")
    repo.held(changed("pkg/mod.py"))


SUB = "SUB = 1\n"  # the text of pkg/sub/x.py at the base


def folder_renamed(repo: Repo) -> dict:
    os.rename(repo.root / "pkg/sub", repo.root / "pkg/sub2")
    return {"pkg/sub/x.py": None, "pkg/sub2/x.py": sha(SUB)}


def file_replaced_by_a_folder(repo: Repo) -> dict:
    (repo.root / "pkg/sub/x.py").unlink()
    repo.write("pkg/sub/x.py/new.py", "NEW = 1\n")
    return {"pkg/sub/x.py": None, "pkg/sub/x.py/new.py": sha("NEW = 1\n")}


def outer_folder_removed(repo: Repo) -> dict:
    shutil.rmtree(repo.root / "pkg")
    return {"pkg/mod.py": None, "pkg/other.py": None, "pkg/sub/x.py": None}


def folder_replaced_by_a_file(repo: Repo) -> dict:
    """Git, asked about a file of the folder, says `Not a directory`."""
    shutil.rmtree(repo.root / "pkg/sub")
    repo.write("pkg/sub", "a file where a folder stood\n")
    listed = run_git(
        repo.root,
        *("ls-files", "--others", "--", "pkg/sub/x.py"),
        env={**os.environ, "LC_ALL": "C"},
    )
    said = listed.stderr.decode("utf-8", "replace").splitlines()
    line = "warning: could not open directory 'pkg/sub/': Not a directory"
    assert (listed.returncode, said) == (0, [line]), said
    return {"pkg/sub/x.py": None}


MOVES = [folder_renamed, file_replaced_by_a_folder, outer_folder_removed]
MOVES += [folder_replaced_by_a_file]


@pytest.mark.parametrize("move", MOVES, ids=lambda move: move.__name__)
def test_sc2_1_a_unit_that_moves_or_replaces_a_folder_or_a_file_ends_green(repo, move):
    repo.write("pkg/sub/x.py", SUB)
    repo.commit()
    repo.start()
    files = move(repo)

    repo.run_unit()

    assert repo.records()[-1]["files"] == files
    repo.green()
