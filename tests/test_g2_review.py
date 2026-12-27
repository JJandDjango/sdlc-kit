"""G2.3 suite: the design review (contract: g2-design-architecture, unit
gd3-design-review; checks SC3.1, SC3.2 and SC3.3).

run: python -m pytest tests/test_g2_review.py -q

What the unit pins:

- `g2-record review {id}` takes the options, the refusals and the exit codes of
  `g1-record review`, over G2.3's 7 items, and appends one G2.3 record to
  .sdlc/g2/{id}.yaml, the file that also holds the red records.
- `g2-check` reads G2.3 from the last review at the current revisions: `done`,
  `failed` with DA301 for each unchecked item, or `to do`. A review of other
  revisions counts as absent, a failed one too.
- the 7 items stand in taskcontract/data/g2-items.yaml, equal to G2's page.
- skills/sdlc/flows/g2.md holds the steps of the review. A live review with a
  person is a manual receipt and has no test here.

Only the G2.3 and G2.5 parts of the state line are read, so G2.1, G2.2 and G2.4
are free to read what their own units build. The fixture has a hard core in
scope, so G2.1 reads `to do` and `g2-check` exits 1 whatever G2.3 reads, and both
declarations say none. Every call runs in process; no test needs git or a tool.

A reader's test first shows `done` or `failed` from a record that reads well,
and only then changes it, so no test passes on a reader that reads every review
as absent.
"""

from __future__ import annotations

import copy
import fnmatch
import hashlib
import json
import re
from pathlib import Path

import pytest
import yaml

import taskcontract
from conftest import write_seat_roster
from taskcontract import g1
from taskcontract.__main__ import main
from taskcontract.g2 import record_red
from taskcontract.progress import head_id

KIT = Path(__file__).resolve().parent.parent
PAGE = KIT / "docs" / "gates" / "G2-design-architecture.md"
FLOW = KIT / "skills" / "sdlc" / "flows" / "g2.md"
PACKAGE = Path(taskcontract.__file__).resolve().parent
ITEMS_FILE = PACKAGE / "data" / "g2-items.yaml"

ID = "apply-discount"
OTHER = "refund-order"
U, OTHER_U = "u1-greet", "u2-other"
FILE, OTHER_FILE = "tests/test_greet.py", "tests/test_other.py"
TEXT, OTHER_TEXT = (
    "def test_one():\n    assert False\n",
    "def test_two():\n    assert False\n",
)
CONFIG = ".sdlc/config.yaml"
CONTRACT = f"specs/{ID}/contract.yaml"
RECORD = f".sdlc/g2/{ID}.yaml"
RECORDED = f"recorded: {RECORD}"
REQUIREMENTS = f"docs/features/{ID}.md"
DESIGN = f"docs/features/{ID}.design.md"
ROSTER = "specs/vocabulary/intake-seat.yaml"
PASSED = "G2.3: the review checks all 7 items"

# G2.3's 7 items as its page ratified them (docs/gates/G2-design-architecture.md).
NAMES = [
    "Why articulated",
    "Alternatives recorded",
    "Consequences name the enforcing artifact",
    "No conflict",
    "Trigger coverage",
    "Structural rules have teeth",
    "Typestate applicability",
]
ALL = "1,2,3,4,5,6,7"
BUT_6 = "1,2,3,4,5,7"
ABSENT = object()  # a key a hand-written record leaves out

STATE = r"(?:done|failed|to do)"
SUMMARY = re.compile(
    rf"{ID}: G2\.1 {STATE}, G2\.2 {STATE}, G2\.3 ({STATE[3:-1]}), "
    rf"G2\.4 {STATE}, G2\.5 ({STATE[3:-1]})"
)


def message(n: int, section: str) -> str:
    """Message 6 of the requirements."""
    return f"G2.3: item {n} {NAMES[n - 1]} is unchecked in {section}"


# --- the fixture repository -------------------------------------------------------


def unit(uid: str, label: str, *sketch: str) -> dict:
    return {
        "unit": label,
        "id": uid,
        "confirmed_by": ["po"],
        "done_means": f"the work of {uid} is done",
        "acceptance_sketch": list(sketch),
    }


UNITS = [
    unit(U, "greet the person by name", "verify that greet names the person (SC1.1)"),
    unit(OTHER_U, "do the other thing", "verify the other thing (SC2.1)"),
]
NAMELESS_UNIT = unit(
    "u3-nameless", "make the thing work", "verify that the thing works"
)
NAMELESS = (
    f"{ID}: DA504 G2.5: u3-nameless names no check; name each check it delivers "
    "in its acceptance_sketch"
)


def document(revision: int, later: str = "") -> str:
    """A feature document: text rows r1 to r<revision>, then the `Ready:` row that
    names r<revision> as the one the contract is derived from."""

    def row(text, by="Ann Lee"):
        return f"| 2026-10-07 | {by} | {text} |\n"

    rows = "".join(row(f"r{n}: the text at r{n}") for n in range(1, revision + 1))
    ready = row(
        f"r{revision + 1}: Ready: contract `{ID}` validates ready-green, "
        f"derived from r{revision}",
        by="intake",
    )
    return (
        f"# {ID} - A fixture feature\n\n| Date | Revised By | Changes |\n| :-- | :-- | :-- |\n"
        + rows
        + ready
        + (row(later) if later else "")
        + "\n## Statement\n\nWords.\n"
    )


NO_READY = "# t\n\n| Date | Revised By | Changes |\n| :-- | :-- | :-- |\n| d | A | r5: text |\n"


def items(unchecked: dict | None = None) -> list[dict]:
    """The `items` of a G2.3 record: the 7, each checked but the ones `unchecked`
    maps to a section."""
    unchecked = unchecked or {}
    held = []
    for n, name in enumerate(NAMES, start=1):
        entry = {"n": n, "name": name, "checked": n not in unchecked}
        if n in unchecked:
            entry["section"] = unchecked[n]
        held.append(entry)
    return held


