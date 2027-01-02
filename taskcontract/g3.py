"""G3: the declaration's reader, `g3-check`, the clean record and the refusal
of a done of `green`.

Contract: g3-implementation. The `g3` block of .sdlc/config.yaml declares
what each of G3.1, G3.2 and G3.3 takes: a `verify` command with its `pin`,
and beside them a `fix` command, a `version` command and the paths left out,
or `none` with a reason. A command is an argv list. A condition takes the
block's entry for it, whole, and with none the entry of the config's `stack`
in data/g3-profiles.yaml. No `fix` command is run here.

A block that cannot be used is a config that cannot be read, after any fault
G1 reads in the file. The block's `exempt` and `code` are held to their form
by that reading.

`g3-check` reads the block from the working directory and runs there the
verify command of a condition that has one, the same argv once. A condition
whose pin names a `version` runs its verify command only when its `version`
command prints that version as its first dotted number. A condition reads
`failed` when its verify command fails, a command that it starts cannot start,
its tool is not at its pin's version, or a none or a left-out path has no
reason; else `done` when its verify command passes or it is declared none, and
`to do` when it has neither. With no option it needs no active G3, writes no
file and starts no program but the `verify` and `version` commands that the
block or the profile names. Exit 0 when all three read `done`, with
`g3-green:` first; 1 when they do not; 2 when the call is refused or the record
cannot be written.

G3 is active for a feature when `active_gates` lists `G3` and no readable
`g3.exempt` names it. The contract's origin changes nothing.

`g3-check --unit CONTRACT/UNIT` needs G3 active. It also starts git, and
reads the unit's change before the first declared command: the files that git
reports as different between the unit's base and the working tree, and the
untracked files that git does not ignore, by their paths from the root, which
may be a folder of a larger repository. The base is the `head` of the unit's
last start of `write-tests` in the progress file, else of its first record
there, else `HEAD`. A code file of the change is one that `g3.code` matches,
and with no entry there one outside .sdlc/; a file under .sdlc/g3/ is never
one. With `--record` the run, clean or failed, is appended to
.sdlc/g3/<id>.yaml, a committed `records` list.

A change that cannot be read is refused, never taken as empty: a git call of
the read that fails, the read of `HEAD` among them, a `warning:` line from a
listing of untracked files, a name that git prints and that is not UTF-8, a
path that git names as standing where Python finds no file, folder or link,
and a code file that stands and cannot be read. The listing of the dropped
paths passes over the `warning:` line that says git could not open a directory
for `No such file or directory` or `Not a directory`, since nothing stands
under it; the listing of all untracked files does not. Each git call of the
read sets core.longpaths=true, whatever the user's setting, so git lists a
path past Windows' limit of 260 characters. core.autocrlf and core.filemode
stay as the user has them, since git decides what differs.

A file that git reports deleted and that a listing of untracked files names is
compared with the base, and is no change when it is as the base has it. Known
limits: a file marked assume-unchanged or skip-worktree is not seen, and an
untracked repository inside this one is left out. A path that git reports
deleted and that no listing names stands with no hash, whatever stands there:
a folder, the other spelling of a rename by case alone, or a file that the
index has dropped in a folder that became its own git repository, whose later
edits are not seen. A changed submodule stands with no hash too, as does a
symbolic link to a folder or to nothing that the index has not dropped.

While G3 is active for the feature, a `progress done` of a `green` task asks
for the unit's clean run, as `clean_run` reads it. The run is current while the
change, read again from the record's base, holds the same code files at the
same hashes. `green_refusal` judges that, and refuses the done too when the
block cannot be used.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import g1, g2
from .progress import PROGRESS_DIR, Malformed, parse
from .scope_check import in_any

G3_DIR = Path(".sdlc") / "g3"
GATE = "G3"
CONDITIONS = ("G3.1", "G3.2", "G3.3")
PROFILES_PATH = Path(__file__).resolve().parent / "data" / "g3-profiles.yaml"
CLEAN = "clean"  # a record's `result` when all three conditions read `done`
FAILED_RUN = "failed"

COMMAND_FAILED = "{condition}: {command} failed"
WRONG_VERSION = "{condition}: {tool} is at version {found}, and its pin says {version}"
NO_COMMAND = (
    "{condition}: no command is declared; declare one, or declare none with a reason"
)
NO_REASON = "{condition}: none is declared with no reason"
LEFT_OUT = "{condition}: {path} is left out with no reason"
DECLARED_NONE = "{condition}: declared none: {reason}"
GREEN = "g3-green: the whole tree"
GREEN_UNIT = "g3-green: {name}"
RECORDED = "recorded: {path}"
UNREADABLE_CONFIG = "g3-check: .sdlc/config.yaml cannot be read: {fault}"
RECORD_NEEDS_UNIT = "g3-check: --record needs --unit"
NOT_A_UNIT = "g3-check: --unit takes CONTRACT/UNIT, not '{value}'"
NO_UNIT = "{contract}: no unit {unit} in specs/{contract}/contract.yaml"
NOT_ACTIVE = "{contract}: G3 is not active"
UNREADABLE_CHANGE = "{name}: its change cannot be read: {reason}"
UNREADABLE_RECORD = "{contract}: unreadable record: {path} ({why})"
UNWRITTEN_RECORD = "{contract}: the record cannot be written: {path} ({why})"

# The refusals of a done of `green`.
GREEN_HELD = "{unit} cannot finish green: "
GREEN_CONFIG = GREEN_HELD + ".sdlc/config.yaml cannot be read: {fault}"
NO_CLEAN_RUN = GREEN_HELD + "it has no clean run; run g3-check and fix what it shows"
GREEN_UNREAD = GREEN_HELD + "its change cannot be read: {reason}"
STALE_RUN = GREEN_HELD + "{file} changed after its clean run; run g3-check again"

# A tool's version in what its `version` command prints: the first dotted number.
_VERSION = re.compile(rb"[0-9]+(\.[0-9]+)+")
# A base that git is handed, and a file's hash in a record, each a whole text.
_COMMIT = re.compile(r"[0-9a-f]{4,64}")
_HASH = re.compile(r"[0-9a-f]{64}")

# The files that differ between a commit and the working tree, as status and
# path pairs. Renames, an external diff, colour, an ignored submodule, an order
# file, fsmonitor and a stale index are set aside; core.autocrlf and
# core.filemode stay as the user has them, since git decides what differs.
_DIFF = (
    "--no-optional-locks",
    "-c",
    "diff.autoRefreshIndex=true",  # else a touched file is listed
    "-c",
    "core.fsmonitor=false",
    "diff",
    "--name-status",
    "-z",
    "--no-renames",
    "--relative",
    "--no-ext-diff",
    "--no-color",
    "--ignore-submodules=none",
    "-O/dev/null",  # an order file that is absent stops git
)
_UNTRACKED = ("-c", "core.fsmonitor=false", "ls-files", "--others", "-z")
# git's whole line for a folder that is gone, or that a file has replaced
_GONE_FOLDER = re.compile(
    r"warning: could not open directory '.*/': "
    r"(No such file or directory|Not a directory)"
)


def _named(value) -> bool:
    """Whether the value is text that is not blank."""
    return isinstance(value, str) and bool(value.strip())


def _command(value) -> bool:
    """Whether the value is a command: a list of text, not empty, whose first
    word is not blank."""
    return g1._text_list(value) and bool(value) and _named(value[0])


def _entry_fault(entry) -> str | None:
    """What makes a condition's entry unusable, as the words that follow its
    name; None when it can be used. An entry that holds `none` holds nothing
    else. A `pin` is judged only beside a `verify`."""
    if not isinstance(entry, dict):
        return " is no mapping"
    if "none" in entry:
        return " declares none beside other keys" if len(entry) > 1 else None
    if "verify" in entry and not _command(entry["verify"]):
        return ".verify is no command"
    if "fix" in entry:
        if not _command(entry["fix"]):
            return ".fix is no command"
        if not any("{file}" in word for word in entry["fix"]):
            return ".fix names no {file}"
    if "version" in entry and not _command(entry["version"]):
        return ".version is no command"
    if "verify" in entry:
        pin = entry.get("pin")
        if not (
            isinstance(pin, dict)
            and _named(pin.get("tool"))
            and g1._text_list(pin.get("files"))
            and pin["files"]
        ):
            return " names no pin"
        if "version" in pin and not _named(pin["version"]):
            return ".pin.version is no text"
    if "left_out" in entry:
        paths = entry["left_out"]
        if not (
            isinstance(paths, list)
            and all(isinstance(p, dict) and _named(p.get("path")) for p in paths)
        ):
            return ".left_out is no list of paths"
    return None


def _block_fault(section) -> str | None:
    """Why the `g3` block cannot be used, the first fault alone; None when it
    can be."""
    if not isinstance(section, dict):
        return "g3 is no mapping"
    for key in ("exempt", "code"):
        if key in section and not g1._text_list(section[key]):
            return f"g3.{key} is no list of text"
    for condition in CONDITIONS:
        if condition in section:
            fault = _entry_fault(section[condition])
            if fault is not None:
                return f"g3.{condition}{fault}"
    return None


def _profile(stack) -> dict:
    """The stack's entries by condition, the stack's spaces cut; empty when it
    is no text or has no profile."""
    if not isinstance(stack, str):
        return {}
    profiles = yaml.safe_load(PROFILES_PATH.read_text(encoding="utf-8"))
    return profiles.get(stack.strip(), {})


def read_declaration(root: Path) -> dict[str, dict]:
    """The entry each condition takes, by its id: the `g3` block's, else the
    stack's profile's, else an empty one. g1.Unreadable with the reason when
    the config cannot be read or the block cannot be used. It starts
    nothing."""
    try:
        fault = g1.config_fault(root)
        config = g1.read_config(root)
    except Exception as exc:  # `!!bool maybe` is a KeyError; deep nesting recurses
        raise g1.Unreadable(f"it is not valid YAML: {g1._ended(exc)}") from None
    if fault is None and "g3" in config:
        fault = _block_fault(config["g3"])
    if fault is not None:
        raise g1.Unreadable(fault)
    section = config.get("g3", {})
    profile = _profile(config.get("stack"))
    return {
        condition: section[condition]
        if condition in section
        else profile.get(condition, {})
        for condition in CONDITIONS
    }


def is_active(config: dict, feature_id: str) -> bool:
    """Whether G3 is active for the feature: listed under `active_gates`, and
    the feature not named by a `g3.exempt` that is a list of text."""
    gates = config.get("active_gates")
    if not isinstance(gates, list) or GATE not in gates:
        return False
    section = config.get("g3")
    exempt = section.get("exempt") if isinstance(section, dict) else None
    return not (g1._text_list(exempt) and feature_id in exempt)


def _code(config: dict) -> list[str]:
    """The entries of `g3.code`; empty when the config holds no list."""
    section = config.get("g3")
    code = section.get("code") if isinstance(section, dict) else None
    return code if g1._text_list(code) else []


def _git(root: Path, *args: str, listing: bool = False, dropped: bool = False) -> bytes:
    """What one git call of the read prints, at the root. g1.Unreadable with the
    reason when git cannot start, the system's, or ends on another exit than 0,
    the first line it wrote on stderr, or the exit when it wrote none. A
    `listing` of untracked files runs in the C locale, and a `warning:` line of
    it is a reason too: git leaves out what it cannot open and still ends on 0.
    In the listing of the `dropped` paths, the line for a folder that is gone or
    is no directory is no reason."""
    try:
        result = subprocess.run(
            # else git on Windows leaves out, or calls deleted, a long path
            ["git", "-c", "core.longpaths=true", *args],
            cwd=root,
            env={**os.environ, "LC_ALL": "C"} if listing else None,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            creationflags=g1.NO_WINDOW,
        )
    except (OSError, ValueError) as exc:
        raise g1.Unreadable(g1._reason(exc)) from None
    # by line feeds alone: a folder's name may hold another line break
    printed = result.stderr.decode("utf-8", "replace")
    said = [line.removesuffix("\r") for line in printed.split("\n")]
    if result.returncode != 0:
        raise g1.Unreadable(
            next(
                (line.strip() for line in said if line.strip()),
                f"git ended on exit {result.returncode}",
            )
        )
    warned = [
        line
        for line in said
        if line.startswith("warning:")
        and not (dropped and _GONE_FOLDER.fullmatch(line))
    ]
    if listing and warned:
        raise g1.Unreadable(warned[0])
    return result.stdout


def _fields(printed: bytes) -> list[str]:
    """The NUL-ended fields of what git printed, as UTF-8. g1.Unreadable for a
    name that is none."""
    try:
        return [field.decode("utf-8") for field in printed.split(b"\0") if field]
    except UnicodeDecodeError as exc:
        name = exc.object.decode("utf-8", "backslashreplace")
        raise g1.Unreadable(f"a file name is not UTF-8: {name}") from None


def _head(root: Path) -> str:
    """The short id of `HEAD`. g1.Unreadable with the reason when git cannot
    give it."""
    printed = _git(root, "rev-parse", "--short", "HEAD")
    return printed.decode("ascii", "replace").strip()


def _batches(paths: list[str]) -> list[list[str]]:
    """The paths in their order, cut into runs that one command line holds:
    Windows ends one at 32,767 characters."""
    batches: list[list[str]] = []
    size = 0
    for path in paths:
        width = len(path) + 3  # its quotes and the space before it
        if not batches or size + width > 16_000:  # half: a character can take two
            batches.append([])
            size = 0
        batches[-1].append(path)
        size += width
    return batches


def _changed(root: Path, commit: str) -> dict[str, bool]:
    """Each file of the change since the commit, as git reports it, by its path
    from the root, and whether it is deleted: git reports it so and no listing
    of untracked files names it. g1.Unreadable with the reason when the change
    cannot be read."""
    fields = _fields(_git(root, *_DIFF, commit, "--"))
    pairs = zip(fields[::2], fields[1::2], strict=True)
    changed = {path: status == "D" for status, path in pairs}
    listed = _git(root, *_UNTRACKED, "--exclude-standard", listing=True)
    # a repository inside this one is listed as a folder, and is no file
    untracked = {path for path in _fields(listed) if not path.endswith("/")}
    # git calls a file deleted when the index has dropped it, though it may
    # stand, and an ignore list keeps it out of the listing above
    dropped = [path for path, gone in changed.items() if gone]
    named = set(untracked)
    for paths in _batches(dropped):
        args = ("--literal-pathspecs", *_UNTRACKED, "--", *paths)
        listed = _git(root, *args, listing=True, dropped=True)
        named.update(_fields(listed))
    stand = sorted(named.intersection(dropped))  # a folder lists more than itself
    changed.update(dict.fromkeys([*untracked, *stand], False))
    for path, gone in sorted(changed.items()):
        # as on Windows past the system's limit: no hash could follow the file
        if not gone and not os.path.lexists(root / path):
            raise g1.Unreadable(f"git names {path}, and Python finds nothing there")
    for path in stand:  # one that is as the commit has it is no change
        now = _git(root, "hash-object", "--", path)
        if now == _git(root, "rev-parse", "--verify", f"{commit}:./{path}"):
            del changed[path]
    return changed


def _hash(root: Path, path: str) -> str | None:
    """The hash of a file of the change, as G2 takes one; None when no file
    stands at the path. g1.Unreadable for a file that cannot be read."""
    digest = g2.file_hash(root / path)
    if digest is None and os.path.isfile(root / path):
        raise g1.Unreadable(f"{path} cannot be read")
    return digest


def _is_code(path: str, code: list[str]) -> bool:
    """Whether a file of the change is a code file: one an entry of `code`
    matches, and with no entry one outside .sdlc/, but never one under
    .sdlc/g3/."""
    if path.startswith(f"{G3_DIR.as_posix()}/"):  # a record cannot hold its own hash
        return False
    return in_any(path, code) if code else not path.startswith(".sdlc/")


def read_change(
    root: Path, base: str | None, code: list[str]
) -> tuple[str, dict[str, str | None]]:
    """The base's short id, and each code file of the change since the base by
    its hash. The hash is None for a path that git reports deleted and that no
    listing of untracked files names, whatever stands there, for a changed
    submodule, and for a link to a folder or to nothing that the index has not
    dropped. g1.Unreadable with the reason when the change cannot be read."""
    if base is None or not _COMMIT.fullmatch(base):
        raise g1.Unreadable(f"its base '{base or ''}' is no commit id")
    commit = f"{base}^{{commit}}"
    short = _git(root, "rev-parse", "--short", "--verify", commit)
    files = {
        path: None if gone else _hash(root, path)
        for path, gone in sorted(_changed(root, commit).items())
        if _is_code(path, code)
    }
    return short.decode("ascii").strip(), files


def _unit_base(root: Path, contract_id: str, unit: str) -> str | None:
    """The unit's base: the `head` of its last start of `write-tests`, else of
    its first record, else the short id of `HEAD`. None for a record with no
    `head`. g1.Unreadable with the reason when the progress file or git cannot
    be read."""
    shown = PROGRESS_DIR / f"{contract_id}.yaml"
    records = []
    if (root / shown).exists():
        try:
            records = parse((root / shown).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            why = getattr(exc, "strerror", None) or "cannot be read"
        except Malformed as exc:
            why = str(exc)
        except Exception as exc:  # `!!bool maybe` is a KeyError; deep nesting recurses
            why = g1._ended(exc)
        else:
            why = None
        if why is not None:
            raise g1.Unreadable(f"unreadable progress: {shown.as_posix()} ({why})")
    name = f"{contract_id}/{unit}"
    started = [
        r for r in records if r.item == f"{name}/write-tests" and r.state == "doing"
    ]
    if started:
        return started[-1].head
    for record in records:
        if record.item == name or record.item.startswith(f"{name}/"):
            return record.head
    return _head(root)


def clean_run(root: Path, contract_id: str, unit: str) -> tuple[str, dict] | None:
    """The base and the files of the unit's clean run: its last G3 record, when
    that one reads `clean`, its `base` is a commit id and its `files` maps each
    path to a hash or to null. None else, and when the record file cannot be
    read."""
    try:
        records = g1._existing(root / G3_DIR / f"{contract_id}.yaml")["records"]
    except g1.Unreadable:
        return None
    last = next(
        (
            r
            for r in reversed(records)
            if isinstance(r, dict)
            and r.get("condition") == GATE
            and r.get("unit") == unit
        ),
        None,
    )
    if last is None or last.get("result") != CLEAN:
        return None
    base, files = last.get("base"), last.get("files")
    if not (isinstance(base, str) and _COMMIT.fullmatch(base)):
        return None
    if not isinstance(files, dict) or not all(
        isinstance(path, str)
        and (held is None or (isinstance(held, str) and bool(_HASH.fullmatch(held))))
        for path, held in files.items()
    ):
        return None
    return base, files


def green_refusal(root: Path, feature_id: str, unit: str) -> str | None:
    """The line that refuses a done of the unit's `green` task; None when the
    unit's clean run is current, or G3 is not active for the feature, which
    starts no git."""
    config = g1.read_config(root)
    if not is_active(config, feature_id):
        return None
    try:
        read_declaration(root)
    except g1.Unreadable as exc:
        return _line(GREEN_CONFIG.format(unit=unit, fault=exc))
    record = clean_run(root, feature_id, unit)
    if record is None:
        return _line(NO_CLEAN_RUN.format(unit=unit))
    base, held = record
    try:
        _, files = read_change(root, base, _code(config))
    except g1.Unreadable as exc:
        return _line(GREEN_UNREAD.format(unit=unit, reason=exc))
    differing = [
        path
        for path in held.keys() | files.keys()
        if path not in held or path not in files or held[path] != files[path]
    ]
    if differing:
        return _line(STALE_RUN.format(unit=unit, file=min(differing)))
    return None


def _start(argv: list[str], root: Path, stderr: int) -> subprocess.CompletedProcess:
    """One declared command, started in the root with no shell, no input, no
    window and no time limit, its stdout captured as bytes."""
    return subprocess.run(
        argv,
        cwd=root,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=stderr,
        creationflags=g1.NO_WINDOW,
    )


def _judge(
    root: Path,
    condition: str,
    entry: dict,
    ran: dict,
    failures: dict,
    started: dict,
) -> str | None:
    """Message 1 or 2 of a condition with a verify command; None when the
    command passes. `ran` holds what each verify command ended on, so none
    starts twice. `failures` gains, by its argv, the output of a command that
    failed the condition, or why it could not start. `started` gains, by its
    argv, the record's entry of a verify command that started, and in it each
    condition it was run for."""
    pin = entry["pin"]
    found = None
    if "version" in pin:
        if "version" in entry:
            try:
                printed = _start(entry["version"], root, subprocess.DEVNULL).stdout
            except (OSError, ValueError) as exc:  # a NUL or an unencodable word
                failures.setdefault(tuple(entry["version"]), g1._reason(exc))
                return COMMAND_FAILED.format(
                    condition=condition, command=" ".join(entry["version"])
                )
            match = _VERSION.search(printed)
            found = match[0].decode("ascii") if match else None
        if found != pin["version"]:
            return WRONG_VERSION.format(
                condition=condition,
                tool=pin["tool"],
                found=found or "unknown",
                version=pin["version"],
            )
    argv = tuple(entry["verify"])
    if argv not in ran:
        try:
            result = _start(entry["verify"], root, subprocess.STDOUT)
        except (OSError, ValueError) as exc:
            ran[argv] = g1._reason(exc)
        else:
            ran[argv] = result.stdout if result.returncode != 0 else None
            version = {} if found is None else {"version": found}
            started[argv] = {
                "command": " ".join(argv),
                "conditions": [],
                "tool": pin["tool"],
                **version,
            }
    if argv in started:
        started[argv]["conditions"].append(condition)
    if ran[argv] is None:
        return None
    failures.setdefault(argv, ran[argv])
    return COMMAND_FAILED.format(condition=condition, command=" ".join(argv))


def run_conditions(
    root: Path, entries: dict[str, dict], started: dict | None = None
) -> tuple[dict[str, str], list[str], list[bytes | str]]:
    """Each condition's status, the lines of the conditions in their order,
    and each failure to show, once, in the order the commands first failed a
    condition. `started` gains the record's entry of each verify command that
    started, in the order the commands started."""
    statuses: dict[str, str] = {}
    lines: list[str] = []
    ran: dict[tuple, bytes | str | None] = {}
    failures: dict[tuple, bytes | str] = {}
    started = {} if started is None else started
    for condition, entry in entries.items():
        if "none" in entry:
            declared = _named(entry["none"])
            statuses[condition] = g1.DONE if declared else g1.FAILED
            lines.append(
                DECLARED_NONE.format(condition=condition, reason=entry["none"])
                if declared
                else NO_REASON.format(condition=condition)
            )
            continue
        unexplained = [
            LEFT_OUT.format(condition=condition, path=left["path"])
            for left in entry.get("left_out", [])
            if not _named(left.get("reason"))
        ]
        lines += unexplained
        if "verify" not in entry:
            message = NO_COMMAND.format(condition=condition)
            statuses[condition] = g1.FAILED if unexplained else g1.TO_DO
        else:
            message = _judge(root, condition, entry, ran, failures, started)
            statuses[condition] = g1.FAILED if unexplained or message else g1.DONE
        if message:
            lines.append(message)
    return statuses, lines, list(failures.values())


def _line(text: str) -> str:
    """The text as one line: each line break one space."""
    return "".join(
        bare if bare == part else f"{bare} "
        for part in text.splitlines(keepends=True)
        for bare in part.splitlines()
    )


def _say(text: str, stream) -> None:
    """Print the text as one line: each line break one space, and a character
    the stream's encoding cannot hold as its backslash escape."""
    encoding = getattr(stream, "encoding", None) or "utf-8"
    print(
        _line(text).encode(encoding, "backslashreplace").decode(encoding, "replace"),
        file=stream,
    )


