"""Spec tests for unit ks1-resume-mode of the resume-session contract (SC2.1 to SC2.3, SC3.1, SC3.2).

`herdr/herdr_start.py` gains two options for the kit's `/resume-session` skill:

  * `--resume`: the loop step of a resume. In a herdr pane in a kit repo (`HERDR_PANE_ID` set,
    `.sdlc/config.yaml` at the repo root) with no `loop.json`, it runs `loop.py on --no-start`
    (also after `/sdlc loop off`, whose `off.json` that removes, and with no loop folder at
    all), shows the line of `loop.py on`, then goes on as the start does: one launcher in one
    tab, its started line. With `loop.json` and no live launcher it shows the started line
    alone; with a live launcher it shows nothing. Outside a pane or a kit repo it shows
    nothing and writes nothing.
  * `--no-loop`: with `--resume` and no `loop.json`, one line, `The session loop stays off
    (no-loop).`, and no file written, no `loop.py` run, no herdr call.

With no option the start acts as today; `tests/test_herdr_start.py` pins that and stands.

The mock tests give `main(argv, run)` a fake `run` that answers herdr and `git` and plays
`loop.py on --no-start`. The end-to-end tests run the real `loop.py` in a real git repo through
a wrapper script that calls the real `herdr_start.main` with a fake `run` that sends `git` and
`loop.py` to the real programs and answers herdr itself.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
LOOP_PY = ROOT / "workflows" / "tools" / "loop.py"
START_PY = ROOT / "herdr" / "herdr_start.py"
LAUNCHER_PY = ROOT / "herdr" / "herdr_loop.py"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

SESSION = "w9:pW"  # the pane of the session that runs /resume-session
LAUNCHER = "w9:p5"  # the pane of a launcher that runs for the repo
NEWPANE = "ws-7:p8"  # the root pane of the new tab
NEWTAB = "ws-7:t4"
SPACE = "ws-7"  # the session pane's space; not a prefix of its id
DEAD_PID = 2000000011  # a pid no process holds

ON_LINE = "session loop on; a launcher may now restart this repo's sessions"
OFF_LINE = "session loop off"
NO_LOOP_LINE = "The session loop stays off (no-loop)."
NOT_IN_PANE = "herdr-loop: not in a herdr pane; no launcher started"
OFF_BY_USER = (
    "herdr-loop: the loop was turned off by /sdlc loop off; no launcher started"
)
STARTED = f"herdr-loop: launcher started in tab {NEWTAB}, watching pane {SESSION}"

RESUME = ["--resume"]
RESUME_NO_LOOP = ["--resume", "--no-loop"]


def cannot_start(code):
    return f"herdr-loop: cannot start the launcher (herdr exit {code})"


def norm(path):
    return os.path.normcase(os.path.normpath(str(path)))


def flag(argv, name):
    assert name in argv and argv.index(name) + 1 < len(argv), (
        f"{name} missing from {argv}"
    )
    return argv[argv.index(name) + 1]


def load():
    """Import the start; a missing module fails the test, it does not error it."""
    try:
        import herdr_start
    except ImportError:
        pytest.fail("herdr_start.py does not exist in herdr/")
    return herdr_start


def process_info_json(pane, argvs):
    procs = [
        {
            "argv": list(a),
            "argv0": a[0],
            "cmdline": " ".join(a),
            "cwd": str(ROOT),
            "name": Path(a[0]).name,
            "pid": 4000 + i,
        }
        for i, a in enumerate(argvs)
    ]
    return json.dumps(
        {
            "id": "cli:pane:process_info",
            "result": {
                "process_info": {
                    "foreground_process_group_id": 4000,
                    "foreground_processes": procs,
                    "pane_id": pane,
                    "shell_pid": 3999,
                },
                "type": "pane_process_info",
            },
        }
    )


LAUNCHER_ARGV = [r"C:\Python313\python.exe", str(LAUNCHER_PY), SESSION]
SHELL_ARGV = [r"C:\Program Files\PowerShell\7\pwsh.exe"]


def snapshot(folder):
    """The loop folder as {file name: bytes}; None when the folder is absent."""
    if not folder.exists():
        return None
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir())}


def assert_one_tab_and_launcher(herdr_calls, repo):
    """One tab opens in the session pane's space at the repo's folder without focus, one
    launcher runs there on the session's pane, and nothing is typed or focused."""

    def sub(*words):
        return [a for a in herdr_calls if a[1 : 1 + len(words)] == list(words)]

    gets = sub("pane", "get")
    assert [g[1:] for g in gets] == [["pane", "get", SESSION]], (
        "the session's pane names the space"
    )
    tabs = sub("tab", "create")
    assert len(tabs) == 1, f"one tab, got {len(tabs)}"
    tab = tabs[0]
    assert flag(tab, "--workspace") == SPACE, (
        "the tab opens in the session pane's space"
    )
    assert norm(flag(tab, "--cwd")) == norm(repo), "the tab opens at the repo's folder"
    assert flag(tab, "--label") == "sdlc-loop"
    assert "--no-focus" in tab, "the focus stays where it was"
    assert not [a for a in herdr_calls if "focus" in a[1:3]], "no call moves the focus"
    runs = sub("pane", "run")
    assert len(runs) == 1, f"one launcher, got {len(runs)}"
    run = runs[0]
    assert run[1:4] == ["pane", "run", NEWPANE] and len(run) == 5, run
    command = run[4]
    assert command.endswith(f" {SESSION}"), "the launcher is named the session's pane"
    assert norm(LAUNCHER_PY) in norm(command.replace('"', "")), command
    assert sub("pane", "send-text") + sub("pane", "send-keys") == [], (
        "nothing is typed into the session's pane"
    )