def written(unchecked: dict | None = None, **keys) -> dict:
    """A G2.3 record as the writer writes it for the fixture's pair, with each
    given key changed, or left out when it is ABSENT."""
    record = {
        "condition": "G2.3",
        "at": "2026-12-26T09:40:02Z",
        "head": "3f2a1b0",
        "by": "Ann Lee",
        "seat": "engineer",
        "requirements": "r5",
        "design": "r4",
        "items": items(unchecked),
    }
    for key, value in keys.items():
        if value is ABSENT:
            record.pop(key, None)
        else:
            record[key] = value
    return record


def proof(uid=U, file=FILE, text=TEXT) -> dict:
    """What the red run hands to `record_red` for a test file holding `text`."""
    return {
        "unit": uid,
        "base": "3f2a1b0",
        "file": file,
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "tests": [{"name": "test_one", "checks": [], "result": "red"}],
        "receipts": [],
    }


def red(uid=U, file=FILE, text=TEXT) -> dict:
    return {
        "condition": "G2.5",
        "at": "2026-12-26T10:00:00Z",
        "head": "3f2a1b0",
        **proof(uid, file, text),
    }


OTHER_RED = (OTHER_U, OTHER_FILE, OTHER_TEXT)


class Repo:
    """One repository at <tmp>/repo with G2 active: the working directory."""

    def __init__(self, tmp: Path, monkeypatch):
        self.root = tmp / "repo"
        self.root.mkdir()
        write_seat_roster(self.root, values=("po", "engineer"))
        self.config()
        self.contract()
        self.dump(
            "specs/components.yaml",
            {
                "version": 1,
                "components": [
                    {
                        "id": "greeter",
                        "paths": ["greeter/"],
                        "hard_core": True,
                        "oracle": "concurrency",
                        "model": "specs/models/greeter.tla",
                        "model_config": "specs/models/greeter.cfg",
                        "checker": "tlc",
                    }
                ],
            },
        )
        self.dump(
            "specs/boundaries.yaml",
            {"version": 1, "trust_boundaries": [], "public_contracts": []},
        )
        self.write(REQUIREMENTS, document(5))
        self.write(DESIGN, document(4))
        self.write(FILE, TEXT)
        self.write(OTHER_FILE, OTHER_TEXT)
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp))
        monkeypatch.chdir(self.root)

    def write(self, rel: str, text) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        return path

    def dump(self, rel: str, doc) -> Path:
        return self.write(rel, yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))

    def remove(self, rel: str) -> None:
        (self.root / rel).unlink()

    def config(self, gates=("G0", "G2"), exempt=("another-feature",)) -> None:
        self.dump(CONFIG, {"active_gates": list(gates), "g2": {"exempt": list(exempt)}})

    def contract(self, *more: dict, origin="human-request", drop=()) -> None:
        doc = {
            "id": ID,
            "title": "A fixture feature",
            "intent": "A contract with a scope of its own and enough words to pass the door.",
            "scope": ["greeter/"],
            "non_goals": ["nothing beyond the scope"],
            "decomposition": [*UNITS, *more],
            "dependencies": [],
            "entities": [],
            "provenance": {"origin": origin, "ref": REQUIREMENTS},
        }
        self.dump(CONTRACT, {k: v for k, v in doc.items() if k not in drop})

    def put(self, *records) -> None:
        """Write the record file by hand: these records and no other."""
        self.dump(RECORD, {"records": list(records)})

    def records(self) -> list[dict]:
        assert (self.root / RECORD).is_file(), f"no record file at {RECORD}"
        return yaml.safe_load((self.root / RECORD).read_text(encoding="utf-8"))[
            "records"
        ]

    def last(self) -> dict:
        return self.records()[-1]

    def files(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }


@pytest.fixture
def repo(tmp_path, monkeypatch) -> Repo:
    return Repo(tmp_path, monkeypatch)


# --- driving the CLI ----------------------------------------------------------------


def cli(capsys, *argv):
    """One taskcontract command in this process: (exit code, stdout, stderr). A
    command the parser does not hold fails here, by name."""
    words = [str(arg) for arg in argv]
    capsys.readouterr()
    try:
        code = main(words)
    except SystemExit:  # argparse refused the words themselves
        code = None
    out, err = capsys.readouterr()
    assert code is not None, (
        f"taskcontract does not take `{' '.join(words[:3])}`: "
        f"{(err.strip().splitlines() or ['no line'])[-1]}"
    )
    return code, out, err


def review(capsys, *args, feature: str = ID):
    return cli(capsys, "g2-record", "review", feature, *args)


def signed(capsys, *args, by: str = "Ann Lee", seat: str = "engineer"):
    return review(capsys, "--by", by, "--seat", seat, *args)


def passing(capsys):
    return signed(capsys, "--checked", ALL)


def drawn(capsys):
    """The design's drawn call."""
    return signed(capsys, "--checked", "1,2,3,4,5,7", "--unchecked", "6=Constraints")


def check(repo: Repo, capsys, *extra: str):
    return cli(capsys, "g2-check", ID, "--root", repo.root, *extra)


def reads(
    repo: Repo, capsys, g2_3: str, *messages: str, g2_5: str = "to do", after=()
) -> None:
    """G2.3 and G2.5 read these states, under these DA301 messages, then the
    `after` lines, and no other line; `g2-check` exits 1."""
    code, out, err = check(repo, capsys)
    assert (code, err) == (1, ""), (code, out, err)
    lines = out.splitlines()
    found = SUMMARY.fullmatch(lines[-1])
    assert found, out
    assert (found[1], found[2]) == (g2_3, g2_5), out
    assert lines[:-1] == [*(f"{ID}: DA301 {m}" for m in messages), *after]


