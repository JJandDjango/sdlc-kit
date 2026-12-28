"""Spec tests for unit lf4-resume-start of the launcher-finds-pane contract (SC5.1 to SC5.3).

`/resume-session` and `/sdlc loop on` start a new launcher for the session's pane, in a new
tab of the pane's space, unless a launcher runs, the loop was turned off by `/sdlc loop off`,
or the session is outside a herdr pane. Three pieces carry it, each pinned here:

  * herdr/herdr_start.py (new): `main(argv, run)`, the start. Tests give it a fake `run`
    that answers herdr and `git` and plays `loop.py on --no-start`; the pane id comes from
    `HERDR_PANE_ID`, the repo from the process's working folder. Nothing real runs.
  * workflows/tools/loop.py: `off` writes `off.json`, `on` removes it, and `on` runs the
    command `.sdlc/config.yaml` names as `loop: start:` after its own line. These tests run
    the real script in a real git repo, with a probe script as the start command; the real
    `wrap` (pick and self-wrap) runs in process behind a fake git and gh, never the real gh.
  * herdr/herdr_loop.py: the launcher writes `launcher.json` when it prints its watching
    line and removes it at each exit; the start reads it to find a live launcher.

The end-to-end tests run the real `loop.py` in a real git repo with a config whose start
command is a small wrapper script (written here): it calls the real `herdr_start.main` with a
fake `run` that sends `git` and `loop.py` to the real programs and answers herdr itself,
logging each herdr call. So `/sdlc loop on` and `/resume-session` are followed from the
config to the tab, with the real files `loop.py` writes and the start reads.
"""

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import time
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
OWN = "w9:p5"
NEWPANE = "ws-7:p8"  # the root pane of the new tab
NEWTAB = "ws-7:t4"
SPACE = "ws-7"  # the session pane's space; not a prefix of its id
CWD = r"E:\sdlc_development_kit"
T0 = 1000.0
NOW = dt.datetime(2026, 12, 10, 9, 30, 0)

ON_LINE = "session loop on; a launcher may now restart this repo's sessions"
OFF_LINE = "session loop off"
NOT_IN_PANE = "herdr-loop: not in a herdr pane; no launcher started"
OFF_BY_USER = (
    "herdr-loop: the loop was turned off by /sdlc loop off; no launcher started"
)
STARTED = f"herdr-loop: launcher started in tab {NEWTAB}, watching pane {SESSION}"
PROBE_STARTED = "herdr-loop: launcher started in tab w9:t4, watching pane w9:pW"


def started(tab=NEWTAB, pane=SESSION):
    return f"herdr-loop: launcher started in tab {tab}, watching pane {pane}"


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
            "cwd": CWD,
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
OTHER_PY_ARGV = [r"C:\Python313\python.exe", r"E:\elsewhere\other_tool.py", SESSION]


def assert_one_tab_and_launcher(herdr_calls, repo):
    """SC5.1 on the herdr calls, in order: the session's pane names the space, one tab opens in
    that space at the repo's folder without focus, the launcher runs there on the session's
    pane, and nothing is typed or focused."""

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
    assert command.startswith("python "), command
    assert command.endswith(f" {SESSION}"), "the launcher is named the session's pane"
    path = command[len("python ") : -len(f" {SESSION}")].strip().strip('"')
    assert norm(path) == norm(LAUNCHER_PY), (
        f"the launcher run is the kit's herdr_loop.py: {path}"
    )
    assert sub("pane", "send-text") + sub("pane", "send-keys") == [], (
        "nothing is typed into the session's pane"
    )
    positions = [a[1:3] for a in herdr_calls]
    assert (
        positions.index(["pane", "get"])
        < positions.index(["tab", "create"])
        < positions.index(["pane", "run"])
    )


# ----------------------------------------------------------------------------------------
# the start, through a fake `run`


class StartHarness:
    def __init__(
        self,
        tmp_path,
        monkeypatch,
        capsys,
        pane=SESSION,
        ran=True,
        loop=False,
        off=False,
        launcher=None,
        procs=None,
        bin_path=None,
    ):
        """`ran`: the loop folder exists; `loop`/`off`: loop.json / off.json present;
        `launcher`: the text of launcher.json (a dict is dumped as JSON), None for none;
        `procs`: what the launcher's pane runs in its foreground (list of argv lists), None
        when `herdr pane process-info` fails (the pane is closed)."""
        self.repo = tmp_path / "repo"
        self.repo.mkdir()
        self.git_dir = self.repo / ".git"
        self.git_dir.mkdir()
        self.folder = self.git_dir / "sdlc-loop"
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
        if bin_path is None:
            monkeypatch.delenv("HERDR_BIN_PATH", raising=False)
        else:
            monkeypatch.setenv("HERDR_BIN_PATH", bin_path)
        self.calls = []  # (kind, argv, cwd); kind is git, loop or herdr
        self.fail = {}  # "tab create" -> exit code of that herdr call
        self.tabs = []  # the space's tabs, as `herdr tab list` gives them
        self.panes = []  # the space's panes, as `herdr pane list` gives them
        self.violations = []

    def write(self, name, record):
        self.folder.mkdir(exist_ok=True)
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def exists(self, name):
        return (self.folder / name).exists()

    def add_tab(self, tab, *panes, label="sdlc-loop", cwd=None, **more):
        """Put an open tab in the space; `more` goes into each pane's entry."""
        self.tabs.append(
            {
                "tab_id": tab,
                "label": label,
                "workspace_id": SPACE,
                "pane_count": len(panes),
                "focused": False,
                "agent_status": "unknown",
            }
        )
        for pane in panes:
            self.panes.append(
                {
                    "pane_id": pane,
                    "tab_id": tab,
                    "workspace_id": SPACE,
                    "cwd": str(self.repo) if cwd is None else str(cwd),
                    "agent_status": "unknown",
                    **more,
                }
            )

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
        if sub in ("tab list", "pane list"):
            if argv[3:] != ["--workspace", SPACE]:
                self.violations.append(f"only the session's space is listed: {argv!r}")
            kind = argv[1] + "s"
            return (
                0,
                json.dumps(
                    {
                        "id": f"cli:{argv[1]}:list",
                        "result": {
                            kind: getattr(self, kind),
                            "type": f"{argv[1]}_list",
                        },
                    }
                ),
            )
        if sub == "tab create":
            self.add_tab(NEWTAB, NEWPANE)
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

    def main(self):
        code = load().main([], self.run)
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
        return StartHarness(tmp_path, monkeypatch, capsys, **kw)

    return build


