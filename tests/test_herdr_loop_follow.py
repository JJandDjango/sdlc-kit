"""Spec tests for herdr_loop.py, unit lf3-follow of the launcher-finds-pane contract.

When Claude leaves the watched pane, the launcher waits up to 5 minutes for the repo's one
Claude pane, follows it there (SC4.1), and with none or many after the window stops the loop
as before (SC4.2). After a follow the sidebar state moves with the launcher (SC4.3).

Each test calls main(argv, run, sleep, clock) with fakes, as tests/test_herdr_loop_pane.py
does. The fake `run` answers `herdr pane list` (a timeline: panes come, go and change what
they run), `herdr pane get`, `herdr pane process-info --pane P` (what each pane's foreground
runs, by time), `herdr pane report-metadata` and `workspace report-metadata` (it keeps a model
of what each pane's sidebar entry and the space show), `git` in the forms the launcher uses,
and `gh`. The fake `sleep` moves a fake clock and fires scheduled events (a sentinel
appearing, the loop turned off). The loop's files are real files in a temp git folder. The
launcher is started with a pane id by hand ("id") or with no argument ("none"); it follows
the same way. Nothing real runs and nothing is typed into a real pane.
"""

import json
import os
from collections import namedtuple

import pytest

OWN = "w9:p3"  # the launcher's own pane (HERDR_PANE_ID)
OLD = "w9:p1"  # the pane Claude leaves
NEW = "w9:pW"  # the pane Claude opens in
NEW2 = "w9:p4"
WS = "ws-4"  # the space of every pane of the repo
CWD = r"E:\sdlc_development_kit"
SUB = r"E:\sdlc_development_kit\engine"
OTHER_A = r"E:\ImSimProject\engine"
OTHER_B = r"E:\sdlc_development_kit_old"
T0 = 1000.0
POSITION = "plan step 4, task none"
TYPING_SUBCOMMANDS = ("send-text", "send-keys", "run")
SOURCE = "sdlc-loop"
THREE = ("sdlc_position", "sdlc_strikes", "sdlc_status")
EXITED = "stopped: session exited"
WINDOW = 300
GIVE_UP = 9000

Call = namedtuple("Call", "time argv cwd")
Report = namedtuple("Report", "time argv kind target sets clears exit")

OFF = "herdr-loop: the session loop is off"
STARTS = ["id", "none"]


class Runaway(Exception):
    """The fake clock passed GIVE_UP: the launcher never ended."""


def load():
    """Import the launcher; a missing module fails the test, it does not error it."""
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


def watching(pane=OLD, cwd=CWD):
    return f"herdr-loop: watching pane {pane} ({cwd})"


def restarted(pane, position=POSITION):
    return f"herdr-loop: restarted pane {pane} at {position}"


def moved(old=OLD, new=NEW):
    return f"herdr-loop: Claude moved from pane {old} to pane {new}; watching {new}"


def exit_message(pane, position):
    return (
        f"session-loop stopped: the session in pane {pane} exited without a wrap; "
        f"last position {position}"
    )


def stopped(kind):
    return f"herdr-loop: the loop stopped: {kind}"


def the_four(pane):
    return [
        ["pane", "send-text", pane, "/clear"],
        ["pane", "send-keys", pane, "Enter"],
        ["pane", "send-text", pane, "/sdlc:resume-session"],
        ["pane", "send-keys", pane, "Enter"],
    ]


def entry(pane, cwd, agent="claude", status="idle"):
    e = {
        "pane_id": pane,
        "cwd": cwd,
        "workspace_id": WS,
        "tab_id": f"{WS}:t1",
        "agent_status": status,
    }
    if agent:
        e["agent"] = agent
    return e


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