def refused(repo: Repo, capsys, words, line: str, feature: str = ID) -> None:
    """Exit 2, nothing on stdout, this one line on stderr, and every file under
    the root keeps every byte."""
    before = repo.files()
    assert review(capsys, *words, feature=feature) == (2, "", line + "\n")
    assert repo.files() == before, "a refused call wrote under the root"


def refused_with_and_without_a_record(
    repo: Repo, capsys, words, line: str, feature: str = ID
) -> None:
    refused(repo, capsys, words, line, feature)
    assert not (repo.root / RECORD).exists(), "a refused call made the record file"
    repo.put(red())
    refused(repo, capsys, words, line, feature)


# === SC3.1: an answer from a person for each of the 7 items =========================


def test_sc3_1_a_review_that_checks_all_7_items_prints_its_line_and_exits_0(
    repo, capsys
):
    assert passing(capsys) == (0, f"{PASSED}\n{RECORDED}\n", "")
    assert [r["condition"] for r in repo.records()] == ["G2.3"]


def test_sc3_1_the_record_holds_the_name_the_seat_and_both_revisions(repo, capsys):
    assert passing(capsys)[0] == 0
    record = repo.last()
    assert list(record) == [
        "condition",
        "at",
        "head",
        "by",
        "seat",
        "requirements",
        "design",
        "items",
    ]
    assert record["condition"] == "G2.3"
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", record["at"])
    assert record["head"] == head_id(repo.root)
    assert (record["by"], record["seat"]) == ("Ann Lee", "engineer")
    assert (record["requirements"], record["design"]) == ("r5", "r4")


def test_sc3_1_the_record_holds_one_answer_for_each_of_the_7_items(repo, capsys):
    assert signed(capsys, "--checked", " 7, 6 ,5,4,3,2 , 1 ") == (
        0,
        f"{PASSED}\n{RECORDED}\n",
        "",
    )
    held = repo.last()["items"]
    assert held == items()
    assert all(list(entry) == ["n", "name", "checked"] for entry in held)


@pytest.mark.parametrize("requirements, design", [(7, 2), (12, 12)])
def test_sc3_1_the_revisions_are_the_ones_the_contract_is_from(
    repo, capsys, requirements, design
):
    """A later text row moves a document on; the contract did not."""
    repo.write(REQUIREMENTS, document(requirements, later="r99: a later text"))
    repo.write(DESIGN, document(design, later="r98: a later text"))
    assert passing(capsys)[0] == 0
    assert (repo.last()["requirements"], repo.last()["design"]) == (
        f"r{requirements}",
        f"r{design}",
    )
    reads(repo, capsys, "done")


def test_sc3_1_a_feature_with_one_document_records_requirements_alone(repo, capsys):
    repo.remove(DESIGN)
    assert passing(capsys) == (0, f"{PASSED}\n{RECORDED}\n", "")
    assert list(repo.last()) == [
        "condition",
        "at",
        "head",
        "by",
        "seat",
        "requirements",
        "items",
    ]
    assert repo.last()["requirements"] == "r5"
    reads(repo, capsys, "done")


@pytest.mark.parametrize(
    "given, kept, seat",
    [
        ("  Ann Lee\t", "Ann Lee", "po"),
        ("Zo\u00eb \u00d3 N\u00e9ill", "Zo\u00eb \u00d3 N\u00e9ill", "engineer"),
        ("null", "null", "engineer"),
    ],
    ids=["outer-space-cut", "not-ascii", "yamls-null-stays-text"],
)
def test_sc3_1_the_name_is_kept_as_written_and_the_file_is_utf8_with_lf(
    repo, capsys, given, kept, seat
):
    assert signed(capsys, "--checked", ALL, by=given, seat=seat)[0] == 0
    assert (repo.last()["by"], repo.last()["seat"]) == (kept, seat)
    text = (repo.root / RECORD).read_bytes()
    assert b"\r" not in text and text.endswith(b"\n")
    text.decode("utf-8")
    reads(repo, capsys, "done")


def test_sc3_1_the_items_file_holds_the_pages_7_items_and_ships_with_the_package():
    page = PAGE.read_text(encoding="utf-8")
    section = page.split("### G2.3 review checklist", 1)[1].split("\n### ", 1)[0]
    ratified = [
        (int(n), name)
        for n, name in re.findall(
            r"^(\d+)\. \*\*(.+?)\*\*", section, flags=re.MULTILINE
        )
    ]
    assert ratified == list(enumerate(NAMES, start=1)), "the page's checklist changed"
    assert ITEMS_FILE.is_file(), "the package holds no data/g2-items.yaml"
    assert yaml.safe_load(ITEMS_FILE.read_text(encoding="utf-8")) == {
        "items": [{"n": n, "name": name} for n, name in ratified]
    }
    project = (KIT / "pyproject.toml").read_text(encoding="utf-8")
    table = project.split("[tool.setuptools.package-data]", 1)[1].split("\n[", 1)[0]
    assert any(
        fnmatch.fnmatchcase("data/g2-items.yaml", p)
        for p in re.findall(r'"([^"]+)"', table)
    )


# --- the calls the writer cannot use: the words ---------------------------------------


def not_named(n):
    return f"item {n} is not named; a review names each of the 7 items once"


def repeated(n):
    return f"item {n} is named more than once; a review names each of the 7 items once"


def no_number(text):
    return f"--checked holds {text!r}, which is no item number from 1 to 7"


def no_pair(text):
    return (
        f"--unchecked {text!r} is no <n>=<section> pair on one line with an item number "
        "from 1 to 7"
    )


def no_section(text):
    return f"--unchecked {text!r} names no section"


