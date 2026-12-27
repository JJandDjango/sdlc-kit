"""`g3-check` over the whole tree (g3-implementation, unit gi1-declaration).

Each test makes a small repository: `.sdlc/config.yaml` and one short Python
program that stands for every tool. The program writes a line to a log outside
the repository each time it starts, and its words say what it does:
`say=TEXT` prints on stdout, `warn=TEXT` on stderr, `exit=N` sets the exit
code, and `stdin` fails when anything can be read from standard input.

Only the command line is driven. `taskcontract.g3` is never imported.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import taskcontract
from taskcontract import g1
from taskcontract.__main__ import main

REPO = Path(__file__).resolve().parent.parent
PACKAGE_HOME = Path(taskcontract.__file__).resolve().parent.parent
PROFILES = REPO / "taskcontract" / "data" / "g3-profiles.yaml"
DOTNET_JSON = (
    REPO / "skills" / "sdlc" / "templates" / "profiles" / "dotnet" / "profile.json"
)

CONDITIONS = ("G3.1", "G3.2", "G3.3")
REFUSAL = "g3-check: .sdlc/config.yaml cannot be read: "
NONE = {"none": "no tool here"}
BACKSLASH = chr(92)

TOOL = """\
import json, os, sys
with open(__LOG__, "a", encoding="utf-8") as log:
    log.write(json.dumps({"words": sys.argv[1:], "file": sys.argv[0], "cwd": os.getcwd()}) + chr(10))
words = sys.argv[1:]
if "stdin" in words and sys.stdin.buffer.read():
    sys.exit(1)
code = 0
for word in words:
    key, _, value = word.partition("=")
    if key == "say":
        print(value, flush=True)
    elif key == "warn":
        print(value, file=sys.stderr, flush=True)
    elif key == "exit":
        code = int(value)
sys.exit(code)
"""


class Repo:
    def __init__(self, tmp_path: Path):
        self.root = tmp_path / "repo"
        self.log = tmp_path / "log.jsonl"
        (self.root / ".sdlc").mkdir(parents=True)
        self.tool_text = TOOL.replace("__LOG__", repr(str(self.log)))
        (self.root / "tool.py").write_text(self.tool_text, encoding="utf-8")

    def cmd(self, name: str, *words: str) -> list[str]:
        return [sys.executable, "tool.py", name, *words]

    def raw(self, text: str) -> None:
        (self.root / ".sdlc" / "config.yaml").write_bytes(text.encode("utf-8"))

    def config(self, g3=None, **other) -> None:
        document = dict(other)
        if g3 is not None:
            document["g3"] = g3
        self.raw(yaml.safe_dump(document, sort_keys=False))

    def three(self, one=None, two=None, three=None, **other) -> None:
        """A `g3` block with all three conditions; a missing one is a none."""
        entries = (one, two, three)
        self.config(
            {
                c: NONE if e is None else e
                for c, e in zip(CONDITIONS, entries, strict=True)
            },
            **other,
        )

    def runs(self) -> list[dict]:
        if not self.log.exists():
            return []
        return [
            json.loads(line)
            for line in self.log.read_text(encoding="utf-8").splitlines()
        ]

    def ran(self) -> list[str]:
        """The first word of each start of the tool, in order."""
        return [run["words"][0] for run in self.runs()]


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path)


@pytest.fixture
def check(repo, monkeypatch, capsysbinary):
    """Run `g3-check` in this process: (exit code, stdout bytes, stderr bytes)."""

    def run():
        monkeypatch.chdir(repo.root)
        try:
            code = main(["g3-check"])
        except SystemExit as stop:  # argparse refused the words
            code = stop.code
        out, err = capsysbinary.readouterr()
        return code, out, err

    return run


def child(repo: Repo, env: dict | None = None, **more) -> subprocess.CompletedProcess:
    """`g3-check` as its own process, on the package under test."""
    environment = dict(os.environ, **(env or {}))
    old = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = str(PACKAGE_HOME) + (os.pathsep + old if old else "")
    return subprocess.run(
        [sys.executable, "-m", "taskcontract", "g3-check"],
        cwd=repo.root,
        env=environment,
        capture_output=True,
        timeout=60,
        **more,
    )


def report(result, code: int) -> list[str]:
    """The stdout lines of a call that ended with `code` and nothing on stderr."""
    got, out, err = result
    assert (got, err.decode("utf-8", "replace")) == (code, "")
    return out.decode("utf-8", "replace").splitlines()


def refused(result, fault: str) -> None:
    code, out, err = result
    assert (code, out, err.decode("utf-8", "replace").splitlines()) == (
        2,
        b"",
        [REFUSAL + fault],
    )


def system_reason(argv: list[str], cwd: Path) -> str:
    """The system's words for why `argv`, a program that is not there, cannot start."""
    try:
        subprocess.run(
            argv, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, timeout=60
        )
    except OSError as error:
        assert error.strerror
        return error.strerror
    raise AssertionError(f"{argv} started")


def entry(
    verify, tool="fmt", files=("fmt.toml",), version=None, ask=None, **more
) -> dict:
    """One condition's declaration: `version` is the pin's, `ask` the command that reads it."""
    pin = {"tool": tool, "files": list(files)}
    if version is not None:
        pin["version"] = version
    declared = {"verify": verify, "pin": pin}
    if ask is not None:
        declared["version"] = ask
    declared.update(more)
    return declared


def failed(condition: str, argv: list[str]) -> str:
    return f"{condition}: {' '.join(argv)} failed"


def wrong_version(condition: str, tool: str, found: str, version: str) -> str:
    return f"{condition}: {tool} is at version {found}, and its pin says {version}"


def no_command(condition: str) -> str:
    return f"{condition}: no command is declared; declare one, or declare none with a reason"