def assert_started_one_launcher(h, code, out, err, loop_calls):
    """The whole of SC5.1 after the start: the loop on, one tab, no focus, the launcher run on
    the session's pane, the started line and nothing else."""
    assert code == 0
    assert out.splitlines() == [started()], f"the start shows one line, got {out!r}"
    assert err == ""
    assert h.violations == []
    assert h.exists("loop.json"), "the loop is on after the start"
    assert not h.exists("off.json")
    assert_one_tab_and_launcher(h.of("herdr"), h.repo)
    assert len(h.of("loop")) == loop_calls
    order = [
        k
        for k, argv, _ in h.calls
        if k != "git"
        and (
            k == "loop"
            or argv[1:3] in (["pane", "get"], ["tab", "create"], ["pane", "run"])
        )
    ]
    assert order == (["loop"] if loop_calls else []) + ["herdr", "herdr", "herdr"], (
        order
    )


def assert_nothing_started(h):
    assert h.opened() == [], "no tab and no launcher"
    assert h.herdr("pane", "get") == []
    assert h.of("loop") == [], "no loop.py run"
    assert h.typed() == []
    assert h.violations == []


# ----------------------------------------------------------------------------------------
# SC5.1: the start


@pytest.mark.parametrize("kind", ["none", "pick", "self-wrap", "waiting"])
def test_sc5_1_resume_session_after_an_automatic_off_writes_loop_json_and_opens_one_tab_without_focus(
    make, kind
):
    # A loop has run (the folder exists); loop.json is gone after a pick, a self-wrap or a
    # launcher stop; no off.json, so `/sdlc loop off` did not do it.
    h = make(ran=True, loop=False)
    if kind in ("pick", "self-wrap"):
        h.write(
            "sentinel.json",
            {
                "kind": kind,
                "position": "plan step 4, task none",
                "next": "(none)",
                "head": "0" * 40,
                "at": "2026-12-09T18:00:00",
            },
        )
    if kind == "waiting":
        h.write("waiting.json", {"issue": 5, "at": "x", "due": "y", "cron": "z"})
    assert not h.exists("loop.json")
    code, out, err = h.main()
    assert_started_one_launcher(h, code, out, err, loop_calls=1)
    assert h.of("loop")[0][-2:] == ["on", "--no-start"]


def test_sc5_1_the_loop_py_it_runs_is_the_kits_own_found_from_the_start_file(make):
    h = make(ran=True, loop=False)
    code, out, err = h.main()
    assert code == 0 and out.splitlines() == [started()]
    loop_runs = h.of("loop")
    assert len(loop_runs) == 1
    assert [a for a in loop_runs[0] if norm(a) == norm(LOOP_PY)], loop_runs


def test_sc5_1_sdlc_loop_on_leaves_loop_json_so_the_start_runs_no_loop_py_and_opens_one_tab(
    make,
):
    # `/sdlc loop on` wrote loop.json and removed off.json before the start command runs.
    h = make(ran=True, loop=True, off=False)
    code, out, err = h.main()
    assert_started_one_launcher(h, code, out, err, loop_calls=0)


@pytest.mark.parametrize(
    "launcher,procs",
    [
        ({"pane": LAUNCHER, "pid": 4242, "watching": SESSION}, [SHELL_ARGV]),
        ({"pane": LAUNCHER, "pid": 4242, "watching": SESSION}, [OTHER_PY_ARGV]),
        ({"pane": LAUNCHER, "pid": 4242, "watching": SESSION}, None),
        ({"pane": LAUNCHER, "pid": 4242, "watching": SESSION}, []),
        ("{ not json", [LAUNCHER_ARGV]),
        ({"pid": 4242}, [LAUNCHER_ARGV]),
    ],
    ids=[
        "shell-only",
        "another-python-script",
        "pane-closed",
        "no-foreground",
        "unreadable-launcher-json",
        "no-pane-key",
    ],
)
def test_sc5_1_a_launcher_json_that_names_no_live_launcher_reads_as_none(
    make, launcher, procs
):
    # launcher.json is left by a killed launcher or a closed pane: the pane's process wins.
    h = make(ran=True, loop=True, launcher=launcher, procs=procs)
    code, out, err = h.main()
    assert_started_one_launcher(h, code, out, err, loop_calls=0)


def test_sc5_1_the_launcher_command_names_the_session_pane_and_the_launcher_reads_it(
    make, tmp_path, monkeypatch, capsys
):
    # The command the start types in the new tab is a real launcher command: run through the
    # launcher, it prints the watching line naming the session's pane, not its own, before
    # its first sleep: within 10 seconds of its start.
    h = make(ran=True, loop=False)
    code, out, err = h.main()
    assert code == 0 and out.splitlines() == [started()]
    command = h.herdr("pane", "run")[0][4]
    pane = command.rsplit(" ", 1)[1]
    assert pane == SESSION
    import herdr_loop

    git_dir = tmp_path / "launcher_git"
    (git_dir / "sdlc-loop").mkdir(parents=True)
    (git_dir / "sdlc-loop" / "loop.json").write_text(
        '{"on": "2026-12-10T10:00:00"}', encoding="utf-8"
    )
    monkeypatch.setenv("HERDR_PANE_ID", NEWPANE)
    now = [T0]
    watching = f"herdr-loop: watching pane {SESSION} ({CWD})"
    printed = []  # the fake clock when the watching line was first seen
    out_seen = []

    def look():
        out_seen.append(capsys.readouterr().out)
        if not printed and watching in "".join(out_seen):
            printed.append(now[0])

    def run(argv, cwd=None):
        if argv[0] == "git":
            return (0, git_dir.as_posix() + "\n")
        if argv[1:3] == ["pane", "get"]:
            e = {
                "pane_id": argv[3],
                "cwd": CWD,
                "workspace_id": SPACE,
                "agent": "claude",
                "agent_status": "idle",
                "tab_id": f"{SPACE}:t1",
            }
            return (0, json.dumps({"result": {"pane": e, "type": "pane_info"}}))
        return (0, "")

    def sleep(seconds):
        look()  # what the launcher printed before this sleep, at this clock
        now[0] += seconds
        if now[0] > T0 + 20:
            (git_dir / "sdlc-loop" / "loop.json").unlink(missing_ok=True)

    capsys.readouterr()
    assert herdr_loop.main([pane], run, sleep, lambda: now[0]) == 0
    look()
    lines = [ln for ln in "".join(out_seen).splitlines() if ln.strip()]
    assert lines[0] == watching
    assert printed, "the launcher printed the watching line"
    assert printed[0] <= T0 + 10, (
        f"the watching line came {printed[0] - T0} seconds after the start; within 10 seconds"
    )