class FollowHarness:
    def __init__(self, tmp_path, monkeypatch, capsys, start="id"):
        self.git_dir = tmp_path / "gitdir"
        self.git_dir.mkdir(parents=True, exist_ok=True)
        self.folder = self.git_dir / "sdlc-loop"
        self.other_git = {OTHER_A: tmp_path / "other_a", OTHER_B: tmp_path / "other_b"}
        self.own_dir = tmp_path / "ownrepo"
        self.own_dir.mkdir(parents=True, exist_ok=True)
        self.home = tmp_path / "home"
        (self.home / ".claude" / "projects").mkdir(parents=True, exist_ok=True)
        monkeypatch.chdir(self.own_dir)
        monkeypatch.setenv("HERDR_PANE_ID", OWN)
        for name in ("HOME", "USERPROFILE"):
            monkeypatch.setenv(name, str(self.home))
        monkeypatch.delenv("HOMEDRIVE", raising=False)
        monkeypatch.delenv("HOMEPATH", raising=False)
        self.argv = [OLD] if start == "id" else []
        self.capsys = capsys
        self.now = T0
        self.calls = []
        self.reports = []
        self.shown = {}
        self.shown_space = {}
        self.snapshots = {}
        self.schedule = []
        self.sleeps = []
        self.first_seen = {}
        self.list_fails_from = None
        self.info_fails_from = None
        self.tl = {}
        self.order = []
        self.proc_tl = {OLD: [(0, ["claude.exe"])]}
        self._out = ""
        self.set(OWN, 0, entry(OWN, CWD, agent=None))
        self.set(OLD, 0, entry(OLD, CWD))
        self.write("loop.json", {"on": "2026-11-22T17:44:02"})

    # the loop folder
    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def exists(self, name):
        return (self.folder / name).exists()

    def turn_loop_off(self):
        (self.folder / "loop.json").unlink()

    def sentinel_at(self, seconds, kind="continue", position=POSITION):
        self.at(
            seconds,
            lambda: self.write(
                "sentinel.json",
                {
                    "kind": kind,
                    "position": position,
                    "next": "Next 31: x" if kind == "continue" else "(none)",
                    "head": "0123456789abcdef0123456789abcdef01234567",
                    "at": "2026-11-22T18:00:00",
                },
            ),
        )

    def at(self, seconds, fn):
        self.schedule.append((T0 + seconds, fn))

    def snapshot_at(self, seconds, name):
        self.at(
            seconds,
            lambda: self.snapshots.__setitem__(
                name,
                ({p: dict(t) for p, t in self.shown.items()}, dict(self.shown_space)),
            ),
        )

    # what herdr lists, by time
    def set(self, pane, seconds, e):
        if pane not in self.tl:
            self.tl[pane] = []
            self.order.append(pane)
        self.tl[pane].append((seconds, e))
        self.tl[pane].sort(key=lambda item: item[0])

    def entry_at(self, pane):
        found = None
        for seconds, e in self.tl.get(pane, []):
            if T0 + seconds <= self.now:
                found = e
        return found

    def listed(self):
        return [e for e in (self.entry_at(p) for p in self.order) if e is not None]

    def leaves(self, seconds, stale=False):
        """Claude exits in the old pane: its foreground turns to a shell. With `stale` the
        pane's list entry keeps showing `agent: claude`."""
        self.set(OLD, seconds, entry(OLD, CWD, agent="claude" if stale else None))
        self.proc_tl[OLD].append((seconds, ["pwsh.exe"]))

    def back(self, seconds):
        self.set(OLD, seconds, entry(OLD, CWD))
        self.proc_tl[OLD].append((seconds, ["claude.exe"]))

    def opens(self, seconds, pane=NEW, cwd=CWD):
        self.set(pane, seconds, entry(pane, cwd))

    def closes(self, seconds, pane):
        self.set(pane, seconds, entry(pane, CWD, agent=None))

    def procs_of(self, pane):
        if pane in self.proc_tl:
            names = []
            for seconds, spec in self.proc_tl[pane]:
                if T0 + seconds <= self.now:
                    names = spec
            return names
        e = self.entry_at(pane)
        return (
            ["claude.exe"]
            if e is not None and e.get("agent") == "claude"
            else ["pwsh.exe"]
        )

    # output
    def _drain(self):
        self._out += self.capsys.readouterr().out
        for line in self._out.splitlines():
            if line.strip() and line not in self.first_seen:
                self.first_seen[line] = self.now

    def lines(self):
        self._drain()
        return [line for line in self._out.splitlines() if line.strip()]

    # the seams
    @staticmethod
    def _same(a, b):
        return os.path.normcase(os.path.normpath(a)) == os.path.normcase(
            os.path.normpath(b)
        )

    def _git(self, argv, cwd):
        rest = argv[1:]
        folder = None
        if rest[:1] == ["-C"]:
            folder = rest[1]
            rest = rest[2:]
        elif cwd is not None:
            folder = cwd
        own = folder is None or self._same(folder, str(self.own_dir))
        if rest == ["rev-parse", "--absolute-git-dir"]:
            if own or folder in (CWD, SUB):
                return (0, self.git_dir.as_posix() + "\n")
            if folder in self.other_git:
                return (0, self.other_git[folder].as_posix() + "\n")
            return (128, "")
        if rest == ["rev-parse", "--show-toplevel"]:
            if own:
                return (0, self.own_dir.as_posix() + "\n")
            return (128, "")
        return (128, "")

    def _report(self, argv):
        kind, rest = argv[1], argv[3:]
        target = rest[0] if rest else None
        sets, clears, bad = [], [], None
        if len(rest) < 3 or rest[1] != "--source" or rest[2] != SOURCE:
            bad = "--source sdlc-loop must follow the id"
        else:
            i = 3
            while i < len(rest) and bad is None:
                flag = rest[i]
                if flag in ("--token", "--clear-token") and i + 1 < len(rest):
                    value = rest[i + 1]
                    if flag == "--token" and "=" in value:
                        name, text = value.split("=", 1)
                        sets.append((name, text))
                    elif flag == "--token":
                        bad = f"--token wants NAME=VALUE, got {value!r}"
                    else:
                        clears.append(value)
                    i += 2
                else:
                    bad = f"unknown option: {flag}"
        if bad is None and not sets and not clears:
            bad = "no token"
        code = 0
        if bad:
            code = 2
        elif kind == "workspace" and target != WS:
            code = 1
        report = Report(self.now, list(argv), kind, target, sets, clears, code)
        self.reports.append(report)
        if code == 0:
            shown = (
                self.shown.setdefault(target, {})
                if kind == "pane"
                else self.shown_space
            )
            for name, text in sets:
                shown[name] = text
            for name in clears:
                shown.pop(name, None)
        return (code, "" if code == 0 else f"error: {bad}")

    def run(self, argv, cwd=None, **kwargs):
        assert (
            isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)
        ), f"run must get an argument list of strings, got {argv!r}"
        self.calls.append(Call(self.now, list(argv), cwd))
        if argv[0] == "git":
            return self._git(argv, cwd)
        if argv[0] == "gh":
            if argv[1:3] == ["issue", "create"]:
                return (
                    0,
                    "https://github.com/JJandDjango/sdlc_development_kit/issues/233\n",
                )
            return (0, "[]")
        sub = argv[1:3]
        if sub in (["pane", "report-metadata"], ["workspace", "report-metadata"]):
            return self._report(argv)
        if sub == ["pane", "list"]:
            if (
                self.list_fails_from is not None
                and self.now >= T0 + self.list_fails_from
            ):
                return (1, "")
            return (
                0,
                json.dumps(
                    {
                        "id": "cli:pane:list",
                        "result": {"panes": self.listed(), "type": "pane_list"},
                    }
                ),
            )
        if sub == ["pane", "get"]:
            pane = self.entry_at(argv[3]) if len(argv) > 3 else None
            if pane is None:
                pane = entry(argv[3], CWD, agent=None)
            return (
                0,
                json.dumps(
                    {
                        "id": "cli:pane:get",
                        "result": {"pane": dict(pane), "type": "pane_info"},
                    }
                ),
            )
        if sub == ["pane", "process-info"]:
            if len(argv) != 5 or argv[3] != "--pane":
                return (1, "unknown option")
            if (
                self.info_fails_from is not None
                and argv[4] == OLD
                and self.now >= T0 + self.info_fails_from
            ):
                return (1, "")
            return (0, process_info_json(argv[4], self.procs_of(argv[4])))
        return (0, "")

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        if self.now > T0 + GIVE_UP or len(self.sleeps) > 20000:
            raise Runaway()
        self._drain()
        self.now += seconds
        due = sorted((s for s in self.schedule if s[0] <= self.now), key=lambda s: s[0])
        self.schedule = [s for s in self.schedule if s[0] > self.now]
        for _, fn in due:
            fn()

    def clock(self):
        return self.now

    def run_main(self):
        module = load()
        try:
            code = module.main(list(self.argv), self.run, self.sleep, self.clock)
        except Runaway:
            pytest.fail("the launcher never ended (the fake clock ran past 2.5 hours)")
        self._drain()
        return code

    # views of the log
    def herdr_calls(self):
        return [c for c in self.calls if c.argv[0] not in ("git", "gh")]

    def typed(self):
        return [
            c
            for c in self.herdr_calls()
            if c.argv[1] == "pane" and c.argv[2] in TYPING_SUBCOMMANDS
        ]

    def creates(self):
        return [
            c
            for c in self.calls
            if c.argv[0] == "gh" and c.argv[1:3] == ["issue", "create"]
        ]

    def toasts(self):
        return [
            c for c in self.herdr_calls() if c.argv[1:3] == ["notification", "show"]
        ]

    def sets_on(self, pane, name):
        return [
            text
            for r in self.reports
            if r.kind == "pane" and r.target == pane
            for n, text in r.sets
            if n == name
        ]