def declared_none(condition: str, reason: str = NONE["none"]) -> str:
    return f"{condition}: declared none: {reason}"


def no_reason(condition: str) -> str:
    return f"{condition}: none is declared with no reason"


def left_out(condition: str, path: str) -> str:
    return f"{condition}: {path} is left out with no reason"


def status(one: str, two: str, three: str) -> str:
    return f"G3.1 {one}, G3.2 {two}, G3.3 {three}"


# --- SC1.1: each verify command, once, over the whole tree ------------------


def test_sc1_1_each_verify_command_runs_once_from_the_root_and_the_run_is_green(
    repo, check
):
    repo.three(
        entry(repo.cmd("layout", "say=NOT-SHOWN-1")),
        entry(repo.cmd("lint", "warn=NOT-SHOWN-2")),
        entry(repo.cmd("types", "say=NOT-SHOWN-3")),
        active_gates=["G0"],
    )

    lines = report(check(), 0)

    assert lines == ["g3-green: the whole tree", status("done", "done", "done")]
    assert sorted(repo.ran()) == ["layout", "lint", "types"]
    assert [Path(run["cwd"]).resolve() for run in repo.runs()] == [
        repo.root.resolve()
    ] * 3


@pytest.mark.parametrize("sharing", [("G3.2", "G3.3"), ("G3.1", "G3.3"), CONDITIONS])
def test_sc1_1_a_verify_command_shared_by_conditions_runs_once(repo, check, sharing):
    shared = entry(repo.cmd("shared"))
    repo.config({c: shared if c in sharing else NONE for c in CONDITIONS})

    lines = report(check(), 0)

    assert lines[0] == "g3-green: the whole tree"
    assert lines[-1] == status("done", "done", "done")
    assert repo.ran() == ["shared"]


def test_sc1_1_commands_are_the_same_only_when_their_argv_lists_are_equal(repo, check):
    repo.three(entry(repo.cmd("t", "say=a b")), entry(repo.cmd("t", "say=a", "b")))

    report(check(), 0)

    assert sorted(run["words"] for run in repo.runs()) == [
        ["t", "say=a", "b"],
        ["t", "say=a b"],
    ]


def test_sc1_2_a_shared_command_fails_each_condition_and_shows_its_output_once(
    repo, check
):
    command = repo.cmd("build", "say=the one error", "exit=1")
    repo.three(entry(command), entry(command), entry(command))

    lines = report(check(), 1)

    assert lines == [
        failed("G3.1", command),
        failed("G3.2", command),
        failed("G3.3", command),
        "the one error",
        status("failed", "failed", "failed"),
    ]
    assert repo.ran() == ["build"]


def test_sc1_2_the_outputs_follow_all_messages_at_the_place_of_the_first_sharer(
    repo, check
):
    first = repo.cmd("a", "say=output of a", "exit=1")
    second = repo.cmd("b", "warn=output of b", "exit=7")
    repo.three(entry(first), entry(second), entry(first))

    lines = report(check(), 1)

    assert lines == [
        failed("G3.1", first),
        failed("G3.2", second),
        failed("G3.3", first),
        "output of a",
        "output of b",
        status("failed", "failed", "failed"),
    ]
    assert sorted(repo.ran()) == ["a", "b"]


@pytest.fixture
def no_dotnet(tmp_path, monkeypatch):
    """PATH is an empty folder, so `dotnet` cannot start on any machine."""
    empty = tmp_path / "empty-path"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))


FORMAT = ["dotnet", "format", "whitespace", "--verify-no-changes"]
BUILD = ["dotnet", "build"]


@pytest.mark.parametrize("stack", ["dotnet", "  dotnet  "])
def test_sc1_1_a_condition_with_no_entry_takes_the_commands_of_the_stacks_profile(
    repo, check, no_dotnet, stack
):
    repo.config(stack=stack)

    lines = report(check(), 1)

    assert len(lines) == 6, lines
    assert lines[:3] == [
        failed("G3.1", FORMAT),
        failed("G3.2", BUILD),
        failed("G3.3", BUILD),
    ]
    reason = system_reason(BUILD, repo.root)
    assert (
        reason in lines[3] and reason in lines[4]
    )  # one reason for each of the two commands
    assert lines[5] == status("failed", "failed", "failed")


def test_sc1_1_an_entry_that_stands_wins_over_the_profile_as_a_whole(
    repo, check, no_dotnet
):
    repo.config(
        {"G3.1": {}, "G3.2": {"pin": {"tool": "dotnet", "files": ["x"]}}},
        stack="dotnet",
    )

    lines = report(check(), 1)

    assert len(lines) == 5, lines
    assert lines[:3] == [no_command("G3.1"), no_command("G3.2"), failed("G3.3", BUILD)]
    assert system_reason(BUILD, repo.root) in lines[3]
    assert lines[4] == status("to do", "to do", "failed")


def dotnet_entry(verify: list[str], *files: str) -> dict:
    return {"verify": verify, "pin": {"tool": "dotnet", "files": list(files)}}


def test_sc1_1_the_profile_file_holds_the_three_conditions_of_dotnet():
    assert PROFILES.is_file(), "taskcontract/data/g3-profiles.yaml is not there"
    props = ("Directory.Build.props", ".editorconfig")

    assert yaml.safe_load(PROFILES.read_text(encoding="utf-8")) == {
        "dotnet": {
            "G3.1": dotnet_entry(FORMAT, ".editorconfig"),
            "G3.2": dotnet_entry(BUILD, *props),
            "G3.3": dotnet_entry(BUILD, *props),
        }
    }