def _show(failure: bytes | str) -> None:
    """A failed command's output byte for byte, with a line break added to a
    last line that has none; the reason of a command that could not start, as a
    line."""
    if isinstance(failure, str):
        _say(failure, sys.stdout)
        return
    sys.stdout.flush()  # the lines printed so far stand before these bytes
    sys.stdout.buffer.write(failure)
    if failure and not failure.endswith(b"\n"):
        sys.stdout.buffer.write(b"\n")
    sys.stdout.buffer.flush()


def _report(
    title: str,
    statuses: dict[str, str],
    lines: list[str],
    failures: list[bytes | str],
) -> bool:
    """Print a run: the title when all three read `done`, the conditions'
    lines, each failure and the statuses. Whether all three read `done`."""
    green = all(held == g1.DONE for held in statuses.values())
    if green:
        _say(title, sys.stdout)
    for line in lines:
        _say(line, sys.stdout)
    for failure in failures:
        _show(failure)
    _say(
        ", ".join(f"{condition} {held}" for condition, held in statuses.items()),
        sys.stdout,
    )
    return green


def _dump(doc) -> str:
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True)


def _appended(before: bytes, record: dict, grown: dict) -> bytes | None:
    """The record file's bytes with the record after them, at the indent of the
    list they end on; None when that does not read as `grown`, as after a list
    in brackets or with no file."""
    newline = "\r\n" if b"\r\n" in before else "\n"
    try:
        doc = yaml.compose(before.decode("utf-8"), Loader=yaml.SafeLoader)
        records = next(value for key, value in doc.value if key.value == "records")
        if records.flow_style:
            return None
        indent = " " * records.start_mark.column
        added = "".join(
            f"{indent}{line}{newline}"
            for line in _dump([record]).rstrip("\n").split("\n")
        )
        gap = "" if before.endswith(b"\n") else newline
        data = before + (gap + added).encode("utf-8")
        return data if yaml.safe_load(data.decode("utf-8")) == grown else None
    except Exception:  # whatever it ends on, the file is written whole instead
        return None


