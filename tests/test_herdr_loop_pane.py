"""Spec tests for herdr_loop.py, unit lf1-pane-arguments of the launcher-finds-pane contract.

Each test calls main(argv, run, sleep, clock) with fakes, as tests/test_herdr_loop.py does.
The fake `run` answers `herdr pane get` and `git -C {cwd} rev-parse --absolute-git-dir`;
the fake `sleep` moves a fake clock and fires scheduled events (a sentinel appearing,
the loop turned off). The loop's files are real files in a temp git folder. Nothing
real runs and nothing is typed into a real pane. `HERDR_PANE_ID` is set or removed by
monkeypatch.

Pinned here: the usage line for two or more arguments (SC1.2), a pane id by hand
read as today (SC1.2, SC3.2) and the refusal of the launcher's own pane (SC3.1).
A start with no argument is pinned by lf2-find-pane's tests, below.
"""

import json
import os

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
    return (
        f"herdr-loop: pane {pane} is this launcher's own; "
        "name the Claude pane, or give no argument"
    )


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
        assert (
            isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)
        ), f"run must get an argument list of strings, got {argv!r}"
        self.calls.append(list(argv))
        if argv[0] == "git":
            if argv[1:] == ["-C", CWD, "rev-parse", "--absolute-git-dir"]:
                return (0, str(self.git_dir) + "\n")
            return (128, "")
        if argv[0] == "gh":
            return (0, "[]")
        if argv[1:3] == ["pane", "get"]:
            pane = {
                "agent": "claude",
                "agent_status": "idle",
                "cwd": CWD,
                "pane_id": argv[3],
                "tab_id": "w9:t1",
                "workspace_id": "w9",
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
        return [
            c
            for c in self.calls
            if c[0] not in ("git", "gh")
            and c[1] == "pane"
            and c[2] in TYPING_SUBCOMMANDS
        ]


def set_own(monkeypatch, own):
    """HERDR_PANE_ID as herdr sets it in the launcher's pane; None removes it."""
    if own is None:
        monkeypatch.delenv("HERDR_PANE_ID", raising=False)
    else:
        monkeypatch.setenv("HERDR_PANE_ID", own)


def the_four(pane):
    return [
        ["pane", "send-text", pane, "/clear"],
        ["pane", "send-keys", pane, "Enter"],
        ["pane", "send-text", pane, "/sdlc:resume-session"],
        ["pane", "send-keys", pane, "Enter"],
    ]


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
    tmp_path, capsys, monkeypatch, own, argv
):
    assert_usage_refusal(tmp_path, capsys, monkeypatch, own, argv)


def test_sc1_2_the_usage_check_comes_before_the_own_pane_check(
    tmp_path, capsys, monkeypatch
):
    # Two arguments, one of them the launcher's own pane: the usage line, not the refusal.
    assert_usage_refusal(tmp_path, capsys, monkeypatch, OWN, [OWN, PANE])
    assert_usage_refusal(tmp_path, capsys, monkeypatch, OWN, [PANE, OWN])


def test_sc1_2_the_usage_line_comes_before_the_no_loop_check(
    tmp_path, capsys, monkeypatch
):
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
def test_sc1_2_sc3_2_a_pane_id_by_hand_is_watched_as_today(
    tmp_path, capsys, monkeypatch, own
):
    set_own(monkeypatch, own)
    h = Harness(tmp_path, capsys)
    h.at(
        30,
        lambda: h.write(
            "sentinel.json",
            {
                "kind": "continue",
                "position": POSITION,
                "next": "Next 31: x",
                "head": "0123456789abcdef0123456789abcdef01234567",
                "at": "2026-11-22T18:00:00",
            },
        ),
    )
    h.at(200, h.turn_loop_off)
    assert h.main([PANE]) == 0
    assert h.calls[0][1:] == ["pane", "get", PANE]
    assert h.calls[1] == ["git", "-C", CWD, "rev-parse", "--absolute-git-dir"]
    assert h.lines() == [
        watching(PANE),
        f"herdr-loop: restarted pane {PANE} at {POSITION}",
        OFF,
    ]
    assert [c[1:] for c in h.typed()] == the_four(PANE)
    assert h.err_lines() == []
    # and with two arguments the same launcher refuses with the new usage line
    h2 = Harness(tmp_path / "again", capsys)
    assert h2.main([PANE, OWN]) == 2
    assert h2.err_lines() == [USAGE]