def test_sc1_1_the_profile_file_agrees_with_the_dotnet_profile_json():
    assert PROFILES.is_file(), "taskcontract/data/g3-profiles.yaml is not there"
    dotnet = yaml.safe_load(PROFILES.read_text(encoding="utf-8"))["dotnet"]

    commands = list(dict.fromkeys(" ".join(dotnet[c]["verify"]) for c in CONDITIONS))

    assert (
        commands
        == json.loads(DOTNET_JSON.read_text(encoding="utf-8"))["commands"]["g3"]
    )


def test_sc1_1_shell_text_in_a_program_name_and_in_arguments_stays_plain_text(
    repo, check
):
    program = "check &;$(x)%PATH% tool.py"
    (repo.root / program).write_text(repo.tool_text, encoding="utf-8")
    arguments = [
        "$(echo x>pwned1)",
        ";echo x>pwned2",
        "&echo.>pwned3",
        "x&&echo x>pwned4",
        "|echo x>pwned5",
        "`echo x>pwned6`",
        "%PATH%",
        "a b",
    ]
    passes = [sys.executable, program, *arguments]
    fails = [*passes, "say=seen", "exit=1"]
    asks = [*passes, "say=1.0"]
    repo.three(entry(passes), entry(fails), entry(passes, version="1.0", ask=asks))

    lines = report(check(), 1)

    assert lines == [failed("G3.2", fails), "seen", status("done", "failed", "done")]
    assert sorted((run["file"], run["words"]) for run in repo.runs()) == sorted(
        [(program, arguments), (program, fails[2:]), (program, asks[2:])]
    )
    assert list(repo.root.rglob("pwned*")) == []


# --- SC1.2: a failed command and a wrong version ----------------------------


def test_sc1_2_the_version_is_read_before_the_verify_command_runs(repo, check):
    repo.three(
        *(
            entry(
                repo.cmd(f"verify{n}"),
                version="1.2.3",
                ask=repo.cmd(f"version{n}", "say=fmt 1.2.3"),
            )
            for n in (1, 2, 3)
        )
    )

    lines = report(check(), 0)

    assert lines == ["g3-green: the whole tree", status("done", "done", "done")]
    order = repo.ran()
    for n in (1, 2, 3):
        assert order.index(f"version{n}") < order.index(f"verify{n}"), order
    assert {Path(run["cwd"]).resolve() for run in repo.runs()} == {repo.root.resolve()}


@pytest.mark.parametrize(
    "words, pin, found",
    [
        (["say=fmt 1.2.3"], "9.9.9", "1.2.3"),
        (["say=typ 2.5 (compiled: 9.9)"], "2.5.0", "2.5"),
        (["say=typ 2.5 (compiled: 9.9)"], "9.9", "2.5"),
        (["say=lint 0.15.17"], "0.15.1", "0.15.17"),
        (["say=v10.20"], "10.2", "10.20"),
        (["say=build 7"], "7.0", "unknown"),
        (
            ["warn=/usr/lib/python3.13/x: No module named no_such_module", "exit=1"],
            "3.13",
            "unknown",
        ),
        (["warn=old 9.9", "say=fmt 1.2.3"], "9.9", "1.2.3"),
    ],
    ids=[
        "other",
        "first-match",
        "pin-is-a-later-match",
        "as-text",
        "after-a-letter",
        "no-dot",
        "stderr-only",
        "stderr-first",
    ],
)
def test_sc1_2_another_version_than_the_pins_fails_and_the_verify_command_does_not_run(
    repo, check, words, pin, found
):
    repo.three(entry(repo.cmd("verify"), version=pin, ask=repo.cmd("ask", *words)))

    lines = report(check(), 1)

    assert lines == [
        wrong_version("G3.1", "fmt", found, pin),
        declared_none("G3.2"),
        declared_none("G3.3"),
        status("failed", "done", "done"),
    ]
    assert repo.ran() == ["ask"]


def test_sc1_2_the_exit_code_of_the_version_command_is_not_read(repo, check):
    repo.three(
        entry(
            repo.cmd("verify"),
            version="1.2.3",
            ask=repo.cmd("ask", "say=fmt 1.2.3", "exit=3"),
        )
    )

    report(check(), 0)

    assert repo.ran() == ["ask", "verify"]


def test_sc1_2_a_pin_with_a_version_and_no_version_command_reads_unknown(repo, check):
    repo.three(entry(repo.cmd("verify"), version="1.2.3"))

    lines = report(check(), 1)

    assert lines[0] == wrong_version("G3.1", "fmt", "unknown", "1.2.3")
    assert lines[-1] == status("failed", "done", "done")
    assert repo.ran() == []


def test_sc1_2_with_no_version_in_the_pin_no_version_command_runs(repo, check):
    repo.three(entry(repo.cmd("verify"), ask=repo.cmd("ask", "say=fmt 1.2.3")))

    report(check(), 0)

    assert repo.ran() == ["verify"]


@pytest.mark.parametrize("wrong", ["G3.1", "G3.2"])
def test_sc1_2_a_shared_command_runs_for_the_sharer_at_the_right_version_alone(
    repo, check, wrong
):
    command = repo.cmd("build", "say=the one error", "exit=1")
    ask = repo.cmd("ask", "say=fmt 1.0")
    pins = {"G3.1": "1.0", "G3.2": "1.0", wrong: "2.0"}
    repo.three(*(entry(command, version=pins[c], ask=ask) for c in ("G3.1", "G3.2")))

    lines = report(check(), 1)

    expected = {
        c: wrong_version(c, "fmt", "1.0", "2.0") if c == wrong else failed(c, command)
        for c in ("G3.1", "G3.2")
    }
    assert lines == [
        expected["G3.1"],
        expected["G3.2"],
        declared_none("G3.3"),
        "the one error",
        status("failed", "failed", "done"),
    ]
    assert repo.ran().count("build") == 1


