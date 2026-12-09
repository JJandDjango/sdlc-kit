"""Spec tests for herdr_loop.py, unit lf1-pane-arguments of the launcher-finds-pane contract.

Each test calls main(argv, run, sleep, clock) with fakes, as tests/test_herdr_loop.py does.
The fake `run` answers `herdr pane get` and `git -C {cwd} rev-parse --absolute-git-dir`;
the fake `sleep` moves a fake clock and fires scheduled events (a sentinel appearing,
the loop turned off). The loop's files are real files in a temp git folder. Nothing
real runs and nothing is typed into a real pane. `HERDR_PANE_ID` is set or removed by
monkeypatch.

Pinned here: the usage line for two or more arguments (SC1.2), a pane id by hand
read as today (SC1.2, SC3.2) and the refusal of the launcher's own pane (SC3.1).
A start with no argument belongs to lf2 and is not pinned here.
"""
import json

import pytest

PANE = "w3:p7"
OWN = "w9:p1"
CWD = r"E:\sdlc_development_kit"
T0 = 1000.0
POSITION = "plan step 4, task none"
TYPING_SUBCOMMANDS = ("send-text", "send-keys", "run")

USAGE = "usage: herdr_loop.py [<pane>]"
OFF = "herdr-loop: the session loop is off"


def watching(pane):
    return f"herdr-loop: watching pane {pane} ({CWD})"


def own_refusal(pane):
    return (f"herdr-loop: pane {pane} is this launcher's own; "
            "name the Claude pane, or give no argument")


def no_loop(pane):
    return f"herdr-loop: no session loop is on in pane {pane}; run /sdlc loop on there"


def load():
    """Import the launcher; a missing module fails the test, it does not error it."""
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


class Harness:
    def __init__(self, tmp_path, capsys, loop=True):
        self.git_dir = tmp_path / "gitdir"
        self.git_dir.mkdir(parents=True, exist_ok=True)
        self.folder = self.git_dir / "sdlc-loop"
        self.capsys = capsys
        self.now = T0
        self.calls = []
        self.schedule = []
        self._out = ""
        self._err = ""
        if loop:
            self.write("loop.json", {"on": "2026-11-22T17:44:02"})

    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def remove(self, name):
        (self.folder / name).unlink()

    def turn_loop_off(self):
        self.remove("loop.json")

    def at(self, seconds, fn):
        self.schedule.append((T0 + seconds, fn))

    def _drain(self):
        captured = self.capsys.readouterr()
        self._out += captured.out
        self._err += captured.err

    def lines(self):
        self._drain()
        return [line for line in self._out.splitlines() if line.strip()]

    def err_lines(self):
        self._drain()
        return [line for line in self._err.splitlines() if line.strip()]

    def run(self, argv, cwd=None):
        assert isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv), \
            f"run must get an argument list of strings, got {argv!r}"
        self.calls.append(list(argv))
        if argv[0] == "git":
            if argv[1:] == ["-C", CWD, "rev-parse", "--absolute-git-dir"]:
                return (0, str(self.git_dir) + "\n")
            return (128, "")
        if argv[0] == "gh":
            return (0, "[]")
        if argv[1:3] == ["pane", "get"]:
            pane = {"agent": "claude", "agent_status": "idle", "cwd": CWD,
                    "pane_id": argv[3], "tab_id": "w9:t1", "workspace_id": "w9"}
            return (0, json.dumps({"id": "cli:pane:get",
                                   "result": {"pane": pane, "type": "pane_info"}}))
        return (0, "")

    def sleep(self, seconds):
        if self.now > T0 + 4 * 3600:
            raise AssertionError("the watch never ended")
        self.now += seconds
        due = sorted((s for s in self.schedule if s[0] <= self.now), key=lambda s: s[0])
        self.schedule = [s for s in self.schedule if s[0] > self.now]
        for _, fn in due:
            fn()

    def clock(self):
        return self.now

    def main(self, argv):
        return load().main(argv, self.run, self.sleep, self.clock)

    def typed(self):
        return [c for c in self.calls
                if c[0] not in ("git", "gh") and c[1] == "pane" and c[2] in TYPING_SUBCOMMANDS]


def set_own(monkeypatch, own):
    """HERDR_PANE_ID as herdr sets it in the launcher's pane; None removes it."""
    if own is None:
        monkeypatch.delenv("HERDR_PANE_ID", raising=False)
    else:
        monkeypatch.setenv("HERDR_PANE_ID", own)


def the_four(pane):
    return [["pane", "send-text", pane, "/clear"], ["pane", "send-keys", pane, "Enter"],
            ["pane", "send-text", pane, "/resume-session"], ["pane", "send-keys", pane, "Enter"]]


def assert_usage_refusal(tmp_path, capsys, monkeypatch, own, argv):
    """Run main with two or more arguments: usage on stderr, exit 2, nothing run."""
    set_own(monkeypatch, own)
    h = Harness(tmp_path, capsys)
    assert h.main(argv) == 2
    assert h.err_lines() == [USAGE]
    assert h.lines() == []
    assert h.calls == [], "the argument count is checked before any herdr or git call"
    assert h.typed() == []


# SC1.2: two or more arguments.

