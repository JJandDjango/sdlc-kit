"""Spec tests for unit le2-start of the loop-edges contract (SC3.1, SC3.2, SC4.1 to SC4.3).

SC3: `herdr/herdr_start.py` types the launcher's command only into the repo's own tab, the one
`{git folder}/sdlc-loop/tab.json` names, when it is free; else into a tab it opens. No other
tab labelled `sdlc-loop` gets the command.

SC4: a start takes `{git folder}/sdlc-loop/start.lock` with `os.open(..., O_CREAT | O_EXCL)`
before it turns the loop on or types, so of two starts one types. The launcher removes the lock
at its watching line. A lock 60 seconds old or more stops no start.

`at` is local time with no zone, so in the hour that repeats when clocks go back it names two
moments: the start ignores one still in the future, and the lock is young when one that is left is
under 60 seconds old (issues #338, #339). Those tests replace `time.time`, `time.localtime` and
`time.mktime` with a zone of their own.

The tests call `herdr_start.main(argv, run)` with a fake `run` that answers herdr and `git` and
plays `loop.py on --no-start`; the tab and pane lists are the fake's. The loop files are real
files in a temp git folder. Where a launcher must run, `herdr_loop.main` runs with fakes too.
No herdr starts, no process is spawned and nothing is typed into a real pane.
"""
import calendar
import datetime as dt
import json
import os
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOOP_PY = ROOT / "workflows" / "tools" / "loop.py"

SESSION = "w9:pW"          # the pane of the session that runs the start
LAUNCHER = "w9:p5"         # the pane a leftover launcher.json names
SPACE = "ws-7"             # the session pane's space
NEWTAB, NEWPANE = "ws-7:t4", "ws-7:p8"       # the first tab a start opens
NEWTAB2 = "ws-7:t5"                          # the second one
OWNTAB, OWNPANE = "ws-7:t6", "ws-7:p11"      # the tab tab.json names
OTHER, OTHERPANE = "ws-7:t2", "ws-7:p3"      # a free sdlc-loop tab that is not the repo's own
DEAD_PID = 2000000011      # a pid no process holds
T0 = 1000.0

ON_LINE = "session loop on; a launcher may now restart this repo's sessions"
SHELL_ARGV = [r"C:\Program Files\PowerShell\7\pwsh.exe"]


def started(tab=NEWTAB, pane=SESSION):
    return f"herdr-loop: launcher started in tab {tab}, watching pane {pane}"


def cannot_start(code):
    return f"herdr-loop: cannot start the launcher (herdr exit {code})"


def norm(path):
    return os.path.normcase(os.path.normpath(str(path)))


def load():
    try:
        import herdr_start
    except ImportError:
        pytest.fail("herdr_start.py does not exist in herdr/")
    return herdr_start


def process_info_json(pane, argvs):
    procs = [{"argv": list(a), "argv0": a[0], "cmdline": " ".join(a), "cwd": str(ROOT),
              "name": Path(a[0]).name, "pid": 4000 + i} for i, a in enumerate(argvs)]
    return json.dumps({"id": "cli:pane:process_info",
                       "result": {"process_info": {"foreground_process_group_id": 4000,
                                                   "foreground_processes": procs,
                                                   "pane_id": pane, "shell_pid": 3999},
                                  "type": "pane_process_info"}})


def stamp(age):
    """The local time `age` seconds ago, as start.lock's `at` holds it."""
    return (dt.datetime.now() - dt.timedelta(seconds=age)).isoformat(timespec="seconds")