@pytest.mark.parametrize("own", [OWN, None])
def test_sc1_2_sc3_2_a_pane_id_by_hand_with_no_loop_prints_the_no_loop_line_as_today(
    tmp_path, capsys, monkeypatch, own
):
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
    tmp_path, capsys, monkeypatch, pane
):
    set_own(monkeypatch, pane)
    h = Harness(tmp_path, capsys)
    assert h.main([pane]) == 2
    assert h.lines() == [own_refusal(pane)]
    assert h.err_lines() == []
    assert h.calls == [], "the own-pane check comes before every herdr and git call"
    assert h.typed() == []
    assert (h.folder / "loop.json").exists(), "a refusal leaves the loop alone"
    assert sorted(p.name for p in h.folder.iterdir()) == ["loop.json"]


def test_sc3_1_the_own_pane_is_refused_even_when_no_loop_is_on(
    tmp_path, capsys, monkeypatch
):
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


# ----------------------------------------------------------------------------
# Spec tests for herdr_loop.py, unit lf2-find-pane of the launcher-finds-pane contract.
#
# Each test calls main(argv, run, sleep, clock) with fakes, as tests/test_herdr_loop_pane.py
# does. The fake `run` answers `herdr pane list`, `herdr pane get`, and `git` in the two forms
# the launcher may use: `git [-C {folder}] rev-parse --absolute-git-dir` and
# `git [-C {folder}] rev-parse --show-toplevel`. A git call with no `-C` and no `cwd` (or one
# that names the process's working folder) is the launcher's own folder; the tests chdir to a
# real folder that stands for it. The loop's files are real files in a temp git folder.
# Nothing real runs and nothing is typed into a real pane. `HERDR_PANE_ID` is set or removed
# by monkeypatch.
#
# Pinned here: a start with no argument reads the one Claude pane of the repo (SC1.1, SC1.3),
# names none or many and exits 2 (SC2.1, SC2.2), and keeps the no-loop line first (SC2.3).
# ----------------------------------------------------------------------------

FIND_OWN = "w9:p1"
FIND_PANE = "w9:pW"
FIND_CWD = r"E:\sdlc_development_kit"
FIND_SUB = r"E:\sdlc_development_kit\engine"
FIND_T0 = 1000.0
FIND_POSITION = "plan step 4, task none"
FIND_TYPING = ("send-text", "send-keys", "run")

FIND_OFF = "herdr-loop: the session loop is off"

# Folders that stand for other repos, other git folders.
FIND_OTHER_A = r"E:\ImSimProject\engine"
FIND_OTHER_B = r"E:\sdlc_development_kit_old"
FIND_NOT_GIT = r"E:\scratch"


def find_watching(pane, cwd=FIND_CWD):
    return f"herdr-loop: watching pane {pane} ({cwd})"


def find_no_pane(repo):
    return f"herdr-loop: no Claude pane in {repo}; start Claude there or name its pane"


def find_many_panes(repo, panes):
    return (
        f"herdr-loop: {len(panes)} Claude panes in {repo}: {', '.join(panes)}; name one"
    )


def find_no_loop_pane(pane):
    return f"herdr-loop: no session loop is on in pane {pane}; run /sdlc loop on there"


def find_no_loop_folder(folder):
    return f"herdr-loop: no session loop is on in {folder}; run /sdlc loop on there"


def find_entry(pane, cwd, agent="claude", status="idle"):
    e = {
        "pane_id": pane,
        "cwd": cwd,
        "workspace_id": pane.split(":")[0],
        "tab_id": pane.split(":")[0] + ":t1",
        "agent_status": status,
    }
    if agent:
        e["agent"] = agent
    return e


