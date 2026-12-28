"""The herdr launcher for the SDLC kit's session loop.

Run it in a second pane, once, with the pane that holds the session ({kit} is
the kit's folder: a clone, or the plugin's install):

    python {kit}/herdr/herdr_loop.py [<pane>]

The launcher refuses its own pane (`HERDR_PANE_ID`): name the Claude pane. With
no pane it reads `herdr pane list` and watches the one Claude pane of its
repo; with none or several it names them and exits 2.

While `/sdlc loop on` is in force, the kit writes a sentinel at each wrap. On
a `continue` sentinel this launcher waits until the pane reads idle or done,
then types `/clear` and `/sdlc:resume-session` into it. On a `self-wrap` or
`pick` sentinel it stops and types nothing. A sentinel of any other kind is
left in place and ends at the hang check. The files are in `<git folder>/sdlc-loop/`.

When Claude leaves the watched pane with no sentinel, the launcher looks at
each poll for the repo's Claude panes, for up to 5 minutes from the first poll
that read Claude gone. Claude in one other pane: it prints `herdr-loop: Claude
moved from pane {old} to pane {new}; watching {new}`, clears the old pane's
sidebar tokens and watches the new pane from then on, typing only there. Two
or more: it waits. Claude back in the old pane ends the wait with no line. A
`continue` sentinel stays in place until the wait ends; the hang check is not
read. A failed `herdr pane list` counts as no Claude pane.

The launcher also stops the loop, typing nothing, when two sessions in a row
end at the same position, when no single Claude pane shows within 5 minutes of
Claude leaving the pane with no sentinel, or when the session shows no change
for 60 minutes. A stop files one `needs-ruling` issue, shows a toast, removes
`loop.json` and exits 1.

The launcher also reports the loop's state to herdr's sidebar, source
`sdlc-loop`. On the pane it sets three tokens: `sdlc_position` and
`sdlc_strikes` at each restart, and `sdlc_status` at each stop, with one of
the five reasons (`stopped: two strikes`, `stopped: session exited`,
`stopped: no change 60m`, `stopped: self-wrap`, `stopped: Next empty`); a stop
clears the position and the strikes. While `waiting.json` stands, at each
poll `sdlc_status` reads `waiting {N}m left`, N the whole minutes before its
`due` and never below 0 (just `waiting` when `due` is no ISO time), reported
again when the text changes; the reply, which removes the file, clears it. A
`waiting.json` not yet whole changes nothing. On the pane's space it sets `sdlc_loop`
at the one stop `stopped: session exited`, since a pane whose Claude has gone
has no entry. At start it clears the pane's three tokens and the space's
`sdlc_loop`, trying again at each poll until the clear succeeds; it also sets
aside an old `self-wrap` or `pick` sentinel, as `sentinel.seen.json`. When
`loop.json` is gone and no sentinel follows, `/sdlc loop off`: it clears the
pane's three tokens, prints `herdr-loop: the session loop is off` and exits 0.
A report that fails prints one line, `herdr-loop: sidebar not updated (herdr
exit N)`, and changes nothing else; a stop's report is tried once. A report's
output goes to a temporary file, not a pipe, under a 5-second limit; past it
the report reads exit 124.

A stuck sentinel, one that cannot be moved to `sentinel.seen.json`, reads as no
sentinel for that poll: the loop-off, Claude-gone and 60-minute checks still
run, and the next poll tries the move again.

From its watching line to every exit it keeps `launcher.json` in the loop
folder: its own pane (`HERDR_PANE_ID`), its pid and the watched pane. The
start in `herdr_start.py` reads it to tell a live launcher from none. Once that
file stands, the launcher removes the start's lock, `start.lock`, there.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

POLL = 2
GAP = 3
HANG = 3600
WINDOW = 300
REPORT_LIMIT = 5
TOKENS = ("sdlc_position", "sdlc_strikes", "sdlc_status")
REASONS = {"self-wrap": "stopped: self-wrap", "pick": "stopped: Next empty"}


def run_command(argv, cwd=None):
    """Run one command, in `cwd` when given; return (exit code, stdout).

    The exit code is 127 when the command cannot start. A sidebar report (an
    argv with `report-metadata`) writes to a temporary file and is waited on
    alone: past 5 seconds it is killed and returns 124 at once, whatever
    process it started still holds the output.
    """
    if "report-metadata" in argv:
        return run_report(argv, cwd)
    try:
        done = subprocess.run(
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            encoding="utf-8",
            errors="replace",
            cwd=cwd,
        )
    except OSError:
        return 127, ""
    return done.returncode, done.stdout or ""


def run_report(argv, cwd=None):
    """Run one sidebar report, its stdout in a temporary file; return (code, stdout).

    Only the child is waited on, so a process it started that keeps the
    output open cannot hold the launcher past the limit.
    """
    handle, name = tempfile.mkstemp(prefix="herdr-loop-", suffix=".out")
    try:
        try:
            with os.fdopen(handle, "wb") as out:
                child = subprocess.Popen(
                    argv, stdin=subprocess.DEVNULL, stdout=out, cwd=cwd
                )
        except OSError:
            return 127, ""
        try:
            code = child.wait(timeout=REPORT_LIMIT)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
            return 124, ""
        with open(name, encoding="utf-8", errors="replace") as text:
            return code, text.read()
    finally:
        try:
            os.unlink(name)
        except OSError:
            pass


def say(line):
    """Print one line to stdout."""
    print(line, flush=True)


def pane_info(run, herdr, pane):
    """Return the pane object from `herdr pane get`, or None."""
    code, output = run([herdr, "pane", "get", pane])
    if code != 0:
        return None
    try:
        info = json.loads(output)["result"]["pane"]
    except (ValueError, KeyError, TypeError):
        return None
    return info if isinstance(info, dict) else None


def read_json(path):
    """Return the object in the file, or None when absent or not yet whole."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