def flag(argv, name):
    assert name in argv and argv.index(name) + 1 < len(argv), (
        f"{name} missing from {argv}"
    )
    return argv[argv.index(name) + 1]


def norm(path):
    return os.path.normcase(os.path.normpath(path))


def assert_no_stop(h):
    assert h.creates() == [], "a follow files no issue"
    assert h.toasts() == [], "a follow shows no notice"


def assert_stop(h, code, left, position="none", seen=False):
    """The stop of today, at 5 minutes after Claude left: one issue, one notice, loop.json
    removed, one printed line, exit 1."""
    message = exit_message(OLD, position)
    assert code == 1, (
        f"the launcher must stop the loop and exit 1, main returned {code!r}"
    )
    creates = h.creates()
    assert len(creates) == 1, f"one issue per stop, got {len(creates)}"
    argv = creates[0].argv
    assert argv[1:5] == ["issue", "create", "--title", message]
    assert flag(argv, "--label") == "needs-ruling"
    prefix = f"pane {OLD}; last position {position}; last sentinel "
    body = flag(argv, "--body")
    assert body.startswith(prefix), f"issue body {body!r} does not start {prefix!r}"
    tail = body[len(prefix) :]
    if seen:
        assert norm(tail) == norm(str(h.folder / "sentinel.seen.json")), tail
    else:
        assert tail == "none", tail
    assert T0 + left + WINDOW - 0.5 <= creates[0].time <= T0 + left + WINDOW + 8, (
        f"the issue was filed {creates[0].time - T0 - left} s after Claude left, not at 300"
    )
    toasts = h.toasts()
    assert len(toasts) == 1, f"one notice per stop, got {len(toasts)}"
    assert toasts[0].argv[1:] == [
        "notification",
        "show",
        "session-loop stopped",
        "--body",
        message,
        "--sound",
        "request",
    ]
    assert not h.exists("loop.json"), "a stop removes loop.json"
    assert h.lines()[-1] == "herdr-loop: " + message