def find_load():
    """Import the launcher; a missing module fails the test, it does not error it."""
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


class FindHarness:
    def __init__(
        self,
        tmp_path,
        capsys,
        monkeypatch,
        panes,
        loop=True,
        own=FIND_OWN,
        status=None,
        list_exit=0,
    ):
        self.git_dir = tmp_path / "gitdir"
        self.git_dir.mkdir(parents=True, exist_ok=True)
        self.other_git = {
            FIND_OTHER_A: tmp_path / "other_a",
            FIND_OTHER_B: tmp_path / "other_b",
        }
        self.own_dir = tmp_path / "ownrepo"
        self.own_dir.mkdir(parents=True, exist_ok=True)
        monkeypatch.chdir(self.own_dir)
        if own is None:
            monkeypatch.delenv("HERDR_PANE_ID", raising=False)
        else:
            monkeypatch.setenv("HERDR_PANE_ID", own)
        self.repo = os.path.normpath(self.own_dir.as_posix())
        self.folder = self.git_dir / "sdlc-loop"
        self.capsys = capsys
        self.panes = panes
        self.status = status or (lambda now: "idle")
        self.list_exit = list_exit
        self.now = FIND_T0
        self.calls = []
        self.type_times = []
        self.schedule = []
        self.first_seen = {}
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
        self.schedule.append((FIND_T0 + seconds, fn))

    def continue_at(self, seconds):
        self.at(
            seconds,
            lambda: self.write(
                "sentinel.json",
                {
                    "kind": "continue",
                    "position": FIND_POSITION,
                    "next": "Next 31: x",
                    "head": "0123456789abcdef0123456789abcdef01234567",
                    "at": "2026-11-22T18:00:00",
                },
            ),
        )

    def _drain(self):
        captured = self.capsys.readouterr()
        self._out += captured.out
        self._err += captured.err
        for line in self._out.splitlines():
            if line.strip() and line not in self.first_seen:
                self.first_seen[line] = self.now

    def lines(self):
        self._drain()
        return [line for line in self._out.splitlines() if line.strip()]

    def err_lines(self):
        self._drain()
        return [line for line in self._err.splitlines() if line.strip()]

    def _same(self, a, b):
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
            if own:
                return (0, str(self.git_dir) + "\n")
            if folder == FIND_CWD or folder == FIND_SUB:
                return (0, self.git_dir.as_posix() + "\n")
            if folder in self.other_git:
                return (0, self.other_git[folder].as_posix() + "\n")
            return (128, "")
        if rest == ["rev-parse", "--show-toplevel"]:
            if own:
                return (0, self.own_dir.as_posix() + "\n")
            return (128, "")
        return (128, "")

    def run(self, argv, cwd=None):
        assert (
            isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)
        ), f"run must get an argument list of strings, got {argv!r}"
        self.calls.append(list(argv))
        if argv[0] == "git":
            return self._git(argv, cwd)
        if argv[0] == "gh":
            return (0, "[]")
        if argv[1:3] == ["pane", "list"]:
            if self.list_exit:
                return (self.list_exit, "")
            return (
                0,
                json.dumps(
                    {
                        "id": "cli:pane:list",
                        "result": {"panes": self.panes, "type": "pane_list"},
                    }
                ),
            )
        if argv[1:3] == ["pane", "get"]:
            known = [p for p in self.panes if p["pane_id"] == argv[3]]
            pane = dict(known[0]) if known else find_entry(argv[3], FIND_CWD)
            if pane.get("agent") == "claude":
                pane["agent_status"] = self.status(self.now)
            return (
                0,
                json.dumps(
                    {
                        "id": "cli:pane:get",
                        "result": {"pane": pane, "type": "pane_info"},
                    }
                ),
            )
        if argv[1] == "pane" and argv[2] in FIND_TYPING:
            self.type_times.append(self.now)
        return (0, "")

    def sleep(self, seconds):
        if self.now > FIND_T0 + 4 * 3600:
            raise AssertionError("the watch never ended")
        self._drain()
        self.now += seconds
        due = sorted((s for s in self.schedule if s[0] <= self.now), key=lambda s: s[0])
        self.schedule = [s for s in self.schedule if s[0] > self.now]
        for _, fn in due:
            fn()

    def clock(self):
        return self.now

    def main(self, argv):
        code = find_load().main(argv, self.run, self.sleep, self.clock)
        self._drain()
        return code

    def typed(self):
        return [
            c
            for c in self.calls
            if c[0] not in ("git", "gh") and c[1] == "pane" and c[2] in FIND_TYPING
        ]

    def herdr_calls(self):
        return [c for c in self.calls if c[0] not in ("git", "gh")]