class Harness:
    def __init__(self, tmp_path, monkeypatch, capsys, ran=True, loop=True):
        """A kit repo with a git folder; `ran`: the loop folder exists; `loop`: loop.json."""
        self.tmp_path = tmp_path
        self.monkeypatch = monkeypatch
        self.capsys = capsys
        self.repo = tmp_path / "repo"
        self.repo.mkdir()
        self.git_dir = self.repo / ".git"
        self.git_dir.mkdir()
        (self.repo / ".sdlc").mkdir()
        (self.repo / ".sdlc" / "config.yaml").write_text("kit: x\n", encoding="utf-8")
        self.folder = self.git_dir / "sdlc-loop"
        if ran:
            self.folder.mkdir()
            if loop:
                self.write("loop.json", {"on": "2026-12-09T10:00:00"})
        home = tmp_path / "home"
        (home / ".claude" / "projects").mkdir(parents=True)
        for name in ("HOME", "USERPROFILE"):
            monkeypatch.setenv(name, str(home))
        monkeypatch.delenv("HOMEDRIVE", raising=False)
        monkeypatch.delenv("HOMEPATH", raising=False)
        monkeypatch.delenv("HERDR_BIN_PATH", raising=False)
        monkeypatch.setenv("HERDR_PANE_ID", SESSION)
        monkeypatch.chdir(self.repo)
        self.tabs, self.panes = [], []
        self.calls = []        # (kind, argv); kind is git, loop or herdr
        self.fail = {}         # "tab create" -> exit code of that herdr call
        self.loop_exit = 0
        self.hooks = {}        # "pane run" -> fn run once, before that call is answered
        self.lock_at = {}      # call -> start.lock's text when the call was made, or None
        self.record_at = {}    # call -> tab.json's text when the call was made, or None
        self.created = []      # the tabs `herdr tab create` opened

    # the loop folder
    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        text = record if isinstance(record, str) else json.dumps(record)
        (self.folder / name).write_text(text, encoding="utf-8")

    def exists(self, name):
        return (self.folder / name).exists()

    def text(self, name):
        return (self.folder / name).read_text(encoding="utf-8") if self.exists(name) else None

    def record(self, name, why=""):
        assert self.exists(name), f"{name} does not stand in the loop folder {why}".strip()
        try:
            return json.loads(self.text(name))
        except ValueError:
            pytest.fail(f"{name} is not JSON: {self.text(name)!r}")

    def names(self):
        return sorted(p.name for p in self.folder.iterdir()) if self.folder.exists() else None

    def lock(self, age=None, mtime_age=None, text=None, pid=DEAD_PID):
        """Write start.lock as an earlier start left it."""
        if text is None:
            text = json.dumps({"pid": pid, "at": stamp(age)})
        self.write("start.lock", text)
        if mtime_age is None:
            mtime_age = age
        when = time.time() - mtime_age
        os.utime(self.folder / "start.lock", (when, when))

    # the space
    def add_tab(self, tab, *panes, label="sdlc-loop", cwd=None, **more):
        self.tabs.append({"tab_id": tab, "label": label, "workspace_id": SPACE,
                          "pane_count": len(panes), "focused": False,
                          "agent_status": "unknown"})
        for pane in panes:
            self.panes.append({"pane_id": pane, "tab_id": tab, "workspace_id": SPACE,
                               "cwd": str(self.repo) if cwd is None else str(cwd),
                               "agent_status": "unknown", **more})

    # the seam
    def run(self, argv, cwd=None, **kwargs):
        assert isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv), \
            f"run must get an argument list of strings, got {argv!r}"
        if argv[0] == "git":
            self.calls.append(("git", list(argv)))
            return self._git(argv)
        if any(norm(a) == norm(LOOP_PY) for a in argv):
            self.calls.append(("loop", list(argv)))
            self._observe("loop")
            if self.loop_exit:
                return (self.loop_exit, "")
            self.write("loop.json", {"on": "2026-12-10T10:00:00"})
            return (0, ON_LINE + "\n")
        self.calls.append(("herdr", list(argv)))
        sub = " ".join(argv[1:3])
        self._observe(sub)
        if sub in self.fail:
            return (self.fail[sub], "")
        if sub == "pane get":
            pane = {"pane_id": argv[3], "workspace_id": SPACE, "tab_id": f"{SPACE}:t1",
                    "cwd": str(self.repo), "agent": "claude", "agent_status": "idle"}
            return (0, json.dumps({"id": "cli:pane:get",
                                   "result": {"pane": pane, "type": "pane_info"}}))
        if sub == "pane process-info":
            return (0, process_info_json(argv[-1], [SHELL_ARGV]))
        if sub in ("tab list", "pane list"):
            kind = argv[1] + "s"
            return (0, json.dumps({"id": f"cli:{argv[1]}:list", "result": {
                kind: list(getattr(self, kind)), "type": f"{argv[1]}_list"}}))
        if sub == "tab create":
            n = len(self.created)
            tab, pane = f"{SPACE}:t{4 + n}", f"{SPACE}:p{8 + n}"
            self.created.append(tab)
            self.add_tab(tab, pane)
            return (0, json.dumps({"id": "cli:tab:create", "result": {
                "root_pane": {"pane_id": pane, "tab_id": tab},
                "tab": {"tab_id": tab, "focused": False}, "type": "tab_created"}}))
        return (0, "")

    def _observe(self, call):
        self.lock_at[call] = self.text("start.lock")
        self.record_at[call] = self.text("tab.json")
        hook = self.hooks.pop(call, None)
        if hook:
            hook()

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

    def start(self, *args):
        """One run of the start; return (exit code, stdout lines, stderr)."""
        self.capsys.readouterr()
        code = load().main(list(args), self.run)
        out = self.capsys.readouterr()
        return code, out.out.splitlines(), out.err

    # views of the log
    def herdr(self, *words):
        return [a for k, a in self.calls if k == "herdr" and a[1:1 + len(words)] == list(words)]

    def loop_runs(self):
        return [a for k, a in self.calls if k == "loop"]

    def typed_panes(self):
        """The panes that got the launcher's command (`herdr pane run`)."""
        return [a[3] for a in self.herdr("pane", "run")]

    def assert_tabs_left_alone(self):
        assert self.herdr("tab", "close") == [] and self.herdr("tab", "rename") == [], \
            "the start closes and renames no tab"
        assert self.herdr("pane", "send-text") == [] and self.herdr("pane", "send-keys") == []
        assert self.herdr("pane", "close") == []

    # the launcher
    def run_launcher(self, own_pane, before_watching=None):
        """Run the real launcher in `own_pane`, watching SESSION; at its first sleep note the
        loop folder, then turn the loop off so it exits. `before_watching` runs at each call the
        launcher makes while launcher.json is not yet written. Return (exit code, what it saw)."""
        try:
            import herdr_loop
        except ImportError:
            pytest.fail("herdr_loop.py does not exist in herdr/")
        self.monkeypatch.setenv("HERDR_PANE_ID", own_pane)
        now, seen = [T0], {}

        def run(argv, cwd=None):
            if before_watching and not seen and not self.exists("launcher.json"):
                self.monkeypatch.setenv("HERDR_PANE_ID", SESSION)
                before_watching(argv)
                self.monkeypatch.setenv("HERDR_PANE_ID", own_pane)
            if argv[0] == "git":
                return (0, self.git_dir.as_posix() + "\n")
            if argv[1:3] == ["pane", "get"]:
                pane = {"pane_id": argv[3], "cwd": str(self.repo), "workspace_id": SPACE,
                        "tab_id": f"{SPACE}:t1", "agent": "claude", "agent_status": "idle"}
                return (0, json.dumps({"result": {"pane": pane, "type": "pane_info"}}))
            if argv[1:3] == ["pane", "process-info"]:
                return (0, process_info_json(argv[-1], [[r"C:\bin\claude.exe"]]))
            return (0, "")

        def sleep(seconds):
            if not seen:
                seen["lock"] = self.exists("start.lock")
                seen["launcher"] = self.exists("launcher.json")
                (self.folder / "loop.json").unlink(missing_ok=True)
            now[0] += seconds
            assert now[0] < T0 + 600, "the launcher did not end after loop.json was removed"

        self.capsys.readouterr()
        code = herdr_loop.main([SESSION], run, sleep, lambda: now[0])
        self.capsys.readouterr()
        self.monkeypatch.setenv("HERDR_PANE_ID", SESSION)
        return code, seen