@pytest.mark.parametrize("fails", ["pane get", "tab create", "pane run"])
def test_sc5_1_a_failed_herdr_call_prints_one_line_and_exits_0(make, fails):
    h = make(ran=True, loop=True)
    h.fail[fails] = 1
    code, out, err = h.main()
    assert code == 0, "the start exits 0 on every path"
    lines = (out + err).splitlines()
    assert lines == [cannot_start(1)], lines
    if fails != "pane run":
        assert h.herdr("pane", "run") == [], "no launcher runs without a tab"
    assert len(h.herdr("tab", "create")) <= 1


def test_sc5_1_herdr_calls_use_the_binary_named_in_herdr_bin_path(make):
    h = make(ran=True, loop=True, bin_path="C:/tools/herdr-x.exe")
    code, out, err = h.main()
    assert code == 0 and out.splitlines() == [started()]
    calls = h.of("herdr")
    assert calls and all(a[0] == "C:/tools/herdr-x.exe" for a in calls), calls
    assert len(h.herdr("tab", "create")) == 1


# ----------------------------------------------------------------------------------------
# the start reuses its own sdlc-loop tab (the user's ruling, 2026-12-20: eight tabs stood
# open, one for each launcher that had ended; there is to be one). Which tab is the own tab
# is pinned in tests/test_loop_edges_start.py.

OLDTAB, OLDPANE = "ws-7:t2", "ws-7:p3"


def test_each_start_after_a_launcher_ended_uses_the_tab_of_the_first_start(make):
    # The reported bug: a launcher that ends leaves its tab, and each later start opened one more.
    h = make(ran=True, loop=True)
    for _ in range(3):
        code, out, err = h.main()
        assert code == 0 and out.splitlines() == [started()] and err == ""
        # the launcher removes the start lock at its watching line
        (h.folder / "start.lock").unlink(missing_ok=True)
    assert len(h.herdr("tab", "create")) == 1, "one tab over three starts"
    assert [r[3] for r in h.herdr("pane", "run")] == [NEWPANE] * 3


@pytest.mark.parametrize(
    "which",
    [
        "another-label",
        "another-folder",
        "a-worktree",
        "an-agent",
        "two-panes",
        "no-pane",
    ],
)
def test_a_tab_that_is_not_the_repos_idle_launcher_tab_is_left_alone(
    make, tmp_path, which
):
    # A launcher of another repo in the same space may be live in a tab of the same label, and
    # on Windows herdr never shows its python: the folder tells the two apart.
    h = make(ran=True, loop=True)
    if which == "another-label":
        h.add_tab(OLDTAB, OLDPANE, label="2")
    elif which == "another-folder":
        h.add_tab(OLDTAB, OLDPANE, cwd=tmp_path / "other")
    elif which == "a-worktree":
        h.add_tab(OLDTAB, OLDPANE, cwd=h.repo / ".claude" / "worktrees" / "x")
    elif which == "an-agent":
        h.add_tab(OLDTAB, OLDPANE, agent="claude")
    elif which == "two-panes":
        h.add_tab(OLDTAB, OLDPANE, f"{SPACE}:p4")
    else:
        h.add_tab(OLDTAB)
    code, out, err = h.main()
    assert_started_one_launcher(h, code, out, err, loop_calls=0)


@pytest.mark.parametrize("fails", ["tab list", "pane list"])
def test_a_failed_list_opens_a_new_tab(make, fails):
    h = make(ran=True, loop=True)
    h.add_tab(OLDTAB, OLDPANE)
    h.fail[fails] = 1
    code, out, err = h.main()
    assert_started_one_launcher(h, code, out, err, loop_calls=0)


# ----------------------------------------------------------------------------------------
# SC5.2: a launcher runs


@pytest.mark.parametrize("loop", [True, False], ids=["loop-on", "loop-file-absent"])
@pytest.mark.parametrize(
    "watching", [SESSION, "w9:p2"], ids=["its-own-restart", "another-pane"]
)
def test_sc5_2_a_live_launcher_means_no_tab_no_second_launcher_and_no_line(
    make, loop, watching
):
    # `/sdlc loop on`, `/resume-session`, and the `/resume-session` a launcher types after a
    # continue restart, all reach the start with a launcher alive for the repo.
    h = make(
        ran=True,
        loop=loop,
        launcher={"pane": LAUNCHER, "pid": 4242, "watching": watching},
        procs=[LAUNCHER_ARGV],
    )
    before = sorted(p.name for p in h.folder.iterdir())
    code, out, err = h.main()
    assert code == 0
    assert out == "" and err == "", (
        f"a live launcher shows no line, got {out!r} {err!r}"
    )
    assert_nothing_started(h)
    asked = h.herdr("pane", "process-info")
    assert [a[1:] for a in asked] == [["pane", "process-info", "--pane", LAUNCHER]], (
        "the launcher's pane is asked for its process"
    )
    assert sorted(p.name for p in h.folder.iterdir()) == before, (
        "the start wrote nothing"
    )


# ----------------------------------------------------------------------------------------
# SC5.3: loop off, no folder, outside herdr