# ----------------------------------------------------------------------------------------
# the start, through a fake `run`


class Harness:
    def __init__(
        self,
        tmp_path,
        monkeypatch,
        capsys,
        pane=SESSION,
        kit=True,
        ran=True,
        loop=False,
        off=False,
        launcher=None,
        procs=None,
    ):
        """`kit`: .sdlc/config.yaml at the repo root; `ran`: the loop folder exists;
        `loop`/`off`: loop.json / off.json present; `launcher`: the text of launcher.json (a
        dict is dumped as JSON), None for none; `procs`: what the launcher's pane runs in its
        foreground (list of argv lists), None when `herdr pane process-info` fails."""
        self.repo = tmp_path / "repo"
        self.repo.mkdir()
        self.git_dir = self.repo / ".git"
        self.git_dir.mkdir()
        self.folder = self.git_dir / "sdlc-loop"
        if kit:
            (self.repo / ".sdlc").mkdir()
            (self.repo / ".sdlc" / "config.yaml").write_text(
                "kit: x\n", encoding="utf-8"
            )
        if ran:
            self.folder.mkdir()
        if loop:
            self.write("loop.json", {"on": "2026-12-09T10:00:00"})
        if off:
            self.write("off.json", {"off": "2026-12-09T09:00:00"})
        if launcher is not None:
            text = launcher if isinstance(launcher, str) else json.dumps(launcher)
            self.folder.mkdir(exist_ok=True)
            (self.folder / "launcher.json").write_text(text, encoding="utf-8")
        self.procs = procs
        self.capsys = capsys
        monkeypatch.chdir(self.repo)
        if pane is None:
            monkeypatch.delenv("HERDR_PANE_ID", raising=False)
        else:
            monkeypatch.setenv("HERDR_PANE_ID", pane)
        monkeypatch.delenv("HERDR_BIN_PATH", raising=False)
        self.calls = []  # (kind, argv, cwd); kind is git, loop or herdr
        self.fail = {}  # "tab create" -> exit code of that herdr call
        self.loop_exit = (
            0  # the exit code `loop.py on --no-start` gives; non-zero writes nothing
        )
        self.violations = []

    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def exists(self, name):
        return (self.folder / name).exists()

    def snap(self):
        return snapshot(self.folder)

    # the seam
    def run(self, argv, cwd=None, **kwargs):
        assert (
            isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)
        ), f"run must get an argument list of strings, got {argv!r}"
        if argv[0] == "git":
            self.calls.append(("git", list(argv), cwd))
            return self._git(argv)
        if any(norm(a) == norm(LOOP_PY) for a in argv):
            self.calls.append(("loop", list(argv), cwd))
            if argv[-2:] != ["on", "--no-start"] or len(argv) < 4:
                self.violations.append(f"loop.py must run as `on --no-start`: {argv!r}")
                return (1, "")
            if self.loop_exit:
                return (self.loop_exit, "loop.py: boom\n")
            self.write("loop.json", {"on": "2026-12-10T10:00:00"})
            if self.exists("off.json"):
                (self.folder / "off.json").unlink()
            return (0, ON_LINE + "\n")
        self.calls.append(("herdr", list(argv), cwd))
        sub = " ".join(argv[1:3])
        if sub in self.fail:
            return (self.fail[sub], "")
        if sub == "pane get":
            pane = {
                "pane_id": argv[3],
                "workspace_id": SPACE,
                "tab_id": f"{SPACE}:t1",
                "cwd": str(self.repo),
                "agent": "claude",
                "agent_status": "idle",
            }
            return (
                0,
                json.dumps(
                    {
                        "id": "cli:pane:get",
                        "result": {"pane": pane, "type": "pane_info"},
                    }
                ),
            )
        if sub == "pane process-info":
            if self.procs is None:
                return (1, "")
            return (0, process_info_json(argv[-1], self.procs))
        if sub == "tab create":
            return (
                0,
                json.dumps(
                    {
                        "id": "cli:tab:create",
                        "result": {
                            "root_pane": {"pane_id": NEWPANE, "tab_id": NEWTAB},
                            "tab": {"tab_id": NEWTAB, "focused": False},
                            "type": "tab_created",
                        },
                    }
                ),
            )
        return (0, "")

    def _git(self, argv):
        rest = argv[1:]
        if rest[:1] == ["-C"]:
            rest = rest[2:]
        if rest[:1] == ["rev-parse"]:
            if "--show-toplevel" in rest:
                return (0, self.repo.as_posix() + "\n")
            if any("git-dir" in a for a in rest):
                return (0, self.git_dir.as_posix() + "\n")
        return (128, "")

    def main(self, argv):
        code = load().main(list(argv), self.run)
        out = self.capsys.readouterr()
        return code, out.out, out.err

    # views of the log
    def of(self, kind):
        return [argv for k, argv, _ in self.calls if k == kind]

    def herdr(self, *words):
        return [a for a in self.of("herdr") if a[1 : 1 + len(words)] == list(words)]

    def opened(self):
        return self.herdr("tab", "create") + self.herdr("pane", "run")

    def typed(self):
        return self.herdr("pane", "send-text") + self.herdr("pane", "send-keys")