def find_the_four(pane):
    return [
        ["pane", "send-text", pane, "/clear"],
        ["pane", "send-keys", pane, "Enter"],
        ["pane", "send-text", pane, "/sdlc:resume-session"],
        ["pane", "send-keys", pane, "Enter"],
    ]


def find_assert_refused(h, code, line):
    """A refusal: exit 2 inside 10 seconds, one stdout line, nothing typed, the loop left alone."""
    assert code == 2
    assert h.lines() == [line]
    assert h.err_lines() == []
    assert h.typed() == []
    assert h.now <= FIND_T0 + 10, "a refusal comes within 10 seconds of the start"
    assert all(c[1:3] == ["pane", "list"] for c in h.herdr_calls()), (
        "a refusal reports nothing and types nothing: only `herdr pane list` may run"
    )
    assert sorted(p.name for p in h.folder.iterdir()) == ["loop.json"]


# SC1.1: one Claude pane in the repo, the loop on.


def test_sc1_1_no_argument_watches_the_one_claude_pane_and_names_it_within_10_seconds(
    tmp_path, capsys, monkeypatch
):
    panes = [
        find_entry(FIND_OWN, FIND_CWD, agent=None),
        find_entry(FIND_PANE, FIND_CWD),
    ]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    h.at(200, h.turn_loop_off)
    assert h.main([]) == 0
    assert h.lines() == [find_watching(FIND_PANE), FIND_OFF]
    assert h.err_lines() == []
    assert h.first_seen[find_watching(FIND_PANE)] <= FIND_T0 + 10
    assert h.typed() == []


def test_sc1_1_the_watching_line_carries_the_claude_panes_own_cwd(
    tmp_path, capsys, monkeypatch
):
    # The one Claude pane runs in a subfolder of the repo: the line shows that folder.
    panes = [
        find_entry(FIND_OWN, FIND_CWD, agent=None),
        find_entry(FIND_PANE, FIND_SUB),
    ]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    h.at(200, h.turn_loop_off)
    assert h.main([]) == 0
    assert h.lines() == [find_watching(FIND_PANE, FIND_SUB), FIND_OFF]


def test_sc1_1_a_continue_sentinel_restarts_the_session_in_that_pane(
    tmp_path, capsys, monkeypatch
):
    panes = [
        find_entry(FIND_OWN, FIND_CWD, agent=None),
        find_entry(FIND_PANE, FIND_CWD),
    ]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    h.continue_at(30)
    h.at(200, h.turn_loop_off)
    assert h.main([]) == 0
    assert h.lines() == [
        find_watching(FIND_PANE),
        f"herdr-loop: restarted pane {FIND_PANE} at {FIND_POSITION}",
        FIND_OFF,
    ]
    assert [c[1:] for c in h.typed()] == find_the_four(FIND_PANE)
    assert h.err_lines() == []


@pytest.mark.parametrize("ready", ["idle", "done"])
def test_sc1_1_the_restart_waits_until_the_pane_reads_idle_or_done(
    tmp_path, capsys, monkeypatch, ready
):
    panes = [
        find_entry(FIND_OWN, FIND_CWD, agent=None),
        find_entry(FIND_PANE, FIND_CWD),
    ]
    h = FindHarness(
        tmp_path,
        capsys,
        monkeypatch,
        panes,
        status=lambda now: "working" if now < FIND_T0 + 45 else ready,
    )
    h.continue_at(30)
    h.at(300, h.turn_loop_off)
    assert h.main([]) == 0
    assert [c[1:] for c in h.typed()] == find_the_four(FIND_PANE)
    assert min(h.type_times) >= FIND_T0 + 45, (
        "nothing is typed while the pane reads working"
    )
    assert h.lines() == [
        find_watching(FIND_PANE),
        f"herdr-loop: restarted pane {FIND_PANE} at {FIND_POSITION}",
        FIND_OFF,
    ]