def test_sc1_2_a_shared_command_does_not_run_when_each_sharer_is_at_another_version(
    repo, check
):
    declared = entry(
        repo.cmd("build"), version="2.0", ask=repo.cmd("ask", "say=fmt 1.0")
    )
    repo.three(declared, declared, declared)

    lines = report(check(), 1)

    assert lines == [
        *(wrong_version(c, "fmt", "1.0", "2.0") for c in CONDITIONS),
        status("failed", "failed", "failed"),
    ]
    assert "build" not in repo.ran()


@pytest.mark.parametrize("wrong", ["G3.1", "G3.2"])
def test_sc1_2_a_shared_command_that_passes_fails_only_the_sharer_at_another_version(
    repo, check, wrong
):
    command = repo.cmd("build", "say=NOT-SHOWN")
    ask = repo.cmd("ask", "say=fmt 1.0")
    pins = {"G3.1": "1.0", "G3.2": "1.0", wrong: "2.0"}
    repo.three(*(entry(command, version=pins[c], ask=ask) for c in ("G3.1", "G3.2")))

    lines = report(check(), 1)

    states = ["failed" if c == wrong else "done" for c in ("G3.1", "G3.2")]
    assert lines == [
        wrong_version(wrong, "fmt", "1.0", "2.0"),
        declared_none("G3.3"),
        status(*states, "done"),
    ]
    assert repo.ran().count("build") == 1


@pytest.mark.parametrize("wrong", ["G3.1", "G3.2"])
def test_sc1_2_a_shared_command_that_passes_fails_only_the_sharer_whose_version_cannot_start(
    repo, check, wrong
):
    command = repo.cmd("build", "say=NOT-SHOWN")
    ask = ["no-such-version-g3", "--version"]
    entries = {
        "G3.1": entry(command),
        "G3.2": entry(command),
        wrong: entry(command, version="1.0", ask=ask),
    }
    repo.three(entries["G3.1"], entries["G3.2"])

    lines = report(check(), 1)

    states = ["failed" if c == wrong else "done" for c in ("G3.1", "G3.2")]
    assert len(lines) == 4, lines
    assert lines[:2] == [failed(wrong, ask), declared_none("G3.3")]
    assert system_reason(ask, repo.root) in lines[2]
    assert lines[3] == status(*states, "done")
    assert repo.ran() == ["build"]


def test_sc1_2_a_shared_output_stands_at_the_first_condition_that_it_failed(
    repo, check
):
    shared = repo.cmd("shared", "say=output of shared", "exit=1")
    other = repo.cmd("other", "say=output of other", "exit=1")
    ask = repo.cmd("ask", "say=fmt 1.0")
    repo.three(
        entry(shared, version="2.0", ask=ask),
        entry(other),
        entry(shared, version="1.0", ask=ask),
    )

    lines = report(check(), 1)

    assert lines == [
        wrong_version("G3.1", "fmt", "1.0", "2.0"),
        failed("G3.2", other),
        failed("G3.3", shared),
        "output of other",
        "output of shared",
        status("failed", "failed", "failed"),
    ]
    assert repo.ran().count("shared") == 1


ENDS_BY_SIGNAL = """\
import os, signal
print("about to end", flush=True)
os.kill(os.getpid(), signal.SIGTERM)
"""


def test_sc1_2_a_command_that_a_signal_ends_has_failed(repo, check):
    """The exit code is negative on Linux and positive on Windows: neither is 0."""
    (repo.root / "ends.py").write_text(ENDS_BY_SIGNAL, encoding="utf-8")
    command = [sys.executable, "ends.py"]
    repo.three(entry(command))

    lines = report(check(), 1)

    assert lines == [
        failed("G3.1", command),
        declared_none("G3.2"),
        declared_none("G3.3"),
        "about to end",
        status("failed", "done", "done"),
    ]


RAW = """\
import sys
for stream, data in ((sys.stdout, b"out-1\\r\\n"), (sys.stderr, bytes([255, 254, 101, 0, 10])),
                     (sys.stdout, b"tail with no line break")):
    stream.buffer.write(data)
    stream.buffer.flush()
sys.exit(1)
"""
ENDED = """\
import sys
sys.stdout.buffer.write(b"b-line\\n")
sys.exit(1)
"""


def test_sc1_2_a_failed_commands_output_is_its_own_bytes_after_the_messages(repo):
    (repo.root / "raw.py").write_text(RAW, encoding="utf-8")
    (repo.root / "ended.py").write_text(ENDED, encoding="utf-8")
    raw = [sys.executable, "raw.py"]
    ended = [sys.executable, "ended.py"]
    repo.three(entry(raw), entry(ended))

    done = child(repo)

    block = b"out-1\r\n" + bytes([255, 254, 101, 0, 10]) + b"tail with no line break"
    assert (done.returncode, done.stderr) == (1, b"")
    assert done.stdout.count(block) == 1, done.stdout
    before, after = done.stdout.split(block)
    assert before.decode("utf-8").splitlines() == [
        failed("G3.1", raw),
        failed("G3.2", ended),
        declared_none("G3.3"),
    ]
    assert re.fullmatch(
        rb"\r?\nb-line\nG3\.1 failed, G3\.2 failed, G3\.3 done\r?\n", after
    ), after


# --- SC1.2: a command that cannot start -------------------------------------


def cannot_start(check, shown: list[str], reason: str) -> None:
    """G3.1 and G3.2 share a command that cannot start, `shown` is its text.

    The line in the output's place holds `reason`; an empty one asks for any line.
    """
    lines = report(check(), 1)

    assert len(lines) == 5, lines
    assert lines[:3] == [
        failed("G3.1", shown),
        failed("G3.2", shown),
        declared_none("G3.3"),
    ]
    assert lines[3].strip() and reason in lines[3], (
        "the system's reason, in the output's place"
    )
    assert "Traceback" not in lines[3]
    assert lines[4] == status("failed", "failed", "done")


