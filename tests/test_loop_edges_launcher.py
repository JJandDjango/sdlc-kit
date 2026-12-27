"""Spec tests for herdr_loop.py, unit le1-launcher of the loop-edges contract.

SC1.1: a sidebar report (a `run_command` call whose argv holds `report-metadata`) returns
within 6 seconds of its start, on Windows too, even while a program of the report keeps its
output open for 30 seconds. These tests start real child processes (python, no window).

SC2.1 and SC2.2: a stuck sentinel (one that `os.replace` cannot move) blinds the launcher to
nothing: it still reads loop off, the 60-minute no-change stop and the session-exited stop at
each poll. These tests call main(argv, run, sleep, clock) with fakes: `run(argv, cwd=None)`
answers herdr, git and gh; `sleep` moves a fake clock and fires scheduled events (the harness
gives up after 2.5 fake hours and main's result reads None, so a launcher that spins at a stuck
sentinel fails on an assertion); `os.replace` is replaced by a fake that fails for a file named
`sentinel.json`. The loop files are real files in a temp git folder. No herdr starts and
nothing is typed into a real pane.
"""

import json
import os
import signal
import sys
import time
from collections import namedtuple

import pytest

PANE = "w9:p1"
CWD = r"E:\sdlc_development_kit"
T0 = 1000.0
POSITION = "plan step 4, task none"
TYPING_SUBCOMMANDS = ("send-text", "send-keys", "run")
SESSION_A = "4e40fb9b-9c8d-4106-b4f4-bc32d7a71559"
HUNG = 3600
FOLLOW = 300
SLACK = 10
GIVE_UP = 9000
OFF = "herdr-loop: the session loop is off"
SOURCE = "sdlc-loop"

Call = namedtuple("Call", "time argv cwd")


class Runaway(Exception):
    """The fake clock passed GIVE_UP: the launcher never ended."""


def load():
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


# SC1.1: a report returns within 6 seconds.

NO_WINDOW = "getattr(subprocess, 'CREATE_NO_WINDOW', 0)"


def holder_script(pidfile, parent_sleeps):
    """A program that starts a child holding its own stdout and stderr for 30 seconds.

    The child's pid goes to `pidfile`. The program then prints `ok` and either sleeps 30
    seconds (`parent_sleeps`) or ends with exit code 3 at once.
    """
    return (
        "import subprocess, sys, time\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'],\n"
        "    stdin=subprocess.DEVNULL, stdout=sys.stdout, stderr=sys.stderr,\n"
        f"    creationflags={NO_WINDOW})\n"
        f"open({str(pidfile)!r}, 'w').write(str(child.pid))\n"
        "print('ok', flush=True)\n"
        + ("time.sleep(30)\n" if parent_sleeps else "sys.exit(3)\n")
    )


def report_argv(script):
    return [
        sys.executable,
        "-c",
        script,
        "pane",
        "report-metadata",
        PANE,
        "--source",
        SOURCE,
        "--token",
        "sdlc_position=plan step 1, task none",
    ]


def kill_held(pidfile):
    try:
        pid = int(pidfile.read_text())
    except (OSError, ValueError):
        return
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        pass


def test_sc1_1_a_report_whose_program_keeps_the_output_open_30_seconds_returns_124_within_6_seconds(
    tmp_path,
):
    module = load()
    pidfile = tmp_path / "held.pid"
    try:
        started = time.monotonic()
        code, out = module.run_command(
            report_argv(holder_script(pidfile, parent_sleeps=True))
        )
        elapsed = time.monotonic() - started
    finally:
        kill_held(pidfile)
    assert elapsed <= 6, f"the report returned after {elapsed:.1f} seconds, past 6"
    assert code == 124, f"a report that ran past its limit returned {code}, not 124"
    assert out == "", f"a report past its limit returns no output, got {out!r}"