# SC4.1: a follow within the window.


@pytest.mark.parametrize("start", STARTS)
def test_sc4_1_claude_runs_in_one_other_pane_the_launcher_prints_the_moved_line_and_files_no_issue(
    tmp_path, monkeypatch, capsys, start
):
    h = FollowHarness(tmp_path, monkeypatch, capsys, start)
    h.leaves(20)
    h.opens(60)
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), OFF]
    assert T0 + 60 <= h.first_seen[moved(OLD, NEW)] <= T0 + 70, (
        "the moved line comes within a poll or two of Claude showing in the new pane"
    )
    assert_no_stop(h)
    assert h.typed() == []


@pytest.mark.parametrize("start", STARTS)
def test_sc4_1_the_next_continue_sentinel_restarts_the_session_in_the_new_pane_alone(
    tmp_path, monkeypatch, capsys, start
):
    h = FollowHarness(tmp_path, monkeypatch, capsys, start)
    h.leaves(20)
    h.opens(60)
    h.sentinel_at(100)
    h.at(250, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), restarted(NEW), OFF]
    assert [c.argv[1:] for c in h.typed()] == the_four(NEW)
    assert not [c for c in h.typed() if c.argv[3] == OLD], (
        "nothing is typed into the earlier pane"
    )
    assert_no_stop(h)


def test_sc4_1_a_continue_sentinel_that_lands_during_the_follow_waits_and_restarts_in_the_new_pane(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20)
    h.sentinel_at(40)
    h.opens(100)
    h.at(250, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), restarted(NEW), OFF]
    typed = h.typed()
    assert [c.argv[1:] for c in typed] == the_four(NEW)
    assert min(c.time for c in typed) >= T0 + 100, (
        "nothing is typed until the follow is made"
    )
    assert_no_stop(h)


def test_sc4_1_the_old_pane_counts_only_while_its_foreground_runs_claude(
    tmp_path, monkeypatch, capsys
):
    # The list still shows `agent: claude` for the old pane; its process says Claude is gone.
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20, stale=True)
    h.opens(60)
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), OFF]
    assert_no_stop(h)


