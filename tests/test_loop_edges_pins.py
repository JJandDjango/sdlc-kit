"""Pins for unit le3-pins of the loop-edges contract: what the launcher, its start and the
loop's stop do today, on the paths the contract does not change.

Each test but the last three passes on the code before this unit, so its proof is a mutation
run (`prove.py --mutations`), not a red one. The last three (SC3.3 and the release) pin this
unit's own edits.

SC1.2 and SC1.3: a sidebar report past its limit is named once and sent again at the next
poll; one that ends in time gives its own exit code and output (a real child process).
SC2.3: a `continue` sentinel that moves lands in `sentinel.seen.json` and the session restarts.
SC5.1 to SC5.3: a failed `gh` or `git` call reads by its exit code, whatever it printed, is
made once, and ends in the line printed today. No test calls the real `gh`, `git` or herdr.
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
from collections import namedtuple
from datetime import datetime, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
LOOP_PY = ROOT / "workflows" / "tools" / "loop.py"
LAUNCHER_CONTRACT = ROOT / "specs" / "launcher-finds-pane" / "contract.yaml"

PANE = "w9:p1"
SPACE = "w9"
CWD = r"E:\sdlc_development_kit"
SESSION = "4e40fb9b-9c8d-4106-b4f4-bc32d7a71559"
T0 = 1000.0
WAIT = 55
POSITION = "plan step 4, task none"
SOURCE = "sdlc-loop"
OFF = "herdr-loop: the session loop is off"
LATE = "herdr-loop: sidebar not updated (herdr exit 124)"
NO_LABEL = (
    "session-loop: the needs-ruling label is missing; run: gh label create needs-ruling"
)
NOT_FILED = "session-loop: could not file the needs-ruling issue"
LABELS = json.dumps([{"name": "needs-ruling"}])
ISSUE_URL = "https://github.com/JJandDjango/sdlc-kit/issues/190\n"

Call = namedtuple("Call", "time argv")


def launcher():
    import herdr_loop

    return herdr_loop


# The launcher under a fake herdr and a fake clock.


class Watch:
    """One run of the launcher. `late(call)` says which sidebar reports ran past their limit;
    `at(seconds, fn)` runs fn when the fake clock passes T0+seconds, inside a sleep."""

    def __init__(self, tmp_path, monkeypatch, capsys, late=lambda call: False):
        self.git_dir = tmp_path / "gitdir"
        self.folder = self.git_dir / "sdlc-loop"
        self.folder.mkdir(parents=True)
        (tmp_path / "home").mkdir()
        for name in ("HOME", "USERPROFILE"):
            monkeypatch.setenv(name, str(tmp_path / "home"))
        monkeypatch.setenv("HERDR_PANE_ID", "w9:p5")
        monkeypatch.delenv("HERDR_BIN_PATH", raising=False)
        self.capsys = capsys
        self.late = late
        self.now = T0
        self.calls = []
        self.schedule = []
        self.write("loop.json", {"on": "2026-12-20T17:44:02"})

    def write(self, name, record):
        (self.folder / name).write_text(json.dumps(record), encoding="utf-8")

    def at(self, seconds, fn):
        self.schedule.append((T0 + seconds, fn))

    def run(self, argv, cwd=None):
        call = Call(self.now, list(argv))
        self.calls.append(call)
        if argv[0] == "git":
            return 0, f"{self.git_dir}\n"
        if "report-metadata" in argv:
            return (124, "") if self.late(call) else (0, "")
        if argv[1:3] == ["pane", "get"]:
            pane = {
                "pane_id": PANE,
                "cwd": CWD,
                "tab_id": "w9:t1",
                "workspace_id": SPACE,
                "agent": "claude",
                "agent_status": "idle",
                "agent_session": {"agent": "claude", "kind": "id", "value": SESSION},
            }
            return 0, json.dumps({"result": {"pane": pane, "type": "pane_info"}})
        if argv[1:3] == ["pane", "process-info"]:
            info = {"foreground_processes": [{"name": "claude.exe", "pid": 23648}]}
            return 0, json.dumps({"result": {"process_info": info}})
        return 0, ""

    def sleep(self, seconds):
        self.now += seconds
        assert self.now < T0 + 600, (
            "the launcher did not end after loop.json was removed"
        )
        due = [fn for moment, fn in self.schedule if moment <= self.now]
        self.schedule = [item for item in self.schedule if item[0] > self.now]
        for fn in due:
            fn()

    def until_off(self, seconds):
        """Run the launcher, turn the loop off at `seconds`; return (exit code, lines)."""
        self.at(seconds, (self.folder / "loop.json").unlink)
        self.capsys.readouterr()
        code = launcher().main([PANE], self.run, self.sleep, lambda: self.now)
        return code, self.capsys.readouterr().out.splitlines()

    def typed(self):
        return [
            c.argv[2:]
            for c in self.calls
            if c.argv[1:3]
            in (["pane", "send-text"], ["pane", "send-keys"], ["pane", "run"])
        ]


# SC1.2: a report past its limit. The report is the one a stop's `waiting.json` causes, in
# the middle of a run: the launcher's first report has no 2 seconds before its first poll.

WAITING = f"sdlc_status=waiting {WAIT}m left"


def stop_waits(h):
    """A stop files `waiting.json` 10 seconds into the run, WAIT minutes before its `due`."""
    # with an offset: Windows gives a naive time this close to 1970 no timestamp
    due = datetime.fromtimestamp(T0 + 10 + WAIT * 60 + 30, timezone.utc).isoformat()
    h.at(10, lambda: h.write("waiting.json", {"issue": 190, "due": due}))


def test_sc1_2_a_report_past_its_limit_is_named_once_and_its_tokens_go_again_2_seconds_later(
    tmp_path, monkeypatch, capsys
):
    h = Watch(tmp_path, monkeypatch, capsys, late=lambda call: call.time == T0 + 10)
    stop_waits(h)
    code, lines = h.until_off(24)
    assert code == 0
    assert lines.count(LATE) == 1, lines
    sent = [c for c in h.calls if WAITING in c.argv]
    assert [c.time - T0 for c in sent] == [10, 12], (
        "the late report goes again 2 seconds later, and once it succeeds no more"
    )
    assert (
        sent[0].argv
        == sent[1].argv
        == [
            "herdr",
            "pane",
            "report-metadata",
            PANE,
            "--source",
            SOURCE,
            "--token",
            WAITING,
        ]
    )


def test_sc1_2_reports_that_stay_past_their_limit_print_one_line_and_go_again_at_each_poll(
    tmp_path, monkeypatch, capsys
):
    h = Watch(
        tmp_path, monkeypatch, capsys, late=lambda call: T0 + 10 <= call.time < T0 + 16
    )
    stop_waits(h)
    code, lines = h.until_off(24)
    assert code == 0
    assert lines.count(LATE) == 1, lines
    assert [c.time - T0 for c in h.calls if WAITING in c.argv] == [10, 12, 14, 16]


# SC1.3: a report that ends in time, through a real child process.


@pytest.mark.parametrize(
    "code, text", [(0, "ok\n"), (0, ""), (3, "no such pane \u2014 w9:p1\n")]
)
def test_sc1_3_a_report_that_ends_within_5_seconds_returns_its_own_exit_code_and_output(
    code, text
):
    script = (
        f"import sys; sys.stdout.buffer.write({text.encode('utf-8')!r}); "
        f"sys.exit({code})"
    )
    argv = [
        sys.executable,
        "-c",
        script,
        "pane",
        "report-metadata",
        PANE,
        "--source",
        SOURCE,
        "--token",
        f"sdlc_position={POSITION}",
    ]
    assert launcher().run_command(argv) == (code, text)


# SC2.3: a continue sentinel that moves.


def test_sc2_3_a_continue_sentinel_that_moves_lands_in_seen_and_the_session_restarts(
    tmp_path, monkeypatch, capsys
):
    record = {
        "kind": "continue",
        "position": POSITION,
        "next": "Next 49: loop-edges",
        "head": "0123456789abcdef0123456789abcdef01234567",
        "at": "2026-12-20T18:00:00",
    }
    h = Watch(tmp_path, monkeypatch, capsys)
    h.at(10, lambda: h.write("sentinel.json", record))
    code, lines = h.until_off(40)
    assert code == 0
    seen = h.folder / "sentinel.seen.json"
    assert seen.is_file(), "the sentinel did not land in sentinel.seen.json"
    assert json.loads(seen.read_text(encoding="utf-8")) == record
    assert not (h.folder / "sentinel.json").exists()
    assert h.typed() == [
        ["send-text", PANE, "/clear"],
        ["send-keys", PANE, "Enter"],
        ["send-text", PANE, "/sdlc:resume-session"],
        ["send-keys", PANE, "Enter"],
    ]
    assert lines == [
        f"herdr-loop: watching pane {PANE} ({CWD})",
        f"herdr-loop: restarted pane {PANE} at {POSITION}",
        OFF,
    ]


# SC5.1 and SC5.2: a failed gh call in the loop's stop.


class Stop:
    """`loop.py stop` in process; its git and gh calls get the answers given here."""

    def __init__(self, tmp_path, monkeypatch, capsys):
        spec = importlib.util.spec_from_file_location("loop_edges_pins_loop", LOOP_PY)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.git_dir = tmp_path / "gitdir"
        (self.git_dir / "sdlc-loop").mkdir(parents=True)
        self.capsys = capsys
        self.label_list = (0, LABELS)
        self.issue_create = (0, ISSUE_URL)
        self.gh = []
        monkeypatch.setattr(self.module, "run", self.run)

    def run(self, argv):
        if argv[0] == "git":
            code, out = 0, f"{self.git_dir}\n"
        else:
            self.gh.append(argv[1:3])
            code, out = {"label": self.label_list, "issue": self.issue_create}[argv[1]]
        return subprocess.CompletedProcess(
            argv, code, out, "gh: not logged in\n" if code else ""
        )

    def stop(self):
        self.capsys.readouterr()
        code = self.module.main(["stop", "--question", "Merge #331?"])
        out = self.capsys.readouterr()
        return code, out.out, out.err

    def waiting(self):
        return (self.git_dir / "sdlc-loop" / "waiting.json").exists()


@pytest.fixture
def loop_stop(tmp_path, monkeypatch, capsys):
    return Stop(tmp_path, monkeypatch, capsys)


def test_sc5_the_fake_gh_files_a_stop_when_no_call_fails(loop_stop):
    code, out, err = loop_stop.stop()
    assert (code, err) == (0, "")
    assert json.loads(out)["issue"] == 190
    assert loop_stop.gh == [["label", "list"], ["issue", "create"]]
    assert loop_stop.waiting()


@pytest.mark.parametrize("output", ["", LABELS])
@pytest.mark.parametrize("failure", [1, 4])
def test_sc5_1_a_failed_gh_label_list_reads_as_the_label_missing_and_files_nothing(
    loop_stop, failure, output
):
    loop_stop.label_list = (failure, output)
    assert loop_stop.stop() == (1, "", NO_LABEL + "\n")
    assert loop_stop.gh == [["label", "list"]], "one call, no retry and no issue"
    assert not loop_stop.waiting()


@pytest.mark.parametrize("output", ["", ISSUE_URL])
@pytest.mark.parametrize("failure", [1, 4])
def test_sc5_2_a_failed_gh_issue_create_prints_its_line_and_writes_no_waiting_json(
    loop_stop, failure, output
):
    loop_stop.issue_create = (failure, output)
    assert loop_stop.stop() == (1, "", NOT_FILED + "\n")
    assert loop_stop.gh == [["label", "list"], ["issue", "create"]], (
        "each call once, no retry"
    )
    assert not loop_stop.waiting()


# SC5.3: a failed git rev-parse in the launcher and its start.


class NoGitDir:
    """A kit repo with the loop on, where `git rev-parse --absolute-git-dir` exits 128."""

    def __init__(self, tmp_path, monkeypatch, output):
        self.repo = tmp_path / "repo"
        (self.repo / ".sdlc").mkdir(parents=True)
        (self.repo / ".sdlc" / "config.yaml").write_text("loop: {}\n", encoding="utf-8")
        self.work = self.repo / "docs"
        self.work.mkdir()
        self.folder = self.repo / ".git" / "sdlc-loop"
        self.folder.mkdir(parents=True)
        (self.folder / "loop.json").write_text(
            '{"on": "2026-12-20T17:44:02"}', encoding="utf-8"
        )
        self.output = f"{self.repo / '.git'}\n" if output else ""
        self.asked = 0
        self.others = []
        monkeypatch.chdir(self.work)
        monkeypatch.setenv("HERDR_PANE_ID", "w9:p5")
        monkeypatch.delenv("HERDR_BIN_PATH", raising=False)

    def run(self, argv, cwd=None, **kwargs):
        if argv[0] == "git" and "--absolute-git-dir" in argv:
            self.asked += 1
            return 128, self.output
        if argv == ["git", "rev-parse", "--show-toplevel"]:
            return 0, f"{self.repo.as_posix()}\n"
        self.others.append(argv)
        return 0, ""

    def assert_nothing_else_ran(self):
        assert self.asked == 1, f"git was asked {self.asked} times: one call, no retry"
        assert self.others == [], "no herdr and no loop.py call follows the failure"
        assert [p.name for p in self.folder.iterdir()] == ["loop.json"]


@pytest.mark.parametrize("output", [False, True], ids=["silent", "prints-a-folder"])
def test_sc5_3_the_launcher_with_no_pane_named_prints_the_no_loop_line_and_exits_2(
    tmp_path, monkeypatch, capsys, output
):
    h = NoGitDir(tmp_path, monkeypatch, output)

    def never(seconds):
        pytest.fail("the launcher watched a pane though git failed")

    code = launcher().main([], h.run, never, lambda: T0)
    out = capsys.readouterr()
    assert out.out == (
        f"herdr-loop: no session loop is on in {os.getcwd()}; run /sdlc loop on there\n"
    )
    assert (code, out.err) == (2, "")
    h.assert_nothing_else_ran()


@pytest.mark.parametrize("output", [False, True], ids=["silent", "prints-a-folder"])
@pytest.mark.parametrize(
    "args",
    [[], ["--resume"], ["--resume", "--no-loop"]],
    ids=["start", "resume", "resume-no-loop"],
)
def test_sc5_3_the_start_prints_nothing_and_exits_0(
    tmp_path, monkeypatch, capsys, args, output
):
    import herdr_start

    h = NoGitDir(tmp_path, monkeypatch, output)
    code = herdr_start.main(args, h.run)
    out = capsys.readouterr()
    assert (code, out.out, out.err) == (0, "", "")
    h.assert_nothing_else_ran()


# SC3.3: the launcher's contract names the tab the start uses.


def test_sc3_3_the_launchers_contract_says_the_start_reuses_its_one_sdlc_loop_tab():
    text = LAUNCHER_CONTRACT.read_text(encoding="utf-8")
    intent = " ".join(yaml.safe_load(text)["intent"].split())
    # the whole phrase is one code span there: "reused" and "free" are not dictionary words
    assert (
        "`from its space's one sdlc-loop tab, reused when free, else a new tab`"
        in intent
    ), intent
    assert "from a new tab" not in " ".join(text.split())


# The release: kit 0.27.1.


def version(path, pattern):
    found = re.search(pattern, (ROOT / path).read_text(encoding="utf-8"), re.MULTILINE)
    assert found, f"no version in {path}"
    return tuple(int(part) for part in found[1].split("."))


def test_release_pyproject_and_init_read_kit_0_27_1_or_later_and_agree():
    # a floor, never the literal: the next release moves both numbers
    project = version("pyproject.toml", r'^version\s*=\s*"(\d+\.\d+\.\d+)"')
    kit = version("skills/sdlc/init.py", r'^KIT_VERSION\s*=\s*"(\d+\.\d+\.\d+)"')
    assert kit == project >= (0, 27, 1), (
        f"pyproject reads {project}, init.py reads {kit}"
    )


def test_release_the_changelog_entry_of_0_27_1_stands_above_0_27_0_and_names_the_units():
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    heads = re.findall(
        r"^## 0\.27\.1 - \d{4}-\d{2}-\d{2} \(tag `v0\.27\.1`\)$", text, re.MULTILINE
    )
    assert len(heads) == 1, "one dated entry heads 0.27.1"
    entry, older = text.split(heads[0], 1)[1].split("\n## ", 1)
    assert older.startswith("0.27.0 - ")
    flat = " ".join(entry.split())
    for held in (
        "`loop-edges`",
        "`le1-launcher`",
        "`le2-start`",
        "`le3-pins`",
        "`0.27.0` -> `0.27.1`",
        "`1.5.0`",
        "Delta note",
    ):
        assert held in flat, f"the 0.27.1 entry lacks {held}"