def test_sc5_3_after_sdlc_loop_off_resume_session_starts_nothing_and_shows_the_off_line(
    make,
):
    h = make(ran=True, loop=False, off=True)
    code, out, err = h.main()
    assert code == 0
    assert out.splitlines() == [OFF_BY_USER] and err == ""
    assert not h.exists("loop.json"), "loop.json stays absent"
    assert h.exists("off.json"), "the mark stays"
    assert_nothing_started(h)


def test_sc5_3_the_off_mark_is_checked_before_a_live_launcher(make):
    h = make(
        ran=True,
        loop=False,
        off=True,
        launcher={"pane": LAUNCHER, "pid": 4242, "watching": SESSION},
        procs=[LAUNCHER_ARGV],
    )
    code, out, err = h.main()
    assert code == 0 and out.splitlines() == [OFF_BY_USER]
    assert_nothing_started(h)


@pytest.mark.parametrize("pane", [None, ""], ids=["unset", "empty"])
@pytest.mark.parametrize("state", ["ran", "off-mark", "no-folder"])
def test_sc5_3_outside_a_herdr_pane_no_tab_opens_and_the_start_says_so(
    make, pane, state
):
    h = make(pane=pane, ran=state != "no-folder", loop=False, off=state == "off-mark")
    code, out, err = h.main()
    assert code == 0
    assert out.splitlines() == [NOT_IN_PANE] and err == ""
    assert h.calls == [], (
        "the pane check comes before every herdr, git and loop.py call"
    )
    assert not h.exists("loop.json")


def test_sc5_3_in_a_repo_where_no_loop_has_run_the_start_turns_nothing_on(make):
    # Non-goal: no first start. No sdlc-loop folder: no line, no write, no tab.
    h = make(ran=False)
    code, out, err = h.main()
    assert code == 0
    assert out == "" and err == ""
    assert_nothing_started(h)
    assert not h.folder.exists(), "the start creates no loop folder"


# ----------------------------------------------------------------------------------------
# the real scripts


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


def loop_script(repo, *args, env=None):
    return run_script(repo, LOOP_PY, *args, env=env)


def write_config(repo, start):
    folder = repo / ".sdlc"
    folder.mkdir(exist_ok=True)
    text = (
        yaml.safe_dump({"loop": {"start": start}}) if start is not None else "kit: x\n"
    )
    (folder / "config.yaml").write_text(text, encoding="utf-8")


PROBE = """import json, os, sys
folder = os.path.join(".git", "sdlc-loop")
with open("probe.json", "w") as fh:
    fh.write(json.dumps({"cwd": os.getcwd(), "files": sorted(os.listdir(folder)),
                         "argv": sys.argv[1:]}))
if sys.argv[1:] == ["fail"]:
    print("oops")
    sys.exit(1)
print("herdr-loop: launcher started in tab w9:t4, watching pane w9:pW")
"""


def probe(repo):
    (repo / "probe.py").write_text(PROBE, encoding="utf-8")


def probed(repo):
    p = repo / "probe.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def folder_of(repo):
    return repo / ".git" / "sdlc-loop"


def mark(repo):
    return folder_of(repo) / "off.json"


def test_sc5_3_the_start_run_as_a_script_outside_herdr_says_so_and_exits_0(real_repo):
    rc, out, err = run_script(real_repo, START_PY)
    assert (rc, out, err) == (0, NOT_IN_PANE + "\n", "")
    assert not (real_repo / ".git" / "sdlc-loop").exists()


def test_sc5_3_sdlc_loop_on_outside_herdr_writes_loop_json_prints_its_line_then_says_no_launcher(
    real_repo,
):
    write_config(real_repo, f'python "{START_PY.as_posix()}"')
    rc, out, err = loop_script(real_repo, "on")
    assert rc == 0
    assert out.splitlines() == [ON_LINE, NOT_IN_PANE], out
    assert folder_of(real_repo).joinpath("loop.json").exists()


def test_sc5_1_sdlc_loop_on_runs_the_start_command_named_in_the_config_after_its_own_line(
    real_repo,
):
    probe(real_repo)
    folder = folder_of(real_repo)
    # no config, a blank start, an unreadable config: today's line alone, nothing run
    assert loop_script(real_repo, "on")[:2] == (0, ON_LINE + "\n")
    write_config(real_repo, "")
    assert loop_script(real_repo, "on")[:2] == (0, ON_LINE + "\n")
    (real_repo / ".sdlc" / "config.yaml").write_text(
        "loop: [unclosed\n", encoding="utf-8"
    )
    assert loop_script(real_repo, "on")[:2] == (0, ON_LINE + "\n")
    assert probed(real_repo) is None, "no start command named: nothing runs"
    # the start command named: it runs after loop.py's own line, at the repo root, once loop.json
    # is written, and its lines follow
    write_config(real_repo, "python probe.py")
    rc, out, err = loop_script(real_repo, "on")
    assert rc == 0
    assert out.splitlines() == [ON_LINE, PROBE_STARTED], out
    seen = probed(real_repo)
    assert seen is not None, "the start command ran"
    assert norm(seen["cwd"]) == norm(real_repo), "it runs at the repo root"
    assert "loop.json" in seen["files"], "loop.json is written before the start runs"
    assert (folder / "loop.json").exists()


def test_sc5_1_on_after_sdlc_loop_off_removes_the_mark_before_the_start_runs(real_repo):
    probe(real_repo)
    write_config(real_repo, "python probe.py")
    assert loop_script(real_repo, "on")[0] == 0
    (real_repo / "probe.json").unlink(missing_ok=True)
    assert loop_script(real_repo, "off")[:2] == (0, OFF_LINE + "\n")
    rc, out, err = loop_script(real_repo, "on")
    assert rc == 0 and out.splitlines() == [ON_LINE, PROBE_STARTED]
    seen = probed(real_repo)
    assert seen is not None
    assert "off.json" not in seen["files"], (
        "the start reads no off mark after /sdlc loop on"
    )
    assert "loop.json" in seen["files"]