@pytest.mark.parametrize("kind", ["no-such-program", "a-nul-in-a-word"])
def test_sc1_2_a_verify_command_that_cannot_start_shows_the_systems_reason(
    repo, check, kind
):
    command = (
        ["no-such-program-g3", "--check"]
        if kind == "no-such-program"
        else repo.cmd("verify", "a\0b")
    )
    repo.three(entry(command), entry(command))
    reason = system_reason(command, repo.root) if kind == "no-such-program" else ""

    cannot_start(check, command, reason)

    assert repo.ran() == []


@pytest.mark.parametrize("kind", ["no-such-program", "a-nul-in-a-word"])
def test_sc1_2_a_version_command_that_cannot_start_fails_and_stops_the_verify_command(
    repo, check, kind
):
    ask = (
        ["no-such-version-g3", "--version"]
        if kind == "no-such-program"
        else repo.cmd("ask", "a\0b")
    )
    declared = entry(repo.cmd("verify"), version="1.0", ask=ask)
    repo.three(declared, declared)
    reason = system_reason(ask, repo.root) if kind == "no-such-program" else ""

    cannot_start(check, ask, reason)

    assert repo.ran() == []


def test_a_command_gets_no_standard_input(repo):
    repo.three(
        entry(
            repo.cmd("verify", "stdin"),
            version="1.0",
            ask=repo.cmd("ask", "stdin", "say=fmt 1.0"),
        )
    )

    done = child(repo, input=b"yes\n" * 10)

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert repo.ran() == ["ask", "verify"]


def test_a_version_commands_warning_never_reaches_the_terminal(repo):
    repo.three(
        entry(
            repo.cmd("verify", "say=NOT-SHOWN", "warn=NOT-SHOWN"),
            version="1.0",
            ask=repo.cmd("ask", "say=fmt 1.0", "warn=a warning"),
        )
    )

    done = child(repo)

    assert (done.returncode, done.stderr) == (0, b""), done.stdout
    assert done.stdout.decode("utf-8").splitlines() == [
        "g3-green: the whole tree",
        declared_none("G3.2"),
        declared_none("G3.3"),
        status("done", "done", "done"),
    ]
    assert repo.ran() == ["ask", "verify"]


# --- SC1.3: no command, none, and a path left out ---------------------------


@pytest.mark.parametrize(
    "config",
    [
        None,
        {"stack": "python"},
        {"active_gates": ["G0", "G3"]},
        {"stack": "Dotnet"},
        {"stack": ["dotnet"]},
        {"stack": 5},
        {"g3": {}},
    ],
    ids=[
        "no-config",
        "no-profile",
        "no-stack",
        "other-case",
        "a-list",
        "a-number",
        "empty-block",
    ],
)
def test_sc1_3_a_condition_with_no_command_reads_to_do(repo, check, no_dotnet, config):
    if config is None:
        (repo.root / ".sdlc").rmdir()
    else:
        repo.config(**config)

    lines = report(check(), 1)

    assert lines == [
        *(no_command(c) for c in CONDITIONS),
        status("to do", "to do", "to do"),
    ]


def test_sc1_3_conditions_declared_none_read_done_and_show_their_reasons(repo, check):
    repo.config({c: {"none": f"reason of {c}"} for c in CONDITIONS})

    lines = report(check(), 0)

    assert lines == [
        "g3-green: the whole tree",
        *(declared_none(c, f"reason of {c}") for c in CONDITIONS),
        status("done", "done", "done"),
    ]


@pytest.mark.parametrize("value", [None, True, 5, "", "   ", [], ["why"], {"why": "x"}])
def test_sc1_3_a_none_with_no_reason_reads_failed(repo, check, value):
    repo.three({"none": value})

    lines = report(check(), 1)

    assert lines == [
        no_reason("G3.1"),
        declared_none("G3.2"),
        declared_none("G3.3"),
        status("failed", "done", "done"),
    ]


def test_sc1_3_each_left_out_path_with_no_reason_fails_and_the_command_still_runs(
    repo, check
):
    command = repo.cmd("lint", "say=an error", "exit=1")
    paths = [
        {"path": "tests/", "reason": "too many"},
        {"path": "gen/"},
        {"path": "vendor/", "reason": True},
        {"path": "a/", "reason": "  "},
        {"path": "b/", "reason": 5},
        {"path": "c/", "reason": None},
    ]
    repo.three(entry(command, left_out=paths))

    lines = report(check(), 1)

    assert lines == [
        *(left_out("G3.1", p) for p in ("gen/", "vendor/", "a/", "b/", "c/")),
        failed("G3.1", command),
        declared_none("G3.2"),
        declared_none("G3.3"),
        "an error",
        status("failed", "done", "done"),
    ]
    assert repo.ran() == ["lint"]


def test_sc1_3_a_bare_left_out_path_fails_a_condition_whose_command_passes(repo, check):
    repo.three(entry(repo.cmd("lint"), left_out=[{"path": "gen/", "reason": ""}]))

    lines = report(check(), 1)

    assert lines == [
        left_out("G3.1", "gen/"),
        declared_none("G3.2"),
        declared_none("G3.3"),
        status("failed", "done", "done"),
    ]
    assert repo.ran() == ["lint"]


def test_sc1_3_a_bare_left_out_path_on_an_entry_with_no_command_reads_failed(
    repo, check
):
    repo.three({"left_out": [{"path": "gen/"}]})

    lines = report(check(), 1)

    assert lines == [
        left_out("G3.1", "gen/"),
        no_command("G3.1"),
        declared_none("G3.2"),
        declared_none("G3.3"),
        status("failed", "done", "done"),
    ]