@pytest.fixture
def make(tmp_path, monkeypatch, capsys):
    def build(**kw):
        return Harness(tmp_path, monkeypatch, capsys, **kw)
    return build


def assert_new_tab(h, code, lines, err):
    """A new tab, opened without focus at the repo's folder, got the command; the line names
    it; tab.json names it; the other tabs got nothing."""
    assert code == 0 and err == ""
    assert lines == [started(NEWTAB)], f"the line names the new tab, got {lines!r}"
    creates = h.herdr("tab", "create")
    assert len(creates) == 1, f"one new tab, got {len(creates)}"
    assert "--no-focus" in creates[0]
    assert h.typed_panes() == [NEWPANE], \
        f"only the new tab's pane gets the command, got {h.typed_panes()}"
    assert h.herdr("pane", "run")[0][4] == f'python "{load().LAUNCHER}" {SESSION}'
    assert h.record("tab.json", "after the start typed into a new tab") == \
        {"tab": NEWTAB, "pane": NEWPANE}
    h.assert_tabs_left_alone()


def assert_own_tab(h, code, lines, err):
    """The own tab got the command and no tab was opened."""
    assert code == 0 and err == ""
    assert h.herdr("tab", "create") == [], "no second sdlc-loop tab opens"
    assert h.typed_panes() == [OWNPANE], \
        f"only the own tab's pane gets the command, got {h.typed_panes()}"
    assert lines == [started(OWNTAB)], f"the line names the own tab, got {lines!r}"
    assert h.record("tab.json") == {"tab": OWNTAB, "pane": OWNPANE}
    h.assert_tabs_left_alone()


def assert_own_lock(record, since):
    """start.lock is this process's, made now."""
    assert isinstance(record, dict) and set(record) == {"pid", "at"}, record
    assert record["pid"] == os.getpid(), f"the lock names the start's own pid, got {record}"
    try:
        at = dt.datetime.fromisoformat(record["at"])
    except (TypeError, ValueError):
        pytest.fail(f"`at` is not an ISO time: {record}")
    assert at.tzinfo is None, f"`at` is local time with no zone: {record}"
    assert since - dt.timedelta(seconds=1) <= at <= dt.datetime.now() + dt.timedelta(seconds=1), \
        f"`at` is not the time of this start: {record}"


def now_to_the_second():
    return dt.datetime.now().replace(microsecond=0)


def assert_stopped_by_the_lock(h, code, lines, err, before):
    assert code == 0
    assert lines == [] and err == "", f"a start that meets the lock prints nothing: {lines!r}"
    assert h.typed_panes() == [], "a start that meets the lock types nothing"
    assert h.herdr("tab", "create") == [] and h.herdr("pane", "get") == []
    assert h.loop_runs() == [], "it turns no loop on"
    assert h.text("start.lock") == before, "the other start's lock stays as it was"
    assert not h.exists("tab.json")


def assert_took_over(h, code, lines, err, since):
    """The old lock stopped nothing: the start typed, under a lock of its own."""
    assert code == 0 and err == ""
    assert lines == [started(NEWTAB)], f"the start runs a launcher, got {lines!r}"
    assert h.typed_panes() == [NEWPANE]
    assert_own_lock(h.record("start.lock", "after a start that typed"), since)
    assert h.lock_at["pane run"] == h.text("start.lock"), "the lock is held while it types"
    assert h.names() == ["loop.json", "start.lock", "tab.json"], \
        f"the old lock is removed, not left aside: {h.names()}"


