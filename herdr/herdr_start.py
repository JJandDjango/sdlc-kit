"""The start of the SDLC kit's session-loop launcher, for a session's pane.

Run it from the repo root, in the herdr pane that holds the Claude session. The
kit's `/sdlc:resume-session` runs it with `--resume`, and `loop: start:` in
`.sdlc/config.yaml` runs it with no option ({kit} is the kit's folder: a clone,
or the plugin's install):

    python {kit}\\herdr\\herdr_start.py [--resume [--no-loop]]

It starts one launcher, in an `sdlc-loop` tab of the session's space, that
watches the session's pane. The one tab it types into again is the repo's own:
the tab and pane that `sdlc-loop/tab.json` names, which the start writes after
it types. That tab is reused when it is still labelled `sdlc-loop` and holds
that one pane, with no agent, at the repo's folder; else the start opens a new
tab, and it types into no other. The focus stays where it was.
It prints at most one of these lines, under `--resume` after the line of
`loop.py on`, and always exits 0, so a session that calls it never fails on it:

    herdr-loop: launcher started in tab {tab}, watching pane {pane}
    herdr-loop: the loop was turned off by /sdlc loop off; no launcher started
    herdr-loop: not in a herdr pane; no launcher started
    herdr-loop: cannot start the launcher (herdr exit {N})

It checks, in this order, each before any write: `HERDR_PANE_ID` is set; the
repo's git folder holds `sdlc-loop/` (a repo where no loop has run prints
nothing); `off.json` is absent; no launcher is alive, which is `launcher.json`
naming a `pid` that is a running python process (checked by ctypes on Windows,
never `os.kill(pid, 0)`, which ends the process there) or naming a pane whose
foreground process has `herdr_loop.py` in its argv (a live launcher prints
nothing). It then takes the start lock, `sdlc-loop/start.lock`, made with
`O_CREAT | O_EXCL`, so that one start at a time goes on. The lock's age is now
less its `at`, the local time with its UTC offset, else (no `at` that parses
with an offset) less the file's modified time. A start that meets a lock under
60 seconds old, and at most 60 seconds in the future, prints nothing. A lock 60
seconds old or more is stale, one further in the future is abandoned, and
either is taken over (two starts that remove one such lock at the same moment
can both go on). Two starts either side of a large clock change (the machine's
clock set by more than 60 seconds) can both launch, and a clock set back by up
to 60 seconds lets a lock stop a start for that much longer. With the lock held
it checks for a live launcher again, since one may have come alive since the
first check, and then only removes its lock. The launcher removes the lock at
its watching line; the start removes it when it cannot start. When `loop.json`
is absent it then runs the kit's `loop.py on --no-start`; the start never
writes the loop's own files itself.

With `--resume` the checks change. It
prints nothing and writes nothing unless `HERDR_PANE_ID` is set and
`.sdlc/config.yaml` is at the repo root. A loop that is off, also by
`/sdlc loop off`, is turned on by `loop.py on --no-start`, whose line the start
shows first, unless `--no-loop` keeps it off: the start then prints
`The session loop stays off (no-loop).` and touches nothing. With no launcher
alive, `loop.py` runs only once the lock is held, so a start that the lock or
the second check stops turns no loop on. A `loop.py` that fails ends in the
cannot-start line, with no herdr call after it.
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
HERE = os.path.dirname(os.path.abspath(__file__))
LOOP_TOOL = os.path.normpath(os.path.join(HERE, "..", "workflows", "tools", "loop.py"))
LAUNCHER = os.path.join(HERE, "herdr_loop.py")
LABEL = "sdlc-loop"
STALE = 60


def real_run(argv, cwd=None, **kwargs):
    """Run one command, in `cwd` when given; return (exit code, stdout).

    The exit code is 127 when the command cannot start. No window opens, since
    the start may itself run with none.
    """
    extra = {"creationflags": NO_WINDOW} if NO_WINDOW else {}
    try:
        done = subprocess.run(
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            encoding="utf-8",
            errors="replace",
            cwd=cwd,
            **extra,
            **kwargs,
        )
    except OSError:
        return 127, ""
    return done.returncode, done.stdout or ""


def say(line):
    """Print one line to stdout."""
    print(line, flush=True)


def read_json(path):
    """Return the object in the file, or None when absent or not whole."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def reply(output, *keys):
    """Return the value under `result` and then `keys` in herdr's JSON, or None."""
    try:
        found = json.loads(output)["result"]
        for key in keys:
            found = found[key]
    except (ValueError, KeyError, TypeError):
        return None
    return found