def test_sc1_3_a_none_with_no_reason_on_g3_3_reads_failed(repo, check):
    repo.three(three={"none": True})

    lines = report(check(), 1)

    assert lines == [
        declared_none("G3.1"),
        declared_none("G3.2"),
        no_reason("G3.3"),
        status("done", "done", "failed"),
    ]


def test_sc1_3_a_bare_left_out_path_on_g3_3_fails_that_condition(repo, check):
    repo.three(three=entry(repo.cmd("types"), left_out=[{"path": "gen/"}]))

    lines = report(check(), 1)

    assert lines == [
        declared_none("G3.1"),
        declared_none("G3.2"),
        left_out("G3.3", "gen/"),
        status("done", "done", "failed"),
    ]
    assert repo.ran() == ["types"]


def test_sc1_3_the_bare_path_stands_before_the_version_message(repo, check):
    repo.three(
        entry(
            repo.cmd("lint"),
            version="2.0",
            ask=repo.cmd("ask", "say=1.0"),
            left_out=[{"path": "gen/"}],
        )
    )

    lines = report(check(), 1)

    assert lines[:2] == [
        left_out("G3.1", "gen/"),
        wrong_version("G3.1", "fmt", "1.0", "2.0"),
    ]
    assert repo.ran() == ["ask"]


def test_sc1_3_a_left_out_path_with_its_reason_gives_no_message(repo, check):
    repo.three(
        entry(repo.cmd("lint"), left_out=[{"path": "tests/", "reason": "too many"}])
    )

    lines = report(check(), 0)

    assert lines == [
        "g3-green: the whole tree",
        declared_none("G3.2"),
        declared_none("G3.3"),
        status("done", "done", "done"),
    ]


def test_sc1_3_the_lines_stand_in_the_order_of_the_conditions_then_output_then_status(
    repo, check
):
    command = repo.cmd("layout", "say=bad layout", "exit=1")
    repo.config({"G3.1": entry(command), "G3.2": {"none": "no analyzer"}})

    lines = report(check(), 1)

    assert lines == [
        failed("G3.1", command),
        declared_none("G3.2", "no analyzer"),
        no_command("G3.3"),
        "bad layout",
        status("failed", "done", "to do"),
    ]


def test_sc1_3_a_to_do_condition_alone_is_no_green_run(repo, check):
    repo.config({"G3.1": entry(repo.cmd("layout", "say=NOT-SHOWN")), "G3.2": NONE})

    lines = report(check(), 1)

    assert lines == [
        declared_none("G3.2"),
        no_command("G3.3"),
        status("done", "done", "to do"),
    ]


def test_each_message_is_one_line(repo, check):
    command = repo.cmd("t", "say=seen", "exit=1", "two\nlines", "cr\r\nlf")
    repo.config(
        {
            "G3.1": entry(command, left_out=[{"path": "te\nsts/"}]),
            "G3.2": {"none": "first\nsecond"},
            "G3.3": entry(
                repo.cmd("u"),
                tool="ty\npe",
                version="2.0",
                ask=repo.cmd("ask", "say=1.0"),
            ),
        }
    )

    lines = report(check(), 1)

    shown = [*command[:-2], "two lines", "cr lf"]
    assert lines == [
        left_out("G3.1", "te sts/"),
        failed("G3.1", shown),
        declared_none("G3.2", "first second"),
        wrong_version("G3.3", "ty pe", "1.0", "2.0"),
        "seen",
        status("failed", "done", "failed"),
    ]


def test_the_run_writes_nothing_and_starts_no_fix_command(repo, check):
    repo.three(
        entry(repo.cmd("verify", "say=bad", "exit=1"), fix=repo.cmd("fix", "{file}"))
    )

    def files() -> dict:
        return {
            p.relative_to(repo.root).as_posix(): p.read_bytes() if p.is_file() else None
            for p in repo.root.rglob("*")
        }

    before = files()

    report(check(), 1)

    assert files() == before
    assert repo.ran() == ["verify"]

    repo.three(entry(repo.cmd("verify"), fix=repo.cmd("fix", "{file}")))
    before = files()

    report(check(), 0)

    assert files() == before
    assert repo.ran() == ["verify", "verify"]


# --- the refusals: a `g3` block that cannot be used -------------------------

GOOD = {"verify": ["x"], "pin": {"tool": "t", "files": ["f"]}}
PIN = GOOD["pin"]


def one(**keys) -> dict:
    """A G3.1 entry that is good but for `keys`."""
    return {"G3.1": {**GOOD, **keys}}