# ----------------------------------------------------------------------------------------
# SC3.1: a free sdlc-loop tab that is not the own tab gets nothing

@pytest.mark.parametrize("args", [(), ("--resume",)], ids=["no-option", "resume"])
def test_sc3_1_an_empty_sdlc_loop_tab_that_is_not_the_own_tab_gets_nothing_and_a_new_tab_opens(
        make, args):
    h = make()
    h.add_tab(OTHER, OTHERPANE)
    h.add_tab(OWNTAB, OWNPANE)         # free too, but no tab.json names it
    assert_new_tab(h, *h.start(*args))
    assert h.record_at["pane run"] is None, "tab.json is written after `herdr pane run`, not before"


@pytest.mark.parametrize("which", ["gone", "relabelled", "split", "an-agent", "another-folder",
                                   "another-pane", "pane-moved"])
def test_sc3_1_an_own_tab_that_is_not_free_reads_as_none_and_a_new_tab_opens(make, which):
    # `gone` is G1.3 item 8: tab.json names a tab herdr no longer lists.
    h = make()
    h.add_tab(OTHER, OTHERPANE)
    if which == "relabelled":
        h.add_tab(OWNTAB, OWNPANE, label="2")
    elif which == "split":
        h.add_tab(OWNTAB, OWNPANE, "ws-7:p12")
    elif which == "an-agent":
        h.add_tab(OWNTAB, OWNPANE, agent="claude")
    elif which == "another-folder":
        h.add_tab(OWNTAB, OWNPANE, cwd=h.tmp_path / "elsewhere")
    elif which == "another-pane":
        h.add_tab(OWNTAB, "ws-7:p12")
    elif which == "pane-moved":         # the recorded pane now sits in a tab not recorded
        h.add_tab("ws-7:t9", OWNPANE)
    h.write("tab.json", {"tab": OWNTAB, "pane": OWNPANE})
    assert_new_tab(h, *h.start())


@pytest.mark.parametrize("text", ["{ not json", "", '{"tab": "ws-7:t6", "pa',
                                  '{"tab": "ws-7:t6"}'],
                         ids=["not-json", "empty", "cut-off", "no-pane-key"])
def test_sc3_1_a_tab_json_that_does_not_parse_reads_as_absent_and_a_new_tab_opens(make, text):
    h = make()
    h.add_tab(OTHER, OTHERPANE)
    h.add_tab(OWNTAB, OWNPANE)
    h.write("tab.json", text)
    assert_new_tab(h, *h.start())


# ----------------------------------------------------------------------------------------
# SC3.2: the own tab takes the next start

@pytest.mark.parametrize("state", ["loop-on", "loop-off", "loop-off-resume"])
def test_sc3_2_the_free_tab_that_tab_json_names_gets_the_launcher_past_another_sdlc_loop_tab(
        make, state):
    h = make(loop=state == "loop-on")
    h.add_tab(OTHER, OTHERPANE)                      # listed first
    h.add_tab(OWNTAB, OWNPANE)
    h.write("tab.json", {"tab": OWNTAB, "pane": OWNPANE})
    code, lines, err = h.start(*(["--resume"] if state == "loop-off-resume" else []))
    if state == "loop-off-resume":
        assert lines[:1] == [ON_LINE], lines
        lines = lines[1:]
    assert_own_tab(h, code, lines, err)


def test_sc3_2_after_its_launcher_exits_the_own_tab_gets_the_next_starts_launcher(make):
    # The whole round, inside 60 seconds: start, launcher up, launcher exits, start.
    h = make()
    h.add_tab(OTHER, OTHERPANE)
    assert_new_tab(h, *h.start())
    for round_ in (1, 2):
        code, seen = h.run_launcher(NEWPANE)
        assert code == 0 and seen, f"round {round_}: the launcher ran and ended"
        assert not h.exists("launcher.json")
        assert h.record("tab.json", "after its launcher exited") == \
            {"tab": NEWTAB, "pane": NEWPANE}
        h.calls.clear()
        code, lines, err = h.start()
        assert code == 0 and err == ""
        assert h.typed_panes() == [NEWPANE], \
            f"round {round_}: the own tab gets the launcher, got {h.typed_panes()}"
        assert lines == [started(NEWTAB)]
        assert h.herdr("tab", "create") == [], "no other sdlc-loop tab opens"
    assert h.created == [NEWTAB]


# ----------------------------------------------------------------------------------------
# SC4.1: two starts at the same time

