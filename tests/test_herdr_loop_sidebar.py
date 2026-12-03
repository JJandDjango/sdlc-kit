"""Spec tests for herdr_loop.py, units sb1-sidebar-tokens and sb2-sidebar-stops of the
session-loop-sidebar contract. sb1's tests come first; sb2's follow its comment block.

The launcher reports `sdlc_position` and `sdlc_strikes` on its own pane, source `sdlc-loop`,
and clears the loop's tokens at loop off. A report is the herdr call
`herdr pane report-metadata <pane> --source sdlc-loop --token NAME=VALUE ...`; a clear is the
same call with `--clear-token NAME`.

Each test calls main(argv, run, sleep, clock) with fakes. The fake `run` takes an argument
list alone at a report call (a keyword argument there raises, as the fake of
tests/test_herdr_loop.py would), answers herdr, git and gh, and keeps a model of what the
sidebar shows: the pane's tokens that a successful report left. The fake `sleep` moves a
fake clock and fires scheduled events. The loop files are real files in a temp git folder.
No herdr starts and nothing is typed into a real pane. One test starts a real process, to
pin the 5-second limit of `run_command`.

sb3 (`waiting`) is not pinned here, and no absence of it is pinned either.
"""
import json
import os
import random
import sys
import time
from collections import Counter, namedtuple

import pytest

PANE = "w9:p1"
CWD = r"E:\sdlc_development_kit"
OTHER_PANE = "w3:p7"
OTHER_CWD = "C:/work/another repo"
T0 = 1000.0
POSITION = "plan step 4, task none"
POSITION_2 = "plan step 5, task t2-code"
POSITION_3 = "plan step 6, task none"
TYPING_SUBCOMMANDS = ("send-text", "send-keys", "run")
SESSION_A = "4e40fb9b-9c8d-4106-b4f4-bc32d7a71559"
SOURCE = "sdlc-loop"
THREE = ("sdlc_position", "sdlc_strikes", "sdlc_status")
LOOP_TOKENS = THREE + ("sdlc_loop",)
GIVE_UP = 9000

Call = namedtuple("Call", "time argv cwd")
Report = namedtuple("Report", "time argv kind target source sets clears exit bad")


class Runaway(Exception):
    """The fake clock passed GIVE_UP: the launcher never ended."""


def load():
    """Import the launcher; a missing module fails the test, it does not error it."""
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


def sentinel(kind="continue", position=POSITION, next_="Next 31: session-loop-sidebar"):
    return {"kind": kind, "position": position, "next": next_,
            "head": "0123456789abcdef0123456789abcdef01234567",
            "at": "2026-11-22T18:00:00"}


def watching(pane=PANE, cwd=CWD):
    return f"herdr-loop: watching pane {pane} ({cwd})"


def restarted(pane=PANE, position=POSITION):
    return f"herdr-loop: restarted pane {pane} at {position}"


OFF = "herdr-loop: the session loop is off"
SIDEBAR_PREFIX = "herdr-loop: sidebar not updated"


def failed_line(code):
    return f"herdr-loop: sidebar not updated (herdr exit {code})"


def the_four(pane):
    return [["pane", "send-text", pane, "/clear"], ["pane", "send-keys", pane, "Enter"],
            ["pane", "send-text", pane, "/resume-session"], ["pane", "send-keys", pane, "Enter"]]


def process_info_json(pane, names):
    procs = [{"argv": [f"C:\\Users\\hyden\\.local\\bin\\{name}", "--model", "x"],
              "argv0": f"C:\\Users\\hyden\\.local\\bin\\{name}", "cmdline": "...",
              "cwd": "E:\\sdlc_development_kit\\", "name": name, "pid": 23648 + i}
             for i, name in enumerate(names)]
    return json.dumps({"id": "cli:pane:process_info",
                       "result": {"process_info": {"foreground_process_group_id": 23648,
                                                   "foreground_processes": procs,
                                                   "pane_id": pane, "shell_pid": 6764},
                                  "type": "pane_process_info"}})