@pytest.fixture
def make(tmp_path, monkeypatch, capsys):
    def build(**kw):
        return Harness(tmp_path, monkeypatch, capsys, **kw)

    return build


def assert_started_after_loop_on(h, code, out, err):
    """The resume that found no loop.json: `loop.py on --no-start` ran once, its line shows,
    then the started line; the loop is on, one tab, one launcher."""
    assert code == 0
    assert out.splitlines() == [ON_LINE, STARTED], (
        f"two lines, loop.py's then the start's: {out!r}"
    )
    assert err == ""
    assert h.violations == []
    assert h.exists("loop.json"), "the loop is on after the resume"
    assert not h.exists("off.json")
    assert len(h.of("loop")) == 1
    assert h.of("loop")[0][-2:] == ["on", "--no-start"]
    assert [a for a in h.of("loop")[0] if norm(a) == norm(LOOP_PY)], (
        "the kit's own loop.py"
    )
    assert_one_tab_and_launcher(h.of("herdr"), h.repo)
    non_git = [(k, argv) for k, argv, _ in h.calls if k != "git"]
    assert non_git[0][0] == "loop", "loop.py on runs before any herdr call"


def assert_nothing_ran(h):
    """No loop.py, no herdr call of any kind (git may answer)."""
    assert h.of("loop") == [], "no loop.py run"
    assert h.of("herdr") == [], "no herdr call"
    assert h.violations == []


# ----------------------------------------------------------------------------------------
# SC2.1: a loop that is off turns on


@pytest.mark.parametrize("state", ["no-loop-folder", "folder-without-loop-json"])
def test_sc2_1_resume_with_no_loop_json_runs_loop_py_on_shows_its_line_then_the_started_line(
    make, state
):
    h = make(ran=state == "folder-without-loop-json")
    assert not h.exists("loop.json")
    code, out, err = h.main(RESUME)
    assert_started_after_loop_on(h, code, out, err)


