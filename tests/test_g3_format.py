"""The formatter and the analyzer of this repository (g3-implementation, unit
gi2-format): `ruff.toml`, the pinned version, `.ruff_cache/` in `.gitignore` and
`.git-blame-ignore-revs`.

The tests run ruff and git and read what they do. ruff runs with `--no-cache`,
so a run writes nothing into the tree. No test reads this repository's history:
SC5.2 runs on a repository that the test makes.

The ignore file names the layout commit, so its two tests stay red until the
last commit of the unit.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
PIN = REPO / "ruff.toml"
IGNORE = REPO / ".git-blame-ignore-revs"

FOLDERS = (
    ".github/scripts",
    "herdr",
    "hooks",
    "skills/sdlc",
    "taskcontract",
    "tests",
    "workflows/tools",
)
CHOSEN = "E4,E7,E9,F,B,PLE,RUF100"
VERSION = "0.15.17"
WITH_PIN = ("--config", "ruff.toml")
PROBE = "taskcontract/probe.py"

SHA = re.compile(r"[0-9a-f]{40}")
TURN_ON = "git config blame.ignoreRevsFile .git-blame-ignore-revs"


def ruff(*words: str, cwd: Path = REPO, stdin: bytes = b""):
    """One run of ruff: (exit code, stdout, stderr), the outputs as bytes."""
    done = subprocess.run(
        [sys.executable, "-P", "-m", "ruff", *words],
        cwd=cwd,
        input=stdin,
        capture_output=True,
        timeout=60,
    )
    return done.returncode, done.stdout, done.stderr


def shown(out: bytes, err: bytes) -> str:
    return (out + err).decode("utf-8", "replace")


def python_files() -> set[Path]:
    """Each Python file of the seven folders on disk, from the root."""
    return {
        path.relative_to(REPO)
        for folder in FOLDERS
        for path in (REPO / folder).rglob("*.py")
        if "__pycache__" not in path.parts
    }


def git(root: Path, *words: str) -> subprocess.CompletedProcess:
    """git with no config of this machine's user or system."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return subprocess.run(
        ["git", *words],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )


def done_git(root: Path, *words: str) -> str:
    done = git(root, *words)
    assert done.returncode == 0, f"git {words}: {done.stderr}"
    return done.stdout


def made_repository(root: Path) -> Path:
    root.mkdir()
    done_git(root, "init", "-q")
    done_git(root, "config", "user.name", "Made")
    done_git(root, "config", "user.email", "made@example.invalid")
    return root


def commit(root: Path, content: bytes) -> str:
    (root / "code.py").write_bytes(content)
    done_git(root, "add", "code.py")
    done_git(root, "commit", "-q", "-m", "change")
    return done_git(root, "rev-parse", "HEAD").strip()


def blamed(root: Path) -> list[str]:
    """The commit that `git blame` names for each line of `code.py`."""
    out = done_git(root, "blame", "--porcelain", "code.py")
    return re.findall(r"(?m)^([0-9a-f]{40}) \d+ \d+", out)


def test_sc5_2_git_blame_shows_the_commit_before_the_layout(tmp_path):
    assert IGNORE.is_file(), "there is no .git-blame-ignore-revs at the root"
    text = IGNORE.read_text(encoding="utf-8")
    lines = text.splitlines()
    shas = [line for line in lines if SHA.fullmatch(line)]
    assert len(shas) == 1, f"the file names {len(shas)} commits"
    commands = [
        found
        for line in lines
        if line.startswith("#")
        for found in re.findall(r"git config blame\.ignoreRevsFile [^\s`'\"]+", line)
    ]
    assert commands == [TURN_ON]

    root = made_repository(tmp_path / "made")
    first = commit(root, b'total = add( 1,2 )\nlabel = "old"\n')
    layout = commit(root, b'total = add(1, 2)\nlabel = "old"\n')
    words = commit(root, b'total = add(1, 2)\nlabel = "new"\n')
    assert blamed(root) == [layout, words], "without the file, blame names the layout"

    (root / IGNORE.name).write_bytes(text.replace(shas[0], layout).encode("utf-8"))
    done_git(root, *commands[0].split()[1:])
    assert blamed(root) == [first, words]