def python_running(pid):
    """True when `pid` is a running process whose program name starts `python`.

    On Windows it asks the process by ctypes, never `os.kill(pid, 0)`, which
    ends the process there. A pid that has ended reads as not running, even
    while its parent holds a handle to it. Any failure reads as not running.
    """
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.OpenProcess.restype = wintypes.HANDLE
            kernel.OpenProcess.argtypes = [
                wintypes.DWORD,
                wintypes.BOOL,
                wintypes.DWORD,
            ]
            kernel.GetExitCodeProcess.argtypes = [
                wintypes.HANDLE,
                ctypes.POINTER(wintypes.DWORD),
            ]
            kernel.QueryFullProcessImageNameW.argtypes = [
                wintypes.HANDLE,
                wintypes.DWORD,
                wintypes.LPWSTR,
                ctypes.POINTER(wintypes.DWORD),
            ]
            kernel.CloseHandle.argtypes = [wintypes.HANDLE]
            handle = kernel.OpenProcess(0x1000, False, pid)
            if not handle:
                return False
            try:
                status = wintypes.DWORD()
                if not kernel.GetExitCodeProcess(handle, ctypes.byref(status)):
                    return False
                if status.value != 259:
                    return False
                size = wintypes.DWORD(32768)
                buffer = ctypes.create_unicode_buffer(size.value)
                if not kernel.QueryFullProcessImageNameW(
                    handle, 0, buffer, ctypes.byref(size)
                ):
                    return False
                name = os.path.basename(buffer.value)
            finally:
                kernel.CloseHandle(handle)
        else:
            os.kill(pid, 0)
            try:
                name = os.path.basename(os.readlink(f"/proc/{pid}/exe"))
            except OSError:
                name = Path(f"/proc/{pid}/comm").read_text(encoding="utf-8").strip()
    except (OSError, ValueError, AttributeError, ImportError):
        return False
    return name.lower().startswith("python")


def launcher_alive(run, herdr, folder):
    """True when `launcher.json` names a running launcher.

    Either its `pid` is a running python process, or its `pane` has a
    foreground process with `herdr_loop.py` in its argv. A file that is absent
    or unreadable, a failed call and a pane with no such process all read as
    no launcher.
    """
    data = read_json(folder / "launcher.json")
    pid = data.get("pid") if data else None
    if (
        isinstance(pid, int)
        and not isinstance(pid, bool)
        and pid > 0
        and python_running(pid)
    ):
        return True
    pane = data.get("pane") if data else None
    if not isinstance(pane, str) or not pane:
        return False
    code, output = run([herdr, "pane", "process-info", "--pane", pane])
    if code != 0:
        return False
    processes = reply(output, "process_info", "foreground_processes")
    if not isinstance(processes, list):
        return False
    return any(
        isinstance(entry, dict)
        and isinstance(entry.get("argv"), list)
        and any(
            isinstance(part, str) and "herdr_loop.py" in part for part in entry["argv"]
        )
        for entry in processes
    )


def same_folder(left, right):
    """True when the two paths name one folder, by their text."""
    return os.path.normcase(os.path.normpath(left)) == os.path.normcase(
        os.path.normpath(right)
    )


def own_tab(run, herdr, space, repo, record):
    """Return (tab id, pane id) of the repo's own `sdlc-loop` tab when free, or None.

    The own tab is the one `record` (`tab.json`) names. Call it only once
    `launcher_alive` has read no launcher for the repo: a launcher that ended
    leaves its tab at a shell prompt. herdr on Windows never lists a launcher's
    python, so the folder, not the process, tells that the pane is still the
    repo's. No record, a tab that is gone, relabelled or split, another pane in
    it, an agent, another folder and a failed call all read as no tab.
    """
    data = read_json(record)
    name = data.get("tab") if data else None
    pane = data.get("pane") if data else None
    if not isinstance(name, str) or not isinstance(pane, str):
        return None
    found = []
    for kind in ("tab", "pane"):
        code, output = run([herdr, kind, "list", "--workspace", space])
        entries = reply(output, kind + "s") if code == 0 else None
        if not isinstance(entries, list):
            return None
        found.append([entry for entry in entries if isinstance(entry, dict)])
    tabs, panes = found
    if not any(tab.get("tab_id") == name and tab.get("label") == LABEL for tab in tabs):
        return None
    held = [entry for entry in panes if entry.get("tab_id") == name]
    if len(held) != 1 or held[0].get("pane_id") != pane or held[0].get("agent"):
        return None
    cwd = held[0].get("cwd")
    if not isinstance(cwd, str) or not same_folder(cwd, repo):
        return None
    return name, pane


def write_tab(record, tab, pane):
    """Write `tab.json` whole; a write that fails leaves the old file."""
    part = record.with_name(f"{record.name}.{os.getpid()}.tmp")
    try:
        part.write_text(json.dumps({"tab": tab, "pane": pane}), encoding="utf-8")
        os.replace(part, record)
    except OSError:
        try:
            part.unlink()
        except OSError:
            pass


def create_lock(lock):
    """Create the start lock; return False when it stands or cannot be made."""
    try:
        handle = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return False
    at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with os.fdopen(handle, "w", encoding="utf-8") as out:
        json.dump({"pid": os.getpid(), "at": at}, out)
    return True