@pytest.mark.parametrize("own", [None, "", OWN])
@pytest.mark.parametrize("argv", [[PANE, "w3:p8"], [PANE, "w3:p8", "w3:p9"], ["", ""]])
def test_sc1_2_two_or_more_arguments_print_the_usage_line_on_stderr_and_exit_2(
        tmp_path, capsys, monkeypatch, own, argv):
    assert_usage_refusal(tmp_path, capsys, monkeypatch, own, argv)


def test_sc1_2_the_usage_check_comes_before_the_own_pane_check(tmp_path, capsys, monkeypatch):
    # Two arguments, one of them the launcher's own pane: the usage line, not the refusal.
    assert_usage_refusal(tmp_path, capsys, monkeypatch, OWN, [OWN, PANE])
    assert_usage_refusal(tmp_path, capsys, monkeypatch, OWN, [PANE, OWN])


def test_sc1_2_the_usage_line_comes_before_the_no_loop_check(tmp_path, capsys, monkeypatch):
    set_own(monkeypatch, OWN)
    h = Harness(tmp_path, capsys, loop=False)
    assert h.main([PANE, "w3:p8"]) == 2
    assert h.err_lines() == [USAGE]
    assert h.lines() == []
    assert h.calls == []


# SC1.2 and SC3.2: a pane id by hand is read as today. Each test ends with the usage
# line for two arguments, the one part of this unit's sketch that is new in the
# same scenario, so each fails before the code does.

@pytest.mark.parametrize("own", [OWN, None, ""])
def test_sc1_2_sc3_2_a_pane_id_by_hand_is_watched_as_today(tmp_path, capsys, monkeypatch, own):
    set_own(monkeypatch, own)
    h = Harness(tmp_path, capsys)
    h.at(30, lambda: h.write("sentinel.json", {
        "kind": "continue", "position": POSITION, "next": "Next 31: x",
        "head": "0123456789abcdef0123456789abcdef01234567", "at": "2026-11-22T18:00:00"}))
    h.at(200, h.turn_loop_off)
    assert h.main([PANE]) == 0
    assert h.calls[0][1:] == ["pane", "get", PANE]
    assert h.calls[1] == ["git", "-C", CWD, "rev-parse", "--absolute-git-dir"]
    assert h.lines() == [watching(PANE), f"herdr-loop: restarted pane {PANE} at {POSITION}", OFF]
    assert [c[1:] for c in h.typed()] == the_four(PANE)
    assert h.err_lines() == []
    # and with two arguments the same launcher refuses with the new usage line
    h2 = Harness(tmp_path / "again", capsys)
    assert h2.main([PANE, OWN]) == 2
    assert h2.err_lines() == [USAGE]


@pytest.mark.parametrize("own", [OWN, None])
def test_sc1_2_sc3_2_a_pane_id_by_hand_with_no_loop_prints_the_no_loop_line_as_today(
        tmp_path, capsys, monkeypatch, own):
    set_own(monkeypatch, own)
    h = Harness(tmp_path, capsys, loop=False)
    assert h.main([PANE]) == 2
    assert h.lines() == [no_loop(PANE)]
    assert h.typed() == []
    h2 = Harness(tmp_path / "again", capsys, loop=False)
    assert h2.main([PANE, "w3:p8"]) == 2
    assert h2.err_lines() == [USAGE]
    assert h2.calls == []


# SC3.1: the launcher's own pane.

@pytest.mark.parametrize("pane", [OWN, "w3:p7"])
def test_sc3_1_the_own_pane_is_refused_before_any_call_and_types_nothing(
        tmp_path, capsys, monkeypatch, pane):
    set_own(monkeypatch, pane)
    h = Harness(tmp_path, capsys)
    assert h.main([pane]) == 2
    assert h.lines() == [own_refusal(pane)]
    assert h.err_lines() == []
    assert h.calls == [], "the own-pane check comes before every herdr and git call"
    assert h.typed() == []
    assert (h.folder / "loop.json").exists(), "a refusal leaves the loop alone"
    assert sorted(p.name for p in h.folder.iterdir()) == ["loop.json"]


def test_sc3_1_the_own_pane_is_refused_even_when_no_loop_is_on(tmp_path, capsys, monkeypatch):
    set_own(monkeypatch, OWN)
    h = Harness(tmp_path, capsys, loop=False)
    assert h.main([OWN]) == 2
    assert h.lines() == [own_refusal(OWN)]
    assert h.calls == []


def test_sc3_1_only_the_exact_own_pane_id_is_refused(tmp_path, capsys, monkeypatch):
    # "w9:p10" begins with "w9:p1", and "w9:p1" begins "w9:p": neither is the own pane.
    set_own(monkeypatch, "w9:p10")
    h = Harness(tmp_path, capsys)
    h.at(10, h.turn_loop_off)
    assert h.main(["w9:p1"]) == 0
    assert h.lines() == [watching("w9:p1"), OFF]
    set_own(monkeypatch, "w9:p1")
    h2 = Harness(tmp_path / "again", capsys)
    h2.at(10, h2.turn_loop_off)
    assert h2.main(["w9:p10"]) == 0
    assert h2.lines() == [watching("w9:p10"), OFF]
    # and the exact id, against the same env, is the refusal
    h3 = Harness(tmp_path / "third", capsys)
    assert h3.main(["w9:p1"]) == 2
    assert h3.lines() == [own_refusal("w9:p1")]
    assert h3.calls == []