@pytest.mark.parametrize("state", ["no-loop-folder", "folder-without-loop-json"])
def test_sc2_1_resume_writes_loop_json_and_shows_the_on_line_before_the_started_line(
    make, state
):
    h = make(ran=state == "folder-without-loop-json")
    code, out, err = h.main(RESUME)
    lines = out.splitlines()
    assert code == 0 and len(lines) == 2, lines
    assert lines[0] == ON_LINE and lines[1] == STARTED
    assert h.exists("loop.json")


@pytest.mark.parametrize("state", ["no-loop-folder", "after-sdlc-loop-off"])
def test_sc2_1_a_failed_loop_py_on_shows_one_cannot_start_line_with_its_exit_code_and_starts_nothing(
    make, state
):
    # The user's ruling (issue #291): N is loop.py's own exit code; no herdr call, no launcher,
    # the start exits 0, and loop.py's own output does not show.
    h = make(ran=state != "no-loop-folder", off=state == "after-sdlc-loop-off")
    h.loop_exit = 7
    before = h.snap()
    code, out, err = h.main(RESUME)
    assert code == 0, "the start exits 0 on every path"
    assert (out + err).splitlines() == [cannot_start(7)], (out, err)
    assert len(h.of("loop")) == 1
    assert h.of("loop")[0][-2:] == ["on", "--no-start"]
    assert h.of("herdr") == [], "no herdr call after a failed loop.py"
    assert h.opened() == [] and h.typed() == [], "no tab and no launcher"
    assert not h.exists("loop.json")
    assert h.snap() == before, "nothing written"


@pytest.mark.parametrize("fails", ["pane get", "tab create", "pane run"])
def test_sc2_1_a_failed_herdr_call_after_loop_py_on_shows_the_on_line_then_the_cannot_start_line(
    make, fails
):
    h = make(ran=True)
    h.fail[fails] = 1
    code, out, err = h.main(RESUME)
    assert code == 0, "the start exits 0 on every path"
    assert (out + err).splitlines() == [ON_LINE, cannot_start(1)], (out, err)
    assert h.exists("loop.json"), (
        "loop.py on turned the loop on before the herdr call failed"
    )
    if fails != "pane run":
        assert h.herdr("pane", "run") == [], "no launcher runs without a tab"
    assert len(h.herdr("tab", "create")) <= 1


# ----------------------------------------------------------------------------------------
# SC2.2: after /sdlc loop off


def test_sc2_2_resume_after_sdlc_loop_off_turns_the_loop_on_removes_off_json_and_starts_a_launcher(
    make,
):
    h = make(ran=True, off=True)
    assert h.exists("off.json") and not h.exists("loop.json")
    code, out, err = h.main(RESUME)
    assert out.splitlines() != [OFF_BY_USER], (
        "after --resume, the mark no longer refuses"
    )
    assert_started_after_loop_on(h, code, out, err)


# ----------------------------------------------------------------------------------------
# SC2.3: --no-loop with the loop off


@pytest.mark.parametrize(
    "args",
    [RESUME_NO_LOOP, ["--no-loop", "--resume"]],
    ids=["resume-first", "no-loop-first"],
)
@pytest.mark.parametrize(
    "state", ["no-loop-folder", "folder-without-loop-json", "after-sdlc-loop-off"]
)
def test_sc2_3_no_loop_with_the_loop_off_shows_one_line_writes_no_file_and_runs_nothing(
    make, state, args
):
    h = make(ran=state != "no-loop-folder", off=state == "after-sdlc-loop-off")
    before = h.snap()
    code, out, err = h.main(args)
    assert code == 0
    assert out.splitlines() == [NO_LOOP_LINE], f"one line, got {out!r}"
    assert err == ""
    assert_nothing_ran(h)
    assert not h.exists("loop.json"), "no loop.json is written"
    assert h.snap() == before, (
        "the loop folder is as it was: no file written, none changed"
    )
    if state == "no-loop-folder":
        assert not h.folder.exists(), "no loop folder is created"
    if state == "after-sdlc-loop-off":
        assert h.exists("off.json"), "off.json stays as it was"