ITEMS_REFUSED = [
    pytest.param([], not_named(1), id="no-item-named"),
    pytest.param(["--checked", BUT_6], not_named(6), id="item-6-left-out"),
    pytest.param(["--checked", "1," + ALL], repeated(1), id="a-repeat-in-checked"),
    pytest.param(
        ["--checked", ALL, "--unchecked", "6=Constraints"],
        repeated(6),
        id="item-6-in-both-flags",
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "6=Constraints", "--unchecked", "6=Risks"],
        repeated(6),
        id="a-repeat-in-unchecked",
    ),
    pytest.param(["--checked", ALL + ",8"], no_number("8"), id="item-8"),
    pytest.param(
        ["--checked", "1,2,3,4,5,6,7,8,9,10,11"], no_number("8"), id="g1s-11-items"
    ),
    pytest.param(["--checked", "0," + ALL], no_number("0"), id="item-0"),
    pytest.param(["--checked", "1-7"], no_number("1-7"), id="a-range"),
    pytest.param(["--checked", ""], no_number(""), id="an-empty-list"),
    pytest.param(
        ["--checked", ALL, "--unchecked", "8=Risks"],
        no_pair("8=Risks"),
        id="unchecked-item-8",
    ),
    pytest.param(
        ["--checked", ALL, "--unchecked", "0=Risks"],
        no_pair("0=Risks"),
        id="unchecked-item-0",
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "6"], no_pair("6"), id="no-equals-sign"
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "six=Risks"],
        no_pair("six=Risks"),
        id="a-word-for-the-number",
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "6=a\nb"],
        no_pair("6=a\nb"),
        id="a-section-of-two-lines",
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "6="], no_section("6="), id="no-section"
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "6=-"],
        no_section("6=-"),
        id="a-section-of-a-dash",
    ),
    pytest.param(
        ["--checked", BUT_6, "--unchecked", "6=\u200b"],
        no_section("6=\u200b"),
        id="a-section-of-a-zero-width-space",
    ),
    pytest.param(
        ["--checked", ALL, "--checked", ALL],
        "--checked is given 2 times; a review takes one list",
        id="two-lists",
    ),
    # as g1-record review refuses it; the line shows the argument as ascii() prints it
    pytest.param(
        ["--checked", ALL + "\n"],
        r"--checked '1,2,3,4,5,6,7\n' holds a line break",
        id="a-line-break-in-checked",
    ),
]


@pytest.mark.parametrize("words, line", ITEMS_REFUSED)
def test_sc3_1_a_review_that_does_not_name_each_of_the_7_items_once_is_refused(
    repo, capsys, words, line
):
    refused_with_and_without_a_record(
        repo, capsys, ["--by", "Ann Lee", "--seat", "engineer", *words], f"{ID}: {line}"
    )


def signer(by=("Ann Lee",), seat=("engineer",)) -> list[str]:
    return [
        *(w for name in by for w in ("--by", name)),
        *(w for one in seat for w in ("--seat", one)),
        "--checked",
        ALL,
    ]


def times(flag, count):
    return f"{flag} is given {count} times; a review takes it once"


def no_person(text):
    return f"--by {text!r} names no person"


def no_seat(text):
    return f"--seat {text!r} is no value of the ratified intake-seat term"


SIGNER_REFUSED = [
    pytest.param(signer(by=()), times("--by", 0), id="no-by"),
    pytest.param(signer(seat=()), times("--seat", 0), id="no-seat"),
    pytest.param(signer(by=("Ann Lee", "Bo Chen")), times("--by", 2), id="by-twice"),
    pytest.param(signer(seat=("po", "po")), times("--seat", 2), id="seat-twice"),
    pytest.param(signer(by=("",)), no_person(""), id="by-empty"),
    pytest.param(signer(by=("   ",)), no_person("   "), id="by-of-spaces"),
    pytest.param(
        signer(by=("...",)), no_person("..."), id="by-with-no-letter-or-digit"
    ),
    pytest.param(signer(by=("Ann\nLee",)), no_person("Ann\nLee"), id="by-of-two-lines"),
    pytest.param(signer(seat=("boss",)), no_seat("boss"), id="an-unknown-seat"),
    pytest.param(signer(seat=("PO",)), no_seat("PO"), id="a-seat-in-capitals"),
    pytest.param(signer(seat=("",)), no_seat(""), id="an-empty-seat"),
]


@pytest.mark.parametrize("words, line", SIGNER_REFUSED)
def test_sc3_1_a_review_with_no_named_person_or_no_known_seat_is_refused(
    repo, capsys, words, line
):
    refused_with_and_without_a_record(repo, capsys, words, f"{ID}: {line}")


# (what is done to the repository, the line's words after `{id}: `)
CALL_REFUSED = [
    pytest.param(
        lambda r: r.config(gates=("G0",)), "G2 is not active", id="g2-no-active-gate"
    ),
    pytest.param(lambda r: r.config(exempt=(ID,)), "G2 is not active", id="exempt"),
    pytest.param(
        lambda r: r.contract(origin="g8-escape"),
        "G2 is not active",
        id="born-of-an-escape",
    ),
    pytest.param(
        lambda r: r.contract(origin="g9-maintenance"),
        "G2 is not active",
        id="born-of-maintenance",
    ),
    pytest.param(
        lambda r: r.contract(drop=("scope",)),
        f"the contract's scope cannot be read at {CONTRACT}",
        id="no-scope",
    ),
    pytest.param(
        lambda r: r.write(CONTRACT, "id: [apply-discount\n"),
        f"the contract's scope cannot be read at {CONTRACT}",
        id="contract-no-yaml",
    ),
    pytest.param(
        lambda r: r.remove(REQUIREMENTS),
        f"no feature document at {REQUIREMENTS}",
        id="no-feature-document",
    ),
    pytest.param(
        lambda r: r.write(REQUIREMENTS, NO_READY),
        f'{REQUIREMENTS} holds no "Ready:" row that names a revision',
        id="requirements-with-no-ready-row",
    ),
    pytest.param(
        lambda r: r.write(DESIGN, NO_READY),
        f'{DESIGN} holds no "Ready:" row that names a revision',
        id="design-with-no-ready-row",
    ),
    pytest.param(
        lambda r: r.remove(ROSTER),
        f"no ratified intake-seat term at {ROSTER}",
        id="no-seat-term",
    ),
    pytest.param(
        lambda r: write_seat_roster(r.root, status="draft", values=("po", "engineer")),
        f"no ratified intake-seat term at {ROSTER}",
        id="a-draft-seat-term",
    ),
    pytest.param(
        lambda r: r.write(CONFIG, "active_gates: G2\n"),
        f"{CONFIG} cannot be read: active_gates is no list of text",
        id="config-that-cannot-be-read",
    ),
]