def test_sc4_1_of_two_starts_at_the_same_moment_one_types_and_the_other_prints_nothing(make):
    # A leftover launcher.json names a dead launcher, so each start asks herdr for its pane's
    # process: both wait there until each has read "no launcher", then go on together.
    h = make()
    h.write("launcher.json", {"pane": LAUNCHER, "pid": DEAD_PID, "watching": SESSION})
    load()
    barrier = threading.Barrier(2)
    codes, errors = [], []

    def run(argv, cwd=None, **kwargs):
        answer = h.run(argv, cwd)
        if argv[1:3] == ["pane", "process-info"]:
            try:
                barrier.wait(timeout=5)
            except threading.BrokenBarrierError:
                pass
        return answer

    def one():
        try:
            codes.append(load().main([], run))
        except BaseException as err:      # reported by the assertion below
            errors.append(repr(err))

    threads = [threading.Thread(target=one, daemon=True) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=20)
    out = h.capsys.readouterr()
    assert errors == [] and not [t for t in threads if t.is_alive()], errors
    assert codes == [0, 0]
    assert len(h.typed_panes()) == 1, f"one launcher's command, got {h.typed_panes()}"
    assert len(h.herdr("tab", "create")) == 1, "one tab"
    assert out.out.splitlines() == [started()] and out.err == "", (out.out, out.err)


@pytest.mark.parametrize("point", ["pane get", "tab create", "pane run"])
def test_sc4_1_a_start_that_runs_while_another_is_under_way_types_nothing_and_exits_0(
        make, point):
    h = make()
    second = {}

    def other():
        first_so_far = h.capsys.readouterr()
        before_calls = len(h.calls)
        second["lock"] = h.text("start.lock")
        second["result"] = h.start()
        second["herdr"] = [a[1:3] for k, a in h.calls[before_calls:] if k == "herdr"]
        second["lock_after"] = h.text("start.lock")
        print(first_so_far.out, end="")

    h.hooks[point] = other
    code, lines, err = h.start()
    assert second, f"the first start never made the call `{point}`"
    assert second["result"] == (0, [], ""), \
        f"the second start prints nothing and exits 0, got {second['result']!r}"
    assert second["herdr"] == [], f"the second start calls no herdr, got {second['herdr']}"
    assert second["lock"] is not None, f"the first start holds start.lock at `{point}`"
    assert second["lock_after"] == second["lock"]
    assert (code, lines, err) == (0, [started()], "")
    assert h.typed_panes() == [NEWPANE], h.typed_panes()


@pytest.mark.parametrize("left", ["no-lock", "stale-lock", "stale-unreadable-lock"])
def test_sc4_1_the_lock_is_made_with_o_excl_so_a_start_that_loses_the_create_types_nothing(
        make, monkeypatch, left):
    # The second start runs whole just before the first one creates the lock where none stands:
    # a lock that is read and then written, or a stale lock written over, would let both type.
    h = make()
    if left == "stale-lock":
        h.lock(age=120)
    elif left == "stale-unreadable-lock":
        h.lock(text="{ not json", mtime_age=120)
    real_open = os.open
    second = {}

    def fake_open(path, flags, *args, **kwargs):
        if (os.path.basename(os.fsdecode(path)) == "start.lock" and flags & os.O_EXCL
                and not second and not os.path.exists(path)):
            second["flags"] = flags
            first_so_far = h.capsys.readouterr()
            second["result"] = h.start()
            print(first_so_far.out, end="")
        return real_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", fake_open)
    code, lines, err = h.start()
    assert second, "the start never made start.lock by os.open with O_EXCL where none stood"
    assert second["flags"] & os.O_CREAT
    assert second["result"] == (0, [started()], ""), second["result"]
    assert (code, lines, err) == (0, [], ""), \
        f"the start that loses the create prints nothing and exits 0: {(code, lines, err)!r}"
    assert h.typed_panes() == [NEWPANE], f"one launcher's command, got {h.typed_panes()}"


@pytest.mark.parametrize("state", ["plain", "resume", "resume-loop-turned-on-meanwhile"])
@pytest.mark.parametrize("alive", ["by-pid", "by-pane"])
def test_sc4_1_a_launcher_that_comes_up_before_the_lock_is_made_gets_no_second_launcher(
        make, monkeypatch, state, alive):
    # Issue #334: this start reads no launcher; then the launcher of an earlier start writes
    # launcher.json and removes that start's lock, so this start's create meets no start.lock.
    h = make(loop=state != "resume-loop-turned-on-meanwhile")
    record = {"pane": LAUNCHER, "pid": os.getpid() if alive == "by-pid" else DEAD_PID,
              "watching": SESSION}
    launcher_argv = [r"C:\Python313\python.exe", str(ROOT / "herdr" / "herdr_loop.py"), SESSION]
    real_run, real_open = h.run, os.open
    came_up = {}

    def run(argv, cwd=None, **kwargs):
        answer = real_run(argv, cwd, **kwargs)
        if (alive == "by-pane" and argv[1:3] == ["pane", "process-info"]
                and argv[-1] == LAUNCHER):
            return (0, process_info_json(LAUNCHER, [launcher_argv]))
        return answer

    def fake_open(path, flags, *args, **kwargs):
        if (os.path.basename(os.fsdecode(path)) == "start.lock" and flags & os.O_EXCL
                and not came_up):
            h.write("loop.json", {"on": "2026-12-10T10:00:00"})
            h.write("launcher.json", record)
            (h.folder / "start.lock").unlink(missing_ok=True)
            came_up["calls"] = len(h.calls)
        return real_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(h, "run", run)
    monkeypatch.setattr(os, "open", fake_open)
    code, lines, err = h.start(*([] if state == "plain" else ["--resume"]))
    assert came_up, "the start never made start.lock by os.open with O_EXCL"
    assert h.typed_panes() == [], \
        f"a launcher is alive once the lock is taken: no second one, got {h.typed_panes()}"
    assert h.herdr("tab", "create") == [], "no tab opens"
    assert (code, lines, err) == (0, [], ""), \
        f"the start prints nothing and exits 0: {(code, lines, err)!r}"
    later = [a[1:3] for k, a in h.calls[came_up["calls"]:] if k == "herdr"]
    assert [c for c in later if c != ["pane", "process-info"]] == [], \
        f"after the lock, only the live-launcher check may call herdr, got {later}"
    assert h.loop_runs() == [], "it runs no loop.py"
    assert h.names() == ["launcher.json", "loop.json"], \
        f"the start removes its own lock and leaves no lock file: {h.names()}"
    assert h.record("launcher.json") == record, "the live launcher's file is left as it was"
    h.assert_tabs_left_alone()