def test_sc2_3_no_loop_shows_its_line_even_when_a_launcher_json_names_a_live_launcher(
    make,
):
    # The loop is off (no loop.json): the line is about the loop, and no herdr call is made.
    h = make(
        ran=True,
        launcher={"pane": LAUNCHER, "pid": DEAD_PID, "watching": SESSION},
        procs=[LAUNCHER_ARGV],
    )
    code, out, err = h.main(RESUME_NO_LOOP)
    assert code == 0 and out.splitlines() == [NO_LOOP_LINE] and err == ""
    assert_nothing_ran(h)


# ----------------------------------------------------------------------------------------
# SC3.1 and SC3.2: loop.json present. Each test first runs a resume with the loop off, which
# turns it on (SC2.1), then a second resume with the loop on: the second resume reads the
# files the first one wrote, and no launcher.json stands unless the test writes one. The
# start lock goes between the two, as the launcher removes it at its watching line.


def first_resume(h):
    code, out, err = h.main(RESUME)
    assert_started_after_loop_on(h, code, out, err)
    h.calls.clear()
    (h.folder / "start.lock").unlink(missing_ok=True)


@pytest.mark.parametrize(
    "args", [RESUME, RESUME_NO_LOOP], ids=["resume", "resume-no-loop"]
)
@pytest.mark.parametrize(
    "launcher,procs",
    [
        (None, None),
        ({"pane": LAUNCHER, "pid": DEAD_PID, "watching": SESSION}, [SHELL_ARGV]),
        ({"pane": LAUNCHER, "pid": DEAD_PID, "watching": SESSION}, None),
        ("{ not json", [LAUNCHER_ARGV]),
    ],
    ids=[
        "no-launcher-json",
        "dead-launcher",
        "pane-closed",
        "unreadable-launcher-json",
    ],
)
def test_sc3_1_loop_json_and_no_live_launcher_starts_one_and_shows_the_started_line_alone(
    make, args, launcher, procs
):
    h = make(ran=False)
    first_resume(h)
    if launcher is not None:
        (h.folder / "launcher.json").write_text(
            launcher if isinstance(launcher, str) else json.dumps(launcher),
            encoding="utf-8",
        )
    h.procs = procs
    loop_json = (h.folder / "loop.json").read_bytes()
    code, out, err = h.main(args)
    assert code == 0
    assert out.splitlines() == [STARTED], f"the started line alone, got {out!r}"
    assert err == ""
    assert h.violations == []
    assert h.of("loop") == [], "the loop is on: loop.py does not run"
    assert (h.folder / "loop.json").read_bytes() == loop_json
    assert_one_tab_and_launcher(h.of("herdr"), h.repo)


@pytest.mark.parametrize(
    "args", [RESUME, RESUME_NO_LOOP], ids=["resume", "resume-no-loop"]
)
@pytest.mark.parametrize("fails", ["pane get", "tab create", "pane run"])
def test_sc3_1_a_failed_herdr_call_with_loop_json_shows_the_one_cannot_start_line(
    make, args, fails
):
    h = make(ran=False)
    first_resume(h)
    h.fail[fails] = 1
    code, out, err = h.main(args)
    assert code == 0
    assert (out + err).splitlines() == [cannot_start(1)], (out, err)
    assert h.of("loop") == []


# ----------------------------------------------------------------------------------------
# SC3.2: loop.json present, a launcher alive


@pytest.mark.parametrize(
    "args", [RESUME, RESUME_NO_LOOP], ids=["resume", "resume-no-loop"]
)
@pytest.mark.parametrize(
    "watching", [SESSION, "w9:p2"], ids=["its-own-restart", "another-pane"]
)
def test_sc3_2_loop_json_and_a_live_launcher_starts_no_second_launcher_and_shows_no_line(
    make, args, watching
):
    h = make(ran=False)
    first_resume(h)
    (h.folder / "launcher.json").write_text(
        json.dumps({"pane": LAUNCHER, "pid": DEAD_PID, "watching": watching}),
        encoding="utf-8",
    )
    h.procs = [LAUNCHER_ARGV]
    before = h.snap()
    code, out, err = h.main(args)
    assert code == 0
    assert out == "" and err == "", (
        f"a live launcher shows no line, got {out!r} {err!r}"
    )
    assert h.of("loop") == [] and h.violations == []
    assert h.opened() == [], "no tab and no launcher"
    assert h.herdr("pane", "get") == []
    assert h.typed() == []
    assert [a[1:] for a in h.herdr("pane", "process-info")] == [
        ["pane", "process-info", "--pane", LAUNCHER]
    ], "the launcher's pane is asked for its process"
    assert h.snap() == before, "the resume wrote nothing"