@pytest.mark.parametrize("break_it, line", CALL_REFUSED)
def test_done_means_a_call_the_writer_cannot_use_is_refused_with_one_line(
    repo, capsys, break_it, line
):
    break_it(repo)
    refused_with_and_without_a_record(repo, capsys, signer(), f"{ID}: {line}")


def test_done_means_a_config_that_is_no_yaml_is_refused_in_the_kits_line(repo, capsys):
    repo.write(CONFIG, "active_gates: [unclosed\n")
    line = g1.config_refusal(repo.root, ID)
    assert line and line.startswith(f"{ID}: {CONFIG} cannot be read: ")
    refused_with_and_without_a_record(repo, capsys, signer(), line)


def test_done_means_an_id_with_no_contract_is_refused(repo, capsys):
    refused(
        repo,
        capsys,
        signer(),
        f"{OTHER}: no contract at specs/{OTHER}/contract.yaml",
        feature=OTHER,
    )
    assert not (repo.root / ".sdlc" / "g2" / f"{OTHER}.yaml").exists()


@pytest.mark.parametrize(
    "text, reason",
    [
        (b"- condition: G2.5\n", "not a mapping"),
        (b"", "not a mapping"),
        (b"records: none\n", "records is not a list"),
        (b"records:\n  - condition: [G2.5\n", "YAML error at line 3"),
        (b"\xff\xfe\x00", "cannot be read"),
    ],
    ids=["a-yaml-list", "an-empty-file", "records-is-no-list", "no-yaml", "not-utf8"],
)
def test_done_means_a_record_file_that_cannot_be_read_is_refused_and_kept(
    repo, capsys, text, reason
):
    """The file holds the red records: a review never writes over it."""
    repo.write(RECORD, text)
    refused(
        repo,
        capsys,
        signer(),
        f"taskcontract g2-record: unreadable record: {RECORD} ({reason})",
    )


# === SC3.2: an unchecked item fails G2.3 =============================================


def test_sc3_2_an_unchecked_item_prints_message_6_records_its_section_and_exits_1(
    repo, capsys
):
    assert drawn(capsys) == (1, f"{message(6, 'Constraints')}\n{RECORDED}\n", "")
    held = repo.last()["items"]
    assert held == items({6: "Constraints"})
    assert list(held[5]) == ["n", "name", "checked", "section"]
    reads(repo, capsys, "failed", message(6, "Constraints"))


def test_sc3_2_each_unchecked_item_is_a_da301_line_by_item_number(repo, capsys):
    messages = [
        message(2, "Scope"),
        message(3, "a=b: c"),
        message(7, "Risks  and cost"),
    ]
    assert signed(
        capsys,
        "--unchecked",
        "7=Risks  and cost",
        "--checked",
        "1,4,5,6",
        "--unchecked",
        " 2 =\tScope ",
        "--unchecked",
        "3=a=b: c",
    ) == (1, "".join(f"{m}\n" for m in messages) + f"{RECORDED}\n", "")
    assert repo.last()["items"] == items(
        {2: "Scope", 3: "a=b: c", 7: "Risks  and cost"}
    )
    before = repo.files()
    reads(repo, capsys, "failed", *messages)
    assert repo.files() == before, "g2-check wrote under the root"


def test_sc3_2_a_review_with_every_item_unchecked_takes_no_checked_flag(repo, capsys):
    words = [w for n in range(1, 8) for w in ("--unchecked", f"{n}=Scope")]
    messages = [message(n, "Scope") for n in range(1, 8)]
    assert signed(capsys, *words) == (
        1,
        "".join(f"{m}\n" for m in messages) + f"{RECORDED}\n",
        "",
    )
    reads(repo, capsys, "failed", *messages)


def test_sc3_2_the_json_envelope_holds_one_da301_finding_for_each_unchecked_item(
    repo, capsys
):
    assert (
        signed(
            capsys,
            "--checked",
            "1,3,4,5,7",
            "--unchecked",
            "6=Constraints",
            "--unchecked",
            "2=Scope",
        )[0]
        == 1
    )
    code, out, err = check(repo, capsys, "--json")
    assert (code, err) == (1, "")
    answer = json.loads(out)
    assert set(answer) == {"note", "findings"}
    assert "G2.3 failed" in answer["note"]
    assert answer["findings"] == [
        {
            "feature": ID,
            "condition": "G2.3",
            "rule": "DA301",
            "message": message(2, "Scope"),
        },
        {
            "feature": ID,
            "condition": "G2.3",
            "rule": "DA301",
            "message": message(6, "Constraints"),
        },
    ]


def test_sc3_2_the_da301_lines_stand_before_g2_5s_lines(repo, capsys):
    repo.contract(NAMELESS_UNIT)
    assert drawn(capsys)[0] == 1
    reads(
        repo,
        capsys,
        "failed",
        message(6, "Constraints"),
        g2_5="failed",
        after=[NAMELESS],
    )