def test_sc5_1_on_with_no_start_flag_runs_no_start_command(real_repo):
    probe(real_repo)
    write_config(real_repo, "python probe.py")
    rc, out, err = loop_script(real_repo, "on", "--no-start")
    assert (rc, out) == (0, ON_LINE + "\n")
    assert folder_of(real_repo).joinpath("loop.json").exists()
    assert probed(real_repo) is None, "--no-start keeps the start from running"
    rc, out, err = loop_script(real_repo, "on")
    assert out.splitlines() == [ON_LINE, PROBE_STARTED]
    assert probed(real_repo) is not None


def test_sc5_1_a_start_command_that_ends_nonzero_prints_one_failed_line_and_on_exits_0(
    real_repo,
):
    probe(real_repo)
    write_config(real_repo, "python probe.py fail")
    rc, out, err = loop_script(real_repo, "on")
    assert rc == 0, "loop.py on exits 0 either way"
    lines = out.splitlines()
    assert lines[0] == ON_LINE
    assert lines[-1] == "loop start failed, exit 1: python probe.py fail", lines
    assert folder_of(real_repo).joinpath("loop.json").exists()


SPAWNER = """import subprocess, sys
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
with open("sleeper.pid", "w") as fh:
    fh.write(str(child.pid))
child.wait()
"""


def ended_within(pid, seconds):
    """True when process `pid` ends within `seconds`; else end it (the test's leftover)."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        k32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        k32.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = k32.OpenProcess(
            0x00100000 | 0x0001, False, pid
        )  # SYNCHRONIZE, TERMINATE
        if not handle:
            return True
        try:
            if k32.WaitForSingleObject(handle, int(seconds * 1000)) == 0:
                return True
            k32.TerminateProcess(handle, 1)
            return False
        finally:
            k32.CloseHandle(handle)
    deadline = time.monotonic() + seconds
    while True:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        if time.monotonic() >= deadline:
            os.kill(pid, 9)
            return False
        time.sleep(0.1)


def test_sc5_1_a_start_command_past_the_limit_is_ended_with_every_process_under_it(
    real_repo, monkeypatch, capsys
):
    # The 30 s bound, cut to 3 s. The start command's shell runs a script that starts a child
    # sleeping 30 s, which holds the output pipe. A timeout ends the whole tree, not the shell
    # alone: `on` returns soon after the bound, prints the timed-out line, and no child stays.
    (real_repo / "spawner.py").write_text(SPAWNER, encoding="utf-8")
    write_config(real_repo, "python spawner.py")
    loop = RealLoop(real_repo, real_repo / ".git", monkeypatch, capsys)
    monkeypatch.setattr(loop.module, "START_LIMIT", 3)
    begun = time.monotonic()
    rc, out, err = loop.main("on")
    took = time.monotonic() - begun
    pid_file = real_repo / "sleeper.pid"
    assert pid_file.exists(), "the start command's child started"
    ended = ended_within(int(pid_file.read_text(encoding="utf-8")), 5)
    assert rc == 0, "loop.py on exits 0 either way"
    assert out.splitlines() == [
        ON_LINE,
        "loop start failed, timed out: python spawner.py",
    ], out
    assert folder_of(real_repo).joinpath("loop.json").exists()
    assert took < 15, f"on returned {took:.1f} s after it began: the child held it"
    assert ended, "the timeout ends the child under the shell, not the shell alone"


def test_sc5_1_this_repos_config_names_the_start_command_of_sdlc_loop_on():
    config = yaml.safe_load(
        (ROOT / ".sdlc" / "config.yaml").read_text(encoding="utf-8")
    )
    assert (config.get("loop") or {}).get("start") == "python herdr/herdr_start.py"
    assert config["tree"]["notify"] == "python herdr/herdr_seat.py", (
        "the tree's opt-in stays"
    )


# ----------------------------------------------------------------------------------------
# the off mark, `loop.py off` and `on`


def test_sc5_3_off_writes_the_mark_and_keeps_its_line_and_removes_loop_json(real_repo):
    assert loop_script(real_repo, "on")[0] == 0
    assert not mark(real_repo).exists(), "on leaves no mark"
    rc, out, err = loop_script(real_repo, "off")
    assert (rc, out, err) == (0, OFF_LINE + "\n", "")
    assert mark(real_repo).exists(), "off writes off.json in the loop folder"
    record = json.loads(mark(real_repo).read_text(encoding="utf-8"))
    assert (
        isinstance(record, dict)
        and isinstance(record.get("off"), str)
        and record["off"]
    )
    assert not folder_of(real_repo).joinpath("loop.json").exists()


def test_sc5_3_on_removes_the_mark(real_repo):
    loop_script(real_repo, "on")
    loop_script(real_repo, "off")
    assert mark(real_repo).exists()
    rc, out, err = loop_script(real_repo, "on")
    assert (rc, out) == (0, ON_LINE + "\n")
    assert not mark(real_repo).exists(), "on removes off.json"
    assert folder_of(real_repo).joinpath("loop.json").exists()


def test_sc5_3_off_when_already_off_keeps_the_mark_and_exits_0(real_repo):
    loop_script(real_repo, "on")
    loop_script(real_repo, "off")
    rc, out, err = loop_script(real_repo, "off")
    assert (rc, out, err) == (0, OFF_LINE + "\n", "")
    assert mark(real_repo).exists()


# ----------------------------------------------------------------------------------------
# the real wrap commands (a pick and a self-wrap) leave no off mark


class RealLoop:
    """The real workflows/tools/loop.py, driven in process: git and gh answer through the
    module's `run` seam (the real gh would file a real issue), and its clock is set."""

    BRANCH = "feat/launcher-finds-pane-lf4"
    HEAD = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"

    def __init__(self, repo, git_dir, monkeypatch, capsys):
        self.repo, self.git_dir, self.capsys = repo, git_dir, capsys
        self.folder = git_dir / "sdlc-loop"
        (repo / "docs").mkdir(exist_ok=True)
        (repo / "docs" / "backlog.md").write_text(
            "## Next\n\n(none)\n", encoding="utf-8"
        )
        monkeypatch.chdir(repo)
        self.calls = []
        self.open_issues = []
        assert LOOP_PY.is_file(), "workflows/tools/loop.py is missing"
        spec = importlib.util.spec_from_file_location(
            "sdlc_loop_under_test_lf4", LOOP_PY
        )
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        monkeypatch.setattr(self.module, "run", self.fake_run)
        monkeypatch.setattr(self.module, "now", lambda: NOW)

    def fake_run(self, argv):
        assert isinstance(argv, list) and all(isinstance(a, str) for a in argv), argv
        self.calls.append(list(argv))

        def done(rc=0, out="", err=""):
            return subprocess.CompletedProcess(argv, rc, out, err)

        rest = argv[1:]
        if argv[0] == "git":
            if rest == ["rev-parse", "--absolute-git-dir"]:
                return done(0, self.git_dir.as_posix() + "\n")
            if rest == ["rev-parse", "--show-toplevel"]:
                return done(0, self.repo.as_posix() + "\n")
            if rest == ["rev-parse", "HEAD"]:
                return done(0, self.HEAD + "\n")
            if rest == ["branch", "--show-current"]:
                return done(0, self.BRANCH + "\n")
            if len(rest) == 3 and rest[:2] == ["ls-remote", "origin"]:
                ref = f"refs/heads/{self.BRANCH}"
                return done(0, f"{self.HEAD}\t{ref}\n" if rest[2] == ref else "")
            return done(128, "", "fake git: not answered\n")
        if argv[0] == "gh":
            if rest[:2] == ["label", "list"]:
                return done(0, json.dumps([{"name": "needs-ruling"}]))
            if rest[:2] == ["issue", "list"]:
                return done(0, json.dumps(self.open_issues))
            if rest[:2] == ["issue", "create"]:
                title = (
                    argv[argv.index("--title") + 1] if "--title" in argv else "issue"
                )
                self.open_issues.append({"number": 172, "title": title})
                return done(0, "https://github.com/JJandDjango/sdlc-kit/issues/172\n")
            if rest[:2] == ["issue", "close"]:
                return done(0)
        return done(127, "", "fake: not answered\n")

    def main(self, *args):
        self.capsys.readouterr()
        rc = self.module.main(list(args))
        out, err = self.capsys.readouterr()
        return rc, out, err

    def exists(self, name):
        return (self.folder / name).exists()

    def on_then_wrap(self, kind):
        """`/sdlc loop on`, then the wrap that ends the loop; assert what each leaves."""
        assert self.main("on") == (0, ON_LINE + "\n", "")
        assert self.exists("loop.json") and not self.exists("off.json")
        if kind == "pick":
            rc, out, err = self.main(
                "wrap", "--plan-step", "6", "--task", "none", "--next", "(none)"
            )
        else:
            rc, out, err = self.main(
                "wrap",
                "--plan-step",
                "5",
                "--task",
                "none",
                "--next",
                "Next 43: lf4-resume-start",
                "--self",
            )
        assert (rc, out, err) == (0, f"sentinel written: {kind}\n", "")
        sentinel = json.loads(
            (self.folder / "sentinel.json").read_text(encoding="utf-8")
        )
        assert sentinel["kind"] == kind
        assert not self.exists("loop.json"), f"a {kind} wrap ends the loop"
        assert not self.exists("off.json"), f"a {kind} wrap writes no off mark"
        assert not [
            c for c in self.calls if c[0] == "gh" and c[1:3] == ["issue", "close"]
        ]