@pytest.mark.parametrize("start", STARTS)
def test_sc4_1_only_a_claude_pane_of_the_repo_is_the_new_pane(
    tmp_path, monkeypatch, capsys, start
):
    h = FollowHarness(tmp_path, monkeypatch, capsys, start)
    h.set(OWN, 0, entry(OWN, CWD))  # the launcher's own pane reads claude
    h.set("w3:p2", 0, entry("w3:p2", OTHER_A))  # Claude in another repo
    h.set("w4:p1", 0, entry("w4:p1", OTHER_B))  # Claude in a lookalike folder
    h.leaves(20)
    h.set("w9:p5", 30, entry("w9:p5", CWD, agent=None))  # a shell of the repo
    h.set("w9:p6", 30, entry("w9:p6", CWD, agent="codex"))
    h.opens(60, NEW, SUB)  # Claude in a subfolder of the repo
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), OFF]
    assert_no_stop(h)


def test_sc4_1_the_follow_waits_for_a_pane_that_shows_late_in_the_window(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20)
    h.opens(310)
    h.at(400, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), OFF]
    assert T0 + 310 <= h.first_seen[moved(OLD, NEW)] <= T0 + 320
    assert_no_stop(h)


def test_sc4_1_two_panes_that_become_one_inside_the_window_are_followed_at_one(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20)
    h.opens(60, NEW)
    h.opens(60, NEW2)
    h.closes(150, NEW2)
    h.at(300, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), moved(OLD, NEW), OFF]
    assert T0 + 150 <= h.first_seen[moved(OLD, NEW)] <= T0 + 160, (
        "with two Claude panes the launcher waits and never guesses"
    )
    assert_no_stop(h)


def test_sc4_1_claude_back_in_the_watched_pane_ends_the_follow_with_no_line_and_no_stop(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20)
    h.back(100)
    h.sentinel_at(150)
    h.at(700, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), restarted(OLD), OFF]
    assert [c.argv[1:] for c in h.typed()] == the_four(OLD)
    assert_no_stop(h)


@pytest.mark.parametrize("kind", ["off", "self-wrap", "pick"])
def test_sc4_1_loop_off_a_self_wrap_and_a_pick_end_the_launcher_during_the_follow_as_today(
    tmp_path, monkeypatch, capsys, kind
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20)
    if kind == "off":
        h.at(40, h.turn_loop_off)
        last = OFF
    else:
        h.sentinel_at(40, kind=kind)
        last = stopped(kind)
    assert h.run_main() == 0
    assert h.lines() == [watching(OLD), last]
    assert_no_stop(h)
    assert h.typed() == []


# SC4.2: no single Claude pane when the window ends.


def arrange_stop(h, case):
    h.leaves(20, stale=(case == "stale-old-entry-only"))
    if case == "two":
        h.opens(60, NEW)
        h.opens(60, NEW2)
    elif case == "other-repo-only":
        h.opens(60, "w5:p1", OTHER_A)
    elif case == "list-fails":
        h.list_fails_from = 30


@pytest.mark.parametrize("start", STARTS)
@pytest.mark.parametrize(
    "case", ["none", "two", "other-repo-only", "stale-old-entry-only", "list-fails"]
)
def test_sc4_2_with_no_single_claude_pane_after_5_minutes_the_loop_stops_as_today(
    tmp_path, monkeypatch, capsys, start, case
):
    h = FollowHarness(tmp_path, monkeypatch, capsys, start)
    arrange_stop(h, case)
    code = h.run_main()
    assert_stop(h, code, 20)
    assert h.lines() == [watching(OLD), "herdr-loop: " + exit_message(OLD, "none")]
    assert h.typed() == []


@pytest.mark.parametrize("then", ["no-pane", "one-pane"])
def test_a_failed_process_read_of_the_old_pane_during_a_follow_does_not_count_claude_back(
    tmp_path, monkeypatch, capsys, then
):
    # Added at Two-Key (session 209): the design's Sources row counts the old pane only
    # while process-info shows `claude`; a failed read shows nothing, so the follow goes on.
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.leaves(20)
    h.info_fails_from = 30
    if then == "one-pane":
        h.opens(60)
        h.at(200, h.turn_loop_off)
        assert h.run_main() == 0
        assert h.lines() == [watching(OLD), moved(OLD, NEW), OFF]
        assert_no_stop(h)
    else:
        code = h.run_main()
        assert_stop(h, code, 20)
        assert h.lines() == [watching(OLD), "herdr-loop: " + exit_message(OLD, "none")]