def test_sc3_2_a_later_review_that_checks_every_item_clears_a_failed_one(repo, capsys):
    assert drawn(capsys)[0] == 1
    reads(repo, capsys, "failed", message(6, "Constraints"))
    assert passing(capsys)[0] == 0
    reads(repo, capsys, "done")
    assert [r["condition"] for r in repo.records()] == ["G2.3", "G2.3"]
    assert repo.records()[0]["items"] == items({6: "Constraints"})


def test_sc3_2_a_later_review_with_an_unchecked_item_fails_a_done_one(repo, capsys):
    assert passing(capsys)[0] == 0
    reads(repo, capsys, "done")
    assert signed(capsys, "--checked", "1,2,4,5,6,7", "--unchecked", "3=Scope")[0] == 1
    reads(repo, capsys, "failed", message(3, "Scope"))


# === SC3.3: a review of other revisions counts as absent =============================


@pytest.mark.parametrize(
    "doc, revision, key",
    [
        (REQUIREMENTS, 6, "requirements"),
        (DESIGN, 5, "design"),
    ],
    ids=["the-requirements-move", "the-design-moves"],
)
@pytest.mark.parametrize("unchecked", [False, True], ids=["passed", "failed"])
def test_sc3_3_a_review_of_an_older_revision_of_one_document_alone_counts_as_absent(
    repo, capsys, doc, revision, key, unchecked
):
    """A failed review too: it reads `to do`, not `failed`."""
    if unchecked:
        assert drawn(capsys)[0] == 1
        reads(repo, capsys, "failed", message(6, "Constraints"))
    else:
        assert passing(capsys)[0] == 0
        reads(repo, capsys, "done")
    repo.write(doc, document(revision))
    reads(repo, capsys, "to do")
    assert passing(capsys)[0] == 0
    assert repo.last()[key] == f"r{revision}"
    reads(repo, capsys, "done")


@pytest.mark.parametrize(
    "key, named",
    [
        ("requirements", "r4"),
        ("design", "r3"),
        ("requirements", "r6"),
        ("design", "R4"),
        ("requirements", "r05"),
        ("requirements", 5),
        ("requirements", ABSENT),
        ("design", ABSENT),
    ],
    ids=[
        "older-requirements",
        "older-design",
        "later-requirements",
        "a-capital",
        "a-leading-zero",
        "a-number",
        "no-requirements",
        "no-design-for-a-pair",
    ],
)
def test_sc3_3_a_record_that_names_other_revisions_reads_to_do(
    repo, capsys, key, named
):
    repo.put(written())
    reads(repo, capsys, "done")
    repo.put(written(**{key: named}))
    reads(repo, capsys, "to do")


def test_sc3_3_the_last_review_of_the_current_documents_is_read_past_a_later_older_one(
    repo, capsys
):
    older = {"requirements": "r3"}
    repo.put(written(), written({6: "Constraints"}, **older))
    reads(repo, capsys, "done")
    repo.put(written({6: "Constraints"}), written(**older))
    reads(repo, capsys, "failed", message(6, "Constraints"))


@pytest.mark.parametrize("doc", [REQUIREMENTS, DESIGN], ids=["requirements", "design"])
def test_sc3_3_a_review_reads_to_do_once_a_document_names_no_revision(
    repo, capsys, doc
):
    assert passing(capsys)[0] == 0
    reads(repo, capsys, "done")
    repo.write(doc, NO_READY)
    reads(repo, capsys, "to do")


def test_sc3_3_a_review_that_names_a_design_does_not_count_once_there_is_none(
    repo, capsys
):
    assert passing(capsys)[0] == 0
    reads(repo, capsys, "done")
    repo.remove(DESIGN)
    reads(repo, capsys, "to do")


# === done_means: one answer for each item, and only the last review is read ==========


def test_done_means_g2_check_reads_the_last_review_and_still_exits_1_when_it_is_done(
    repo, capsys
):
    repo.put(written({6: "Constraints"}), written())
    reads(repo, capsys, "done")
    code, out, err = check(repo, capsys)
    assert (code, err) == (1, "")
    assert out.startswith(f"{ID}: G2.1 to do, "), "a hard core is in scope"
    repo.put(written(), written({6: "Constraints"}))
    reads(repo, capsys, "failed", message(6, "Constraints"))
    repo.put(written(), red())
    reads(repo, capsys, "done")
    repo.put(written(), written(by=""))
    reads(repo, capsys, "to do")


def test_done_means_g2_check_reads_the_review_and_the_documents_under_root(
    repo, capsys, tmp_path, monkeypatch
):
    assert passing(capsys)[0] == 0
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    before = repo.files()
    reads(repo, capsys, "done")
    assert repo.files() == before, "g2-check wrote under the root"
    assert list(elsewhere.iterdir()) == []


def test_done_means_the_items_of_a_record_count_in_any_order(repo, capsys):
    repo.put(written(items=items({2: "Scope", 7: "Risks"})[::-1]))
    reads(repo, capsys, "failed", message(2, "Scope"), message(7, "Risks"))
    repo.put(written(items=items()[::-1]))
    reads(repo, capsys, "done")


def change(**keys):
    return lambda record: record.update(keys)


def drop(key):
    return lambda record: record.pop(key)


def item(place: int, /, **keys):
    """Change the entry of the item at that place; ABSENT leaves a key out."""

    def apply(record):
        entry = record["items"][place - 1]
        for key, value in keys.items():
            if value is ABSENT:
                entry.pop(key)
            else:
                entry[key] = value

    return apply