def test_sc1_1_a_report_that_ends_at_once_returns_its_own_exit_and_output_while_a_child_holds_the_output(
    tmp_path,
):
    module = load()
    pidfile = tmp_path / "held.pid"
    try:
        started = time.monotonic()
        code, out = module.run_command(
            report_argv(holder_script(pidfile, parent_sleeps=False))
        )
        elapsed = time.monotonic() - started
    finally:
        kill_held(pidfile)
    assert elapsed <= 6, f"the report returned after {elapsed:.1f} seconds, past 6"
    assert code == 3, f"a report that ended with exit 3 returned {code}"
    assert out.strip() == "ok", f"its output came back as {out!r}"


# The fakes for SC2.1 and SC2.2.


def sentinel(kind="continue", position=POSITION, next_="Next 49: loop-edges"):
    return {
        "kind": kind,
        "position": position,
        "next": next_,
        "head": "0123456789abcdef0123456789abcdef01234567",
        "at": "2026-12-20T18:00:00",
    }


def watching(pane=PANE, cwd=CWD):
    return f"herdr-loop: watching pane {pane} ({cwd})"


def exit_message(pane, position):
    return (
        f"session-loop stopped: the session in pane {pane} exited without a wrap; "
        f"last position {position}"
    )


def hung_message(pane, position):
    return (
        f"session-loop stopped: the session in pane {pane} showed no change for "
        f"60 minutes; last position {position}"
    )


def process_info_json(pane, names):
    procs = [
        {
            "argv": [f"C:\\Users\\hyden\\.local\\bin\\{name}", "--model", "x"],
            "argv0": f"C:\\Users\\hyden\\.local\\bin\\{name}",
            "cmdline": "...",
            "cwd": "E:\\sdlc_development_kit\\",
            "name": name,
            "pid": 23648 + i,
        }
        for i, name in enumerate(names)
    ]
    return json.dumps(
        {
            "id": "cli:pane:process_info",
            "result": {
                "process_info": {
                    "foreground_process_group_id": 23648,
                    "foreground_processes": procs,
                    "pane_id": pane,
                    "shell_pid": 6764,
                },
                "type": "pane_process_info",
            },
        }
    )


class Stuck:
    """os.replace fails (PermissionError) for any source file named sentinel.json."""

    def __init__(self, monkeypatch):
        self.attempts = 0
        real = os.replace

        def fake(src, dst, *args, **kwargs):
            if os.path.basename(os.fspath(src)) == "sentinel.json":
                self.attempts += 1
                raise PermissionError(13, "the file is in use by another process")
            return real(src, dst, *args, **kwargs)

        monkeypatch.setattr(os, "replace", fake)