SHAPES = {
    "g3 is no mapping": [5, None, [], "text", True],
    "g3.exempt is no list of text": [
        {"exempt": 5},
        {"exempt": "a"},
        {"exempt": [1]},
        {"exempt": None},
        {"exempt": {"a": 1}},
    ],
    "g3.code is no list of text": [
        {"code": "*.py"},
        {"code": [1]},
        {"code": {}},
        {"code": None},
    ],
    "g3.G3.1 is no mapping": [{"G3.1": 5}, {"G3.1": None}, {"G3.1": []}, {"G3.1": "x"}],
    "g3.G3.1 declares none beside other keys": [
        {"G3.1": {"none": "r", "verify": ["x"]}},
        {"G3.1": {"none": "r", "left_out": [{"path": "a", "reason": "r"}]}},
        {"G3.1": {"none": "r", "note": "x"}},
        {"G3.1": {"none": "r", "verfy": ["x"]}},
    ],
    "g3.G3.1.verify is no command": [
        one(verify=v) for v in ("x y", [], [""], ["  "], [1], ["x", 1], {"a": 1}, None)
    ],
    "g3.G3.1.fix is no command": [
        one(fix=v) for v in ("x {file}", [], ["", "{file}"], ["x", "{file}", 2], None)
    ],
    "g3.G3.1.fix names no {file}": [one(fix=["x"]), one(fix=["x", "file", "{File}"])],
    "g3.G3.1.version is no command": [
        one(version=v) for v in ("x", [], [" "], [1], None)
    ],
    "g3.G3.1 names no pin": [{"G3.1": {"verify": ["x"]}}]
    + [
        one(pin=v)
        for v in (
            None,
            5,
            "ruff",
            [],
            {},
            {"files": ["f"]},
            {"tool": "t"},
            {"tool": "", "files": ["f"]},
            {"tool": "  ", "files": ["f"]},
            {"tool": 5, "files": ["f"]},
            {"tool": "t", "files": []},
            {"tool": "t", "files": "f"},
            {"tool": "t", "files": [1]},
        )
    ],
    "g3.G3.1.pin.version is no text": [
        one(pin={**PIN, "version": v}) for v in (1.1, 5, True, [], None, "", "  ")
    ],
    "g3.G3.1.left_out is no list of paths": [
        one(left_out=v)
        for v in (
            "tests/",
            {"path": "a"},
            ["tests/"],
            [{"reason": "r"}],
            [{"path": ""}],
            [{"path": "  "}],
            [{"path": 5}],
            [{"path": "a"}, 5],
            None,
        )
    ],
}


@pytest.mark.parametrize("fault", SHAPES)
def test_each_shape_that_cannot_be_used_is_refused_by_its_fault(repo, check, fault):
    for block in SHAPES[fault]:
        repo.raw(yaml.safe_dump({"g3": block}, sort_keys=False))

        refused(check(), fault)


ALL_BAD = {"verify": 5, "fix": 5, "version": 5, "left_out": 5}
ORDER = [
    ({"exempt": 5, "code": 5, "G3.1": 5}, "g3.exempt is no list of text"),
    ({"code": 5, "G3.1": 5}, "g3.code is no list of text"),
    ({"G3.1": 5, "G3.2": 5}, "g3.G3.1 is no mapping"),
    ({"G3.1": {"none": "r", **ALL_BAD}}, "g3.G3.1 declares none beside other keys"),
    ({"G3.1": ALL_BAD}, "g3.G3.1.verify is no command"),
    ({"G3.1": {**ALL_BAD, "verify": ["x"]}}, "g3.G3.1.fix is no command"),
    (
        {"G3.1": {**ALL_BAD, "verify": ["x"], "fix": ["x"]}},
        "g3.G3.1.fix names no {file}",
    ),
    (
        {"G3.1": {**ALL_BAD, "verify": ["x"], "fix": ["{file}"]}},
        "g3.G3.1.version is no command",
    ),
    ({"G3.1": {"verify": ["x"], "left_out": 5}}, "g3.G3.1 names no pin"),
    (one(pin={**PIN, "version": 1.1}, left_out=5), "g3.G3.1.pin.version is no text"),
    ({**one(left_out=5), "G3.2": 5}, "g3.G3.1.left_out is no list of paths"),
    ({"G3.2": 5, "G3.3": 5}, "g3.G3.2 is no mapping"),
    ({"G3.2": {"verify": []}, "G3.3": 5}, "g3.G3.2.verify is no command"),
    ({"G3.3": {"verify": []}}, "g3.G3.3.verify is no command"),
    ({"G3.3": GOOD | {"fix": ["x"]}}, "g3.G3.3.fix names no {file}"),
]


def test_the_first_fault_in_the_order_is_the_one_named(repo, check):
    for block, fault in ORDER:
        repo.config(block)

        refused(check(), fault)


def test_a_refused_call_starts_no_command(repo, check):
    good = entry(repo.cmd("verify"), version="1.0", ask=repo.cmd("ask", "say=1.0"))
    repo.config({"G3.1": good, "G3.2": good, "G3.3": 5})

    refused(check(), "g3.G3.3 is no mapping")

    assert repo.ran() == []


@pytest.mark.parametrize(
    "text",
    [
        "a: [1\n",
        "- a\n",
        "",
        "active_gates: G3\ng3: 5\n",
        "g1: 5\ng3: 5\n",
    ],
    ids=["bad-yaml", "a-list", "empty", "active-gates", "g1-block"],
)
def test_a_fault_that_g1_names_today_is_named_first(repo, check, text):
    repo.raw(text)
    fault = g1.config_fault(repo.root)
    assert fault is not None

    refused(check(), fault)


@pytest.mark.parametrize(
    "text",
    [
        "g3: {G3.1: !!bool maybe}\n",
        "g3: {G3.1: !!timestamp x}\n",
        "g3: " + "[" * 3000 + "]" * 3000 + "\n",
    ],
    ids=["bool-maybe", "timestamp", "too-deep"],
)
def test_a_value_the_yaml_reader_ends_on_is_refused(repo, check, text):
    repo.raw(text)

    code, out, err = check()

    lines = err.decode("utf-8", "replace").splitlines()
    assert (code, out, len(lines)) == (2, b"", 1), err[-400:]
    start = REFUSAL + "it is not valid YAML: "
    assert lines[0].startswith(start) and lines[0][len(start) :].strip(), lines[0]