READY = ("idle", "done")


def wait_idle(run, sleep, herdr, pane, between=None):
    """Poll the pane until its agent status reads `idle` or `done`; return True.

    Both are herdr's ready states: a turn that ends in a pane nobody has
    looked at reads `done`, not `idle`. `working`, `blocked` and `unknown`
    are not ready. `between`, when given, is called at the start of each poll;
    when it returns True the wait ends at once and the result is False.
    """
    while True:
        if between is not None and between():
            return False
        info = pane_info(run, herdr, pane)
        if info is not None and info.get("agent_status") in READY:
            return True
        sleep(POLL)


def restart(run, sleep, herdr, pane):
    """Type `/clear`, then `/sdlc:resume-session`, each followed by Enter."""
    run([herdr, "pane", "send-text", pane, "/clear"])
    run([herdr, "pane", "send-keys", pane, "Enter"])
    sleep(GAP)
    run([herdr, "pane", "send-text", pane, "/sdlc:resume-session"])
    run([herdr, "pane", "send-keys", pane, "Enter"])


def claude_gone(run, herdr, pane, unread=False):
    """True when `herdr pane process-info` lists no `claude` in the foreground.

    A failed call, or output that is empty or not JSON, is not gone; during a
    follow `unread` is True and such a read counts as gone.
    """
    code, output = run([herdr, "pane", "process-info", "--pane", pane])
    if code != 0:
        return unread
    try:
        info = json.loads(output)["result"]["process_info"]["foreground_processes"]
        return not any(
            isinstance(entry, dict) and entry.get("name") in ("claude.exe", "claude")
            for entry in info
        )
    except (ValueError, KeyError, TypeError):
        return unread


def transcript_time(run, herdr, pane):
    """Return the mtime of the pane's session transcript, or None.

    The transcript is `~/.claude/projects/*/<id>.jsonl`, found by the id alone.
    The id and the home folder are read again at each call.
    """
    info = pane_info(run, herdr, pane)
    agent = info.get("agent_session") if info else None
    session = agent.get("value") if isinstance(agent, dict) else None
    if not isinstance(session, str) or not session or session != Path(session).name:
        return None
    times = []
    try:
        for project in (Path.home() / ".claude" / "projects").iterdir():
            try:
                times.append((project / f"{session}.jsonl").stat().st_mtime)
            except OSError:
                pass
    except OSError:
        pass
    return max(times) if times else None