@pytest.mark.parametrize("state", ["loop-on", "loop-off-resume", "no-loop-folder-resume"])
def test_sc4_1_the_start_holds_its_own_lock_before_it_turns_the_loop_on_or_types(make, state):
    h = make(ran=state != "no-loop-folder-resume", loop=state == "loop-on")
    since = now_to_the_second()
    code, lines, err = h.start(*([] if state == "loop-on" else ["--resume"]))
    assert code == 0 and err == "" and lines[-1:] == [started()], lines
    calls = ["pane run"] + ([] if state == "loop-on" else ["loop"])
    for call in calls:
        assert h.lock_at.get(call) is not None, f"start.lock does not stand at the `{call}` call"
        assert_own_lock(json.loads(h.lock_at[call]), since)


# ----------------------------------------------------------------------------------------
# SC4.2: after an earlier start typed, before its launcher wrote launcher.json

@pytest.mark.parametrize("args", [(), ("--resume",), ("--resume", "--no-loop")],
                         ids=["no-option", "resume", "resume-no-loop"])
@pytest.mark.parametrize("first", ["new-tab", "own-tab", "dead-launcher-json"])
def test_sc4_2_a_start_before_the_typed_launcher_writes_launcher_json_types_nothing(
        make, first, args):
    h = make()
    dead = {"pane": LAUNCHER, "pid": DEAD_PID, "watching": SESSION}
    if first == "own-tab":
        h.add_tab(OWNTAB, OWNPANE)
        h.write("tab.json", {"tab": OWNTAB, "pane": OWNPANE})
        assert_own_tab(h, *h.start())
    else:
        if first == "dead-launcher-json":   # an earlier launcher died and left its file
            h.write("launcher.json", dead)
        assert_new_tab(h, *h.start())
    lock = h.text("start.lock")
    assert lock is not None, "a start that typed leaves its lock for the launcher to remove"
    if first != "dead-launcher-json":       # the typed launcher has written nothing yet
        assert not h.exists("launcher.json")
    h.calls.clear()
    assert h.start(*args) == (0, [], ""), "the second start prints nothing and exits 0"
    assert h.typed_panes() == [], f"no second launcher, got {h.typed_panes()}"
    assert h.herdr("tab", "create") == []
    h.assert_tabs_left_alone()
    assert not [a for _, a in h.calls if any("herdr_loop.py" in part for part in a)], \
        "the second start starts no launcher by any other call"
    assert h.text("start.lock") == lock


def test_sc4_2_a_start_at_any_call_the_typed_launcher_makes_before_launcher_json_types_nothing(
        make):
    h = make()
    code, _, _ = h.start()
    assert code == 0 and h.typed_panes() == [NEWPANE]
    seconds = []                # (the launcher's call, the second start's result, its panes)

    def second(argv):
        h.calls.clear()
        result = h.start()
        seconds.append((argv[:3], result, h.typed_panes()))

    code, seen = h.run_launcher(NEWPANE, before_watching=second)
    assert code == 0 and seen.get("launcher") is True, "the launcher reached its watching line"
    assert seconds, "the launcher made no call before it wrote launcher.json"
    for call, result, panes in seconds:
        assert panes == [], f"a start at the launcher's `{call}` typed into {panes}"
        assert result == (0, [], ""), f"a start at the launcher's `{call}` got {result!r}"


def test_sc4_2_the_launcher_removes_the_start_lock_at_its_watching_line(make):
    h = make()
    h.lock(age=1)
    code, seen = h.run_launcher(OWNPANE)
    assert code == 0 and seen.get("launcher") is True, "the launcher reached its watching line"
    assert seen["lock"] is False, "start.lock still stands beside launcher.json"
    assert not h.exists("start.lock")


# ----------------------------------------------------------------------------------------
# SC4.3: a lock left behind

@pytest.mark.parametrize("age", [60, 3600], ids=["60-seconds", "an-hour"])
@pytest.mark.parametrize("pid", ["dead", "running"])
def test_sc4_3_a_lock_60_seconds_old_or_more_stops_no_start(make, age, pid):
    h = make()
    h.lock(age=age, pid=DEAD_PID if pid == "dead" else os.getppid())
    since = now_to_the_second()
    assert_took_over(h, *h.start(), since)