class Harness:
    """The fakes for main(argv, run, sleep, clock), one event log, one fake clock.

    `timeline`: (seconds after T0, agent_status) entries for `herdr pane get`.
    `report_exit(index, now, report)`: the exit code of the index-th report call (0 when
    None); a 124 also moves the fake clock by 5 seconds, the wait of a report that hung.
    `shown` is what the pane's sidebar shows: the tokens left by successful pane reports.
    """

    def __init__(self, tmp_path, monkeypatch, capsys, pane=PANE, cwd=CWD,
                 timeline=((0, "idle"),), report_exit=None):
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
        self.pane = pane
        self.workspace = pane.split(":")[0]
        self.cwd = cwd
        self.timeline = sorted(timeline)
        self.report_exit = report_exit
        self.now = T0
        self.calls = []
        self.reports = []
        self.shown = {}
        self.shown_space = {}
        self.snapshots = []
        self.sleeps = []
        self.schedule = []
        self.clock_reads = 0
        self.removed_at = None
        self._out = ""
        self.write("loop.json", {"on": "2026-11-22T17:44:02"})

    # files
    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def read(self, name):
        return json.loads((self.folder / name).read_text(encoding="utf-8"))

    def exists(self, name):
        return (self.folder / name).exists()

    def turn_loop_off(self):
        (self.folder / "loop.json").unlink()
        self.removed_at = self.now

    def send(self, positions, start=30, gap=60):
        for i, position in enumerate(positions):
            self.at(start + gap * i, lambda p=position: self.write("sentinel.json",
                                                                     sentinel(position=p)))

    def snapshot_at(self, seconds):
        self.at(seconds, lambda: self.snapshots.append(dict(self.shown)))

    # events
    def at(self, seconds, fn):
        self.schedule.append((T0 + seconds, fn))

    def lines(self):
        self._out += self.capsys.readouterr().out
        return [line for line in self._out.splitlines() if line.strip()]

    def sidebar_lines(self):
        return [line for line in self.lines() if line.startswith(SIDEBAR_PREFIX)]

    def other_lines(self):
        return [line for line in self.lines() if not line.startswith(SIDEBAR_PREFIX)]

    @staticmethod
    def _last_at(entries, moment, default=None):
        value = default
        for seconds, item in entries:
            if T0 + seconds <= moment:
                value = item
        return value

    # the seams
    def run(self, argv, cwd=None, **kwargs):
        assert isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv), \
            f"run must get an argument list of strings, got {argv!r}"
        self.calls.append(Call(self.now, list(argv), cwd))
        head = argv[0]
        if head == "git":
            if argv[1:] == ["-C", self.cwd, "rev-parse", "--absolute-git-dir"]:
                return (0, str(self.git_dir) + "\n")
            return (128, "")
        if head == "gh":
            if argv[1:3] == ["issue", "create"]:
                return (0, "https://github.com/JJandDjango/sdlc_development_kit/issues/190\n")
            return (0, "[]")
        if argv[1:3] in (["pane", "report-metadata"], ["workspace", "report-metadata"]):
            if cwd is not None or kwargs:
                raise AssertionError(
                    f"a report call takes an argument list alone, got cwd={cwd!r} {kwargs!r}")
            return self._report(argv)
        if argv[1:3] == ["pane", "get"]:
            if argv[3:] != [self.pane]:
                return (1, "")
            pane = {"agent": "claude",
                    "agent_session": {"agent": "claude", "kind": "id",
                                      "source": "herdr:claude", "value": SESSION_A},
                    "agent_status": self._last_at(self.timeline, self.now),
                    "cwd": self.cwd, "pane_id": self.pane, "tab_id": f"{self.workspace}:t1",
                    "workspace_id": self.workspace}
            return (0, json.dumps({"id": "cli:pane:get",
                                   "result": {"pane": pane, "type": "pane_info"}}))
        if argv[1:3] == ["pane", "process-info"]:
            if argv[3:] != ["--pane", self.pane]:
                return (1, f"unknown option: {argv[3] if len(argv) > 3 else ''}")
            return (0, process_info_json(self.pane, ["claude.exe"]))
        return (0, "")

    def _report(self, argv):
        """herdr's report-metadata: the id first, then --source ID, then --token and
        --clear-token pairs; the id must be this pane (or its space)."""
        kind, rest = argv[1], argv[3:]
        target = rest[0] if rest else None
        source, sets, clears, bad = None, [], [], None
        if len(rest) < 3 or rest[1] != "--source":
            bad = "--source must follow the id"
        else:
            source = rest[2]
            i = 3
            while i < len(rest) and bad is None:
                flag = rest[i]
                if flag in ("--token", "--clear-token") and i + 1 < len(rest):
                    value = rest[i + 1]
                    if flag == "--token":
                        if "=" in value:
                            name, text = value.split("=", 1)
                            sets.append((name, text))
                        else:
                            bad = f"--token wants NAME=VALUE, got {value!r}"
                    else:
                        clears.append(value)
                    i += 2
                else:
                    bad = f"unknown option: {flag}"
            if bad is None and not sets and not clears:
                bad = "no token"
        own = self.pane if kind == "pane" else self.workspace
        if bad:
            code, out = 2, f"error: {bad}"
        elif target != own:
            code, out = 1, "pane_not_found"
        else:
            code, out = 0, ""
        report = Report(self.now, list(argv), kind, target, source, sets, clears, code, bad)
        if code == 0 and self.report_exit is not None:
            code = self.report_exit(len(self.reports), self.now, report)
            out = "" if code == 0 else "herdr: report failed"
        report = report._replace(exit=code)
        self.reports.append(report)
        if code == 124:
            self.now += 5
        if code == 0:
            shown = self.shown if kind == "pane" else self.shown_space
            for name, text in sets:
                shown[name] = text
            for name in clears:
                shown.pop(name, None)
        return (code, out)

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
            return module.main([self.pane], self.run, self.sleep, self.clock)
        except Runaway:
            pytest.fail("the launcher never ended (the fake clock ran past 2.5 hours)")

    # views of the log
    def herdr_calls(self):
        return [c for c in self.calls if c.argv[0] not in ("git", "gh")]

    def typed(self):
        return [c for c in self.herdr_calls()
                if c.argv[1] == "pane" and c.argv[2] in TYPING_SUBCOMMANDS]

    def creates(self):
        return [c for c in self.calls if c.argv[0] == "gh" and c.argv[1:3] == ["issue", "create"]]

    def toasts(self):
        return [c for c in self.herdr_calls() if c.argv[1:3] == ["notification", "show"]]

    def agent_reports(self):
        return [c for c in self.herdr_calls()
                if c.argv[1:3] in (["pane", "report-agent"], ["pane", "release-agent"])]

    def sets(self, name):
        """The values the launcher reported for a pane token, in order."""
        return [text for r in self.reports if r.kind == "pane"
                for n, text in r.sets if n == name]

    def set_reports(self, name):
        return [r for r in self.reports if r.kind == "pane" and any(n == name for n, _ in r.sets)]

    def after_off(self):
        assert self.removed_at is not None, "the test never turned the loop off"
        return [r for r in self.reports if r.time >= self.removed_at]


def assert_well_formed(h):
    """Every herdr pane call names the launcher's own pane, and no other."""
    for call in h.herdr_calls():
        if call.argv[1:3] == ["pane", "process-info"]:
            assert call.argv[3:5] == ["--pane", h.pane], f"a call names another pane: {call.argv}"
        elif call.argv[1] == "pane":
            assert call.argv[3] == h.pane, f"a call names another pane: {call.argv}"
    for seconds in h.sleeps:
        assert 0 <= seconds <= 5, f"a sleep of {seconds} seconds leaves the folder unread"
    assert not h.agent_reports(), "the launcher must not report or release an agent"


def expected_runs(positions):
    """The reported values: each token's values in order, a repeat of the last one dropped."""
    pos, strikes = [], []
    for i, p in enumerate(positions):
        s = "strikes 1" if i > 0 and p == positions[i - 1] else "strikes 0"
        if not pos or pos[-1] != p:
            pos.append(p)
        if not strikes or strikes[-1] != s:
            strikes.append(s)
    return pos, strikes


def strikes_of(positions):
    return ["strikes 1" if i > 0 and p == positions[i - 1] else "strikes 0"
            for i, p in enumerate(positions)]


# SC1.1 and SC1.2: the position and the strike count after a restart.

@pytest.mark.parametrize("pane, cwd", [(PANE, CWD), (OTHER_PANE, OTHER_CWD)])
def test_sc1_1_a_continue_sentinel_reports_its_position_and_strikes_0_on_the_launchers_pane(
        tmp_path, monkeypatch, capsys, pane, cwd):
    h = Harness(tmp_path, monkeypatch, capsys, pane=pane, cwd=cwd)
    h.send([POSITION])
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.sets("sdlc_position") == [POSITION]
    assert h.sets("sdlc_strikes") == ["strikes 0"]
    for report in h.reports:
        assert report.bad is None, report.bad
        if report.kind == "workspace":
            assert report.target == h.workspace, report.argv
            assert report.sets == [] and report.clears == ["sdlc_loop"], report.argv
            continue
        assert report.argv[1:3] == ["pane", "report-metadata"]
        assert report.argv[3] == pane and report.argv[4:6] == ["--source", SOURCE]