@pytest.mark.parametrize("kind", ["pick", "self-wrap"])
def test_sc5_1_a_real_pick_or_self_wrap_wrap_ends_the_loop_with_loop_json_gone_and_no_off_mark(
    tmp_path, monkeypatch, capsys, kind
):
    repo = tmp_path / "wrapped"
    git_dir = repo / ".git"
    git_dir.mkdir(parents=True)
    wraps = RealLoop(repo, git_dir, monkeypatch, capsys)
    wraps.on_then_wrap(kind)
    # only `/sdlc loop off` leaves the mark, so the wrap's loop and `/sdlc loop off`'s differ
    assert wraps.main("on")[0] == 0
    assert wraps.main("off") == (0, OFF_LINE + "\n", "")
    assert wraps.exists("off.json") and not wraps.exists("loop.json")
    assert wraps.main("on")[0] == 0
    assert not wraps.exists("off.json") and wraps.exists("loop.json")


@pytest.mark.parametrize("kind", ["pick", "self-wrap"])
def test_sc5_1_resume_session_after_a_real_pick_or_self_wrap_writes_loop_json_and_opens_one_tab(
    make, monkeypatch, capsys, kind
):
    # The loop is off by the real wrap, which leaves no off mark: `/resume-session` is the
    # restart, not the off line.
    h = make(ran=True, loop=False)
    RealLoop(h.repo, h.git_dir, monkeypatch, capsys).on_then_wrap(kind)
    assert not h.exists("loop.json") and not h.exists("off.json")
    code, out, err = h.main()
    assert out.splitlines() != [OFF_BY_USER], "a wrap is not `/sdlc loop off`"
    assert_started_one_launcher(h, code, out, err, loop_calls=1)


# ----------------------------------------------------------------------------------------
# `/sdlc loop on` and `/resume-session` end to end: the real loop.py and the real files,
# the start through a wrapper that fakes only herdr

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