# SC1.1 and SC1.3: which entries count.


def test_sc1_3_claude_panes_of_other_repos_change_nothing(
    tmp_path, capsys, monkeypatch
):
    panes = [
        find_entry("w3:p2", FIND_OTHER_A),
        find_entry(FIND_OWN, FIND_CWD, agent=None),
        find_entry("w4:p1", FIND_OTHER_B),
        find_entry("w5:p1", FIND_NOT_GIT),
        find_entry(FIND_PANE, FIND_CWD),
        find_entry("w6:p1", FIND_OTHER_A, agent="codex"),
        find_entry("w9:p3", FIND_CWD, agent=None),
    ]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    h.continue_at(30)
    h.at(200, h.turn_loop_off)
    assert h.main([]) == 0
    assert h.lines() == [
        find_watching(FIND_PANE),
        f"herdr-loop: restarted pane {FIND_PANE} at {FIND_POSITION}",
        FIND_OFF,
    ]
    assert [c[1:] for c in h.typed()] == find_the_four(FIND_PANE), (
        "only the repo's Claude pane is typed into"
    )


def test_sc1_3_a_claude_pane_in_a_subfolder_of_the_repo_is_the_repos_own(
    tmp_path, capsys, monkeypatch
):
    panes = [
        find_entry("w3:p2", FIND_OTHER_A),
        find_entry("w9:p4", FIND_SUB),
        find_entry(FIND_OWN, FIND_CWD, agent=None),
    ]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    h.at(200, h.turn_loop_off)
    assert h.main([]) == 0
    assert h.lines() == [find_watching("w9:p4", FIND_SUB), FIND_OFF]


def test_sc1_1_the_launchers_own_pane_is_not_a_claude_pane(
    tmp_path, capsys, monkeypatch
):
    # The list shows the launcher's own pane with agent claude: it is left out of the search.
    panes = [find_entry(FIND_OWN, FIND_CWD), find_entry(FIND_PANE, FIND_CWD)]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    h.continue_at(30)
    h.at(200, h.turn_loop_off)
    assert h.main([]) == 0
    assert h.lines() == [
        find_watching(FIND_PANE),
        f"herdr-loop: restarted pane {FIND_PANE} at {FIND_POSITION}",
        FIND_OFF,
    ]
    assert [c[1:] for c in h.typed()] == find_the_four(FIND_PANE)


@pytest.mark.parametrize("own", [None, ""])
def test_sc1_1_with_no_own_pane_id_no_pane_is_left_out_of_the_search(
    tmp_path, capsys, monkeypatch, own
):
    # HERDR_PANE_ID unset or empty: the pane "w9:p1" counts like any other.
    panes = [find_entry(FIND_OWN, FIND_CWD), find_entry(FIND_PANE, FIND_CWD)]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes, own=own)
    code = h.main([])
    find_assert_refused(h, code, find_many_panes(h.repo, [FIND_OWN, FIND_PANE]))


# SC2.1: no Claude pane in the repo.


@pytest.mark.parametrize(
    "panes",
    [
        [],
        [
            find_entry(FIND_OWN, FIND_CWD, agent=None),
            find_entry("w9:p2", FIND_SUB, agent=None),
        ],
        [
            find_entry("w3:p2", FIND_OTHER_A),
            find_entry("w4:p1", FIND_OTHER_B),
            find_entry("w5:p1", FIND_NOT_GIT),
        ],
        [find_entry("w9:p2", FIND_CWD, agent="codex")],
        [find_entry(FIND_OWN, FIND_CWD)],
    ],
    ids=[
        "empty-list",
        "shells-only",
        "other-repos-only",
        "other-agent",
        "own-pane-only",
    ],
)
def test_sc2_1_no_claude_pane_names_the_repo_types_nothing_and_exits_2(
    tmp_path, capsys, monkeypatch, panes
):
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    code = h.main([])
    find_assert_refused(h, code, find_no_pane(h.repo))