def stop(run, herdr, pane, cwd, loop, message, position, sentinel):
    """Stop the loop: file one issue, show a toast, remove `loop.json`; return 1.

    Nothing is typed into the pane.
    """
    body = f"pane {pane}; last position {position}; last sentinel {sentinel}"
    run(
        [
            "gh",
            "issue",
            "create",
            "--title",
            message,
            "--body",
            body,
            "--label",
            "needs-ruling",
        ],
        cwd=cwd,
    )
    run(
        [
            herdr,
            "notification",
            "show",
            "session-loop stopped",
            "--body",
            message,
            "--sound",
            "request",
        ]
    )
    try:
        loop.unlink()
    except OSError:
        pass
    say(f"herdr-loop: {message}")
    return 1


def same_folder(left, right):
    """True when two git folders are the same one, as git and herdr print them."""
    return os.path.normcase(os.path.normpath(left)) == os.path.normcase(
        os.path.normpath(right)
    )


def repo_panes(run, entries, own_git, folders=None):
    """Return the entries of `herdr pane list` that are Claude panes of the repo.

    The launcher's own pane, panes whose agent is not `claude` and panes of
    other repos are left out. `folders`, when given, holds the git folder of
    each pane folder already asked.
    """
    mine = os.environ.get("HERDR_PANE_ID")
    found = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("agent") != "claude":
            continue
        pane, cwd = entry.get("pane_id"), entry.get("cwd")
        if (
            not isinstance(pane, str)
            or not isinstance(cwd, str)
            or (mine and pane == mine)
        ):
            continue
        if folders is not None and cwd in folders:
            git = folders[cwd]
        else:
            code, git = run(["git", "-C", cwd, "rev-parse", "--absolute-git-dir"])
            git = git.strip() if code == 0 else ""
            if folders is not None:
                folders[cwd] = git
        if git and same_folder(git, own_git):
            found.append(entry)
    return found


def find_pane(run, herdr, own_git):
    """Return (pane entry, None) for the one Claude pane of the repo, else (None, code).

    A refusal is printed here.
    """
    toplevel_code, toplevel = run(["git", "rev-parse", "--show-toplevel"])
    repo = (
        os.path.normpath(toplevel.strip())
        if toplevel_code == 0 and toplevel.strip()
        else os.getcwd()
    )
    if not (Path(own_git) / "sdlc-loop" / "loop.json").exists():
        say(f"herdr-loop: no session loop is on in {repo}; run /sdlc loop on there")
        return None, 2
    code, output = run([herdr, "pane", "list"])
    try:
        entries = json.loads(output)["result"]["panes"] if code == 0 else None
    except (ValueError, KeyError, TypeError):
        entries = None
    if not isinstance(entries, list):
        print(
            f"herdr-loop: cannot list herdr's panes (herdr exit {code})",
            file=sys.stderr,
        )
        return None, 2
    found = repo_panes(run, entries, own_git)
    if not found:
        say(
            f"herdr-loop: no Claude pane in {repo}; start Claude there or name its pane"
        )
        return None, 2
    if len(found) > 1:
        names = ", ".join(entry["pane_id"] for entry in found)
        say(f"herdr-loop: {len(found)} Claude panes in {repo}: {names}; name one")
        return None, 2
    return found[0], None


def main(argv, run, sleep, clock):
    """Watch the pane's loop folder and restart the pane; return the exit code.

    `launcher.json` stands from the watching line to every exit.
    """
    marks = []
    try:
        return watch(argv, run, sleep, clock, marks)
    finally:
        for mark in marks:
            try:
                mark.unlink()
            except OSError:
                pass