def is_young(lock):
    """True when the lock is under 60 seconds old, at most 60 in the future.

    Its age is by its `at`, which names one moment by its UTC offset, else (no
    `at` that parses with an offset) by the file's modified time.
    """
    data = read_json(lock)
    try:
        at = datetime.fromisoformat(data["at"])
    except (KeyError, TypeError, ValueError):
        at = None
    if at is None or at.tzinfo is None:
        made = lock.stat().st_mtime
    else:
        made = at.timestamp()
    return -STALE <= time.time() - made < STALE


def take_lock(lock):
    """Return True when this start now holds the start lock.

    A lock that is not young (stale, or abandoned in the future) is renamed
    aside and removed. Two starts that remove one such lock at the same moment
    can both hold it.
    """
    if create_lock(lock):
        return True
    try:
        if is_young(lock):
            return False
        aside = lock.with_name(f"{lock.name}.{os.getpid()}.stale")
        os.rename(lock, aside)
        aside.unlink()
    except OSError:
        return False
    return create_lock(lock)


def drop_lock(lock, made):
    """Remove this start's lock, and the folder it made when that is then empty."""
    data = read_json(lock)
    if not data or data.get("pid") != os.getpid():
        return
    try:
        lock.unlink()
        if made:
            lock.parent.rmdir()
    except OSError:
        pass


def failed(code):
    """Print the cannot-start line for exit `code`; return 0."""
    say(f"herdr-loop: cannot start the launcher (herdr exit {code})")
    return 0


def main(argv, run):
    """Start the launcher for this pane when the checks pass; return 0.

    With `--resume` the start also turns the loop on when it is off (`--no-loop`
    keeps it off), and it prints nothing outside a herdr pane of a kit repo.
    """
    resume = "--resume" in argv
    no_loop = resume and "--no-loop" in argv
    pane = os.environ.get("HERDR_PANE_ID")
    if not pane:
        if not resume:
            say("herdr-loop: not in a herdr pane; no launcher started")
        return 0
    herdr = os.environ.get("HERDR_BIN_PATH") or "herdr"

    if resume:
        code, output = run(["git", "rev-parse", "--show-toplevel"])
        if (
            code != 0
            or not output.strip()
            or not (Path(output.strip()) / ".sdlc" / "config.yaml").is_file()
        ):
            return 0
    code, output = run(["git", "rev-parse", "--absolute-git-dir"])
    if code != 0 or not output.strip():
        return 0
    folder = Path(output.strip()) / "sdlc-loop"
    if resume:
        if no_loop and not (folder / "loop.json").exists():
            say("The session loop stays off (no-loop).")
            return 0
    else:
        if not folder.is_dir():
            return 0
        if (folder / "off.json").exists():
            say(
                "herdr-loop: the loop was turned off by /sdlc loop off; "
                "no launcher started"
            )
            return 0
    alive = launcher_alive(run, herdr, folder)
    if alive and not resume:
        return 0
    lock = folder / "start.lock"
    made = False
    if not alive:
        try:
            folder.mkdir()
            made = True
        except OSError:
            pass
        if not take_lock(lock):
            return 0
        # A launcher may have come alive since the first check, and removed
        # the earlier start's lock.
        if launcher_alive(run, herdr, folder):
            drop_lock(lock, made)
            return 0

    def cannot_start(code):
        """Give back the lock this start holds; print the cannot-start line."""
        if not alive:
            drop_lock(lock, made)
        return failed(code)

    if not (folder / "loop.json").exists():
        code, output = run([sys.executable, LOOP_TOOL, "on", "--no-start"])
        if code != 0:
            return cannot_start(code)
        if resume and output.strip():
            say(output.strip())
    if alive:
        return 0
    code, output = run([herdr, "pane", "get", pane])
    space = reply(output, "pane", "workspace_id") if code == 0 else None
    if code != 0 or not isinstance(space, str) or not space:
        return cannot_start(code)
    code, output = run(["git", "rev-parse", "--show-toplevel"])
    repo = (
        os.path.normpath(output.strip())
        if code == 0 and output.strip()
        else os.getcwd()
    )
    record = folder / "tab.json"
    tab, root = own_tab(run, herdr, space, repo, record) or (None, None)
    if tab is None:
        code, output = run(
            [
                herdr,
                "tab",
                "create",
                "--workspace",
                space,
                "--cwd",
                repo,
                "--label",
                LABEL,
                "--no-focus",
            ]
        )
        tab = reply(output, "tab", "tab_id") if code == 0 else None
        root = reply(output, "root_pane", "pane_id") if code == 0 else None
        if code != 0 or not isinstance(tab, str) or not isinstance(root, str):
            return cannot_start(code)
    code, _ = run([herdr, "pane", "run", root, f'python "{LAUNCHER}" {pane}'])
    if code != 0:
        return cannot_start(code)
    write_tab(record, tab, root)
    say(f"herdr-loop: launcher started in tab {tab}, watching pane {pane}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], real_run))