class Harness:
    """`timeline`: (seconds after T0, agent_status) for `herdr pane get`.
    `processes`: (seconds after T0, foreground process names) for `herdr pane process-info`.
    `at(seconds, fn)` runs fn when the fake clock passes T0+seconds, inside a sleep.
    """

    def __init__(
        self,
        tmp_path,
        monkeypatch,
        capsys,
        timeline=((0, "idle"),),
        processes=((0, ["claude.exe"]),),
    ):
        self.git_dir = tmp_path / "gitdir"
        self.git_dir.mkdir()
        self.folder = self.git_dir / "sdlc-loop"
        self.home = tmp_path / "home"
        (self.home / ".claude" / "projects").mkdir(parents=True)
        for name in ("HOME", "USERPROFILE"):
            monkeypatch.setenv(name, str(self.home))
        monkeypatch.delenv("HOMEDRIVE", raising=False)
        monkeypatch.delenv("HOMEPATH", raising=False)
        self.capsys = capsys
        self.timeline = sorted(timeline)
        self.processes = sorted(processes, key=lambda p: p[0])
        self.now = T0
        self.calls = []
        self.sleeps = []
        self.schedule = []
        self.clock_reads = 0
        self.removed_at = None
        self._out = ""
        self.stuck = Stuck(monkeypatch)
        self.write("loop.json", {"on": "2026-12-20T17:44:02"})

    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def exists(self, name):
        return (self.folder / name).exists()

    def turn_loop_off(self):
        (self.folder / "loop.json").unlink()
        self.removed_at = self.now

    def at(self, seconds, fn):
        self.schedule.append((T0 + seconds, fn))

    def lines(self):
        self._out += self.capsys.readouterr().out
        return [line for line in self._out.splitlines() if line.strip()]

    @staticmethod
    def _last_at(entries, moment):
        value = entries[0][1]
        for seconds, item in entries:
            if T0 + seconds <= moment:
                value = item
        return value

    def run(self, argv, cwd=None):
        assert (
            isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)
        ), f"run must get an argument list of strings, got {argv!r}"
        self.calls.append(Call(self.now, list(argv), cwd))
        head = argv[0]
        if head == "git":
            if argv[1:] == ["-C", CWD, "rev-parse", "--absolute-git-dir"]:
                return (0, str(self.git_dir) + "\n")
            return (128, "")
        if head == "gh":
            if argv[1:3] == ["issue", "create"]:
                return (
                    0,
                    "https://github.com/JJandDjango/sdlc_development_kit/issues/190\n",
                )
            return (0, "[]")
        if argv[1:3] == ["pane", "get"]:
            if argv[3:] != [PANE]:
                return (1, "")
            pane = {
                "agent_status": self._last_at(self.timeline, self.now),
                "cwd": CWD,
                "pane_id": PANE,
                "tab_id": "w9:t1",
                "workspace_id": "w9",
                "agent": "claude",
                "agent_session": {
                    "agent": "claude",
                    "kind": "id",
                    "source": "herdr:claude",
                    "value": SESSION_A,
                },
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
        if argv[1:3] == ["pane", "process-info"]:
            if argv[3:] != ["--pane", PANE]:
                return (1, "")
            return (0, process_info_json(PANE, self._last_at(self.processes, self.now)))
        return (0, "")

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        if self.now > T0 + GIVE_UP or len(self.sleeps) > 20000:
            raise Runaway()
        self.now += seconds
        due = sorted((s for s in self.schedule if s[0] <= self.now), key=lambda s: s[0])
        self.schedule = [s for s in self.schedule if s[0] > self.now]
        for _, fn in due:
            fn()

    def clock(self):
        self.clock_reads += 1
        if self.clock_reads > 400000:
            raise Runaway()
        return self.now

    def run_main(self):
        module = load()
        try:
            return module.main([PANE], self.run, self.sleep, self.clock)
        except Runaway:
            return None

    def typed(self):
        return [
            c
            for c in self.calls
            if c.argv[0] not in ("git", "gh")
            and c.argv[1] == "pane"
            and c.argv[2] in TYPING_SUBCOMMANDS
        ]

    def creates(self):
        return [
            c
            for c in self.calls
            if c.argv[0] == "gh" and c.argv[1:3] == ["issue", "create"]
        ]

    def toasts(self):
        return [
            c
            for c in self.calls
            if c.argv[0] not in ("git", "gh")
            and c.argv[1:3] == ["notification", "show"]
        ]


def flag(argv, name):
    assert name in argv, f"{name} missing from {argv}"
    return argv[argv.index(name) + 1]


def assert_stopped(h, code, message):
    """The launcher stopped the loop: one issue, one toast, loop.json removed, exit 1."""
    assert code == 1, (
        f"the launcher must stop the loop and exit 1, main returned {code!r}"
    )
    creates = h.creates()
    assert len(creates) == 1, f"one issue per stop, got {len(creates)}"
    assert creates[0].argv[:3] == ["gh", "issue", "create"]
    assert flag(creates[0].argv, "--title") == message
    assert flag(creates[0].argv, "--label") == "needs-ruling"
    assert len(h.toasts()) == 1, f"one toast per stop, got {len(h.toasts())}"
    assert not h.exists("loop.json"), "a stop removes loop.json"
    assert h.lines()[-1] == "herdr-loop: " + message
    assert h.typed() == [], "a stop types nothing"


# SC2.1: loop off past a stuck sentinel.


def test_sc2_1_a_stuck_continue_sentinel_still_reads_loop_off_within_4_seconds(
    tmp_path, monkeypatch, capsys
):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.at(20, lambda: h.write("sentinel.json", sentinel(kind="continue")))
    h.at(60, h.turn_loop_off)
    code = h.run_main()
    assert h.removed_at is not None, (
        "the launcher never reached the moment loop.json was removed"
    )
    assert h.stuck.attempts >= 1, (
        "the launcher never tried to move the continue sentinel"
    )
    assert code == 0, (
        f"loop off must end the launcher with exit 0, main returned {code!r}"
    )
    assert h.now - h.removed_at <= 4, (
        f"the launcher ended {h.now - h.removed_at} seconds after loop.json was removed"
    )
    lines = h.lines()
    assert lines[-1] == OFF
    assert lines.count(OFF) == 1
    assert h.typed() == [], "a sentinel that cannot be moved restarts nothing"
    assert h.creates() == []


@pytest.mark.parametrize("kind", ["self-wrap", "pick"])
def test_sc2_1_a_stuck_old_sentinel_at_the_launchers_start_still_reads_loop_off_within_4_seconds(
    tmp_path, monkeypatch, capsys, kind
):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.write("sentinel.json", sentinel(kind=kind))
    h.at(60, h.turn_loop_off)
    code = h.run_main()
    assert h.removed_at is not None, (
        "the launcher never reached the moment loop.json was removed"
    )
    assert h.stuck.attempts >= 1, (
        f"the launcher never tried to set the old {kind} sentinel aside"
    )
    assert code == 0, (
        f"loop off must end the launcher with exit 0, main returned {code!r}"
    )
    assert h.now - h.removed_at <= 4, (
        f"the launcher ended {h.now - h.removed_at} seconds after loop.json was removed"
    )
    lines = h.lines()
    assert lines[-1] == OFF
    assert lines.count(OFF) == 1
    assert not [line for line in lines if "the loop stopped" in line], (
        f"an old {kind} sentinel that cannot be set aside is never read as a reason to stop"
    )
    assert h.typed() == []
    assert h.creates() == []


# SC2.2: the two stops past a stuck continue sentinel.


def test_sc2_2_a_stuck_continue_sentinel_still_ends_a_hung_session_in_the_stop_for_a_hung_session(
    tmp_path, monkeypatch, capsys
):
    h = Harness(tmp_path, monkeypatch, capsys, timeline=[(0, "working")])
    h.at(30, lambda: h.write("sentinel.json", sentinel(kind="continue")))
    code = h.run_main()
    assert h.stuck.attempts >= 1, (
        "the launcher never tried to move the continue sentinel"
    )
    assert_stopped(h, code, hung_message(PANE, "none"))
    stopped = h.creates()[0].time
    assert T0 + HUNG - 0.5 <= stopped <= T0 + HUNG + SLACK, (
        f"stopped at {stopped - T0} s after the start, not at 60 minutes"
    )


def test_sc2_2_a_stuck_continue_sentinel_still_ends_a_session_that_exits_with_no_wrap_in_that_stop(
    tmp_path, monkeypatch, capsys
):
    h = Harness(
        tmp_path,
        monkeypatch,
        capsys,
        processes=[(0, ["claude.exe"]), (100, ["pwsh.exe"])],
    )
    h.at(30, lambda: h.write("sentinel.json", sentinel(kind="continue")))
    code = h.run_main()
    assert h.stuck.attempts >= 1, (
        "the launcher never tried to move the continue sentinel"
    )
    assert_stopped(h, code, exit_message(PANE, "none"))
    stopped = h.creates()[0].time
    assert T0 + 100 + FOLLOW <= stopped <= T0 + 100 + FOLLOW + SLACK, (
        f"stopped at {stopped - T0} s: Claude was gone from the pane from 100 s, for 5 minutes"
    )
