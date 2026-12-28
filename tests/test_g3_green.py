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

import hashlib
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