def _append(path: Path, record: dict) -> None:
    """Add the record to the record file, the records before it kept.
    g1.Unreadable with the reason when the file cannot be used, which is then
    left as it is, or cannot be written."""
    doc = g1._existing(path)
    grown = {**doc, "records": [*doc["records"], record]}
    try:
        before = path.read_bytes() if path.exists() else b""
        data = _appended(before, record, grown) or _dump(grown).encode("utf-8")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except Exception as exc:  # the system's refusal, or a value that no file holds
        raise g1.Unreadable(g1._reason(exc)) from None


def _refuse(line: str) -> int:
    _say(line, sys.stderr)
    return 2


def _check_unit(root: Path, name: str, record: bool) -> int:
    """`g3-check --unit`: the refusals, the unit's change, the run, and with
    `record` its record."""
    contract_id, _, unit = name.partition("/")
    if not contract_id or not unit:
        return _refuse(NOT_A_UNIT.format(value=name))
    contract = g2.read_contract(root, contract_id)
    if contract is None:
        return _refuse(g1._no_contract(contract_id))
    if g2.unit_of(contract, unit) is None:
        return _refuse(NO_UNIT.format(contract=contract_id, unit=unit))
    try:
        entries = read_declaration(root)
    except g1.Unreadable as exc:
        return _refuse(UNREADABLE_CONFIG.format(fault=exc))
    config = g1.read_config(root)
    if not is_active(config, contract_id):
        return _refuse(NOT_ACTIVE.format(contract=contract_id))
    try:
        base = _unit_base(root, contract_id, unit)
        base, files = read_change(root, base, _code(config))
        head = _head(root) if record else None
    except g1.Unreadable as exc:
        return _refuse(
            UNREADABLE_CHANGE.format(name=f"{contract_id}/{unit}", reason=exc)
        )
    path = root / G3_DIR / f"{contract_id}.yaml"
    shown = (G3_DIR / path.name).as_posix()
    if record:
        try:
            g1._existing(path)
        except g1.Unreadable as exc:
            return _refuse(
                UNREADABLE_RECORD.format(contract=contract_id, path=shown, why=exc)
            )

    started: dict[tuple, dict] = {}
    statuses, lines, failures = run_conditions(root, entries, started)
    title = GREEN_UNIT.format(name=f"{contract_id}/{unit}")
    green = _report(title, statuses, lines, failures)
    if record:
        declared = {
            DECLARED_NONE.format(condition=condition, reason=entry["none"])
            for condition, entry in entries.items()
            if _named(entry.get("none"))
        }
        run = {
            "condition": GATE,
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "head": head,
            "unit": unit,
            "result": CLEAN if green else FAILED_RUN,
            "base": base,
            "statuses": statuses,
            "messages": [_line(line) for line in lines if line not in declared],
            "commands": list(started.values()),
            "files": files,
        }
        try:
            _append(path, run)
        except g1.Unreadable as exc:
            sys.stdout.flush()
            return _refuse(
                UNWRITTEN_RECORD.format(contract=contract_id, path=shown, why=exc)
            )
        _say(RECORDED.format(path=shown), sys.stdout)
    return 0 if green else 1


def main_g3_check(args) -> int:
    """`taskcontract g3-check`: the messages, then each failed command's own
    output, then the three statuses, and with `--record` the record file. Exit
    0 when all three read `done`, with `g3-green:` first; 1 when they do not; 2
    when the call is refused or the record cannot be written. The working
    directory is the repository."""
    root = Path(".")
    if args.unit is not None:
        return _check_unit(root, args.unit, args.record)
    if args.record:
        return _refuse(RECORD_NEEDS_UNIT)
    try:
        entries = read_declaration(root)
    except g1.Unreadable as exc:
        return _refuse(UNREADABLE_CONFIG.format(fault=exc))
    return 0 if _report(GREEN, *run_conditions(root, entries)) else 1