def test_sc5_2_the_ignore_file_names_one_full_commit():
    assert IGNORE.is_file(), "there is no .git-blame-ignore-revs at the root"
    lines = IGNORE.read_text(encoding="utf-8").splitlines()
    wrong = [
        line
        for line in lines
        if line.strip() and not line.startswith("#") and not SHA.fullmatch(line)
    ]
    assert wrong == [], "a line is blank, a comment or one full sha"
    shas = [line for line in lines if SHA.fullmatch(line)]
    assert len(shas) == 1, f"the file names {len(shas)} commits"
    assert shas[0] != "0" * 40
    assert any(TURN_ON in line for line in lines if line.startswith("#")), (
        f"no comment gives the command: {TURN_ON}"
    )


@pytest.mark.parametrize(
    "words",
    [("format", "--check"), ("check",)],
    ids=["formatter", "analyzer"],
)
def test_each_verify_command_passes_on_this_repository(words):
    code, out, err = ruff(*words, "--no-cache", *WITH_PIN, ".")
    assert code == 0, shown(out, err)


def test_the_pin_reads_each_python_file_of_the_seven_folders_and_no_other(tmp_path):
    code, out, err = ruff("check", "--show-files", "--no-cache", *WITH_PIN, ".")
    assert code == 0, shown(out, err)
    listed = {
        Path(line).resolve().relative_to(REPO)
        for line in out.decode("utf-8").splitlines()
        if line.strip()
    }
    on_disk = python_files()
    assert on_disk
    assert listed == on_disk

    # A copy of the pin, over one bad file at each real path and at new ones.
    copy = (tmp_path / "copy").resolve()
    inside = on_disk | {Path(folder) / "zz_probe.py" for folder in FOLDERS}
    inside.add(Path("tests/zz_deeper/zz_probe.py"))
    outside = {
        Path(name)
        for name in (
            "zz_probe.py",
            ".claude/workflows/zz_probe.py",
            "docs/zz_probe.py",
            "skills/zz_probe.py",
            "workflows/zz_probe.py",
        )
    }
    for path in inside | outside:
        (copy / path).parent.mkdir(parents=True, exist_ok=True)
        (copy / path).write_bytes(b"import os\nx=1\n")
    shutil.copyfile(PIN, copy / "ruff.toml")

    words = ("check", "--no-cache", "--output-format", "json", *WITH_PIN, ".")
    code, out, err = ruff(*words, cwd=copy)
    assert code == 1, shown(out, err)
    found = json.loads(out)
    assert {Path(f["filename"]).resolve().relative_to(copy) for f in found} == inside
    assert {f["code"] for f in found} == {"F401"}

    code, out, err = ruff("format", "--check", "--no-cache", *WITH_PIN, ".", cwd=copy)
    assert code == 1, shown(out, err)
    lead = "Would reformat: "
    changed = {
        (copy / line.removeprefix(lead)).resolve().relative_to(copy)
        for line in out.decode("utf-8").splitlines()
        if line.startswith(lead)
    }
    assert changed == inside


STDIN = ("--stdin-filename", PROBE, "-")