def test_sc1_1_the_position_is_the_sentinels_text_verbatim(tmp_path, monkeypatch, capsys):
    text = "plan step 9, task t3-wrap"
    h = Harness(tmp_path, monkeypatch, capsys)
    h.send([text])
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.sets("sdlc_position") == [text]
    assert any(f"sdlc_position={text}" in r.argv for r in h.reports)


@pytest.mark.parametrize("idle_after", [0, 70])
def test_sc1_1_the_position_shows_within_10_seconds_of_the_restart(
        tmp_path, monkeypatch, capsys, idle_after):
    wrote = 30
    h = Harness(tmp_path, monkeypatch, capsys,
                timeline=[(0, "working"), (wrote + idle_after, "idle")] if idle_after
                else [(0, "idle")])
    h.send([POSITION], start=wrote)
    h.at(wrote + 300, h.turn_loop_off)
    assert h.run_main() == 0
    typed = h.typed()
    assert [c.argv[1:] for c in typed] == the_four(PANE)
    for name, value in (("sdlc_position", POSITION), ("sdlc_strikes", "strikes 0")):
        reports = h.set_reports(name)
        assert len(reports) == 1 and reports[0].sets and (name, value) in reports[0].sets
        assert T0 + wrote <= reports[0].time <= typed[3].time + 10, \
            f"{name} reported at {reports[0].time - T0}, the restart ended at {typed[3].time - T0}"


def test_sc1_2_a_session_that_ends_where_it_started_reports_strikes_1_within_10_seconds(
        tmp_path, monkeypatch, capsys):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.send([POSITION, POSITION], start=30, gap=60)
    h.at(300, h.turn_loop_off)
    assert h.run_main() == 0
    typed = h.typed()
    assert [c.argv[1:] for c in typed] == the_four(PANE) * 2
    assert h.sets("sdlc_strikes") == ["strikes 0", "strikes 1"]
    one = [r for r in h.set_reports("sdlc_strikes") if ("sdlc_strikes", "strikes 1") in r.sets]
    assert len(one) == 1
    assert T0 + 90 <= one[0].time <= typed[7].time + 10
    assert h.sets("sdlc_position") == [POSITION], "an unchanged position is not reported again"


@pytest.mark.parametrize("positions", [
    [POSITION, POSITION],
    [POSITION, POSITION_2],
    [POSITION, POSITION_2, POSITION_2],
    [POSITION, POSITION, POSITION_2],
    [POSITION, POSITION, POSITION_2, POSITION_2, POSITION_3],
    [POSITION, POSITION_2, POSITION, POSITION_2],
], ids=["repeat", "move", "move-repeat", "repeat-move", "repeat-move-repeat-move", "back-and-forth"])
def test_sc1_2_a_token_is_reported_when_its_value_changes_and_not_otherwise(
        tmp_path, monkeypatch, capsys, positions):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.send(positions)
    h.at(30 + 60 * len(positions) + 60, h.turn_loop_off)
    assert h.run_main() == 0
    want_pos, want_strikes = expected_runs(positions)
    assert h.sets("sdlc_position") == want_pos
    assert h.sets("sdlc_strikes") == want_strikes
    assert len(h.typed()) == 4 * len(positions)


# SC1.3: the launcher names only its own pane or its space, and reports no agent.

def one_full_run(h, positions=(POSITION, POSITION_2)):
    h.send(list(positions))
    h.at(30 + 60 * len(positions) + 60, h.turn_loop_off)
    assert h.run_main() == 0


@pytest.mark.parametrize("pane, cwd", [(PANE, CWD), (OTHER_PANE, OTHER_CWD)])
def test_sc1_3_every_report_names_only_the_launchers_pane_or_its_space_with_source_sdlc_loop(
        tmp_path, monkeypatch, capsys, pane, cwd):
    h = Harness(tmp_path, monkeypatch, capsys, pane=pane, cwd=cwd)
    one_full_run(h)
    assert h.reports, "the launcher reported nothing to the sidebar"
    for report in h.reports:
        assert report.bad is None, f"{report.argv}: {report.bad}"
        assert report.argv[0] == h.calls[0].argv[0], "reports go through the same herdr"
        if report.kind == "pane":
            assert report.target == pane, f"a report names another pane: {report.argv}"
        else:
            assert report.kind == "workspace"
            assert report.target == h.workspace, f"a report names another space: {report.argv}"
        assert report.source == SOURCE
        assert {n for n, _ in report.sets} | set(report.clears) <= set(LOOP_TOKENS)
    assert not any("sdlc:tree" in a for c in h.herdr_calls() for a in c.argv), \
        "the tree pane's source is the seat hook's alone"
    assert_well_formed(h)


def test_sc1_3_no_report_agent_release_agent_and_no_flag_beyond_source_token_and_clear_token(
        tmp_path, monkeypatch, capsys):
    h = Harness(tmp_path, monkeypatch, capsys)
    one_full_run(h)
    assert h.reports, "the launcher reported nothing to the sidebar"
    assert h.agent_reports() == []
    assert not [c for c in h.herdr_calls() if c.argv[2:3] in (["report-agent"], ["release-agent"])]
    for report in h.reports:
        flags = [a for a in report.argv[4:] if a.startswith("--")]
        assert set(flags) <= {"--source", "--token", "--clear-token"}, flags
        for banned in ("--agent", "--display-agent", "--title", "--ttl-ms", "--state"):
            assert banned not in report.argv


# SC4.1: loop off clears the pane's tokens within 10 seconds.

def clear_names(reports):
    names = []
    for report in reports:
        names += report.clears
    return names


@pytest.mark.parametrize("pane, cwd", [(PANE, CWD), (OTHER_PANE, OTHER_CWD)])
def test_sc4_1_loop_off_clears_the_three_pane_tokens_within_10_seconds(
        tmp_path, monkeypatch, capsys, pane, cwd):
    h = Harness(tmp_path, monkeypatch, capsys, pane=pane, cwd=cwd)
    h.send([POSITION])
    h.snapshot_at(190)
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.snapshots[0] == {"sdlc_position": POSITION, "sdlc_strikes": "strikes 0"}
    post = h.after_off()
    assert Counter(clear_names(post)) == Counter(THREE), "each of the three is cleared once"
    for report in post:
        assert report.kind == "pane" and report.target == pane and report.source == SOURCE
        assert report.sets == []
        assert report.time <= h.removed_at + 10, "the clear came more than 10 seconds late"
    assert h.shown == {}, "the sidebar still shows a token of the loop"
    assert len(h.typed()) == 4, "no restart after loop off"
    assert h.lines()[-1] == OFF