def watch(argv, run, sleep, clock, marks):
    """The launcher's run; the file it writes goes on `marks` for main to remove."""
    if len(argv) > 1:
        print("usage: herdr_loop.py [<pane>]", file=sys.stderr)
        return 2
    own = os.environ.get("HERDR_PANE_ID")
    if argv and own and argv[0] == own:
        say(
            f"herdr-loop: pane {argv[0]} is this launcher's own; "
            "name the Claude pane, or give no argument"
        )
        return 2
    herdr = os.environ.get("HERDR_BIN_PATH") or "herdr"

    if argv:
        pane = argv[0]
        no_loop = (
            f"herdr-loop: no session loop is on in pane {pane}; run /sdlc loop on there"
        )
        info = pane_info(run, herdr, pane)
        if info is None or not isinstance(info.get("cwd"), str):
            print(f"herdr-loop: cannot read pane {pane}", file=sys.stderr)
            return 2
        cwd = info["cwd"]
        code, output = run(["git", "-C", cwd, "rev-parse", "--absolute-git-dir"])
        if code != 0 or not output.strip():
            say(no_loop)
            return 2
        git_dir = output.strip()
    else:
        code, output = run(["git", "rev-parse", "--absolute-git-dir"])
        if code != 0 or not output.strip():
            say(
                f"herdr-loop: no session loop is on in {os.getcwd()}; "
                "run /sdlc loop on there"
            )
            return 2
        git_dir = output.strip()
        info, refused = find_pane(run, herdr, git_dir)
        if info is None:
            return refused
        pane, cwd = info["pane_id"], info["cwd"]
        no_loop = (
            f"herdr-loop: no session loop is on in pane {pane}; run /sdlc loop on there"
        )
    folder = Path(git_dir) / "sdlc-loop"
    loop = folder / "loop.json"
    sentinel = folder / "sentinel.json"
    seen = folder / "sentinel.seen.json"
    waiting = folder / "waiting.json"

    if not loop.exists():
        say(no_loop)
        return 2
    say(f"herdr-loop: watching pane {pane} ({cwd})")
    mark = folder / "launcher.json"
    try:
        mark.write_text(
            json.dumps({"pane": own, "pid": os.getpid(), "watching": pane}),
            encoding="utf-8",
        )
        marks.append(mark)
        (folder / "start.lock").unlink()
    except OSError:
        pass

    previous = None
    strikes = 0
    last = None
    filed = False
    began = clock()
    gone = False
    want = {}
    status = None
    sent = {}
    failing = False
    aside = True
    space = info.get("workspace_id")
    space = space if isinstance(space, str) and space else None
    space_clear = space is not None
    left = None
    folders = {}

    def send(call):
        """Run one sidebar report; return True when it succeeded.

        It never changes the loop, and a failure prints one line per run of
        failures, counted across every report.
        """
        nonlocal failing
        code, _ = run(call)
        if code != 0 and not failing:
            say(f"herdr-loop: sidebar not updated (herdr exit {code})")
        failing = code != 0
        return code == 0

    def report(tokens, force=False):
        """Send the pane's tokens that changed or whose last report failed.

        A value of None clears the token. One call carries them all.
        """
        todo = [
            (name, value)
            for name, value in tokens
            if force or sent.get(name) != (value, True)
        ]
        if not todo:
            return
        call = [herdr, "pane", "report-metadata", pane, "--source", "sdlc-loop"]
        for name, value in todo:
            call += (
                ["--clear-token", name]
                if value is None
                else ["--token", f"{name}={value}"]
            )
        ok = send(call)
        for name, value in todo:
            sent[name] = (value, ok)

    def report_space(value):
        """Set the space's `sdlc_loop` token, or clear it when None; return ok."""
        call = [herdr, "workspace", "report-metadata", space, "--source", "sdlc-loop"]
        call += (
            ["--clear-token", "sdlc_loop"]
            if value is None
            else ["--token", f"sdlc_loop={value}"]
        )
        return send(call)

    def waiting_status():
        """Set `status` from `waiting.json`; a file not yet whole changes nothing."""
        nonlocal status
        if not loop.exists():
            return
        if not waiting.exists():
            status = None
            return
        try:
            data = json.loads(waiting.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        try:
            due = datetime.fromisoformat(data["due"]).timestamp()
        except (KeyError, TypeError, ValueError, OverflowError, OSError):
            status = "waiting"
            return
        status = f"waiting {max(0, int((due - clock()) // 60))}m left"

    def refresh():
        """Send what the sidebar still lacks: the clears at start, the held tokens."""
        nonlocal space_clear
        waiting_status()
        report(
            [
                (name, None)
                for name in TOKENS
                if name not in want and name != "sdlc_status"
            ]
            + [("sdlc_status", status)]
            + list(want.items())
        )
        if space_clear:
            space_clear = not report_space(None)

    def halt(message, reason, exited=False):
        code = stop(
            run,
            herdr,
            pane,
            cwd,
            loop,
            message,
            "none" if last is None else last,
            str(seen) if filed else "none",
        )
        shut(reason)
        if exited and space:
            report_space(reason)
        return code

    def shut(reason):
        """Report a stop's reason once; it takes the position and the strikes."""
        report(
            [("sdlc_status", reason), ("sdlc_position", None), ("sdlc_strikes", None)],
            force=True,
        )

    def set_aside():
        """Move an old `self-wrap` or `pick` sentinel aside; True to try again."""
        data = read_json(sentinel)
        if not data or data.get("kind") not in REASONS:
            return False
        try:
            os.replace(sentinel, seen)
        except OSError:
            return True
        return False

    def put_aside():
        """Move the sentinel to `sentinel.seen.json`; False when it stays stuck.

        A stuck sentinel is read as none this poll and moved again at the next.
        """
        try:
            os.replace(sentinel, seen)
        except OSError:
            return False
        return True

    def between():
        if not loop.exists():
            return True
        refresh()
        return False

    def other_pane():
        """Return the one Claude pane of the repo besides the watched pane, or None.

        A failed list, no such pane and several of them all read None.
        """
        code, output = run([herdr, "pane", "list"])
        try:
            entries = json.loads(output)["result"]["panes"] if code == 0 else None
        except (ValueError, KeyError, TypeError):
            entries = None
        if not isinstance(entries, list):
            return None
        found = [
            entry
            for entry in repo_panes(run, entries, git_dir, folders)
            if entry["pane_id"] != pane
        ]
        return found[0] if len(found) == 1 else None

    def move(entry):
        """Watch the pane Claude moved to; its sidebar takes the old pane's state."""
        nonlocal pane, space, began
        old, pane = pane, entry["pane_id"]
        say(f"herdr-loop: Claude moved from pane {old} to pane {pane}; watching {pane}")
        call = [herdr, "pane", "report-metadata", old, "--source", "sdlc-loop"]
        for name in TOKENS:
            call += ["--clear-token", name]
        send(call)
        sent.clear()
        moved = entry.get("workspace_id")
        space = moved if isinstance(moved, str) and moved else space
        began = clock()
        refresh()

    refresh()
    while True:
        if aside:
            aside = set_aside()
        if sentinel.exists() and not aside:
            data = read_json(sentinel)
            kind = data.get("kind") if data else None
            if kind == "continue" and left is None and put_aside():
                position = str(data.get("position", ""))
                strikes = strikes + 1 if position == previous else 0
                previous = last = position
                filed = True
                if strikes == 2:
                    return halt(
                        "session-loop stopped: two sessions in a row "
                        f"ended at {position}",
                        "stopped: two strikes",
                    )
                if not wait_idle(run, sleep, herdr, pane, between):
                    continue
                restart(run, sleep, herdr, pane)
                began = clock()
                want = {"sdlc_position": position, "sdlc_strikes": f"strikes {strikes}"}
                say(f"herdr-loop: restarted pane {pane} at {position}")
                continue
            if kind in REASONS:
                say(f"herdr-loop: the loop stopped: {kind}")
                shut(REASONS[kind])
                return 0
        if not loop.exists():
            if not gone and not sentinel.exists():
                gone = True
                sleep(POLL)
                continue
            report(
                [
                    ("sdlc_position", None),
                    ("sdlc_strikes", None),
                    ("sdlc_status", None),
                ],
                force=True,
            )
            say("herdr-loop: the session loop is off")
            return 0
        gone = False
        where = "none" if last is None else last
        if left is not None:
            if not claude_gone(run, herdr, pane, unread=True):
                left = None
                continue
            entry = other_pane()
            if entry is not None:
                left = None
                move(entry)
            elif clock() - left >= WINDOW:
                return halt(
                    f"session-loop stopped: the session in pane {pane} "
                    f"exited without a wrap; last position {where}",
                    "stopped: session exited",
                    exited=True,
                )
            else:
                refresh()
            sleep(POLL)
            continue
        if claude_gone(run, herdr, pane):
            left = clock()
            refresh()
            sleep(POLL)
            continue
        written = transcript_time(run, herdr, pane)
        if clock() - max(began, written or began) >= HANG:
            return halt(
                f"session-loop stopped: the session in pane {pane} "
                f"showed no change for 60 minutes; last position {where}",
                "stopped: no change 60m",
            )
        refresh()
        sleep(POLL)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], run_command, time.sleep, time.time))