def test_other_keys_of_a_block_are_ignored(repo, check):
    declared = entry(
        repo.cmd("verify"),
        left_out=[{"path": "a/", "reason": "r", "note": 1}],
        note="x",
        fix=repo.cmd("fix", "--file={file}"),
    )
    declared["pin"]["note"] = 5
    repo.config(
        {
            "G3.1": declared,
            "G3.2": NONE,
            "G3.3": NONE,
            "note": 7,
            "G3.4": 5,
            "exempt": [],
            "code": ["*.py"],
        }
    )

    lines = report(check(), 0)

    assert lines[0] == "g3-green: the whole tree"
    assert repo.ran() == ["verify"]


# --- case D: any YAML under `g3` gives a message or a refusal ---------------

VALUES = [
    "null",
    "true",
    "5",
    "2026-01-01",
    "[]",
    "[[1]]",
    "{a: 1}",
    "text",
    "&a [*a]",
    "&m {k: *m}",
    "!!bool maybe",
    '"a' + BACKSLASH + '0b"',
    '["a' + BACKSLASH + '0b"]',
]

# A command that cannot start, so no case needs a Python start and none is green.
_VERIFY = "verify: [no-such-tool-g3]"
_PIN = "pin: {tool: t, files: [f]}"
_ASK = "version: [no-such-version-g3]"
_VPIN = 'pin: {tool: t, version: "1.0", files: [f]}'
_BASE = f"G3.1: {{{_VERIFY}, {_PIN}}}"


def _g31(*parts: str) -> str:
    return "g3: {G3.1: {" + ", ".join(parts) + "}}"


PLACES = {
    "block": "g3: @",
    "exempt": "g3: {exempt: @, " + _BASE + "}",
    "code": "g3: {code: @, " + _BASE + "}",
    "entry": "g3: {G3.1: @}",
    "none": _g31("none: @"),
    "verify": _g31("verify: @", _PIN),
    "fix": _g31(_VERIFY, "fix: @", _PIN),
    "version": _g31(_VERIFY, "version: @", _VPIN),
    "pin": _g31(_VERIFY, "pin: @"),
    "pin.tool": _g31(_VERIFY, _ASK, 'pin: {tool: @, version: "1.0", files: [f]}'),
    "pin.version": _g31(_VERIFY, _ASK, "pin: {tool: t, version: @, files: [f]}"),
    "pin.files": _g31(_VERIFY, "pin: {tool: t, files: @}"),
    "left_out": _g31(_VERIFY, _PIN, "left_out: @"),
    "left_out.path": _g31(_VERIFY, _PIN, "left_out: [{path: @, reason: r}]"),
    "left_out.reason": _g31(_VERIFY, _PIN, "left_out: [{path: p, reason: @}]"),
}

_ENTRY = r"g3\.G3\.[123]"
FAULT = re.compile(
    re.escape(REFUSAL) + "(?:"
    r"it is not valid YAML: .+|g3 is no mapping|g3\.(?:exempt|code) is no list of text|"
    + _ENTRY
    + r" (?:is no mapping|declares none beside other keys|names no pin)|"
    + _ENTRY
    + r"\.(?:verify|fix|version) is no command|"
    + _ENTRY
    + r"\.fix names no \{file\}|"
    + _ENTRY
    + r"\.pin\.version is no text|"
    + _ENTRY
    + r"\.left_out is no list of paths)"
)
MESSAGE = re.compile(
    r"G3\.[123]: (?:.* failed|.* is at version .*, and its pin says .*|"
    r"no command is declared; declare one, or declare none with a reason|"
    r"none is declared with no reason|.* is left out with no reason|declared none: .*)"
)
STATUS = re.compile(
    r"G3\.1 (done|failed|to do), G3\.2 (done|failed|to do), "
    r"G3\.3 (done|failed|to do)"
)


@pytest.mark.parametrize("place", PLACES)
def test_any_yaml_value_under_g3_gives_a_message_or_a_refusal(repo, check, place):
    for value in VALUES:
        repo.raw(PLACES[place].replace("@", value) + "\n")

        code, out, err = check()

        said = (out + err).decode("utf-8", "replace")
        assert "Traceback" not in said, (value, said)
        assert code in (1, 2), (value, code, said)
        if code == 2:
            assert out == b"", (value, said)
            lines = err.decode("utf-8", "replace").splitlines()
            assert len(lines) == 1 and FAULT.fullmatch(lines[0]), (value, lines)
        else:
            assert err == b"", (value, said)
            lines = out.decode("utf-8", "replace").splitlines()
            assert lines and STATUS.fullmatch(lines[-1]), (value, lines)
            messages = [line for line in lines[:-1] if MESSAGE.fullmatch(line)]
            reasons = len(lines) - 1 - len(messages)
            assert messages and MESSAGE.fullmatch(lines[0]), (value, lines)
            assert reasons <= sum(m.endswith(" failed") for m in messages), (
                value,
                lines,
            )


def test_text_that_the_output_stream_cannot_write_gives_no_traceback(repo):
    """A character outside the stream's code page, and half a surrogate pair."""
    arrow = BACKSLASH + "u2192"
    half = BACKSLASH + "uD800"
    repo.raw(
        f'g3:\n  G3.1: {{none: "a{arrow}b"}}\n  G3.2: {{none: "c{half}d"}}\n'
        f'  G3.3: {{verify: ["no-such-tool-{half}"], pin: {{tool: t, files: [f]}}}}\n'
    )

    done = child(repo, env={"PYTHONIOENCODING": "cp1252"})

    assert b"Traceback" not in done.stderr, done.stderr[-600:]
    assert (done.returncode, done.stderr) == (1, b"")
    lines = done.stdout.decode("utf-8", "replace").splitlines()
    assert lines[0].startswith("G3.1: declared none: a")
    assert lines[1].startswith("G3.2: declared none: c")
    assert lines[2].startswith("G3.3: no-such-tool-") and lines[2].endswith(" failed")
    assert lines[-1] == status("done", "done", "failed")