def test_sc4_1_loop_off_clears_the_three_tokens_though_nothing_was_reported(
        tmp_path, monkeypatch, capsys):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.at(42, h.turn_loop_off)
    assert h.run_main() == 0
    post = h.after_off()
    assert Counter(clear_names(post)) == Counter(THREE)
    assert all(r.kind == "pane" and r.target == PANE and r.source == SOURCE and not r.sets
               for r in post)
    assert h.typed() == []
    assert h.lines() == [watching(), OFF]


def test_sc4_1_with_no_loop_json_and_no_sentinel_the_launcher_polls_once_more_after_2_seconds(
        tmp_path, monkeypatch, capsys):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.at(50, h.turn_loop_off)
    assert h.run_main() == 0
    post = h.after_off()
    assert post, "no clear after loop off"
    assert min(r.time for r in post) >= h.removed_at + 2, \
        "loop off was read at the first poll that found loop.json gone"
    assert max(r.time for r in post) <= h.removed_at + 10


@pytest.mark.parametrize("kind", ["self-wrap", "pick"])
def test_sc4_1_a_sentinel_that_lands_during_the_extra_poll_is_read_before_loop_off(
        tmp_path, monkeypatch, capsys, kind):
    h = Harness(tmp_path, monkeypatch, capsys)
    h.at(50, h.turn_loop_off)
    h.at(51, lambda: h.write("sentinel.json", sentinel(kind=kind, next_="(none)")))
    assert h.run_main() == 0
    assert h.lines() == [watching(), f"herdr-loop: the loop stopped: {kind}"]
    assert h.typed() == []