sys.exit(herdr_start.main([], run))
"""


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
                "HERDR_PANE_ID": pane,
                "KIT_HERDR": str(ROOT / "herdr"),
                "FAKE_HERDR": str(self.base),
                "FAKE_SPACE": SPACE,
                "FAKE_NEWPANE": NEWPANE,
                "FAKE_NEWTAB": NEWTAB,
            }
        )
        return env

    def calls(self):
        log = self.base / "calls.jsonl"
        if not log.exists():
            return []
        return [
            json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines() if ln
        ]


@pytest.mark.parametrize("state", ["no-loop-has-run", "after-sdlc-loop-off"])
def test_sc5_1_sdlc_loop_on_in_a_herdr_pane_writes_loop_json_and_starts_one_launcher_in_one_tab(
    real_repo, tmp_path, state
):
    fake = FakeHerdr(tmp_path)
    if state == "after-sdlc-loop-off":
        assert loop_script(real_repo, "on")[0] == 0
        assert loop_script(real_repo, "off")[0] == 0
        assert (
            mark(real_repo).exists()
            and not folder_of(real_repo).joinpath("loop.json").exists()
        )
    else:
        assert not folder_of(real_repo).exists()
    write_config(real_repo, fake.command)
    rc, out, err = loop_script(real_repo, "on", env=fake.env())
    assert rc == 0, err
    assert out.splitlines() == [ON_LINE, started()], out
    assert folder_of(real_repo).joinpath("loop.json").exists(), "the loop is on"
    assert not mark(real_repo).exists()
    assert_one_tab_and_launcher(fake.calls(), real_repo)


def test_sc5_2_sdlc_loop_on_with_a_launcher_running_opens_no_tab_and_starts_no_other(
    real_repo, tmp_path
):
    fake = FakeHerdr(tmp_path, procs=[LAUNCHER_ARGV])
    assert loop_script(real_repo, "on")[0] == 0
    folder_of(real_repo).joinpath("launcher.json").write_text(
        json.dumps({"pane": LAUNCHER, "pid": 4242, "watching": SESSION}),
        encoding="utf-8",
    )
    write_config(real_repo, fake.command)
    rc, out, err = loop_script(real_repo, "on", env=fake.env())
    assert rc == 0, err
    assert out.splitlines() == [ON_LINE], out
    calls = fake.calls()
    assert [c[1:3] for c in calls] == [["pane", "process-info"]], (
        "only the launcher's pane is asked; no tab, no launcher"
    )
    assert folder_of(real_repo).joinpath("loop.json").exists()


# ----------------------------------------------------------------------------------------
# SC5.2 on Windows: a launcher reads as alive by its pid
# herdr 0.9.5's `pane process-info` lists only the launcher pane's shell on Windows, never the
# launcher's python (lf4's live receipt, session 212). The user's ruling (session 213,
# 2026-12-14): a launcher is alive when launcher.json's `pid` is a running python process;
# the pane's foreground stays a second way to read it alive.


def spawn(argv):
    return subprocess.Popen(
        argv,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=NO_WINDOW,
    )


def other_program_argv():
    """A running program that is not python, for a pid a killed launcher left and another
    program took."""
    return ["ping", "-n", "60", "127.0.0.1"] if os.name == "nt" else ["sleep", "60"]


@pytest.mark.parametrize("route", ["resume-session", "sdlc-loop-on"])
def test_sc5_2_a_launcher_whose_pid_runs_python_is_alive_while_its_pane_shows_only_the_shell(
    real_repo, tmp_path, route
):
    fake = FakeHerdr(tmp_path, procs=[SHELL_ARGV])
    assert loop_script(real_repo, "on")[0] == 0
    live = spawn([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        folder_of(real_repo).joinpath("launcher.json").write_text(
            json.dumps({"pane": LAUNCHER, "pid": live.pid, "watching": SESSION}),
            encoding="utf-8",
        )
        write_config(real_repo, fake.command)
        if route == "resume-session":
            rc, out, err = run_script(real_repo, fake.starter, env=fake.env())
            shown = []
        else:
            rc, out, err = loop_script(real_repo, "on", env=fake.env())
            shown = [ON_LINE]
        assert live.poll() is None, "the launcher's process ran through the start"
    finally:
        live.kill()
        live.wait()
    assert rc == 0, err
    assert out.splitlines() == shown, out
    opened = [
        c
        for c in fake.calls()
        if c[1:3] in (["pane", "get"], ["tab", "create"], ["pane", "run"])
    ]
    assert opened == [], "no tab and no second launcher"


@pytest.mark.parametrize("which", ["ended-python", "other-program"])
def test_sc5_2_a_launcher_json_pid_that_runs_no_python_reads_as_none(
    real_repo, tmp_path, which
):
    # A launcher killed hard leaves launcher.json: its pid has ended, or another program
    # took it.
    fake = FakeHerdr(tmp_path, procs=[SHELL_ARGV])
    assert loop_script(real_repo, "on")[0] == 0
    proc = spawn(
        [sys.executable, "-c", "pass"]
        if which == "ended-python"
        else other_program_argv()
    )
    if which == "ended-python":
        proc.wait()
    try:
        folder_of(real_repo).joinpath("launcher.json").write_text(
            json.dumps({"pane": LAUNCHER, "pid": proc.pid, "watching": SESSION}),
            encoding="utf-8",
        )
        write_config(real_repo, fake.command)
        rc, out, err = run_script(real_repo, fake.starter, env=fake.env())
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
    assert rc == 0, err
    assert out.splitlines() == [started()], out
    assert_one_tab_and_launcher(fake.calls(), real_repo)


@pytest.mark.parametrize("state", ["after-a-launcher-stop", "after-a-self-wrap"])
def test_sc5_1_resume_session_in_a_herdr_pane_writes_loop_json_through_the_real_loop_py_and_opens_one_tab(
    real_repo, tmp_path, state
):
    # The real `loop.py on --no-start` writes loop.json; with the start named in the config
    # too, a start that did not pass --no-start would start itself again and open two tabs.
    fake = FakeHerdr(tmp_path)
    assert loop_script(real_repo, "on")[0] == 0
    folder_of(real_repo).joinpath("loop.json").unlink()
    if state == "after-a-self-wrap":
        folder_of(real_repo).joinpath("sentinel.json").write_text(
            json.dumps(
                {
                    "kind": "self-wrap",
                    "position": "plan step 4, task none",
                    "next": "(none)",
                    "head": "0" * 40,
                    "at": "2026-12-09T18:00:00",
                }
            ),
            encoding="utf-8",
        )
    write_config(real_repo, fake.command)
    assert not mark(real_repo).exists()
    rc, out, err = run_script(real_repo, fake.starter, env=fake.env())
    assert rc == 0, err
    assert out.splitlines() == [started()], out
    assert folder_of(real_repo).joinpath("loop.json").exists(), "the loop is on"
    assert not mark(real_repo).exists()
    assert_one_tab_and_launcher(fake.calls(), real_repo)


def test_sc5_3_resume_session_after_a_real_sdlc_loop_off_starts_none_and_shows_the_off_line(
    real_repo, tmp_path
):
    fake = FakeHerdr(tmp_path)
    assert loop_script(real_repo, "on")[0] == 0
    assert loop_script(real_repo, "off")[0] == 0
    write_config(real_repo, fake.command)
    rc, out, err = run_script(real_repo, fake.starter, env=fake.env())
    assert rc == 0, err
    assert out.splitlines() == [OFF_BY_USER], out
    assert not folder_of(real_repo).joinpath("loop.json").exists(), (
        "loop.json stays absent"
    )
    assert fake.calls() == [], "no herdr call: no tab, no launcher"


# ----------------------------------------------------------------------------------------
# the launcher's launcher.json

PANE = "w3:p7"
LAUNCH_OWN = "w9:p1"
HOME_FILES = ("HOME", "USERPROFILE")


def load_launcher():
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


class Launch:
    """The launcher with fakes: Claude is in PANE (until `leaves` seconds after T0), the pane
    list fails once it left, so the loop stops at 5 minutes with exit 1."""

    def __init__(self, tmp_path, monkeypatch, capsys, leaves=None):
        self.git_dir = tmp_path / "gitdir"
        self.git_dir.mkdir()
        self.folder = self.git_dir / "sdlc-loop"
        self.folder.mkdir()
        (self.folder / "loop.json").write_text(
            '{"on": "2026-11-22T17:44:02"}', encoding="utf-8"
        )
        self.home = tmp_path / "home"
        (self.home / ".claude" / "projects").mkdir(parents=True)
        for name in HOME_FILES:
            monkeypatch.setenv(name, str(self.home))
        monkeypatch.delenv("HOMEDRIVE", raising=False)
        monkeypatch.delenv("HOMEPATH", raising=False)
        monkeypatch.setenv("HERDR_PANE_ID", LAUNCH_OWN)
        monkeypatch.chdir(tmp_path)
        self.capsys = capsys
        self.leaves = leaves
        self.now = T0
        self.sleeps = 0
        self.seen = []
        self.schedule = []

    def at(self, seconds, fn):
        self.schedule.append((T0 + seconds, fn))

    def run(self, argv, cwd=None):
        if argv[0] == "git":
            return (0, self.git_dir.as_posix() + "\n")
        if argv[0] == "gh":
            if argv[1:3] == ["issue", "create"]:
                return (
                    0,
                    "https://github.com/JJandDjango/sdlc_development_kit/issues/233\n",
                )
            return (0, "[]")
        sub = argv[1:3]
        gone = self.leaves is not None and self.now >= T0 + self.leaves
        if sub == ["pane", "get"]:
            e = {
                "pane_id": argv[3],
                "cwd": CWD,
                "workspace_id": SPACE,
                "tab_id": f"{SPACE}:t1",
                "agent_status": "idle",
            }
            if not gone:
                e["agent"] = "claude"
            return (0, json.dumps({"result": {"pane": e, "type": "pane_info"}}))
        if sub == ["pane", "process-info"]:
            name = "pwsh.exe" if gone else "claude.exe"
            return (0, process_info_json(argv[-1], [[f"C:\\bin\\{name}"]]))
        if sub == ["pane", "list"]:
            return (
                (1, "")
                if gone
                else (0, json.dumps({"result": {"panes": [], "type": "x"}}))
            )
        return (0, "")

    def sleep(self, seconds):
        self.sleeps += 1
        if self.now > T0 + 9000 or self.sleeps > 20000:
            raise AssertionError("the launcher never ended")
        info = self.folder / "launcher.json"
        if info.exists():
            self.seen.append(info.read_text(encoding="utf-8"))
        self.now += seconds
        due = [s for s in self.schedule if s[0] <= self.now]
        self.schedule = [s for s in self.schedule if s[0] > self.now]
        for _, fn in sorted(due, key=lambda s: s[0]):
            fn()

    def clock(self):
        return self.now

    def main(self, argv):
        code = load_launcher().main(argv, self.run, self.sleep, self.clock)
        out = self.capsys.readouterr().out
        return code, [ln for ln in out.splitlines() if ln.strip()]


def test_sc5_2_the_launcher_writes_launcher_json_while_it_watches_and_removes_it_at_exit_0(
    tmp_path, monkeypatch, capsys
):
    h = Launch(tmp_path, monkeypatch, capsys)
    assert not (h.folder / "off.json").exists()
    h.at(200, lambda: (h.folder / "loop.json").unlink())
    code, lines = h.main([PANE])
    assert code == 0
    assert lines[0] == f"herdr-loop: watching pane {PANE} ({CWD})"
    assert h.seen, "launcher.json shows while the launcher watches"
    assert json.loads(h.seen[0]) == {
        "pane": LAUNCH_OWN,
        "pid": os.getpid(),
        "watching": PANE,
    }
    assert not (h.folder / "launcher.json").exists(), (
        "the launcher removes it at its exit"
    )
    assert not (h.folder / "loop.json").exists()
    assert not (h.folder / "off.json").exists(), (
        "the launcher's exit 0 leaves no off mark: `/resume-session` then restarts, not the off line"
    )


def test_sc5_2_the_launcher_removes_launcher_json_at_a_stop_with_exit_1_and_writes_no_off_mark(
    tmp_path, monkeypatch, capsys
):
    h = Launch(tmp_path, monkeypatch, capsys, leaves=30)
    code, lines = h.main([PANE])
    assert code == 1, "no Claude pane 5 minutes after Claude left: the stop of today"
    assert h.seen, "launcher.json showed while the launcher watched"
    assert json.loads(h.seen[0]) == {
        "pane": LAUNCH_OWN,
        "pid": os.getpid(),
        "watching": PANE,
    }
    assert not (h.folder / "launcher.json").exists()
    assert not (h.folder / "loop.json").exists(), "the stop removes loop.json as today"
    assert not (h.folder / "off.json").exists(), (
        "a stop of the launcher leaves no off mark"
    )