def test_sc4_2_the_stop_names_the_last_position_and_sentinel_and_counts_from_the_exit(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.sentinel_at(10)
    h.leaves(100)
    code = h.run_main()
    assert_stop(h, code, 100, position=POSITION, seen=True)
    assert h.lines() == [
        watching(OLD),
        restarted(OLD),
        "herdr-loop: " + exit_message(OLD, POSITION),
    ]
    assert [c.argv[1:] for c in h.typed()] == the_four(OLD)


def test_sc4_2_the_earlier_panes_entry_shows_stopped_session_exited(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.sentinel_at(10)
    h.leaves(100)
    assert h.run_main() == 1
    assert h.shown.get(OLD) == {"sdlc_status": EXITED}, (
        f"the earlier pane's entry shows {h.shown.get(OLD)}"
    )
    assert h.shown_space == {"sdlc_loop": EXITED}
    assert h.sets_on(OLD, "sdlc_status") == [EXITED]
    status = [
        r
        for r in h.reports
        if r.kind == "pane" and r.target == OLD and ("sdlc_status", EXITED) in r.sets
    ]
    assert T0 + 100 + WINDOW - 0.5 <= status[0].time <= T0 + 100 + WINDOW + 8, (
        "the reason shows when the 5-minute window ends, not before"
    )
    assert not [
        r for r in h.reports if r.kind == "pane" and r.target not in (OLD,) and r.sets
    ], "no other pane's entry is set"


# SC4.3: the sidebar moves with the follow.


def test_sc4_3_within_10_seconds_of_a_follow_the_new_pane_shows_position_and_strikes_and_the_old_none(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.sentinel_at(10)  # the first session: strikes 0
    h.snapshot_at(40, "before")
    h.leaves(60)
    h.opens(100)
    h.snapshot_at(110, "after_follow")
    h.sentinel_at(150)  # the same position again in the new pane: strikes 1
    h.snapshot_at(170, "after_restart")
    h.at(250, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.lines() == [
        watching(OLD),
        restarted(OLD),
        moved(OLD, NEW),
        restarted(NEW),
        OFF,
    ]
    before, _ = h.snapshots["before"]
    assert (
        before[OLD]["sdlc_position"] == POSITION
        and before[OLD]["sdlc_strikes"] == "strikes 0"
    )
    shown, _ = h.snapshots["after_follow"]
    assert shown[NEW]["sdlc_position"] == POSITION, (
        f"the new pane shows {shown.get(NEW)}"
    )
    assert shown[NEW]["sdlc_strikes"] == "strikes 0"
    assert not set(shown.get(OLD, {})) & set(THREE), (
        f"the old pane still shows {shown.get(OLD)}"
    )
    later, _ = h.snapshots["after_restart"]
    assert later[NEW]["sdlc_position"] == POSITION
    assert later[NEW]["sdlc_strikes"] == "strikes 1", "a follow changes no strike count"
    assert not set(later.get(OLD, {})) & set(THREE)
    followed = h.first_seen[moved(OLD, NEW)]
    assert [
        r
        for r in h.reports
        if r.kind == "pane" and r.target == OLD and r.sets and r.time > followed
    ] == [], "nothing is set on the old pane after the follow"
    assert h.shown.get(NEW, {}) == {} and h.shown.get(OLD, {}) == {}, (
        "loop off clears the watched pane's entry as today"
    )
    assert all(r.target in (OLD, NEW, WS) for r in h.reports), (
        "a report names another pane"
    )
    assert_no_stop(h)


def test_sc4_3_the_new_pane_gets_its_report_within_10_seconds_of_the_moved_line(
    tmp_path, monkeypatch, capsys
):
    h = FollowHarness(tmp_path, monkeypatch, capsys)
    h.sentinel_at(10)
    h.leaves(60)
    h.opens(100)
    h.at(300, h.turn_loop_off)
    assert h.run_main() == 0
    followed = h.first_seen[moved(OLD, NEW)]
    first = [r for r in h.reports if r.kind == "pane" and r.target == NEW and r.sets]
    assert first, "nothing was reported on the new pane"
    assert first[0].time <= followed + 10
    assert {n for r in first for n, _ in r.sets} >= {"sdlc_position", "sdlc_strikes"}
    for report in first:
        assert report.exit == 0 and report.argv[4:6] == ["--source", SOURCE]