@pytest.mark.parametrize("pid", ["dead", "running"])
def test_sc4_3_a_lock_younger_than_60_seconds_stops_a_start_whatever_its_pid(make, pid):
    h = make(loop=False)
    h.lock(age=50, pid=DEAD_PID if pid == "dead" else os.getpid())
    before = h.text("start.lock")
    assert_stopped_by_the_lock(h, *h.start("--resume"), before)
    assert not h.exists("loop.json")


def test_sc4_3_the_age_of_a_lock_is_read_from_at_when_at_parses_not_from_the_file_time(
        make):
    h = make()
    h.lock(age=50, mtime_age=3600)          # `at` is young, the file is old
    before = h.text("start.lock")
    assert_stopped_by_the_lock(h, *h.start(), before)
    h.lock(age=120, mtime_age=0)            # `at` is old, the file is young
    since = now_to_the_second()
    assert_took_over(h, *h.start(), since)


UNREADABLE = {"empty": "", "not-json": "{ not json", "no-at-key": '{"pid": 4120}',
              "at-not-a-time": '{"pid": 4120, "at": "soon"}',
              "at-a-number": '{"pid": 4120, "at": 7}'}


@pytest.mark.parametrize("text", list(UNREADABLE.values()), ids=list(UNREADABLE))
def test_sc4_3_a_lock_whose_at_does_not_parse_and_whose_file_is_60_seconds_old_stops_no_start(
        make, text):
    h = make()
    h.lock(text=text, mtime_age=60)
    since = now_to_the_second()
    assert_took_over(h, *h.start(), since)


@pytest.mark.parametrize("text", list(UNREADABLE.values()), ids=list(UNREADABLE))
def test_sc4_3_a_lock_whose_at_does_not_parse_and_whose_file_is_younger_stops_the_start(
        make, text):
    h = make()
    h.lock(text=text, mtime_age=50)
    before = h.text("start.lock")
    assert_stopped_by_the_lock(h, *h.start(), before)


# ----------------------------------------------------------------------------------------
# SC4.3 in the hour that repeats when clocks go back (issue #338)

DAYLIGHT, STANDARD = -4 * 3600, -5 * 3600                  # the zone's offsets from UTC
CLOCKS_BACK = calendar.timegm((2026, 11, 1, 6, 0, 0))      # local 02:00 becomes 01:00


class Zone:
    """A local zone whose clocks go back one hour at CLOCKS_BACK, stopped at `now`. It stands in
    for `time.time`, `time.localtime` and `time.mktime`, so the machine's zone plays no part."""

    def __init__(self, now):
        self.now = float(now)

    def time(self):
        return self.now

    def localtime(self, secs=None):
        secs = self.now if secs is None else secs
        daylight = secs < CLOCKS_BACK
        wall = time.gmtime(secs + (DAYLIGHT if daylight else STANDARD))
        return time.struct_time(tuple(wall)[:8] + (int(daylight),))

    def mktime(self, parts):
        """As C's mktime: tm_isdst 1 reads the wall time as daylight time, 0 as standard time,
        and -1 takes the earlier moment the wall time names."""
        wall, isdst = calendar.timegm(tuple(parts)[:6]), tuple(parts)[8]
        if isdst < 0:
            isdst = 1 if wall - DAYLIGHT < CLOCKS_BACK else 0
        return float(wall - (DAYLIGHT if isdst else STANDARD))

    def stamp(self, secs):
        """The local time at `secs`, as start.lock's `at` holds it."""
        return time.strftime("%Y-%m-%dT%H:%M:%S", self.localtime(secs))


def lock_in_zone(h, monkeypatch, made, later, mtime_age):
    """Stop the clock `later` seconds after the UTC time `made` on 2026-11-01 and write the lock
    a start left at `made`. The file's time is `mtime_age` seconds old; `at` must decide."""
    then = calendar.timegm((2026, 11, 1, *made))
    zone = Zone(then + later)
    for name in ("time", "localtime", "mktime"):
        monkeypatch.setattr(time, name, getattr(zone, name))
    h.lock(text=json.dumps({"pid": DEAD_PID, "at": zone.stamp(then)}), mtime_age=mtime_age)
    return zone


@pytest.mark.parametrize("made, later", [
    ((6, 30, 0), 5),            # at 01:30:00, second pass: the first reading is an hour old
    ((6, 30, 0), 59),
    ((5, 30, 0), 5),            # at 01:30:00, first pass: the second reading is still to come
    ((5, 59, 50), 20),          # made at 01:59:50, the clocks go back, the start is at 01:00:10
    ((6, 59, 59), 5),           # made at 01:59:59 second pass, the start is past the hour
], ids=["second-pass-5s", "second-pass-59s", "first-pass-5s", "clocks-go-back-between",
        "hour-ends-between"])
def test_sc4_3_a_lock_made_under_60_seconds_ago_in_the_repeated_hour_stops_the_start(
        make, monkeypatch, made, later):
    h = make()
    lock_in_zone(h, monkeypatch, made, later, mtime_age=3600)
    before = h.text("start.lock")
    code, lines, err = h.start()
    assert h.text("start.lock") == before and h.typed_panes() == [], \
        f"a lock {later} seconds old was taken over, `at` read one way only: {before} {lines!r}"
    assert_stopped_by_the_lock(h, code, lines, err, before)