# ----------------------------------------------------------------------------------------
# the gates: outside a pane or a kit repo, nothing shows and nothing is written


@pytest.mark.parametrize(
    "args", [RESUME, RESUME_NO_LOOP], ids=["resume", "resume-no-loop"]
)
@pytest.mark.parametrize("pane", [None, ""], ids=["unset", "empty"])
@pytest.mark.parametrize(
    "state",
    ["folder-without-loop-json", "loop-on", "after-sdlc-loop-off", "no-loop-folder"],
)
def test_resume_outside_a_herdr_pane_prints_nothing_runs_nothing_and_writes_nothing(
    make, pane, state, args
):
    h = make(
        pane=pane,
        ran=state != "no-loop-folder",
        loop=state == "loop-on",
        off=state == "after-sdlc-loop-off",
    )
    before = h.snap()
    code, out, err = h.main(args)
    assert code == 0
    assert out == "" and err == "", f"outside a pane nothing shows, got {out!r} {err!r}"
    assert_nothing_ran(h)
    assert h.snap() == before, "nothing written"


@pytest.mark.parametrize(
    "args", [RESUME, RESUME_NO_LOOP], ids=["resume", "resume-no-loop"]
)
@pytest.mark.parametrize(
    "state", ["folder-without-loop-json", "loop-on", "after-sdlc-loop-off"]
)
def test_resume_in_a_repo_with_no_sdlc_config_prints_nothing_runs_nothing_and_writes_nothing(
    make, state, args
):
    h = make(
        kit=False, ran=True, loop=state == "loop-on", off=state == "after-sdlc-loop-off"
    )
    assert not (h.repo / ".sdlc" / "config.yaml").exists()
    before = h.snap()
    code, out, err = h.main(args)
    assert code == 0
    assert out == "" and err == "", (
        f"outside a kit repo nothing shows, got {out!r} {err!r}"
    )
    assert_nothing_ran(h)
    assert h.snap() == before, "nothing written"


# ----------------------------------------------------------------------------------------
# the real scripts: the real loop.py and the real files, the start through a wrapper that
# fakes only herdr

STARTER = """import json, os, subprocess, sys
sys.path.insert(0, os.environ["KIT_HERDR"])
import herdr_start

base = os.environ["FAKE_HERDR"]
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def real(argv, cwd):
    done = subprocess.run(argv, cwd=cwd, capture_output=True, encoding="utf-8",
                          errors="replace", creationflags=NO_WINDOW)
    return done.returncode, done.stdout


def run(argv, cwd=None, **kwargs):
    if argv[0] == "git" or any(a.replace("\\\\", "/").endswith("workflows/tools/loop.py")
                              for a in argv):
        return real(argv, cwd)
    with open(os.path.join(base, "calls.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(argv) + "\\n")
    sub = " ".join(argv[1:3])
    if sub == "pane get":
        pane = {"pane_id": argv[3], "workspace_id": os.environ["FAKE_SPACE"], "cwd": os.getcwd(),
                "agent": "claude", "agent_status": "idle"}
        return 0, json.dumps({"result": {"pane": pane, "type": "pane_info"}})
    if sub == "pane process-info":
        path = os.path.join(base, "procinfo.json")
        if not os.path.exists(path):
            return 1, ""
        with open(path, encoding="utf-8") as fh:
            return 0, fh.read()
    if sub == "tab create":
        return 0, json.dumps({"result": {
            "root_pane": {"pane_id": os.environ["FAKE_NEWPANE"],
                          "tab_id": os.environ["FAKE_NEWTAB"]},
            "tab": {"tab_id": os.environ["FAKE_NEWTAB"], "focused": False},
            "type": "tab_created"}})
    return 0, ""


sys.exit(herdr_start.main(sys.argv[1:], run))
"""


@pytest.fixture
def real_repo(tmp_path):
    repo = tmp_path / "real"
    repo.mkdir()
    done = subprocess.run(
        ["git", "init", "-q", str(repo)], capture_output=True, creationflags=NO_WINDOW
    )
    assert done.returncode == 0, "git init failed in the fixture"
    return repo