# A record changed by hand so that it holds no signed answer for each of the 7
# items: it counts as no review.
RECORD_AS_ABSENT = [
    pytest.param(drop("by"), id="no-by"),
    pytest.param(change(by="-"), id="by-of-a-dash"),
    pytest.param(change(by="Ann\nLee"), id="by-of-two-lines"),
    pytest.param(change(by=7), id="by-a-number"),
    pytest.param(drop("seat"), id="no-seat"),
    pytest.param(change(seat=" "), id="seat-of-a-space"),
    pytest.param(drop("items"), id="no-items"),
    pytest.param(change(items=[]), id="items-empty"),
    pytest.param(change(items=ALL), id="items-a-text"),
    pytest.param(lambda r: r["items"].pop(), id="six-items"),
    pytest.param(lambda r: r["items"].append(dict(r["items"][2])), id="item-3-twice"),
    pytest.param(
        lambda r: r["items"].append({"n": 8, "name": "Signed", "checked": True}),
        id="an-item-8",
    ),
    pytest.param(item(1, n="1"), id="a-number-as-a-text"),
    pytest.param(item(1, n=True), id="a-boolean-for-item-1"),
    pytest.param(item(6, checked=ABSENT), id="no-checked"),
    pytest.param(item(6, checked="true"), id="checked-a-text"),
    pytest.param(item(6, checked=1), id="checked-a-number"),
    pytest.param(item(6, name=ABSENT), id="no-name"),
    pytest.param(item(6, name="Trigger coverage"), id="another-items-name"),
    pytest.param(item(6, checked=False), id="unchecked-with-no-section"),
    pytest.param(item(6, checked=False, section="-"), id="unchecked-in-a-dash"),
    pytest.param(item(6, checked=False, section=7), id="unchecked-in-a-number"),
]


@pytest.mark.parametrize("edit", RECORD_AS_ABSENT)
def test_done_means_a_record_with_no_signed_answer_for_each_item_counts_as_no_review(
    repo, capsys, edit
):
    repo.put(written())
    reads(repo, capsys, "done")
    record = copy.deepcopy(written())
    edit(record)
    repo.put(record)
    reads(repo, capsys, "to do")


ANOTHER_CONDITION = pytest.mark.parametrize(
    "condition", ["G2.5", "G2.4", ABSENT], ids=["g2-5", "g2-4", "no-condition"]
)


@ANOTHER_CONDITION
def test_done_means_a_later_record_of_another_condition_is_not_read_as_the_review(
    repo, capsys, condition
):
    """It has every key of a review, at the same revisions, with an item unchecked:
    the G2.3 review before it still reads `done`, with no DA301 line."""
    repo.put(written(), written({6: "Constraints"}, condition=condition))
    reads(repo, capsys, "done")


@ANOTHER_CONDITION
def test_done_means_a_record_of_another_condition_alone_is_no_design_review(
    repo, capsys, condition
):
    """It checks every item at the current revisions, and G2.3 reads `to do`."""
    repo.put(written())
    reads(repo, capsys, "done")
    repo.put(written(condition=condition))
    reads(repo, capsys, "to do")


@pytest.mark.parametrize(
    "text",
    [
        b"records: [unclosed\n",
        b"records: none\n",
        b"- a\n",
        b"\xff\xfe\x00",
    ],
    ids=["no-yaml", "records-is-no-list", "a-yaml-list", "not-utf8"],
)
def test_done_means_a_record_file_that_cannot_be_read_counts_as_absent(
    repo, capsys, text
):
    assert passing(capsys)[0] == 0
    reads(repo, capsys, "done")
    repo.write(RECORD, text)
    reads(repo, capsys, "to do")


# === one record file for red records and design reviews ==============================


def test_done_means_a_review_keeps_each_red_record_that_stands_there(repo, capsys):
    before = [red(text="older\n"), red(*OTHER_RED), red()]
    repo.put(*before)
    assert drawn(capsys)[0] == 1
    assert passing(capsys)[0] == 0
    records = repo.records()
    assert records[:3] == before
    assert [r["condition"] for r in records] == ["G2.5"] * 3 + ["G2.3"] * 2


def test_done_means_a_red_record_written_later_keeps_the_review(repo, capsys):
    assert passing(capsys)[0] == 0
    signed_record = repo.last()
    record_red(repo.root, ID, proof())
    record_red(repo.root, ID, proof(*OTHER_RED))
    records = repo.records()
    assert records[0] == signed_record
    assert [r["condition"] for r in records] == ["G2.3", "G2.5", "G2.5"]
    reads(repo, capsys, "done", g2_5="done")


@pytest.mark.parametrize(
    "held, more, g2_5, after",
    [
        ([red()], [], "to do", []),
        ([red(), red(*OTHER_RED)], [], "done", []),
        ([], [NAMELESS_UNIT], "failed", [NAMELESS]),
    ],
    ids=["to-do", "done", "failed"],
)
def test_done_means_a_review_does_not_change_what_g2_check_reads_for_g2_5(
    repo, capsys, held, more, g2_5, after
):
    repo.contract(*more)
    repo.put(*held)
    reads(repo, capsys, "to do", g2_5=g2_5, after=after)
    assert passing(capsys)[0] == 0
    reads(repo, capsys, "done", g2_5=g2_5, after=after)


# === SC3.1: the flow's text ===========================================================

VALIDATE = "`python -m taskcontract validate specs/{id}/contract.yaml --profile ready`"
G2_CHECK = "python -m taskcontract g2-check {id}"
REVIEW = (
    'python -m taskcontract g2-record review {id} --by "{name}" --seat {seat} '
    '--checked {checked} --unchecked {n}="{section}"'
)
NEXT_ITEM = "before the next item is shown"
ASKED_AGAIN = "An item with no answer from the person is asked again, never filled in."
NO_AGENT = (
    "An agent may draft a reading of an item; it never answers one and never signs."
)
ONLY_AFTER = "only after the person has given a name, a seat and the word to sign"
DECLINES = "A person who declines to sign gets no review record"
TRIGGERS = [
    "fixes or changes a public surface or baseline",
    "crosses or creates a trust boundary",
    "designates or de-designates a hard core",
    "fixes a structural rule",
    "is irreversible without a migration",
]


