"""G3: the declaration's reader and `g3-check`.

Contract: g3-implementation. The `g3` block of .sdlc/config.yaml declares
what each of G3.1, G3.2 and G3.3 runs: a `verify` command with its `pin`,
and beside them a `fix` command, a `version` command and the paths left out,
or `none` with a reason. A command is an argv list. A condition takes the
block's entry for it, whole, and with none the entry of the config's `stack`
in data/g3-profiles.yaml.

A block that cannot be used is a config that cannot be read, after any fault
G1 reads in the file. The block's `exempt` and `code` are held to their form
alone.

`g3-check` reads the block whether or not `active_gates` lists `G3`, from the
working directory, and runs the conditions' verify commands there, the same
argv once. It writes no file and starts no program but the declared `verify`
and `version` commands. A condition reads `failed` when its command fails or
cannot start, its tool is at another version than its pin's, or a none or a
left-out path has no reason; else `to do` when it has no command, and `done`
when its command passes or it is declared none. Exit 0 when all three read
`done`, with `g3-green:` first; 1 when they do not; 2 when the config cannot
be read.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

from . import g1

CONDITIONS = ("G3.1", "G3.2", "G3.3")
PROFILES_PATH = Path(__file__).resolve().parent / "data" / "g3-profiles.yaml"

COMMAND_FAILED = "{condition}: {command} failed"
WRONG_VERSION = "{condition}: {tool} is at version {found}, and its pin says {version}"
NO_COMMAND = (
    "{condition}: no command is declared; declare one, or declare none with a reason"
)
NO_REASON = "{condition}: none is declared with no reason"
LEFT_OUT = "{condition}: {path} is left out with no reason"
DECLARED_NONE = "{condition}: declared none: {reason}"
GREEN = "g3-green: the whole tree"
UNREADABLE_CONFIG = "g3-check: .sdlc/config.yaml cannot be read: {fault}"

# A tool's version in what its `version` command prints: the first dotted number.
_VERSION = re.compile(rb"[0-9]+(\.[0-9]+)+")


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
    root: Path, condition: str, entry: dict, ran: dict, failures: dict
) -> str | None:
    """Message 1 or 2 of a condition with a verify command; None when the
    command passes. `ran` holds what each verify command ended on, so none
    starts twice. `failures` gains, by its argv, the output of a command that
    failed the condition, or why it could not start."""
    pin = entry["pin"]
    if "version" in pin:
        found = None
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
            ran[argv] = result.stdout if result.returncode != 0 else None
        except (OSError, ValueError) as exc:
            ran[argv] = g1._reason(exc)
    if ran[argv] is None:
        return None
    failures.setdefault(argv, ran[argv])
    return COMMAND_FAILED.format(condition=condition, command=" ".join(argv))


def run_conditions(
    root: Path, entries: dict[str, dict]
) -> tuple[dict[str, str], list[str], list[bytes | str]]:
    """Each condition's status, the lines of the conditions in their order,
    and each failure to show, once, in the order the commands first failed a
    condition."""
    statuses: dict[str, str] = {}
    lines: list[str] = []
    ran: dict[tuple, bytes | str | None] = {}
    failures: dict[tuple, bytes | str] = {}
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
            message = _judge(root, condition, entry, ran, failures)
            statuses[condition] = g1.FAILED if unexplained or message else g1.DONE
        if message:
            lines.append(message)
    return statuses, lines, list(failures.values())


def _say(text: str, stream) -> None:
    """Print the text as one line: each line break one space, and a character
    the stream's encoding cannot hold as its backslash escape."""
    line = "".join(
        bare if bare == part else f"{bare} "
        for part in text.splitlines(keepends=True)
        for bare in part.splitlines()
    )
    encoding = getattr(stream, "encoding", None) or "utf-8"
    print(
        line.encode(encoding, "backslashreplace").decode(encoding, "replace"),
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


def main_g3_check(args) -> int:
    """`taskcontract g3-check`: the messages, then each failed command's own
    output, then the three statuses. Exit 0 when all three read `done`, with
    `g3-green:` first; 1 when they do not; 2 when the config cannot be read.
    The working directory is the repository."""
    root = Path(".")
    try:
        entries = read_declaration(root)
    except g1.Unreadable as exc:
        _say(UNREADABLE_CONFIG.format(fault=exc), sys.stderr)
        return 2
    statuses, lines, failures = run_conditions(root, entries)
    green = all(held == g1.DONE for held in statuses.values())
    if green:
        _say(GREEN, sys.stdout)
    for line in lines:
        _say(line, sys.stdout)
    for failure in failures:
        _show(failure)
    _say(
        ", ".join(f"{condition} {held}" for condition, held in statuses.items()),
        sys.stdout,
    )
    return 0 if green else 1