def script_env():
    drop = ("HERDR_PANE_ID", "HERDR_ENV", "HERDR_BIN_PATH", "HERDR_SOCKET_PATH")
    return {k: v for k, v in os.environ.items() if k not in drop}


def run_script(repo, path, *args, env=None):
    done = subprocess.run(
        [sys.executable, str(path), *args],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        creationflags=NO_WINDOW,
        env=env if env is not None else script_env(),
    )
    return done.returncode, done.stdout, done.stderr


def loop_script(repo, *args):
    return run_script(repo, LOOP_PY, *args)


def write_config(repo, start):
    folder = repo / ".sdlc"
    folder.mkdir(exist_ok=True)
    text = (
        yaml.safe_dump({"loop": {"start": start}}) if start is not None else "kit: x\n"
    )
    (folder / "config.yaml").write_text(text, encoding="utf-8")


def folder_of(repo):
    return repo / ".git" / "sdlc-loop"


class FakeHerdr:
    """A folder with the wrapper script, the log of the herdr calls it saw, and the process
    list of a launcher's pane (none: `herdr pane process-info` fails)."""

    def __init__(self, tmp_path, procs=None):
        self.base = tmp_path / "fake_herdr"
        self.base.mkdir()
        self.starter = self.base / "starter.py"
        self.starter.write_text(STARTER, encoding="utf-8")
        if procs is not None:
            (self.base / "procinfo.json").write_text(
                process_info_json(LAUNCHER, procs), encoding="utf-8"
            )

    @property
    def command(self):
        return f'python "{self.starter.as_posix()}"'

    def env(self, pane=SESSION):
        env = script_env()
        env.update(
            {
                "KIT_HERDR": str(ROOT / "herdr"),
                "FAKE_HERDR": str(self.base),
                "FAKE_SPACE": SPACE,
                "FAKE_NEWPANE": NEWPANE,
                "FAKE_NEWTAB": NEWTAB,
            }
        )
        if pane is not None:
            env["HERDR_PANE_ID"] = pane
        return env

    def calls(self):
        log = self.base / "calls.jsonl"
        if not log.exists():
            return []
        return [
            json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines() if ln
        ]

    def resume(self, repo, *args, pane=SESSION):
        return run_script(repo, self.starter, *args, env=self.env(pane))


@pytest.mark.parametrize("state", ["no-loop-folder", "after-sdlc-loop-off"])
def test_sc2_1_and_sc2_2_resume_through_the_real_loop_py_writes_loop_json_removes_off_json_and_opens_one_tab(
    real_repo, tmp_path, state
):
    # The start command stands in the config too: a resume that did not pass --no-start to
    # loop.py would start the launcher twice and open two tabs.
    fake = FakeHerdr(tmp_path)
    if state == "after-sdlc-loop-off":
        assert loop_script(real_repo, "on")[0] == 0
        assert loop_script(real_repo, "off")[:2] == (0, OFF_LINE + "\n")
        assert folder_of(real_repo).joinpath("off.json").exists()
        assert not folder_of(real_repo).joinpath("loop.json").exists()
    else:
        assert not folder_of(real_repo).exists()
    write_config(real_repo, fake.command)
    rc, out, err = fake.resume(real_repo, "--resume")
    assert rc == 0, err
    assert out.splitlines() == [ON_LINE, STARTED], out
    assert folder_of(real_repo).joinpath("loop.json").exists(), "loop.json exists after"
    assert not folder_of(real_repo).joinpath("off.json").exists(), "off.json is gone"
    assert_one_tab_and_launcher(fake.calls(), real_repo)