def plain(text: str) -> str:
    """Text for a word-for-word comparison: bold marks dropped, a Markdown link
    cut to its words, whitespace collapsed."""
    text = text.replace("**", "")
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return " ".join(text.split())


def page_items() -> dict[int, str]:
    """G2.3's items as G2's page ratified them: number to plain text."""
    page = PAGE.read_text(encoding="utf-8")
    block = page.split("### G2.3 review checklist", 1)[1].split("\n### ", 1)[0]
    held: dict[int, str] = {}
    number = None
    for line in block.splitlines()[1:]:
        opened = re.match(r"^(\d+)\. (.*)$", line)
        if opened:
            number = int(opened[1])
            held[number] = opened[2]
        elif number is not None and line.startswith(" ") and line.strip():
            held[number] += " " + line.strip()
        else:
            number = None
    return {n: plain(words) for n, words in held.items()}


def flow_text() -> str:
    assert FLOW.is_file(), "skills/sdlc/flows/g2.md is not written"
    return FLOW.read_text(encoding="utf-8")


def steps() -> str:
    block = re.search(r"<instructions>\n(.*?)</instructions>", flow_text(), re.DOTALL)
    assert block, "the flow's steps stand inside one instructions block"
    return block[1]


def item_places(text: str) -> list[int]:
    """Where each of the page's 7 items stands, each on one indented line of its
    own that opens on its number."""
    page = page_items()
    assert sorted(page) == list(range(1, 8)), "the page holds 7 items"
    places = []
    for number in range(1, 8):
        found = [
            m
            for m in re.finditer(rf"^[ \t]+{number}\. .+$", text, re.MULTILINE)
            if plain(m[0]) == f"{number}. {page[number]}"
        ]
        assert len(found) == 1, (
            f"item {number} does not stand once, in the page's words"
        )
        places.append(found[0].start())
    return places


def test_sc3_1_flow_is_a_promptlang_file_for_sdlc_g2():
    text = flow_text()
    assert text.startswith("---\nname: sdlc-flow-g2\ndescription: ")
    for tag in ("purpose", "instructions"):
        assert text.count(f"<{tag}>") == 1 and text.count(f"</{tag}>") == 1, tag
    assert text.index("</purpose>") < text.index("<instructions>")
    assert "`/sdlc g2 {id}`" in text
    assert len(text) < 12_000


def test_sc3_1_flow_starts_the_review_only_on_a_ready_contract_with_g2_active():
    text = steps()
    places = item_places(text)
    assert VALIDATE in text and f"`{G2_CHECK}`" in text
    assert text.index(VALIDATE) < text.index(f"`{G2_CHECK}`") < places[0]
    before = text[: places[0]]
    assert "not ready-green" in before
    assert "`{id}: G2 is not active`" in before
    assert before.count("STOP") >= 2


def test_sc3_1_flow_asks_a_person_the_pages_7_items_one_at_a_time():
    text = steps()
    places = item_places(text)
    assert places == sorted(places)
    words = plain(text)
    for phrase in (
        "7 items",
        "one at a time",
        "checked or unchecked",
        NEXT_ITEM,
        ASKED_AGAIN,
        "docs/features/{id}.md",
        "docs/features/{id}.design.md",
    ):
        assert phrase in words, phrase


def test_sc3_1_flow_holds_the_decision_records_and_the_five_triggers_beside_the_items():
    text = steps()
    assert REVIEW in text, "the review command is not in the flow"
    before = plain(text[: text.index(REVIEW)])
    assert "decision record" in before
    for trigger in TRIGGERS:
        assert trigger in before, trigger


def test_sc3_1_flow_asks_the_section_then_the_name_the_seat_and_the_word_to_sign():
    text = steps()
    item_places(text)
    words = plain(text)
    section = re.search(r"[^.]*item left unchecked[^.]*\.", words)
    assert section and "ASK which section" in section[0], "no section is asked"
    for phrase in (
        "ASK the signer's name and seat",
        "the word to sign",
        NO_AGENT,
        ONLY_AFTER,
        DECLINES,
    ):
        assert phrase in words, phrase
    assert words.index(f"7. {page_items()[7]}") < words.index("item left unchecked")
    assert words.index("item left unchecked") < words.index(
        "ASK the signer's name and seat"
    )
    command = words.index(plain(REVIEW))
    for said_first in ("ASK the signer's name and seat", NO_AGENT, ONLY_AFTER):
        assert words.index(said_first) < command, said_first


def test_sc3_1_flow_records_the_review_and_then_reads_g2_check():
    text = steps()
    places = item_places(text)
    assert REVIEW in [line.strip() for line in text.splitlines()], (
        "the review command stands alone on one line"
    )
    assert flow_text().count("python -m taskcontract g2-record review") == 1
    command = text.index(REVIEW)
    assert places[-1] < command
    assert G2_CHECK in text[command + len(REVIEW) :], "no g2-check after the record"
    words = plain(text)
    for phrase in (
        "one comma-separated list",
        "once for each unchecked item",
        "with no item unchecked the flag is absent",
        "with no item checked `--checked` is absent",
    ):
        assert phrase.lower() in words.lower(), phrase


def test_sc3_1_flow_authors_each_command_as_one_segment():
    text = flow_text()
    commands = re.findall(r"`(python -m [^`]*)`", text) + re.findall(
        r"^[ \t]+(python -m .*)$", text, re.MULTILINE
    )
    assert len(commands) >= 4, "validate, g2-check twice and the review"
    for command in commands:
        for mark in ("|", "&&", ";", "$("):
            assert mark not in command, f"{mark!r} in {command!r}"
    assert text.count("python -m ") == len(commands)