@pytest.mark.parametrize(
    ("target", "program", "codes"),
    [
        (STDIN, b"import os, sys\nprint(os, sys)\n", ["E401"]),
        (STDIN, b"l = 1\n", ["E741"]),
        # E9 holds a file that cannot be read, so this one is not there.
        (("taskcontract/zz_not_there.py",), b"", ["E902"]),
        (STDIN, b"import os\n", ["F401"]),
        (STDIN, b"print(zip([], []))\n", ["B905"]),
        (STDIN, b'__all__ = "a"\n', ["PLE0605"]),
        (STDIN, b"print()  # noqa: E711\n", ["RUF100"]),
        (STDIN, b'assert __name__\nprint("' + b"a" * 100 + b'")\n', []),
        (STDIN, b"match 1:\n    case _:\n        pass\n", []),
        (
            STDIN,
            b"try:\n    pass\nexcept* ValueError:\n    pass\n",
            ["invalid-syntax"],
        ),
    ],
    ids=[
        "E4",
        "E7",
        "E9",
        "F",
        "B",
        "PLE",
        "RUF100",
        "no-chosen-rule",
        "python-3.10-syntax",
        "python-3.11-syntax",
    ],
)
def test_the_pin_reports_what_its_rules_and_target_catch(target, program, codes):
    assert PIN.is_file(), "there is no ruff.toml at the root"
    words = ("check", "--no-cache", "--output-format", "json", *WITH_PIN, *target)
    code, out, err = ruff(*words, stdin=program)
    assert code == (1 if codes else 0), shown(out, err)
    assert [finding["code"] for finding in json.loads(out)] == codes


def settings(*words: str) -> tuple[list[str], str]:
    """The rules that are on, and the per-file ignores, as ruff resolves them."""
    code, out, err = ruff(
        "check", "--show-settings", "--no-cache", *words, "taskcontract/__init__.py"
    )
    assert code == 0, shown(out, err)
    text = out.decode("utf-8", "replace").replace("\r\n", "\n")
    rules = re.search(r"(?ms)^linter\.rules\.enabled = \[\n(.*?)^\]", text)
    ignores = re.search(r"(?m)^linter\.per_file_ignores = .*$", text)
    assert rules and ignores, text
    return rules[1].splitlines(), ignores[0]


def test_the_pin_turns_on_each_rule_of_the_chosen_sets_and_ignores_none():
    pinned = settings(*WITH_PIN)
    chosen = settings("--isolated", "--target-version", "py310", "--select", CHOSEN)
    assert chosen[1] == "linter.per_file_ignores = {}"
    assert pinned == chosen


def test_the_pin_the_test_extra_and_the_installed_ruff_hold_one_version():
    assert PIN.is_file(), "there is no ruff.toml at the root"
    pin = PIN.read_text(encoding="utf-8")
    required = re.findall(r"(?m)^required-version\s*=\s*[\"']([^\"']*)[\"']", pin)
    assert required == [f"=={VERSION}"]

    project = (REPO / "pyproject.toml").read_text(encoding="utf-8")
    extra = re.search(r"(?m)^test\s*=\s*\[([^\]]*)\]", project)
    assert extra, "pyproject.toml has no test extra"
    held = [
        name
        for name in re.findall(r"[\"']([^\"']*)[\"']", extra[1])
        if re.match(r"ruff\b", name)
    ]
    assert held == [f"ruff=={VERSION}"]

    code, out, err = ruff("--version")
    assert (code, out.decode("utf-8").split()) == (0, ["ruff", VERSION]), shown(
        out, err
    )


def test_the_layout_is_the_formatters_default():
    assert PIN.is_file(), "there is no ruff.toml at the root"

    def formatted(source: bytes) -> bytes:
        words = ("format", "--no-cache", *WITH_PIN, *STDIN)
        code, out, err = ruff(*words, stdin=source)
        assert code == 0, shown(out, err)
        return out

    at_88 = b'print("' + b"a" * 79 + b'")\n'
    at_89 = b'print("' + b"a" * 80 + b'")\n'
    assert formatted(at_88) == at_88
    assert formatted(at_89) == b'print(\n    "' + b"a" * 80 + b'"\n)\n'


def test_git_leaves_out_the_cache_of_the_analyzer(tmp_path):
    root = made_repository(tmp_path / "made")
    shutil.copyfile(REPO / ".gitignore", root / ".gitignore")
    cached = root / ".ruff_cache" / VERSION / "entry"
    cached.parent.mkdir(parents=True)
    cached.write_bytes(b"x")
    done = git(
        root,
        "-c",
        f"core.excludesFile={tmp_path / 'none'}",
        "check-ignore",
        "-q",
        cached.relative_to(root).as_posix(),
    )
    assert done.returncode == 0, ".gitignore does not leave out .ruff_cache/"