# SC2.2: two or more Claude panes in the repo.


@pytest.mark.parametrize(
    "panes,named",
    [
        (
            [find_entry(FIND_PANE, FIND_CWD), find_entry("w9:p4", FIND_CWD)],
            [FIND_PANE, "w9:p4"],
        ),
        (
            [
                find_entry("w9:p4", FIND_SUB),
                find_entry("w3:p2", FIND_OTHER_A),
                find_entry(FIND_PANE, FIND_CWD),
                find_entry("w9:p2", FIND_CWD),
            ],
            ["w9:p4", FIND_PANE, "w9:p2"],
        ),
        (
            [
                find_entry(FIND_OWN, FIND_CWD),
                find_entry(FIND_PANE, FIND_CWD),
                find_entry("w9:p4", FIND_CWD, agent=None),
                find_entry("w9:p5", FIND_CWD),
                find_entry("w4:p1", FIND_OTHER_B),
            ],
            [FIND_PANE, "w9:p5"],
        ),
    ],
    ids=[
        "two",
        "three-in-list-order-with-a-subfolder",
        "own-shell-and-other-repos-left-out",
    ],
)
def test_sc2_2_two_or_more_claude_panes_are_named_in_list_order_and_nothing_is_typed(
    tmp_path, capsys, monkeypatch, panes, named
):
    h = FindHarness(tmp_path, capsys, monkeypatch, panes)
    code = h.main([])
    find_assert_refused(h, code, find_many_panes(h.repo, named))


# SC2.3: no loop on, with or without an argument.


@pytest.mark.parametrize(
    "panes",
    [
        [find_entry(FIND_OWN, FIND_CWD, agent=None), find_entry(FIND_PANE, FIND_CWD)],
        [],
        [find_entry(FIND_PANE, FIND_CWD), find_entry("w9:p4", FIND_CWD)],
    ],
    ids=["one-claude-pane", "no-claude-pane", "two-claude-panes"],
)
def test_sc2_3_with_no_loop_the_no_loop_line_comes_first_with_or_without_an_argument(
    tmp_path, capsys, monkeypatch, panes
):
    # With a pane id: the no-loop line names the pane, as today.
    h = FindHarness(tmp_path, capsys, monkeypatch, panes, loop=False, own=None)
    assert h.main([FIND_PANE]) == 2
    assert h.lines() == [find_no_loop_pane(FIND_PANE)]
    assert h.typed() == []
    # With no argument: the line names the launcher's own folder, and no herdr call runs,
    # so the loop check comes before the search for a Claude pane.
    h2 = FindHarness(tmp_path / "again", capsys, monkeypatch, panes, loop=False)
    assert h2.main([]) == 2
    assert h2.lines() == [find_no_loop_folder(h2.repo)]
    assert h2.err_lines() == []
    assert h2.herdr_calls() == []
    assert h2.typed() == []
    assert h2.now <= FIND_T0 + 10


# The design's list failure: a start with no argument when herdr cannot list panes.


@pytest.mark.parametrize("exit_code", [1, 3])
def test_design_a_failed_pane_list_prints_the_error_on_stderr_and_exits_2(
    tmp_path, capsys, monkeypatch, exit_code
):
    panes = [find_entry(FIND_PANE, FIND_CWD)]
    h = FindHarness(tmp_path, capsys, monkeypatch, panes, list_exit=exit_code)
    assert h.main([]) == 2
    assert h.err_lines() == [
        f"herdr-loop: cannot list herdr's panes (herdr exit {exit_code})"
    ]
    assert h.lines() == []
    assert h.typed() == []
    assert all(c[1:3] == ["pane", "list"] for c in h.herdr_calls())