@pytest.mark.parametrize("made, later", [
    ((6, 30, 0), 60),           # at 01:30:00, second pass: readings 60 and 3660 seconds old
    ((5, 30, 0), 3660),         # at 01:30:00, first pass: readings 3660 and 60 seconds old
    ((6, 30, 0), 3600),
    ((4, 59, 59), 3605),        # at 00:59:59, before the repeated hour: it names one moment
], ids=["second-pass-60s", "first-pass-both-60s-or-more", "second-pass-an-hour",
        "before-the-repeated-hour"])
def test_sc4_3_a_lock_60_seconds_old_or_more_in_both_readings_of_at_stops_no_start(
        make, monkeypatch, made, later):
    h = make()
    zone = lock_in_zone(h, monkeypatch, made, later, mtime_age=0)
    code, lines, err = h.start()
    assert (code, lines, err) == (0, [started(NEWTAB)], ""), \
        f"a lock {later} seconds old stops no start, got {(code, lines, err)!r}"
    assert h.typed_panes() == [NEWPANE]
    assert h.record("start.lock", "after a start that typed") == \
        {"pid": os.getpid(), "at": zone.stamp(zone.now)}, \
        "the start's own lock, its `at` the local time with no zone"
    assert h.names() == ["loop.json", "start.lock", "tab.json"], \
        f"the old lock is removed, not left aside: {h.names()}"


@pytest.mark.parametrize("made, later", [
    ((5, 30, 0), 60),           # at 01:30:00, first pass; the second reading is 3540 seconds ahead
    ((5, 30, 0), 120),          # the start at 01:32, still the first pass
    ((5, 30, 0), 3000),         # the clocks went back: at 01:20, 01:30 is still to come
    ((5, 30, 0), 3599),         # the second reading is 1 second ahead
    ((5, 59, 59), 60),          # made at 01:59:59, the start is at 01:00:59 second pass
], ids=["60s", "120s", "clocks-went-back", "1s-before-the-second-reading", "made-at-01-59-59"])
def test_sc4_3_a_first_pass_lock_60_seconds_old_with_a_second_reading_still_to_come_stops_no_start(
        make, monkeypatch, made, later):
    h = make()
    zone = lock_in_zone(h, monkeypatch, made, later, mtime_age=0)
    before = h.text("start.lock")
    code, lines, err = h.start()
    assert h.typed_panes() == [NEWPANE], \
        f"a lock {later} seconds old held a start, a reading still to come counted: {before}"
    assert (code, lines, err) == (0, [started(NEWTAB)], "")
    assert h.record("start.lock", "after a start that typed") == \
        {"pid": os.getpid(), "at": zone.stamp(zone.now)}, \
        "the start's own lock, its `at` the local time with no zone"
    assert h.names() == ["loop.json", "start.lock", "tab.json"], \
        f"the old lock is removed, not left aside: {h.names()}"


# ----------------------------------------------------------------------------------------
# a start that cannot start gives its lock up

@pytest.mark.parametrize("fails, own", [("pane get", False), ("tab create", False),
                                        ("pane run", False), ("pane run", True)],
                         ids=["pane-get", "tab-create", "pane-run", "own-tab-pane-run"])
def test_g13_a_start_that_herdr_fails_removes_its_own_lock_and_the_next_start_types(
        make, fails, own):
    h = make()
    if own:
        h.add_tab(OWNTAB, OWNPANE)
        h.write("tab.json", {"tab": OWNTAB, "pane": OWNPANE})
    record = h.text("tab.json")
    h.fail[fails] = 3
    code, lines, err = h.start()
    assert h.lock_at.get(fails) is not None, f"the start holds start.lock at `{fails}`"
    assert code == 0 and lines + err.splitlines() == [cannot_start(3)], (lines, err)
    assert not h.exists("start.lock"), "the start removes its own lock when herdr fails"
    assert h.text("tab.json") == record, "no tab got the command: the record does not change"
    h.fail.clear()
    h.calls.clear()
    code, lines, err = h.start()
    assert code == 0 and err == ""
    tab = OWNTAB if own else h.created[-1]
    assert lines == [started(tab)], f"the next start is not held back: {lines!r}"
    assert len(h.typed_panes()) == 1


@pytest.mark.parametrize("state", ["loop-folder", "no-loop-folder"])
def test_g13_a_resume_whose_loop_py_fails_removes_its_own_lock_and_leaves_the_folder_as_it_was(
        make, state):
    h = make(ran=state == "loop-folder", loop=False)
    before = h.names()
    h.loop_exit = 7
    code, lines, err = h.start("--resume")
    assert h.lock_at.get("loop") is not None, "the start holds start.lock when it runs loop.py"
    assert code == 0 and lines + err.splitlines() == [cannot_start(7)], (lines, err)
    assert h.names() == before, "no lock stays, and a folder the start made goes again"
    h.loop_exit = 0
    code, lines, err = h.start("--resume")
    assert (code, lines, err) == (0, [ON_LINE, started()], "")