@pytest.mark.parametrize("state", ["no-loop-folder", "after-sdlc-loop-off"])
def test_sc2_3_no_loop_through_the_real_scripts_shows_one_line_writes_no_file_and_calls_no_herdr(
    real_repo, tmp_path, state
):
    fake = FakeHerdr(tmp_path)
    if state == "after-sdlc-loop-off":
        assert loop_script(real_repo, "on")[0] == 0
        assert loop_script(real_repo, "off")[0] == 0
    write_config(real_repo, fake.command)
    before = snapshot(folder_of(real_repo))
    rc, out, err = fake.resume(real_repo, "--resume", "--no-loop")
    assert rc == 0, err
    assert out.splitlines() == [NO_LOOP_LINE], out
    assert not folder_of(real_repo).joinpath("loop.json").exists(), "no loop.json"
    assert snapshot(folder_of(real_repo)) == before, (
        "off.json as it was; no file written"
    )
    if state == "after-sdlc-loop-off":
        assert folder_of(real_repo).joinpath("off.json").exists()
    else:
        assert not folder_of(real_repo).exists(), "no loop folder made"
    assert fake.calls() == [], "no herdr call: no tab, no launcher"


def fresh_calls(fake):
    log = fake.base / "calls.jsonl"
    if log.exists():
        log.unlink()


def test_sc3_1_a_second_real_resume_with_loop_json_and_no_launcher_starts_one_and_shows_the_started_line_alone(
    real_repo, tmp_path
):
    fake = FakeHerdr(tmp_path)
    write_config(real_repo, fake.command)
    rc, out, err = fake.resume(real_repo, "--resume")
    assert (rc, out.splitlines()) == (0, [ON_LINE, STARTED]), (out, err)
    fresh_calls(fake)
    lock = folder_of(real_repo) / "start.lock"
    lock.unlink(missing_ok=True)  # as the launcher does at its watching line
    before = snapshot(folder_of(real_repo))
    assert "loop.json" in before
    rc, out, err = fake.resume(real_repo, "--resume")
    assert rc == 0, err
    assert out.splitlines() == [STARTED], out
    lock.unlink(missing_ok=True)
    assert snapshot(folder_of(real_repo)) == before, "loop.json as it was"
    assert_one_tab_and_launcher(fake.calls(), real_repo)


def test_sc3_2_a_second_real_resume_with_loop_json_and_a_live_launcher_opens_no_tab_and_shows_no_line(
    real_repo, tmp_path
):
    fake = FakeHerdr(tmp_path, procs=[LAUNCHER_ARGV])
    write_config(real_repo, fake.command)
    rc, out, err = fake.resume(real_repo, "--resume")
    assert (rc, out.splitlines()) == (0, [ON_LINE, STARTED]), (out, err)
    fresh_calls(fake)
    folder_of(real_repo).joinpath("launcher.json").write_text(
        json.dumps({"pane": LAUNCHER, "pid": DEAD_PID, "watching": SESSION}),
        encoding="utf-8",
    )
    before = snapshot(folder_of(real_repo))
    rc, out, err = fake.resume(real_repo, "--resume")
    assert rc == 0, err
    assert out == "", out
    assert [c[1:3] for c in fake.calls()] == [["pane", "process-info"]], (
        "only the launcher's pane is asked; no tab, no launcher"
    )
    assert snapshot(folder_of(real_repo)) == before


@pytest.mark.parametrize(
    "args", [["--resume"], ["--resume", "--no-loop"]], ids=["resume", "resume-no-loop"]
)
def test_resume_outside_a_herdr_pane_as_a_script_prints_nothing_and_writes_nothing(
    real_repo, tmp_path, args
):
    fake = FakeHerdr(tmp_path)
    write_config(real_repo, fake.command)
    rc, out, err = fake.resume(real_repo, *args, pane=None)
    assert (rc, out) == (0, ""), (rc, out, err)
    assert fake.calls() == []
    assert not folder_of(real_repo).exists(), "no loop file, no loop folder"


@pytest.mark.parametrize(
    "args", [["--resume"], ["--resume", "--no-loop"]], ids=["resume", "resume-no-loop"]
)
def test_resume_in_a_repo_with_no_sdlc_config_as_a_script_prints_nothing_and_writes_nothing(
    real_repo, tmp_path, args
):
    fake = FakeHerdr(tmp_path)
    assert loop_script(real_repo, "on")[0] == 0
    assert loop_script(real_repo, "off")[0] == 0
    assert not (real_repo / ".sdlc" / "config.yaml").exists()
    before = snapshot(folder_of(real_repo))
    rc, out, err = fake.resume(real_repo, *args)
    assert (rc, out) == (0, ""), (rc, out, err)
    assert fake.calls() == []
    assert snapshot(folder_of(real_repo)) == before, (
        "off.json stays; no loop.json written"
    )