def test_sc4_1_loop_off_while_waiting_for_the_pane_to_go_idle_clears_and_restarts_nothing(
        tmp_path, monkeypatch, capsys):
    h = Harness(tmp_path, monkeypatch, capsys, timeline=[(0, "working"), (600, "idle")])
    h.send([POSITION])
    h.at(100, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.typed() == [], "a pane waiting to go idle is not restarted after loop off"
    assert not any("restarted pane" in line for line in h.lines())
    post = h.after_off()
    assert Counter(clear_names(post)) == Counter(THREE)
    assert max(r.time for r in post) <= h.removed_at + 10
    assert h.shown == {}
    assert h.now < T0 + 600, "the launcher kept waiting for the pane after loop off"


@pytest.mark.parametrize("code", [1, 124])
def test_sc4_1_a_failed_clear_is_tried_once_and_the_launcher_still_exits_0(
        tmp_path, monkeypatch, capsys, code):
    h = Harness(tmp_path, monkeypatch, capsys, report_exit=lambda i, now, r: code)
    h.at(42, h.turn_loop_off)
    assert h.run_main() == 0
    assert Counter(clear_names(h.after_off())) == Counter(THREE), \
        "a failed clear is not tried again"
    assert h.typed() == []
    assert h.sidebar_lines() == [failed_line(code)]
    assert OFF in h.lines()


# Ruling 1: a failed report prints one line, once per run of failures, and changes nothing else.

def window_codes(windows):
    """report_exit: a report with the fake time in [start, end) seconds after T0 gets `code`."""
    def decide(index, now, report):
        for start, end, code in windows:
            if T0 + start <= now < T0 + end:
                return code
        return 0
    return decide


@pytest.mark.parametrize("code", [1, 3, 124])
def test_a_failed_report_prints_one_line_naming_the_herdr_exit(
        tmp_path, monkeypatch, capsys, code):
    h = Harness(tmp_path, monkeypatch, capsys, report_exit=lambda i, now, r: code)
    h.send([POSITION])
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.sidebar_lines() == [failed_line(code)]
    assert h.other_lines() == [watching(), restarted(), OFF]
    assert [c.argv[1:] for c in h.typed()] == the_four(PANE), "the restart goes on"
    assert h.shown == {}


def window_run(tmp_path, monkeypatch, capsys):
    windows = [(25, 60, 1), (185, 215, 7)]
    h = Harness(tmp_path, monkeypatch, capsys, report_exit=window_codes(windows))
    h.send([POSITION], start=30)
    h.send([POSITION_2], start=190)
    h.snapshot_at(150)
    h.snapshot_at(280)
    h.at(300, h.turn_loop_off)
    assert h.run_main() == 0
    return h


def test_a_failed_report_prints_its_line_once_per_run_of_failures(tmp_path, monkeypatch, capsys):
    h = window_run(tmp_path, monkeypatch, capsys)
    assert [r.exit for r in h.reports if r.exit != 0], "no report failed"
    assert h.sidebar_lines() == [failed_line(1), failed_line(7)]


def test_a_failed_report_is_tried_again_at_the_next_poll_until_the_sidebar_shows_it(
        tmp_path, monkeypatch, capsys):
    h = window_run(tmp_path, monkeypatch, capsys)
    assert h.snapshots[0] == {"sdlc_position": POSITION, "sdlc_strikes": "strikes 0"}
    assert h.snapshots[1] == {"sdlc_position": POSITION_2, "sdlc_strikes": "strikes 0"}
    for start, end in ((25, 60), (185, 215)):
        window = [r for r in h.reports if T0 + start <= r.time < T0 + end]
        rounds = sorted({r.time for r in window})
        assert len(rounds) >= 2, "a failed report was not tried again at the next poll"
        assert all(0 < b - a <= 10 for a, b in zip(rounds, rounds[1:])), rounds
        later = [r for r in h.reports if r.time >= T0 + end and r.exit == 0 and r.sets]
        assert later and later[0].time <= T0 + end + 10, \
            "the report that failed was not shown within 10 seconds of herdr answering again"


@pytest.mark.parametrize("code", [1, 124])
def test_a_failing_report_is_tried_again_at_every_2_second_poll_not_at_every_second_one(
        tmp_path, monkeypatch, capsys, code):
    """After the restart ended and while no new sentinel comes, the launcher only polls. The
    attempts of one token's failing report then stand one 2-second poll apart in fake time,
    plus the 5 seconds that each 124 report of the fake took in between."""
    h = Harness(tmp_path, monkeypatch, capsys, report_exit=window_codes([(25, 150, code)]))
    h.send([POSITION], start=30)
    h.snapshot_at(250)
    h.at(300, h.turn_loop_off)
    assert h.run_main() == 0
    typed = h.typed()
    assert [c.argv[1:] for c in typed] == the_four(PANE)
    assert h.snapshots[0] == {"sdlc_position": POSITION, "sdlc_strikes": "strikes 0"}
    ended = typed[3].time
    for name in ("sdlc_position", "sdlc_strikes"):
        tries = [i for i, r in enumerate(h.reports)
                 if r.kind == "pane" and r.time >= ended and any(n == name for n, _ in r.sets)]
        assert len(tries) >= 6, f"{name} was tried {len(tries)} times in a stretch of polling"
        assert [h.reports[i].exit for i in tries[:-1]] == [code] * (len(tries) - 1)
        assert h.reports[tries[-1]].exit == 0
        assert h.reports[tries[-1]].time >= T0 + 150
        for a, b in zip(tries, tries[1:]):
            hung = sum(1 for r in h.reports[a:b] if r.exit == 124)
            gap = h.reports[b].time - h.reports[a].time - 5 * hung
            assert gap == 2, \
                f"{name} was tried again after {gap} seconds of polling, not at the next 2-second poll"


@pytest.mark.parametrize("code", [1, 124])
@pytest.mark.parametrize("ending", ["stop", "off"])
def test_a_failed_report_changes_no_restart_stop_or_exit_code(
        tmp_path, monkeypatch, capsys, ending, code):
    def outcome(report_exit):
        folder = tmp_path / f"run-{'bad' if report_exit else 'good'}"
        folder.mkdir()
        h = Harness(folder, monkeypatch, capsys, report_exit=report_exit)
        if ending == "stop":
            h.send([POSITION, POSITION, POSITION])
        else:
            h.send([POSITION, POSITION_2])
            h.at(250, h.turn_loop_off)
        result = h.run_main()
        seen = h.read("sentinel.seen.json") if h.exists("sentinel.seen.json") else None
        return h, {"code": result,
                   "typed": [c.argv[1:] for c in h.typed()],
                   "creates": [[a.replace(str(folder), "FOLDER") for a in c.argv]
                               for c in h.creates()],
                   "toasts": [c.argv for c in h.toasts()],
                   "lines": h.other_lines(),
                   "loop_json": h.exists("loop.json"),
                   "seen": seen}

    good, want = outcome(None)
    assert good.reports, "the launcher reported nothing to the sidebar"
    assert good.sidebar_lines() == []
    bad, got = outcome(lambda i, now, r: code)
    assert bad.sidebar_lines() == [failed_line(code)], "one line for one run of failures"
    assert got == want, "a failed report changed a restart, a stop or an exit code"
    assert want["code"] == (1 if ending == "stop" else 0)


def test_a_report_that_has_not_ended_after_5_seconds_ends_with_exit_124_and_no_other_command_is_cut():
    module = load()
    argv = [sys.executable, "-c", "import time; time.sleep(10)",
            "pane", "report-metadata", PANE, "--source", SOURCE,
            "--token", "sdlc_position=plan step 1, task none"]
    started = time.monotonic()
    code, _ = module.run_command(argv)
    elapsed = time.monotonic() - started
    assert code == 124, f"a report that ran on for {elapsed:.1f} seconds returned {code}"
    assert 4.5 <= elapsed <= 8, f"the limit ended it after {elapsed:.1f} seconds"
    # The limit covers report commands only: a command with no report-metadata item that
    # runs about 6 seconds is not cut, and returns its own exit code and stdout.
    other = [sys.executable, "-c",
             "import sys, time; time.sleep(6); print('the long command ended'); sys.exit(3)"]
    started = time.monotonic()
    code, out = module.run_command(other)
    elapsed = time.monotonic() - started
    assert elapsed >= 5.9, f"the command was cut after {elapsed:.1f} seconds"
    assert code == 3, f"a command that is not a report returned {code}, not its own exit code"
    assert out.strip() == "the long command ended", f"its stdout came back as {out!r}"


# Ruling 2: a token is reported only when its value changes or its last report failed.

class Flaky:
    """report_exit: about 40% of reports fail (exit 1, 2 or 124), never 4 in a row."""

    def __init__(self, seed):
        self.r = random.Random(seed * 7919 + 1)
        self.streak = 0

    def __call__(self, index, now, report):
        if self.streak < 3 and self.r.random() < 0.4:
            self.streak += 1
            return self.r.choice([1, 2, 124])
        self.streak = 0
        return 0


def generated(seed):
    r = random.Random(seed)
    alphabet = [POSITION, POSITION_2, POSITION_3]
    positions = []
    for _ in range(r.randint(3, 8)):
        while True:
            p = r.choice(alphabet)
            if len(positions) >= 2 and positions[-1] == positions[-2] == p:
                continue
            positions.append(p)
            break
    return positions


def property_run(tmp_path, monkeypatch, capsys, seed):
    positions = generated(seed)
    last = 30 + 60 * (len(positions) - 1)
    h = Harness(tmp_path, monkeypatch, capsys, report_exit=Flaky(seed))
    h.send(positions)
    h.snapshot_at(last + 120)
    h.at(last + 140, h.turn_loop_off)
    assert h.run_main() == 0
    return h, positions


SEEDS = list(range(25))


@pytest.mark.parametrize("seed", SEEDS)
def test_a_token_is_reported_only_when_its_value_changes_or_its_last_report_failed(
        tmp_path, monkeypatch, capsys, seed):
    h, positions = property_run(tmp_path, monkeypatch, capsys, seed)
    assert h.reports, "nothing was reported"
    for name in ("sdlc_position", "sdlc_strikes"):
        last = None                      # (value or None for a clear, did it succeed)
        for report in h.reports:
            if report.kind != "pane":
                continue
            values = [text for n, text in report.sets if n == name]
            cleared = name in report.clears
            if values:
                if last is not None and last[1]:
                    assert values[0] != last[0], \
                        f"{name} reported again as {values[0]!r} after that value showed"
                last = (values[0], report.exit == 0)
            elif cleared:
                last = (None, report.exit == 0)


@pytest.mark.parametrize("seed", SEEDS)
def test_a_failed_report_is_repeated_until_the_sidebar_shows_the_current_value(
        tmp_path, monkeypatch, capsys, seed):
    h, positions = property_run(tmp_path, monkeypatch, capsys, seed)
    assert h.snapshots, "no snapshot"
    shown_before_off = {"sdlc_position": positions[-1], "sdlc_strikes": strikes_of(positions)[-1]}
    assert h.snapshots[0] == shown_before_off
    # The clear at loop off is tried once, and the same Flaky herdr may fail it. A token
    # leaves the sidebar exactly when a clear call that named it ended with exit 0.
    post = h.after_off()
    assert Counter(clear_names(post)) == Counter(THREE), "the clear is tried once, not retried"
    cleared = {name for r in post if r.exit == 0 for name in r.clears}
    assert h.shown == {n: v for n, v in shown_before_off.items() if n not in cleared}, \
        f"after loop off the sidebar shows {h.shown}, clears that succeeded: {sorted(cleared)}"


# Unit sb2-sidebar-stops. The launcher reports each stop in `$sdlc_status` on its own pane
# (source `sdlc-loop`), the session-exited stop also in `$sdlc_loop` on the pane's space, and
# at start it clears the pane's three tokens and the space's `$sdlc_loop` and sets an old
# `self-wrap` or `pick` sentinel aside. A subclass of Harness can start a launcher on a
# sidebar that already shows tokens, change what `herdr pane process-info` lists, leave a
# session transcript, drop `workspace_id` from `herdr pane get`, and note the issues and
# toasts that stood when each report was sent.

SPACE = "ws-4"
EXITED = "stopped: session exited"
REASON = {"two strikes": "stopped: two strikes", "session exited": EXITED,
          "no change 60m": "stopped: no change 60m", "self-wrap": "stopped: self-wrap",
          "pick": "stopped: Next empty"}
LAUNCHER_STOPS = ["two strikes", "session exited", "no change 60m"]
FIVE = LAUNCHER_STOPS + ["self-wrap", "pick"]
STOP_EXIT = {"two strikes": 1, "session exited": 1, "no change 60m": 1, "self-wrap": 0, "pick": 0}
STOP_MESSAGE = {
    "two strikes": f"session-loop stopped: two sessions in a row ended at {POSITION}",
    "session exited": (f"session-loop stopped: the session in pane {PANE} exited without a wrap; "
                       f"last position {POSITION}"),
    "no change 60m": (f"session-loop stopped: the session in pane {PANE} showed no change "
                      f"for 60 minutes; last position {POSITION}"),
}
OLD_PANE = {"sdlc_position": POSITION_2, "sdlc_strikes": "strikes 1",
            "sdlc_status": "stopped: two strikes"}
OLD_SPACE = {"sdlc_loop": EXITED}


class StopsHarness(Harness):
    """Harness plus: tokens already on the sidebar, a changing process list, a transcript,
    no workspace_id, and a note of what had been done when each report was sent.

    The space's id is SPACE, not the pane id's prefix, so the launcher must read it from
    `herdr pane get`. `processes`: (seconds after T0, names of the foreground processes).
    """

    def __init__(self, tmp_path, monkeypatch, capsys, old_pane=None, old_space=None,
                 no_workspace=False, **kwargs):
        super().__init__(tmp_path, monkeypatch, capsys, **kwargs)
        self.workspace = SPACE
        self.processes = [(0, ["claude.exe"])]
        self.no_workspace = no_workspace
        self.shown.update(old_pane or {})
        self.shown_space.update(old_space or {})
        self.trace = []
        self.looks = []

    def run(self, argv, cwd=None, **kwargs):
        if argv[1:3] == ["pane", "process-info"] and argv[3:] == ["--pane", self.pane]:
            self.calls.append(Call(self.now, list(argv), cwd))
            names = self._last_at(sorted(self.processes, key=lambda e: e[0]), self.now)
            return (0, process_info_json(self.pane, names))
        code, out = super().run(argv, cwd, **kwargs)
        if self.no_workspace and argv[1:3] == ["pane", "get"] and code == 0:
            data = json.loads(out)
            data["result"]["pane"].pop("workspace_id")
            out = json.dumps(data)
        return code, out

    def _report(self, argv):
        self.trace.append({"creates": len(self.creates()), "toasts": len(self.toasts()),
                           "loop_json": self.exists("loop.json")})
        return super()._report(argv)

    def transcript_at(self, seconds):
        folder = self.home / ".claude" / "projects" / "proj"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{SESSION_A}.jsonl"
        path.write_text("{}", encoding="utf-8")
        os.utime(path, (T0 + seconds, T0 + seconds))

    def look_at(self, seconds):
        self.at(seconds, lambda: self.looks.append((dict(self.shown), dict(self.shown_space))))

    def after_removal(self):
        """The reports sent once loop.json was gone: a stop's, whose report comes last."""
        return [r for r, t in zip(self.reports, self.trace) if not t["loop_json"]]

    def stop_reports(self):
        """The reports that set a stop reason: `$sdlc_status` on the pane, `$sdlc_loop` on the
        space, each with what had been done when it was sent."""
        return [(r, t) for r, t in zip(self.reports, self.trace)
                if r.sets and (r.kind == "workspace" or any(n == "sdlc_status" for n, _ in r.sets))]


def arrange(h, which):
    """Set up one of the five ends of a loop: a continue sentinel at 30 seconds, then the end.
    Returns the second at which the sidebar still shows the position and strikes."""
    if which == "two strikes":
        h.send([POSITION] * 3)
        return 140
    h.send([POSITION])
    if which == "session exited":
        h.processes.append((100, ["pwsh.exe"]))
        return 90
    if which == "no change 60m":
        h.transcript_at(0)
        return 3000
    h.at(90, lambda: h.write("sentinel.json", sentinel(kind=which, next_="(none)")))
    return 80


def before_the_end(which):
    return {"sdlc_position": POSITION, "sdlc_strikes": "strikes 1" if which == "two strikes"
            else "strikes 0"}


# SC3.1: the launcher's three stops.

@pytest.mark.parametrize("which", LAUNCHER_STOPS)
def test_sc3_1_each_stop_shows_its_reason_in_status_on_the_launchers_pane_after_it_exits(
        tmp_path, monkeypatch, capsys, which):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    arrange(h, which)
    assert h.run_main() == 1
    assert h.sets("sdlc_status") == [REASON[which]]
    report = h.set_reports("sdlc_status")[0]
    assert report.target == PANE and report.source == SOURCE and report.bad is None
    assert h.shown.get("sdlc_status") == REASON[which], \
        "after the launcher exited the pane's entry does not show the stop reason"


@pytest.mark.parametrize("which", LAUNCHER_STOPS)
def test_sc3_1_each_stop_still_files_its_one_issue_shows_its_toast_removes_loop_json_and_exits_1(
        tmp_path, monkeypatch, capsys, which):
    message = STOP_MESSAGE[which]
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    arrange(h, which)
    assert h.run_main() == 1
    assert not h.exists("loop.json")
    creates = h.creates()
    assert len(creates) == 1
    argv = creates[0].argv
    assert argv[1:5] == ["issue", "create", "--title", message]
    assert argv[5] == "--body"
    assert argv[6].startswith(f"pane {PANE}; last position {POSITION}; last sentinel ")
    assert argv[7:] == ["--label", "needs-ruling"]
    toasts = h.toasts()
    assert len(toasts) == 1
    assert toasts[0].argv[1:] == ["notification", "show", "session-loop stopped", "--body",
                                  message, "--sound", "request"]
    stop_lines = [line for line in h.other_lines() if "session-loop stopped" in line]
    assert stop_lines == [f"herdr-loop: {message}"]
    assert h.shown.get("sdlc_status") == REASON[which], "the stop is not on the sidebar"


@pytest.mark.parametrize("which", LAUNCHER_STOPS)
def test_sc3_1_the_stops_report_comes_after_the_issue_the_toast_and_the_loop_json_removal(
        tmp_path, monkeypatch, capsys, which):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    arrange(h, which)
    assert h.run_main() == 1
    sent = h.stop_reports()
    assert sent, "the stop reported nothing to the sidebar"
    for report, then in sent:
        assert then == {"creates": 1, "toasts": 1, "loop_json": False}, \
            f"the report {report.argv[3:]} was sent when {then}"


# Ruling 3 and 4: what a stop clears, and the space's token.

@pytest.mark.parametrize("which", FIVE)
def test_a_stop_clears_position_and_strikes_and_leaves_its_reason_for_all_five_reasons(
        tmp_path, monkeypatch, capsys, which):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    seconds = arrange(h, which)
    h.snapshot_at(seconds)
    assert h.run_main() == STOP_EXIT[which]
    assert h.snapshots == [before_the_end(which)]
    assert h.shown == {"sdlc_status": REASON[which]}, \
        f"after the stop the pane's entry shows {h.shown}"


@pytest.mark.parametrize("which", FIVE)
def test_sc3_1_the_spaces_loop_token_reads_session_exited_at_that_stop_alone(
        tmp_path, monkeypatch, capsys, which):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    arrange(h, which)
    assert h.run_main() == STOP_EXIT[which]
    assert h.shown.get("sdlc_status") == REASON[which]
    sets = [r for r in h.reports if r.kind == "workspace" and r.sets]
    if which == "session exited":
        assert [(r.target, r.source, r.sets, r.clears, r.bad) for r in sets] == \
            [(SPACE, SOURCE, [("sdlc_loop", EXITED)], [], None)], \
            "one report on the space, the id from herdr pane get, one token sdlc_loop"
        assert h.shown_space == {"sdlc_loop": EXITED}
    else:
        assert sets == []
        assert h.shown_space == {}


@pytest.mark.parametrize("code", [1, 124])
@pytest.mark.parametrize("which", LAUNCHER_STOPS)
def test_a_failed_stop_report_is_tried_once_and_changes_no_issue_toast_removal_line_or_exit_code(
        tmp_path, monkeypatch, capsys, which, code):
    def outcome(fail):
        folder = tmp_path / f"run-{'bad' if fail else 'good'}"
        folder.mkdir()
        h = StopsHarness(folder, monkeypatch, capsys)
        arrange(h, which)
        if fail:
            h.report_exit = lambda i, now, r: code if not h.exists("loop.json") else 0
        result = h.run_main()
        return h, {"code": result,
                   "typed": [c.argv[1:] for c in h.typed()],
                   "creates": [[a.replace(str(folder), "FOLDER") for a in c.argv]
                               for c in h.creates()],
                   "toasts": [c.argv for c in h.toasts()],
                   "lines": h.other_lines(),
                   "loop_json": h.exists("loop.json")}

    good, want = outcome(False)
    assert good.sidebar_lines() == []
    assert good.after_removal(), "the stop reported nothing to the sidebar"
    bad, got = outcome(True)
    assert bad.sidebar_lines() == [failed_line(code)], \
        "one line for one run of failures, over the pane's and the space's reports"
    assert len(bad.after_removal()) == len(good.after_removal()), \
        "a failed stop report was tried again"
    assert got == want, "a failed report changed a restart, a stop or an exit code"
    assert want["code"] == 1


def test_a_launcher_whose_pane_get_gives_no_workspace_id_sends_no_space_report_and_prints_nothing(
        tmp_path, monkeypatch, capsys):
    h = StopsHarness(tmp_path, monkeypatch, capsys, no_workspace=True)
    arrange(h, "session exited")
    assert h.run_main() == 1
    assert h.shown == {"sdlc_status": EXITED}
    assert [r for r in h.reports if r.kind == "workspace"] == []
    assert h.sidebar_lines() == []
    assert h.other_lines() == [watching(), restarted(),
                               f"herdr-loop: {STOP_MESSAGE['session exited']}"]


# SC3.2: a self-wrap or pick sentinel.

@pytest.mark.parametrize("removed", [False, True], ids=["loop-json-kept", "loop-json-removed"])
@pytest.mark.parametrize("kind", ["self-wrap", "pick"])
def test_sc3_2_a_sentinel_that_lands_while_the_launcher_watches_shows_its_reason(
        tmp_path, monkeypatch, capsys, kind, removed):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    h.send([POSITION])

    def land():
        if removed:
            h.turn_loop_off()
        h.write("sentinel.json", sentinel(kind=kind, next_="(none)"))

    h.at(90, land)
    assert h.run_main() == 0
    assert h.other_lines() == [watching(), restarted(), f"herdr-loop: the loop stopped: {kind}"]
    assert h.shown == {"sdlc_status": REASON[kind]}
    assert h.shown_space == {}
    shown = h.set_reports("sdlc_status")
    assert len(shown) == 1 and T0 + 90 <= shown[0].time <= T0 + 100
    assert h.creates() == [] and h.toasts() == []
    assert len(h.typed()) == 4


@pytest.mark.parametrize("kind", ["self-wrap", "pick"])
def test_sc3_2_a_sentinel_that_lands_in_the_extra_poll_shows_its_reason_and_no_loop_off_clear_is_sent(
        tmp_path, monkeypatch, capsys, kind):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    h.at(50, h.turn_loop_off)
    h.at(51, lambda: h.write("sentinel.json", sentinel(kind=kind, next_="(none)")))
    assert h.run_main() == 0
    assert h.lines() == [watching(), f"herdr-loop: the loop stopped: {kind}"]
    assert h.shown == {"sdlc_status": REASON[kind]}
    shown = h.set_reports("sdlc_status")
    assert len(shown) == 1 and shown[0].time <= T0 + 51 + 10
    post = h.after_off()
    assert not any("sdlc_status" in r.clears or set(THREE) <= set(r.clears) for r in post), \
        "loop off's clear was sent for a loop that stopped on a sentinel"
    assert h.typed() == []


# SC3.3: the clear at start and the old sentinel.

def test_sc3_3_when_it_starts_the_launcher_clears_the_panes_three_tokens_and_the_spaces_loop_token(
        tmp_path, monkeypatch, capsys):
    h = StopsHarness(tmp_path, monkeypatch, capsys, old_pane=OLD_PANE, old_space=OLD_SPACE)
    h.look_at(10)
    h.at(100, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.looks == [({}, {})], "the entry still shows a reason or a position of an earlier launcher"
    early = [r for r in h.reports if r.time <= T0 + 10]
    assert all(r.bad is None and r.source == SOURCE and not r.sets for r in early)
    assert Counter(clear_names([r for r in early if r.kind == "pane"])) == Counter(THREE)
    assert all(r.target == PANE for r in early if r.kind == "pane")
    space = [r for r in early if r.kind == "workspace"]
    assert [(r.target, r.clears) for r in space] == [(SPACE, ["sdlc_loop"])]


def test_sc3_3_a_second_launcher_removes_the_first_launchers_stop_reasons_from_the_sidebar(
        tmp_path, monkeypatch, capsys):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    arrange(h, "session exited")
    assert h.run_main() == 1
    assert h.shown == {"sdlc_status": EXITED} and h.shown_space == {"sdlc_loop": EXITED}
    h.write("loop.json", {"on": "2026-11-22T19:00:00"})
    later = h.now - T0
    h.processes.append((later, ["claude.exe"]))
    h.look_at(later + 10)
    h.at(later + 50, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.looks == [({}, {})]


@pytest.mark.parametrize("kind", ["self-wrap", "pick"])
def test_sc3_3_an_old_sentinel_is_set_aside_never_read_as_a_reason_and_the_launcher_goes_on(
        tmp_path, monkeypatch, capsys, kind):
    old = sentinel(kind=kind, position=POSITION, next_="(none)")
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    h.write("sentinel.json", old)
    h.at(5, lambda: h.looks.append(
        (h.exists("sentinel.json"), h.read("sentinel.seen.json") if h.exists("sentinel.seen.json")
         else None)))
    h.send([POSITION], start=30)
    h.at(200, h.turn_loop_off)
    assert h.run_main() == 0
    assert h.looks == [(False, old)], "the old sentinel was not moved to sentinel.seen.json"
    assert h.other_lines() == [watching(), restarted(), OFF]
    assert [c.argv[1:] for c in h.typed()] == the_four(PANE), "a continue sentinel restarts as usual"
    assert h.sets("sdlc_status") == []
    assert h.sets("sdlc_position") == [POSITION], "the old sentinel's position was held as the last"
    assert h.sets("sdlc_strikes") == ["strikes 0"], "the old sentinel counted as a strike"
    assert h.creates() == [] and h.toasts() == []


@pytest.mark.parametrize("kind", ["self-wrap", "pick"])
def test_sc3_3_a_set_aside_sentinel_is_neither_the_last_sentinel_nor_the_last_position_of_a_stop(
        tmp_path, monkeypatch, capsys, kind):
    h = StopsHarness(tmp_path, monkeypatch, capsys)
    h.write("sentinel.json", sentinel(kind=kind, position=POSITION_2, next_="(none)"))
    h.processes.append((10, ["pwsh.exe"]))
    assert h.run_main() == 1
    assert h.exists("sentinel.seen.json") and not h.exists("sentinel.json")
    argv = h.creates()[0].argv
    assert argv[argv.index("--title") + 1] == (
        f"session-loop stopped: the session in pane {PANE} exited without a wrap; "
        "last position none")
    assert argv[argv.index("--body") + 1] == f"pane {PANE}; last position none; last sentinel none"
    assert h.shown == {"sdlc_status": EXITED}


# Ruling 9: loop off after the clear at start.

def test_sc4_1_loop_off_clears_the_three_again_after_the_clear_at_start_and_never_touches_the_space(
        tmp_path, monkeypatch, capsys):
    h = StopsHarness(tmp_path, monkeypatch, capsys, old_pane=OLD_PANE, old_space=OLD_SPACE)
    h.at(42, h.turn_loop_off)
    assert h.run_main() == 0
    before = [r for r in h.reports if r.time < h.removed_at]
    assert Counter(clear_names([r for r in before if r.kind == "pane"])) == Counter(THREE)
    assert [r.clears for r in before if r.kind == "workspace"] == [["sdlc_loop"]]
    post = h.after_off()
    assert Counter(clear_names(post)) == Counter(THREE), "loop off did not clear the three again"
    assert all(r.kind == "pane" and not r.sets for r in post), "loop off touched the space"
    assert h.shown == {} and h.shown_space == {}


# Ruling 10: a clear at start that failed.

@pytest.mark.parametrize("failing", ["pane", "space", "both"])
def test_sc3_3_a_clear_at_start_that_failed_is_tried_at_each_poll_until_it_succeeds_and_then_not(
        tmp_path, monkeypatch, capsys, failing):
    kinds = {"pane": ("pane",), "space": ("workspace",), "both": ("pane", "workspace")}[failing]
    h = StopsHarness(tmp_path, monkeypatch, capsys, old_pane=OLD_PANE, old_space=OLD_SPACE)
    h.report_exit = lambda i, now, r: 1 if r.kind in kinds and now < T0 + 7 else 0
    h.look_at(20)
    h.send([POSITION], start=30)
    h.at(100, h.turn_loop_off)
    assert h.run_main() == 0
    before = [r for r in h.reports if r.time < h.removed_at]
    for kind, names in (("pane", THREE), ("workspace", ("sdlc_loop",))):
        for name in names:
            tries = [r for r in before if r.kind == kind and name in r.clears]
            if kind in kinds:
                good = [r for r in tries if r.exit == 0]
                assert len(good) == 1 and tries[-1] is good[0], \
                    f"{name}: the clear that succeeded must be the last one, and the only one"
                assert T0 + 7 <= good[0].time <= T0 + 10
                rounds = sorted({r.time for r in tries})
                assert len(tries) - 1 >= 3 and len(rounds) >= 4, f"{name}: tried at {rounds}"
                assert all(b - a == 2 for a, b in zip(rounds, rounds[1:])), rounds
            else:
                assert [r.exit for r in tries] == [0], f"{name}: sent {len(tries)} times"
    assert h.looks == [({}, {})]
    lines = h.sidebar_lines()
    assert lines and set(lines) == {failed_line(1)}
    if failing == "both":
        assert len(lines) == 1, "one run of failures over the pane's and the space's reports"
