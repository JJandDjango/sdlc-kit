"""G2 refuses a task, and G2 in the tree (contract: g2-design-architecture,
unit gd5-tree-refusal; checks SC5.2 and SC5.3).

run: python -m pytest tests/test_g2_tree.py -q

What the unit pins:

- while G2 is active for a feature and one of G2.1 to G2.4 is not `done`,
  `progress start` and `done` of its tasks, and a `done` that closes a unit or
  the contract, are refused (exit 2, nothing written). The config's own line
  and G1's line stand before it, the red record's two lines after it.
- the tree shows an active G2 with its five conditions as `g2-check` reads
  them, the findings of each one that reads `failed`, and the evidence of the
  design review; its problem lines; and nothing of G2 for a feature it is not
  active for, or with G2 not listed.
- three edges of the declarations: an absolute baseline inside the repository,
  an abuse case's contract in another letter case, a blank `threat_model`.

The fixture repository reads `done` at G2.1 to G2.4 (no component, two empty
lists, a design review that checks the 7 items) and has no red record, so
G2.5 reads `to do`. Each unit's `unit` text is a label and not its id. A test
that expects a refusal also shows the same calls accepted, and a test whose
last word is that nothing shows also shows, on the same repository, that the
gate or the tree reads G2.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from conftest import write_seat_roster
from taskcontract import g1, g2, progress, tree, tree_view
from taskcontract.__main__ import main

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows

ID, OTHER = "apply-discount", "refund-order"
OLD, BOTH, FIX, UPKEEP, IDEA = (
    "old-feature",
    "older-still",
    "fix-bug",
    "keep-up",
    "new-idea",
)
U, OTHER_U = "u1-greet", "u2-other"
CONFIG = ".sdlc/config.yaml"
RECORD = f".sdlc/g2/{ID}.yaml"
DECL = "specs/boundaries.yaml"
COMPONENTS = "specs/components.yaml"
BOUNDARY, API = "payment-webhook", "orders-api"
THREATS = f"specs/threats/{BOUNDARY}.yaml"
BASELINE = "specs/baselines/openapi.yaml"
TO_DO, DOING, DONE, FAILED = "to do", "doing", "done", "failed"
ABSENT = object()  # a key that is left out

CONDITIONS = {
    "G2.1": "Design-level model checking",
    "G2.2": "Breaking-change baseline lock",
    "G2.3": "ADR review",
    "G2.4": "Threat-model existence",
    "G2.5": "Spec-suite red run",
}
ITEMS = [
    "Why articulated",
    "Alternatives recorded",
    "Consequences name the enforcing artifact",
    "No conflict",
    "Trigger coverage",
    "Structural rules have teeth",
    "Typestate applicability",
]
G1_ITEMS = [
    "Testable",
    "Unambiguous",
    "Traceable",
    "Complete over units",
    "Covers the sketch",
    "Consistent",
    "Respects non-goals",
    "Boundary + error paths",
    "Property-spec applicability",
    "Schema presence",
    "Oracle designation answered",
]
KINDS = [
    "spoofing",
    "tampering",
    "repudiation",
    "information disclosure",
    "denial of service",
    "elevation of privilege",
]
TASKS = (
    "approve-tests",
    "write-tests",
    "prove-red",
    "green",
    "approve-commit",
    "commit",
    "two-key",
)
APPROVALS = ("approve-tests", "approve-commit")

LEDGER = {
    "id": "ledger",
    "paths": ["greeter/"],
    "hard_core": True,
    "oracle": "concurrency",
    "model": "specs/models/ledger.tla",
    "model_config": "specs/models/ledger.cfg",
    "checker": "tlc",
}

NO_BASELINE = f"G2.2: public contract {API} has no committed baseline"
NO_MODEL = f"G2.4: trust boundary {BOUNDARY} has no threat model"
PROBLEM = "taskcontract tree: "
EVIDENCE = "by engineer at r5, design r4"

# The design's drawing (docs/features/g2-design-architecture.design.md, "The tree"),
# line for line.
DRAWING = [
    "  apply-discount/G2 Design / Architecture [failed]",
    "    apply-discount/G2/G2.1 Design-level model checking [done]",
    "    apply-discount/G2/G2.2 Breaking-change baseline lock [failed]",
    "      - G2.2: public contract orders-api has no committed baseline",
    "    apply-discount/G2/G2.3 ADR review [done] by engineer at r5, design r4",
    "    apply-discount/G2/G2.4 Threat-model existence [done]",
    "    apply-discount/G2/G2.5 Spec-suite red run [to do]",
    "  apply-discount/G3 Implementation [to do] inactive",
]

ITEM = re.compile(
    r"^(?P<indent>(?:  )*)(?P<id>\S+)(?: (?P<name>.*?))? \[(?P<tag>[^\]]*)\]"
    r"(?P<rest>.*)$"
)
DIAGNOSTIC = re.compile(r"^(?P<indent>(?:  )*)- (?P<text>.*)$")


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    monkeypatch.setenv("COLUMNS", "500")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)


# --- the fixture repository -------------------------------------------------------------


def made(base: dict, keys: dict) -> dict:
    for key, value in keys.items():
        if value is ABSENT:
            base.pop(key, None)
        else:
            base[key] = value
    return base


def unit(uid: str, *sketch: str, label: str | None = None) -> dict:
    return {
        "unit": label or f"the work called {uid}",
        "id": uid,
        "confirmed_by": ["po"],
        "done_means": f"the work of {uid} is done",
        "acceptance_sketch": list(sketch),
    }


UNITS = [
    unit(
        U,
        "verify that greet names the person (SC1.1)",
        label="greet the person by name",
    ),
    unit(OTHER_U, "verify the other thing (SC2.1)", label="do the other thing"),
]


def document(revision: int, feature: str) -> str:
    def row(text, by="Ann Lee"):
        return f"| 2026-10-07 | {by} | {text} |\n"

    rows = "".join(row(f"r{n}: the text at r{n}") for n in range(1, revision + 1))
    ready = row(
        f"r{revision + 1}: Ready: contract `{feature}` validates ready-green, "
        f"derived from r{revision}",
        by="intake",
    )
    return (
        f"# {feature} - A fixture feature\n\n| Date | Revised By | Changes |\n"
        "| :-- | :-- | :-- |\n" + rows + ready + "\n## Statement\n\nWords.\n"
    )


def design_review(unchecked: dict | None = None, **keys) -> dict:
    """A G2.3 record as the writer writes it for the fixture's pair."""
    unchecked = unchecked or {}
    held = []
    for n, name in enumerate(ITEMS, start=1):
        entry = {"n": n, "name": name, "checked": n not in unchecked}
        if n in unchecked:
            entry["section"] = unchecked[n]
        held.append(entry)
    return made(
        {
            "condition": "G2.3",
            "at": "2026-12-26T09:00:00Z",
            "head": "3f2a1b0",
            "by": "Ann Lee",
            "seat": "engineer",
            "requirements": "r5",
            "design": "r4",
            "items": held,
        },
        keys,
    )


def g1_review() -> dict:
    return {
        "condition": "G1.3",
        "at": "2026-10-07T14:20:40Z",
        "head": "8635064",
        "by": "Ann Lee",
        "seat": "po",
        "requirements": "r5",
        "design": "r4",
        "items": [
            {"n": n, "name": name, "checked": True}
            for n, name in enumerate(G1_ITEMS, 1)
        ],
    }


def unit_file(uid: str) -> str:
    return f"tests/test_{uid.replace('-', '_')}.py"


TEST_TEXT = "def test_one():\n    assert False\n"


def red(uid: str) -> dict:
    return {
        "condition": "G2.5",
        "at": "2026-12-26T10:00:00Z",
        "head": "3f2a1b0",
        "unit": uid,
        "base": "3f2a1b0",
        "file": unit_file(uid),
        "sha256": hashlib.sha256(TEST_TEXT.encode("utf-8")).hexdigest(),
        "tests": [{"name": "test_one", "checks": [], "result": "red"}],
        "receipts": [],
    }


def boundary(name: str = BOUNDARY, paths=("greeter/",), model=THREATS) -> dict:
    return made({"id": name, "paths": list(paths)}, {"threat_model": model})


def public(name: str = API, paths=("greeter/",), baseline=ABSENT) -> dict:
    return made({"id": name, "paths": list(paths)}, {"baseline": baseline})


def case(name: str = "AC1", check=f"{ID}/SC1.1") -> dict:
    return {"id": name, "case": "a caller changes the amount", "check": check}


def threat_model(name: str = BOUNDARY, *cases: dict) -> dict:
    cases = list(cases) or [case()]
    return {
        "version": 1,
        "boundary": name,
        "threats": [
            {"kind": kind, "abuse_cases": cases}
            if kind == "tampering"
            else {"kind": kind, "none": "the gateway signs each call"}
            for kind in KINDS
        ],
    }


def git(cwd: Path, *args: str) -> None:
    done = subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.com",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=cwd,
        capture_output=True,
        creationflags=NO_WINDOW,
        timeout=60,
    )
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")


class Repo:
    """One repository at <tmp>/repo with G2 active; never the working directory."""

    def __init__(self, tmp: Path):
        self.root = tmp / "repo"
        self.root.mkdir()
        write_seat_roster(self.root, values=("po", "engineer"))
        self.config()
        self.feature(ID)
        self.components()
        self.declare()

    def write(self, rel: str, text) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        return path

    def dump(self, rel: str, doc) -> Path:
        return self.write(rel, yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))

    def remove(self, rel: str) -> None:
        path = self.root / rel
        if path.is_file():
            path.unlink()

    def config(self, active=("G0", "G2"), **keys) -> None:
        self.dump(CONFIG, {"active_gates": list(active), **keys})

    def contract(
        self, cid: str = ID, units=None, scope=("greeter/",), origin="human-request"
    ) -> None:
        self.dump(
            f"specs/{cid}/contract.yaml",
            {
                "id": cid,
                "title": "A fixture feature",
                "intent": "A contract with a scope of its own and enough words to pass the door.",
                "scope": list(scope),
                "non_goals": ["nothing beyond the scope"],
                "decomposition": list(units or UNITS),
                "dependencies": [],
                "entities": [],
                "provenance": {"origin": origin, "ref": f"docs/features/{cid}.md"},
            },
        )

    def feature(self, cid: str, **contract) -> None:
        """A contract, its two documents and its design review."""
        self.contract(cid, **contract)
        self.write(f"docs/features/{cid}.md", document(5, cid))
        self.write(f"docs/features/{cid}.design.md", document(4, cid))
        self.records(design_review(), cid=cid)

    def idea(self, fid: str = IDEA) -> None:
        self.write(
            f"docs/features/{fid}.md",
            f"# {fid} - An idea\n\n| Date | Revised By | Changes |\n| :-- | :-- | :-- |\n"
            "| 2026-10-07 | Ann Lee | r1: the first text |\n\n## Statement\n\nWords.\n",
        )

    def components(self, *entries: dict) -> None:
        self.dump(COMPONENTS, {"version": 1, "components": list(entries)})

    def declare(self, trust=(), contracts=()) -> None:
        self.dump(
            DECL,
            {
                "version": 1,
                "trust_boundaries": list(trust),
                "public_contracts": list(contracts),
            },
        )

    def records(self, *records: dict, cid: str = ID) -> None:
        self.dump(f".sdlc/g2/{cid}.yaml", {"records": list(records)})

    def reds(self, *units: str, review: bool = True, cid: str = ID) -> None:
        """A current red record for each unit, its test file beside it."""
        units = units or (U, OTHER_U)
        for uid in units:
            self.write(unit_file(uid), TEST_TEXT)
        self.records(*([design_review()] if review else []), *map(red, units), cid=cid)

    def pass_g1(self, cid: str = ID) -> None:
        self.dump(f".sdlc/g1/{cid}.yaml", {"records": [g1_review()]})

    def files(self) -> dict:
        return {
            path.relative_to(self.root).as_posix(): None
            if path.is_dir()
            else path.read_bytes()
            for path in self.root.rglob("*")
            if ".git" not in path.relative_to(self.root).parts
        }


@pytest.fixture
def repo(tmp_path) -> Repo:
    return Repo(tmp_path)


# --- driving the CLI ----------------------------------------------------------------------


def cli(capsys, *argv):
    """One taskcontract command in this process: (exit code, stdout, stderr). A
    command that ends on an exception gives a code that names it."""
    capsys.readouterr()
    try:
        code = main([str(arg) for arg in argv])
    except SystemExit as exc:  # argparse's own exit
        code = exc.code
    except Exception as exc:  # a traceback: no command may end on one
        code = f"a traceback ({type(exc).__name__}: {str(exc)[:120]})"
    out, err = capsys.readouterr()
    return code, out, err


def mark(repo: Repo, capsys, action: str, rid: str, *options):
    return cli(capsys, "progress", action, rid, "--root", repo.root, *options)


def calls(feature: str = ID, uid: str = U) -> list[tuple[tuple, str, str]]:
    """Each call that G2 holds: its words, the name its refusal gives, and the
    line it prints when it goes through."""
    held = []
    for task in TASKS:
        rid = f"{feature}/{uid}/{task}"
        seat = ("--by", "po") if task in APPROVALS else ()
        held.append((("start", rid), uid, f"{rid}: doing\n"))
        held.append(
            (("done", rid, *seat), uid, f"{rid}: done{' by po' if seat else ''}\n")
        )
    held.append((("done", f"{feature}/{uid}"), uid, f"{feature}/{uid}: done\n"))
    held.append((("done", feature), feature, f"{feature}: done\n"))
    return held


def cannot(name: str, condition: str, feature: str = ID) -> str:
    """Message 12."""
    return f"{name} cannot start: {condition} has not passed for {feature}\n"


def refused(repo: Repo, capsys, condition: str, feature: str = ID) -> None:
    """Each call is refused with message 12 for this condition, and writes nothing."""
    before = repo.files()
    for call, name, _ in calls(feature):
        assert mark(repo, capsys, *call) == (2, "", cannot(name, condition, feature)), (
            call
        )
    assert repo.files() == before, "a refused call wrote something"


def through(repo: Repo, capsys, feature: str = ID) -> None:
    for call, _, line in calls(feature):
        assert mark(repo, capsys, *call) == (0, line, ""), call


def starts(repo: Repo, capsys, feature: str = ID, task: str = "approve-tests"):
    return mark(repo, capsys, "start", f"{feature}/{U}/{task}")


def accepted(
    repo: Repo, capsys, feature: str = ID, task: str = "approve-tests"
) -> None:
    assert starts(repo, capsys, feature, task) == (
        0,
        f"{feature}/{U}/{task}: doing\n",
        "",
    )


def held_at(
    repo: Repo, capsys, condition: str, name: str = U, feature: str = ID
) -> None:
    """One start is refused with message 12 for this condition."""
    assert starts(repo, capsys, feature) == (2, "", cannot(name, condition, feature))


def check_states(repo: Repo, capsys, cid: str = ID) -> tuple[dict, dict]:
    """`g2-check --json`: each condition's status and its findings' messages."""
    code, out, err = cli(capsys, "g2-check", cid, "--root", repo.root, "--json")
    assert code in (0, 1), (code, out, err)
    answer = json.loads(out)
    statuses = dict(part.split(" ", 1) for part in answer["note"].split(", "))
    messages = {
        key: [f["message"] for f in answer["findings"] if f["condition"] == key]
        for key in CONDITIONS
    }
    return statuses, messages


def counted_builds(monkeypatch) -> list:
    """One entry for each call of the tree's `build`, under each name of it."""
    held: list = []
    real = tree.build

    def build(*args, **kwargs):
        held.append(args)
        return real(*args, **kwargs)

    for module in (tree, tree_view, progress):
        if getattr(module, "build", None) is real:
            monkeypatch.setattr(module, "build", build)
    return held


# --- reading the tree ---------------------------------------------------------------------


class Print:
    """One whole print: its stdout, its stderr's lines, and each item line as a
    row with the diagnostics printed under it."""

    def __init__(self, out: str, err: str):
        self.out, self.err = out, err
        self.lines = out.splitlines()
        self.problems = err.splitlines()
        self.rows: list[dict] = []
        for text in self.lines:
            diagnostic = DIAGNOSTIC.match(text)
            if diagnostic:
                assert self.rows, f"a diagnostic line opens the print: {text!r}"
                assert len(diagnostic["indent"]) // 2 == self.rows[-1]["depth"] + 1, (
                    text
                )
                self.rows[-1]["diagnostics"].append(diagnostic["text"])
                continue
            item = ITEM.match(text)
            assert item, f"neither an item line nor a diagnostic line: {text!r}"
            self.rows.append(
                {
                    "depth": len(item["indent"]) // 2,
                    "id": item["id"],
                    "tag": item["tag"],
                    "rest": item["rest"],
                    "line": text,
                    "diagnostics": [],
                }
            )

    def row(self, rid: str) -> dict:
        for held in self.rows:
            if held["id"] == rid:
                return held
        raise AssertionError(f"{rid} not printed")

    def tag(self, rid: str) -> str:
        return self.row(rid)["tag"]

    def conditions(self, fid: str = ID) -> list[str]:
        return [self.tag(f"{fid}/G2/{key}") for key in CONDITIONS]

    def block(self, fid: str) -> list[str]:
        """The feature's own lines: its line, then every line under it."""
        start = next(
            n for n, text in enumerate(self.lines) if text.startswith(f"{fid} ")
        )
        size = next(
            (
                n
                for n, text in enumerate(self.lines[start + 1 :])
                if not text.startswith(" ")
            ),
            len(self.lines) - start - 1,
        )
        return self.lines[start : start + 1 + size]

    def gate(self, fid: str, gate: str) -> list[str]:
        """A feature's gate: the verdict's line and every line under it."""
        block = self.block(fid)
        head = f"  {fid}/{gate} "
        start = next(n for n, text in enumerate(block) if text.startswith(head))
        size = next(
            (
                n
                for n, text in enumerate(block[start + 1 :])
                if not text.startswith("    ")
            ),
            len(block) - start - 1,
        )
        return block[start : start + 1 + size]

    def verdicts(self, fid: str) -> list[str]:
        return [
            held["line"]
            for held in self.rows
            if held["depth"] == 1
            and re.fullmatch(rf"{re.escape(fid)}/G\d+", held["id"])
        ]

    def after(self, line: str, count: int) -> list[str]:
        assert line in self.lines, f"not printed: {line!r}"
        at = self.lines.index(line)
        return self.lines[at : at + count]


def show(repo: Repo, capsys) -> Print:
    code, out, err = cli(capsys, "tree", "--root", repo.root)
    assert code == 0, (code, err)
    return Print(out, err)


def g2_lines(
    fid: str, verdict: str, conditions=(TO_DO,) * 5, mark_: str = ""
) -> list[str]:
    """A G2 verdict's line and its five conditions', with no evidence."""
    return [f"  {fid}/G2 Design / Architecture [{verdict}]{mark_}"] + [
        f"    {fid}/G2/{key} {name} [{status}]"
        for (key, name), status in zip(CONDITIONS.items(), conditions, strict=True)
    ]


def agree(repo: Repo, capsys, printed: Print, cid: str = ID) -> dict:
    """One reading: each G2 condition's status in the tree is `g2-check`'s, and
    its diagnostics are the messages of `g2-check`'s findings, in its order."""
    statuses, messages = check_states(repo, capsys, cid)
    assert list(statuses) == list(CONDITIONS)
    for key in CONDITIONS:
        held = printed.row(f"{cid}/G2/{key}")
        assert held["tag"] == statuses[key], (key, held["line"], statuses)
        assert held["diagnostics"] == messages[key], (key, held["diagnostics"])
        assert held["diagnostics"] == [] or held["tag"] == FAILED, key
    return statuses


PASSED = [DONE, DONE, DONE, DONE, TO_DO]  # the fixture as it is built


def passes(repo: Repo, capsys) -> Print:
    """The guard of a test on the fixture as built: the tree reads G2 there."""
    printed = show(repo, capsys)
    assert printed.conditions() == PASSED, printed.gate(ID, "G2")
    return printed


# === SC5.2: no task starts before G2.1 to G2.4 are done =====================================

ONE_NOT_DONE = {
    "g2-1-a-hard-core": ("G2.1", TO_DO, lambda r: r.components(LEDGER)),
    "g2-1-no-components": ("G2.1", TO_DO, lambda r: r.remove(COMPONENTS)),
    "g2-2-no-baseline": ("G2.2", FAILED, lambda r: r.declare([], [public()])),
    "g2-3-no-review": ("G2.3", TO_DO, lambda r: r.reds(review=False)),
    "g2-3-an-unchecked-item": (
        "G2.3",
        FAILED,
        lambda r: r.records(design_review({6: "Constraints"}), red(U), red(OTHER_U)),
    ),
    "g2-4-no-threat-model": (
        "G2.4",
        FAILED,
        lambda r: r.declare([boundary(model=ABSENT)]),
    ),
    "g2-4-a-broken-threat-model": (
        "G2.4",
        FAILED,
        lambda r: (r.write(THREATS, "threats: [unclosed\n"), r.declare([boundary()])),
    ),
}


def repair(repo: Repo) -> None:
    repo.components()
    repo.declare()
    repo.reds()


@pytest.mark.parametrize("case_", list(ONE_NOT_DONE))
def test_sc5_2_each_start_and_done_is_refused_while_one_condition_is_not_done(
    repo, capsys, monkeypatch, case_
):
    condition, status, break_it = ONE_NOT_DONE[case_]
    repo.reds()
    break_it(repo)
    statuses, _ = check_states(repo, capsys)
    assert {
        key: value for key, value in statuses.items() if key != "G2.5" and value != DONE
    } == {condition: status}
    refused(repo, capsys, condition)
    builds = counted_builds(monkeypatch)
    held_at(repo, capsys, condition)
    assert len(builds) == 1, "the refusal reads the one tree that the call builds"
    repair(repo)
    through(repo, capsys)


@pytest.mark.parametrize(
    "broken, named",
    [
        (("G2.1", "G2.2"), "G2.1"),
        (("G2.1", "G2.3"), "G2.1"),
        (("G2.2", "G2.4"), "G2.2"),
        (("G2.3", "G2.4"), "G2.3"),
        (("G2.1", "G2.2", "G2.3", "G2.4"), "G2.1"),
    ],
    ids=["1-and-2", "1-and-3", "2-and-4", "3-and-4", "all-four"],
)
def test_sc5_2_the_first_condition_not_done_is_named_in_the_order_of_g2(
    repo, capsys, broken, named
):
    repo.reds()
    repo.components(*([LEDGER] if "G2.1" in broken else []))
    repo.declare(
        [boundary(model=ABSENT)] if "G2.4" in broken else [],
        [public()] if "G2.2" in broken else [],
    )
    if "G2.3" in broken:
        repo.records(red(U), red(OTHER_U))
    held_at(repo, capsys, named)
    repair(repo)
    accepted(repo, capsys)


def test_sc5_2_g1s_line_stands_before_and_the_red_records_lines_after(repo, capsys):
    g1_line = f"{U} cannot start: G1 has not passed for {ID}\n"
    no_record = (
        f"{U} cannot start green: it has no red record; prove its tests red first\n"
    )
    changed = (
        f"{U} cannot start green: {unit_file(U)} changed after its red record; "
        "prove its tests red again\n"
    )
    repo.config(("G0", "G1", "G2"), g1={"schemas": []})
    repo.declare([], [public()])

    def green(*line: str) -> None:
        for action in ("start", "done"):
            assert mark(repo, capsys, action, f"{ID}/{U}/green") == (2, "", *line), (
                action
            )

    green(g1_line)
    repo.pass_g1()
    green(cannot(U, "G2.2"))
    repo.declare()
    green(no_record)
    repo.reds()
    repo.write(unit_file(U), TEST_TEXT + "# more\n")
    green(changed)
    repo.declare([], [public()])
    green(cannot(U, "G2.2"))
    repo.remove(f".sdlc/g1/{ID}.yaml")
    green(g1_line)
    repo.pass_g1()
    repo.declare()
    repo.reds()
    accepted(repo, capsys, task="green")


def test_sc5_2_the_configs_own_line_stands_before_g1s_and_g2s(repo, capsys):
    own = f"{U} cannot start: .sdlc/config.yaml cannot be read: "
    repo.declare([], [public()])
    on = ("G0", "G1", "G2")
    repo.config(on, g1={"schemas": []})
    assert starts(repo, capsys) == (
        2,
        "",
        f"{U} cannot start: G1 has not passed for {ID}\n",
    )
    repo.config(on, g1={"schemas": []}, g2={"exempt": "word"})
    assert starts(repo, capsys) == (2, "", own + "g2.exempt is no list of text\n")
    repo.config(on, g1={"schemas": []})
    repo.pass_g1()
    held_at(repo, capsys, "G2.2")
    repo.declare()
    accepted(repo, capsys)


def test_sc5_2_block_and_run_stay_open_while_g2_has_not_passed(repo, capsys):
    repo.reds()
    repo.declare([], [public()])
    refused(repo, capsys, "G2.2")
    task = f"{ID}/{U}/write-tests"
    assert mark(repo, capsys, "block", task, "--reason", "waits") == (
        0,
        f"{task}: blocked\n",
        "",
    )
    check = f"{ID}/{U}/SC1.1"
    assert cli(
        capsys,
        "progress",
        "run",
        check,
        "--root",
        repo.root,
        "--",
        sys.executable,
        "-c",
        "pass",
    ) == (0, f"{check}: green, expected green\n", "")
    refused(repo, capsys, "G2.2")
    repo.declare()
    through(repo, capsys)


@pytest.mark.parametrize("held", ["no-red-record", "a-unit-with-no-check"])
def test_sc5_2_g2_5_never_refuses_a_call(repo, capsys, monkeypatch, held):
    g2_5 = TO_DO
    if held == "a-unit-with-no-check":
        repo.contract(
            units=[*UNITS, unit("u3-nameless", "verify that the thing works")]
        )
        g2_5 = FAILED
    repo.declare([], [public()])
    held_at(repo, capsys, "G2.2")
    repo.declare()
    assert show(repo, capsys).conditions() == [DONE, DONE, DONE, DONE, g2_5]
    for task in ("approve-tests", "write-tests", "prove-red"):
        accepted(repo, capsys, task=task)
    done = f"{ID}/{U}/approve-tests"
    assert mark(repo, capsys, "done", done, "--by", "po") == (
        0,
        f"{done}: done by po\n",
        "",
    )
    # the close of a unit, one with no red record
    closed = f"{ID}/{OTHER_U}"
    assert mark(repo, capsys, "done", closed) == (0, f"{closed}: done\n", "")

    def raises(*args, **kwargs):
        raise RuntimeError("no such reading")

    monkeypatch.setattr(g2, "read_red", raises)
    accepted(repo, capsys, task="commit")


INACTIVE = {
    "gate-not-listed": (("G0",), {}, "human-request"),
    "exempt": (("G0", "G2"), {"exempt": ["another", ID]}, "human-request"),
    "born-of-an-escape": (("G0", "G2"), {}, "g8-escape"),
    "born-of-maintenance": (("G0", "G2"), {}, "g9-maintenance"),
}


@pytest.mark.parametrize("case_", list(INACTIVE))
def test_sc5_2_a_feature_g2_is_not_active_for_is_never_refused(repo, capsys, case_):
    active, keys, origin = INACTIVE[case_]
    repo.reds()
    repo.declare([], [public()])
    refused(repo, capsys, "G2.2")
    repo.config(active, **({"g2": keys} if keys else {}))
    repo.contract(origin=origin)
    through(repo, capsys)


@pytest.mark.parametrize(
    "reader, condition",
    [
        ("read_hard_cores", "G2.1"),
        ("read_baselines", "G2.2"),
        ("read_review", "G2.3"),
        ("read_threats", "G2.4"),
    ],
    ids=["g2-1", "g2-2", "g2-3", "g2-4"],
)
def test_sc5_2_a_condition_whose_reader_fails_refuses(
    repo, capsys, monkeypatch, reader, condition
):
    repo.reds()
    accepted(repo, capsys)

    def raises(*args, **kwargs):
        raise RuntimeError("no such reading")

    monkeypatch.setattr(g2, reader, raises)
    refused(repo, capsys, condition)


# a feature's contract id may be `gates`: its verdicts then share their ids with the
# repository's own gate items, `gates/G1` and `gates/G2`
GATES = "gates"


def test_sc5_2_a_feature_named_gates_is_held_by_its_own_g2_verdict(repo, capsys):
    repo.feature(GATES)
    repo.reds()  # the other feature has passed
    repo.records(red(U), red(OTHER_U), cid=GATES)  # this one has no design review
    assert check_states(repo, capsys, GATES)[0]["G2.3"] == TO_DO
    refused(repo, capsys, "G2.3", GATES)
    # exempt, it has no verdict of its own to hold it: the repository's `gates/G2` never does
    repo.config(g2={"exempt": [GATES]})
    repo.records(red(U), red(OTHER_U))  # the other feature fails now
    accepted(repo, capsys, GATES)
    held_at(repo, capsys, "G2.3")
    repo.config()
    repo.reds()
    repo.reds(cid=GATES)
    through(repo, capsys, GATES)


def test_sc5_2_a_feature_named_gates_is_held_by_its_own_g1_verdict(repo, capsys):
    repo.config(("G0", "G1"), g1={"schemas": []})
    repo.feature(GATES)
    repo.pass_g1()  # the other feature has passed; this one has no G1 record
    repo.reds(cid=GATES)
    refused(repo, capsys, "G1", GATES)
    # exempt, it has no verdict of its own to hold it: the repository's `gates/G1` never does
    repo.config(("G0", "G1"), g1={"schemas": [], "exempt": [GATES]})
    repo.remove(f".sdlc/g1/{ID}.yaml")  # the other feature fails now
    accepted(repo, capsys, GATES)
    held_at(repo, capsys, "G1")
    repo.config(("G0", "G1"), g1={"schemas": []})
    # the other way round: the repository's `gates/G1` has not passed, this feature has
    repo.remove(f".sdlc/g1/{ID}.yaml")
    repo.pass_g1(GATES)
    through(repo, capsys, GATES)
    refused(repo, capsys, "G1")


def test_sc5_2_a_feature_named_gates_is_held_by_g1_alone_while_g2_is_inactive_for_it(
    repo, capsys
):
    """G2 is listed and `gates` is exempt from it, while the other feature's G2
    has not passed: only the feature's own G1 verdict holds it."""
    repo.config(("G0", "G1", "G2"), g1={"schemas": []}, g2={"exempt": [GATES]})
    repo.feature(GATES)
    repo.pass_g1()
    repo.records(red(U), red(OTHER_U))  # the other feature has no design review
    repo.records(red(U), red(OTHER_U), cid=GATES)
    refused(repo, capsys, "G1", GATES)  # no G1 record yet
    repo.pass_g1(GATES)
    through(repo, capsys, GATES)
    held_at(repo, capsys, "G2.3")


@pytest.mark.parametrize(
    "passing, failing",
    [(ID, OTHER), (OTHER, ID), (GATES, ID)],
    ids=["the-first-has-passed", "the-second-has-passed", "gates-has-passed"],
)
def test_sc5_2_each_feature_is_held_by_its_own_g2_conditions(
    repo, capsys, passing, failing
):
    repo.feature(GATES if passing == GATES else OTHER)
    repo.reds(cid=passing)
    repo.records(red(U), red(OTHER_U), cid=failing)  # no design review
    refused(repo, capsys, "G2.3", failing)
    through(repo, capsys, passing)
    refused(repo, capsys, "G2.3", failing)


def test_sc5_2_whatever_g2s_part_ends_on_outside_a_reader_refuses_with_g2_1(
    repo, capsys, monkeypatch
):
    repo.reds()
    accepted(repo, capsys)
    with monkeypatch.context() as patched:  # the fixture's isolation stays
        patched.setattr(g2, "is_active", raises)
        refused(repo, capsys, "G2.1")
    through(repo, capsys)


# === the config's fault ======================================================================

NO_MAPPING = "g2 is no mapping"
NO_LIST = "g2.exempt is no list of text"
BAD_G2 = {
    "g2-a-number": ("g2: 5", NO_MAPPING),
    "g2-null": ("g2:", NO_MAPPING),
    "g2-a-list": ("g2: []", NO_MAPPING),
    "exempt-a-text": ("g2: {exempt: apply-discount}", NO_LIST),
    "exempt-null": ("g2: {exempt: null}", NO_LIST),
    "exempt-a-mapping": ("g2: {exempt: {apply-discount: true}}", NO_LIST),
    "exempt-holds-a-number": ("g2: {exempt: [apply-discount, 5]}", NO_LIST),
    "exempt-holds-a-number-of-4800-digits": (
        "g2: {exempt: [0x" + "F" * 4000 + "]}",
        NO_LIST,
    ),
}


def config_line(name: str, reason: str) -> str:
    return f"{name}: .sdlc/config.yaml cannot be read: {reason}\n"


@pytest.mark.parametrize("case_", list(BAD_G2))
def test_done_means_a_g2_key_that_cannot_be_read_refuses_progress_and_g2s_commands(
    repo, capsys, monkeypatch, case_
):
    text, reason = BAD_G2[case_]
    on = "active_gates: [G0, G1, G2]\ng1: {schemas: []}\n"
    repo.write(CONFIG, on + "g2: {}\n")
    repo.pass_g1()
    repo.reds()
    accepted(repo, capsys)
    repo.write(CONFIG, on + text + "\n")
    before = repo.files()
    for call, name, _ in calls():
        assert mark(repo, capsys, *call) == (
            2,
            "",
            f"{name} cannot start: .sdlc/config.yaml cannot be read: {reason}\n",
        ), call
    for extra in ((), ("--json",)):
        assert cli(capsys, "g2-check", ID, "--root", repo.root, *extra) == (
            2,
            "",
            config_line(ID, reason),
        ), extra
    monkeypatch.chdir(repo.root)
    assert cli(
        capsys,
        "g2-record",
        "review",
        ID,
        "--by",
        "Ann Lee",
        "--seat",
        "po",
        "--checked",
        "1,2,3,4,5,6,7",
    ) == (2, "", config_line(ID, reason))
    assert repo.files() == before, "a refused call wrote something"
    # G1's commands never read the key
    code, out, err = cli(capsys, "g1-check", ID, "--root", repo.root)
    assert (code, err) == (0, ""), (out, err)
    code, out, err = cli(
        capsys,
        "g1-record",
        "review",
        ID,
        "--by",
        "Ann Lee",
        "--seat",
        "po",
        "--checked",
        "1,2,3,4,5,6,7,8,9,10,11",
    )
    assert (code, err) == (0, ""), (out, err)
    repo.write(CONFIG, on + "g2: {}\n")
    code, out, err = cli(capsys, "g2-check", ID, "--root", repo.root)
    assert (code, err) == (0, ""), (out, err)
    code, out, err = cli(
        capsys,
        "g2-record",
        "review",
        ID,
        "--by",
        "Ann Lee",
        "--seat",
        "po",
        "--checked",
        "1,2,3,4,5,6,7",
    )
    assert (code, err) == (0, ""), (out, err)
    through(repo, capsys)


def test_done_means_a_fault_g1_reads_in_the_config_is_named_before_g2s(
    repo, capsys, monkeypatch
):
    accepted(repo, capsys)
    monkeypatch.chdir(repo.root)
    commands = [
        ("g2-check", ID),
        (
            "g2-record",
            "review",
            ID,
            "--by",
            "Ann Lee",
            "--seat",
            "po",
            "--checked",
            "1,2,3,4,5,6,7",
        ),
    ]

    def named(reason: str) -> None:
        assert starts(repo, capsys) == (
            2,
            "",
            f"{U} cannot start: .sdlc/config.yaml cannot be read: {reason}\n",
        )
        for command in commands:
            assert cli(capsys, *command) == (2, "", config_line(ID, reason)), command

    repo.write(CONFIG, "active_gates: [G0, G1, G2]\ng1: 5\ng2: 5\n")
    named("g1 is no mapping")
    repo.write(CONFIG, "active_gates: [G0, G1, G2]\ng2: 5\n")
    named(NO_MAPPING)
    repo.write(CONFIG, "active_gates: [G0, G2]\n")
    for command in commands:
        code, out, err = cli(capsys, *command)
        assert (code, err) == (0, ""), (command, out, err)
    accepted(repo, capsys, task="write-tests")


def test_done_means_with_g2_not_listed_no_command_reads_the_g2_key(repo, capsys):
    repo.reds()
    repo.write(CONFIG, "active_gates: [G0, G2]\ng2: 5\n")
    assert starts(repo, capsys) == (
        2,
        "",
        f"{U} cannot start: .sdlc/config.yaml cannot be read: {NO_MAPPING}\n",
    )
    repo.write(CONFIG, "active_gates: [G0]\ng2: 5\n")
    through(repo, capsys)
    assert cli(capsys, "g2-check", ID, "--root", repo.root) == (
        2,
        "",
        f"{ID}: G2 is not active\n",
    )
    assert show(repo, capsys).problems == []


# === SC5.3: the tree shows G2 ==================================================================


def test_sc5_3_the_tree_prints_the_designs_drawing_line_for_line(repo, capsys):
    repo.declare([], [public()])
    printed = show(repo, capsys)
    assert printed.after(DRAWING[0], len(DRAWING)) == DRAWING
    assert printed.problems == []
    agree(repo, capsys, printed)


def _passed(repo: Repo) -> None:
    repo.reds()


def _no_review(repo: Repo) -> None:
    repo.components(LEDGER)
    repo.records()


def _no_declaration(repo: Repo) -> None:
    repo.remove(DECL)


def _older_review(repo: Repo) -> None:
    repo.records(design_review(requirements="r4", design="r3"), red(U))


def _two_of_each(repo: Repo) -> None:
    repo.declare(
        [boundary("zeta-hook", model=ABSENT), boundary("alpha-hook", model=ABSENT)],
        [public("zeta-api"), public("alpha-api")],
    )


def _unchecked(repo: Repo) -> None:
    repo.records(design_review({2: "Scope", 6: "Constraints", 7: "Interfaces"}))


def _abuse_cases(repo: Repo) -> None:
    repo.dump(
        THREATS,
        threat_model(
            BOUNDARY,
            case("AC9", check=None),
            case("AC3"),
            case("AC2", check="no-such/SC1.1"),
        ),
    )
    repo.declare([boundary(), boundary("alpha-hook", model=ABSENT)])


def _nameless(repo: Repo) -> None:
    repo.contract(
        units=[
            *UNITS,
            unit("u3-nameless", "verify that the thing works"),
            unit("u4-nameless", "verify that it works too"),
        ]
    )


def _broken_model(repo: Repo) -> None:
    repo.write(THREATS, "threats: [unclosed\n")
    repo.declare([boundary()])


SCENARIOS = {
    "every-condition-done": _passed,
    "a-hard-core-and-no-review": _no_review,
    "no-declaration": _no_declaration,
    "a-review-of-older-revisions": _older_review,
    "two-baselines-and-two-boundaries-missing": _two_of_each,
    "three-unchecked-items": _unchecked,
    "abuse-cases-that-name-no-check": _abuse_cases,
    "two-units-with-no-check": _nameless,
    "a-threat-model-that-is-no-yaml": _broken_model,
}


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_sc5_3_one_source_each_status_and_finding_is_g2_checks(repo, capsys, scenario):
    SCENARIOS[scenario](repo)
    printed = show(repo, capsys)
    statuses = agree(repo, capsys, printed)
    assert set(statuses.values()) != {TO_DO}, statuses
    for key in CONDITIONS:
        if key != "G2.3":  # no other condition has evidence
            assert printed.row(f"{ID}/G2/{key}")["rest"] == "", key
    assert printed.row(f"{ID}/G2")["diagnostics"] == []


def test_sc5_3_findings_stand_in_the_readers_order(repo, capsys):
    _two_of_each(repo)
    printed = show(repo, capsys)
    assert printed.row(f"{ID}/G2/G2.2")["diagnostics"] == [
        f"G2.2: public contract {name} has no committed baseline"
        for name in ("zeta-api", "alpha-api")
    ]
    assert printed.row(f"{ID}/G2/G2.4")["diagnostics"] == [
        f"G2.4: trust boundary {name} has no threat model"
        for name in ("zeta-hook", "alpha-hook")
    ]


def test_sc5_3_a_finding_prints_on_one_line(repo, capsys):
    repo.contract(units=[*UNITS, unit("u3\nname\nless", "verify that the thing works")])
    code, out, err = cli(capsys, "tree", "--root", repo.root)
    assert code == 0, err
    line = (
        "      - G2.5: u3 name less names no check; name each check it delivers in its "
        "acceptance_sketch"
    )
    assert line in out.split("\n")


def test_sc5_3_g2_3_shows_the_evidence_of_the_review_that_was_judged(repo, capsys):
    line = f"    {ID}/G2/G2.3 ADR review "

    def shown(*records) -> str:
        repo.records(*records)
        printed = show(repo, capsys)
        agree(repo, capsys, printed)
        return printed.row(f"{ID}/G2/G2.3")["line"]

    older = design_review(requirements="r4", design="r3")
    assert shown(design_review()) == line + "[done] by engineer at r5, design r4"
    assert shown(design_review({6: "Constraints"}, seat="po")) == (
        line + "[failed] by po at r5, design r4"
    )
    # a later record of other revisions is not the review that was judged
    assert (
        shown(design_review(seat="po"), older) == line + "[done] by po at r5, design r4"
    )
    assert shown(design_review({6: "Constraints"}, seat="po"), older) == (
        line + "[failed] by po at r5, design r4"
    )
    # the last at the current revisions wins over an earlier one
    assert shown(design_review(), design_review(seat="po")) == (
        line + "[done] by po at r5, design r4"
    )
    assert shown(design_review(seat="  po  ")) == line + "[done] by po at r5, design r4"
    # no review that counts: no evidence
    assert shown() == line + "[to do]"
    assert shown(older) == line + "[to do]"
    assert shown(design_review(by=ABSENT)) == line + "[to do]"
    # a feature with one document: its review names one revision
    repo.remove(f"docs/features/{ID}.design.md")
    assert shown(design_review(design=ABSENT)) == line + "[done] by engineer at r5"
    code, out, err = cli(capsys, "tree", f"{ID}/G2/G2.3", "--root", repo.root)
    assert (code, err) == (0, "")
    assert out.splitlines()[0] == f"{ID}/G2/G2.3 ADR review [done] by engineer at r5"


@pytest.mark.parametrize(
    "state, verdict, feature",
    [
        ("g2-5-to-do", DOING, DOING),
        ("all-done", DONE, TO_DO),
        ("g2-1-to-do", DOING, DOING),
        ("a-review-that-fails", FAILED, FAILED),
        ("a-unit-with-no-check", FAILED, FAILED),
    ],
)
def test_sc5_3_g2_reads_the_roll_up_of_all_five_conditions(
    repo, capsys, state, verdict, feature
):
    if state == "all-done":
        repo.reds()
    elif state == "g2-1-to-do":
        repo.components(LEDGER)
    elif state == "a-review-that-fails":
        repo.reds()
        repo.records(design_review({6: "Constraints"}), red(U), red(OTHER_U))
    elif state == "a-unit-with-no-check":
        repo.contract(
            units=[*UNITS, unit("u3-nameless", "verify that the thing works")]
        )
    printed = show(repo, capsys)
    agree(repo, capsys, printed)
    assert (
        printed.row(f"{ID}/G2")["line"]
        == f"  {ID}/G2 Design / Architecture [{verdict}]"
    )
    assert printed.tag(ID) == feature
    gate = printed.row("gates/G2")
    assert gate["line"] == f"gates/G2 Design / Architecture [{verdict}]"
    assert gate["diagnostics"] == (
        [] if verdict == DONE else [f"{ID} holds G2 at {verdict}"]
    )
    if state == "a-unit-with-no-check":
        assert printed.conditions() == [DONE, DONE, DONE, DONE, FAILED]
        assert printed.row(f"{ID}/G2/G2.5")["diagnostics"] == [
            "G2.5: u3-nameless names no check; name each check it delivers in its "
            "acceptance_sketch"
        ]
        code, _, err = cli(capsys, "g2-check", ID, "--root", repo.root)
        assert (code, err) == (0, "")
        accepted(repo, capsys)


def test_sc5_3_gates_g2_and_its_conditions_name_each_feature_that_holds_them(
    repo, capsys
):
    repo.feature(OTHER, scope=("other/",))
    repo.feature(OLD)
    repo.config(g2={"exempt": [OLD]})
    repo.declare([], [public()])
    printed = show(repo, capsys)
    assert printed.after("gates/G2 Design / Architecture [failed]", 11) == [
        "gates/G2 Design / Architecture [failed]",
        f"  - {ID} holds G2 at failed",
        f"  - {OTHER} holds G2 at doing",
        "  gates/G2/G2.1 Design-level model checking [done]",
        "  gates/G2/G2.2 Breaking-change baseline lock [failed]",
        f"    - {ID} holds G2.2 at failed",
        "  gates/G2/G2.3 ADR review [done]",
        "  gates/G2/G2.4 Threat-model existence [done]",
        "  gates/G2/G2.5 Spec-suite red run [to do]",
        f"    - {ID} holds G2.5 at to do",
        f"    - {OTHER} holds G2.5 at to do",
    ]
    for cid in (ID, OTHER):
        agree(repo, capsys, printed, cid)


def test_done_means_an_exempt_feature_keeps_its_g1_line_while_g2_is_active(
    repo, capsys
):
    repo.config(("G0", "G1", "G2"), g1={"exempt": [ID]})
    printed = show(repo, capsys)
    assert printed.gate(ID, "G1") == [
        f"  {ID}/G1 Requirements / Spec [to do] inactive",
        f"    {ID}/G1/G1.1 Spec/schema linting [to do]",
        f"    {ID}/G1/G1.2 Model checking [to do]",
        f"    {ID}/G1/G1.3 Criteria completeness + ambiguity review [to do]",
    ]
    assert printed.verdicts(ID)[1:] == [
        f"  {ID}/G1 Requirements / Spec [to do] inactive",
        f"  {ID}/G2 Design / Architecture [doing]",
        f"  {ID}/G3 Implementation [to do] inactive",
    ]
    assert printed.conditions() == PASSED
    assert printed.row("gates/G1")["diagnostics"] == []


def _exempt_features(repo: Repo) -> None:
    """`apply-discount` fails G2.2; each other feature is one G2 is not active for."""
    repo.declare([], [public()])
    repo.feature(OLD)
    repo.feature(BOTH)
    repo.feature(FIX, origin="g8-escape")
    repo.feature(UPKEEP, origin="g9-maintenance")
    repo.idea(IDEA)
    # no cause to read any of these record files
    for fid in (OLD, BOTH, FIX, UPKEEP, IDEA):
        repo.write(f".sdlc/g2/{fid}.yaml", "- no mapping\n")


@pytest.mark.parametrize(
    "active",
    [("G0", "G2"), ("G0", "G1", "G2"), ("G0", "G1", "G2", "G3")],
    ids=["g2-last", "after-g1", "g3-later"],
)
def test_sc5_3_a_feature_g2_is_not_active_for_prints_as_with_g2_not_listed(
    repo, capsys, active
):
    _exempt_features(repo)
    keys = {"g2": {"exempt": [OLD, BOTH, IDEA]}, "g1": {"exempt": [BOTH]}}
    repo.config(tuple(gate for gate in active if gate != "G2"), **keys)
    off = show(repo, capsys)
    repo.config(active, **keys)
    on = show(repo, capsys)
    assert on.problems == []
    for fid in (OLD, BOTH, FIX, UPKEEP, IDEA):
        expected = off.block(fid)
        if "G3" in active:  # G2 stands inactive at its place
            at = next(
                n for n, text in enumerate(expected) if text.startswith(f"  {fid}/G3 ")
            )
            expected = (
                expected[:at] + g2_lines(fid, TO_DO, mark_=" inactive") + expected[at:]
            )
        assert on.block(fid) == expected, fid
    if active == ("G0", "G1", "G2"):
        assert (
            on.verdicts(OLD)[-1] == f"  {OLD}/G2 Design / Architecture [to do] inactive"
        )
        for fid in (BOTH, FIX, UPKEEP):
            assert (
                on.verdicts(fid)[-1]
                == f"  {fid}/G1 Requirements / Spec [to do] inactive"
            )
    # the one feature G2 is active for, and it alone at gates/G2
    assert on.conditions() == [DONE, FAILED, DONE, DONE, TO_DO]
    assert on.row("gates/G2")["diagnostics"] == [f"{ID} holds G2 at failed"]
    assert on.row("gates/G2/G2.2")["diagnostics"] == [f"{ID} holds G2.2 at failed"]
    assert on.row("gates/G2/G2.1")["diagnostics"] == []
    if "G1" not in active:
        for fid in (OLD, BOTH, FIX, UPKEEP):
            accepted(repo, capsys, fid)


def test_sc5_3_with_g2_not_listed_the_tree_reads_no_source_of_g2(repo, capsys):
    record = f"{PROBLEM}unreadable record: {RECORD} (not a mapping)"

    def printed_as_without(breaker, *lines: str) -> None:
        breaker()
        repo.write(RECORD, "- no mapping\n")
        repo.config(("G0", "G2"), g2={"exempt": ["ghost"]})
        on = show(repo, capsys)
        for line in (f"{PROBLEM}g2.exempt names no feature: ghost", *lines, record):
            assert any(p.startswith(line) for p in on.problems), (line, on.problems)
        repo.config(("G0",), g2={"exempt": ["ghost"]})
        off = show(repo, capsys)
        for rel in (DECL, THREATS, RECORD):
            repo.remove(rel)
        repo.config(("G0",))
        without = show(repo, capsys)
        assert (off.out, off.err) == (without.out, without.err)
        assert off.err == ""
        repo.config(("G0",), g2=5)
        unread = show(repo, capsys)
        assert (unread.out, unread.err) == (without.out, without.err)

    printed_as_without(
        lambda: repo.write(DECL, "version: [1\n"),
        f"{PROBLEM}unreadable boundary declaration: {DECL} (",
    )
    printed_as_without(
        lambda: (
            repo.write(THREATS, "threats: [unclosed\n"),
            repo.declare([boundary()]),
        ),
        f"{PROBLEM}unreadable threat model: {THREATS} (",
    )


@pytest.mark.parametrize(
    "broken, conditions",
    [
        ("declaration", [DONE, FAILED, TO_DO, FAILED, TO_DO]),
        ("threat-model", [DONE, DONE, TO_DO, FAILED, TO_DO]),
    ],
    ids=["a-broken-declaration", "a-broken-threat-model"],
)
def test_sc5_3_g2_as_the_inactive_next_gate_after_g1_reads_no_source_of_g2(
    repo, capsys, broken, conditions
):
    repo.write(THREATS, "threats: [unclosed\n")
    if broken == "declaration":
        repo.write(DECL, "version: [1\n")
        unreadable = f"{PROBLEM}unreadable boundary declaration: {DECL} ("
    else:
        repo.declare([boundary()])
        unreadable = f"{PROBLEM}unreadable threat model: {THREATS} ("
    repo.write(RECORD, "- no mapping\n")
    # the guard: with G2 listed, the same files are read
    repo.config(("G0", "G1", "G2"), g2={"exempt": ["ghost"]})
    on = show(repo, capsys)
    assert on.conditions() == conditions, on.gate(ID, "G2")
    assert on.row(f"{ID}/G2")["line"] == f"  {ID}/G2 Design / Architecture [failed]"
    assert len(on.problems) == 3, on.problems
    assert on.problems[0] == f"{PROBLEM}g2.exempt names no feature: ghost"
    assert on.problems[1].startswith(unreadable), on.problems
    assert on.problems[2] == f"{PROBLEM}unreadable record: {RECORD} (not a mapping)"
    # G2 the next gate after an active G1: no source of it is read
    repo.config(("G0", "G1"), g2={"exempt": ["ghost"]})
    off = show(repo, capsys)
    assert off.err == ""
    assert off.gate(ID, "G2") == g2_lines(ID, TO_DO, mark_=" inactive")


def test_sc5_3_a_feature_before_intake_shows_g2_active_and_to_do_from_no_file(
    repo, capsys
):
    repo.idea(IDEA)
    expected = g2_lines(IDEA, TO_DO)
    for held in (
        yaml.safe_dump({"records": [design_review({6: "Constraints"})]}),
        "- no mapping\n",
    ):
        repo.write(f".sdlc/g2/{IDEA}.yaml", held)
        printed = show(repo, capsys)
        assert printed.conditions() == PASSED  # the contract beside it reads its files
        assert printed.gate(IDEA, "G2") == expected
        assert printed.problems == []
        assert printed.row("gates/G2")["diagnostics"] == [
            f"{ID} holds G2 at doing",
            f"{IDEA} holds G2 at to do",
        ]


# === the tree's problem lines =================================================================


def check_lines(repo: Repo, capsys, cid: str = ID) -> list[str]:
    """What `g2-check` prints on stderr for a file it cannot use."""
    code, out, err = cli(capsys, "g2-check", cid, "--root", repo.root)
    assert code in (0, 1), (out, err)
    return err.splitlines()


@pytest.mark.parametrize(
    "exempt", [ID, {ID: True}, 5, None], ids=["a-text", "a-mapping", "a-number", "null"]
)
def test_done_means_an_exempt_value_that_is_no_list_exempts_nothing_and_gets_one_line(
    repo, capsys, exempt
):
    repo.feature(OTHER)
    repo.config(g2={"exempt": exempt})
    printed = show(repo, capsys)
    assert printed.problems == [
        f"{PROBLEM}unreadable g2.exempt: {CONFIG} (it is no list)"
    ]
    assert printed.conditions(ID) == PASSED
    assert printed.conditions(OTHER) == PASSED


@pytest.mark.parametrize("value", [5, None], ids=["a-number", "null"])
def test_done_means_a_g2_that_is_no_mapping_exempts_nothing_in_the_tree(
    repo, capsys, value
):
    repo.config(g2=value)
    assert (
        passes(repo, capsys).verdicts(ID)[1]
        == f"  {ID}/G2 Design / Architecture [doing]"
    )


def test_done_means_each_exempt_entry_that_names_no_feature_gets_one_line(repo, capsys):
    repo.feature(OLD)
    repo.idea(IDEA)
    repo.config(
        g2={
            "exempt": ["ghost-b", OLD, IDEA, "ghost-a", "Apply-Discount", 5, "no\nsuch"]
        }
    )
    printed = show(repo, capsys)
    assert printed.problems == [
        f"{PROBLEM}g2.exempt names no feature: {name}"
        for name in ("ghost-b", "ghost-a", "Apply-Discount", "5", "no such")
    ]
    assert printed.conditions() == PASSED
    for fid in (OLD, IDEA):  # each prints as with G2 not listed
        assert (
            printed.verdicts(fid)[-1]
            == f"  {fid}/G1 Requirements / Spec [to do] inactive"
        )
        assert [text for text in printed.lines if text.startswith(f"  {fid}/G2 ")] == []


@pytest.mark.parametrize(
    "text",
    [
        b"version: [1\n",
        b"\xff\xfe\x00",
        b"- version: 1\n",
        b"version: 1\ntrust_boundaries: !!bool maybe\n",
    ],
    ids=["no-yaml", "not-utf8", "a-list", "a-key-error"],
)
def test_done_means_an_unreadable_declaration_gets_g2_checks_line_once(
    repo, capsys, text
):
    repo.feature(OTHER)
    repo.write(DECL, text)
    (line,) = check_lines(repo, capsys)
    assert line.startswith(f"unreadable boundary declaration: {DECL} (")
    printed = show(repo, capsys)
    assert printed.problems == [PROBLEM + line]
    for cid in (ID, OTHER):
        assert printed.conditions(cid) == [DONE, FAILED, DONE, FAILED, TO_DO]
        agree(repo, capsys, printed, cid)
    # it is read whenever G2 is listed, with every feature exempt too
    repo.config(g2={"exempt": [ID, OTHER]})
    assert show(repo, capsys).problems == [PROBLEM + line]


def test_done_means_a_threat_model_line_stands_once_in_the_declarations_order(
    repo, capsys
):
    repo.feature(OTHER)
    names = ["zeta-hook", "alpha-hook"]
    paths = [f"specs/threats/{name}.yaml" for name in names]
    for path in paths:
        repo.write(path, "threats: [unclosed\n")
    repo.declare(
        [boundary(name, model=path) for name, path in zip(names, paths, strict=True)]
    )
    lines = check_lines(repo, capsys)
    assert [line.split(" (")[0] for line in lines] == [
        f"unreadable threat model: {path}" for path in paths
    ]
    repo.write(RECORD, "- no mapping\n")
    printed = show(repo, capsys)
    assert printed.problems == [PROBLEM + line for line in lines] + [
        f"{PROBLEM}unreadable record: {RECORD} (not a mapping)"
    ]


def test_done_means_the_threat_models_lines_keep_the_declarations_order_across_two_scopes(
    repo, capsys
):
    """Each feature holds one boundary, and the first feature the tree reads
    holds the boundary declared last."""
    repo.feature(OTHER, scope=("other/",))
    first, last = "specs/threats/first-hook.yaml", "specs/threats/last-hook.yaml"
    for path in (first, last):
        repo.write(path, "threats: [unclosed\n")
    repo.declare(
        [
            boundary("first-hook", paths=("other/",), model=first),
            boundary("last-hook", model=last),
        ]
    )
    of_first, of_last = check_lines(repo, capsys, OTHER), check_lines(repo, capsys, ID)
    assert [line.split(" (")[0] for line in of_first + of_last] == [
        f"unreadable threat model: {path}" for path in (first, last)
    ]
    printed = show(repo, capsys)
    assert printed.lines.index(printed.block(ID)[0]) < printed.lines.index(
        printed.block(OTHER)[0]
    )
    assert printed.problems == [PROBLEM + line for line in of_first + of_last]


def test_done_means_a_threat_model_is_named_only_for_an_active_feature_that_holds_it(
    repo, capsys
):
    repo.feature(OTHER, scope=("other/",))
    repo.write(THREATS, "threats: [unclosed\n")
    repo.declare([boundary()])
    (line,) = check_lines(repo, capsys)
    assert show(repo, capsys).problems == [PROBLEM + line]
    # the feature that holds the boundary in scope is exempt, the other holds it not
    repo.config(g2={"exempt": [ID]})
    printed = show(repo, capsys)
    assert printed.problems == []
    assert printed.conditions(OTHER) == PASSED
    repo.contract(OTHER, scope=("greeter/",))
    assert show(repo, capsys).problems == [PROBLEM + line]


@pytest.mark.parametrize(
    "held, reason",
    [
        (b"- no mapping\n", "not a mapping"),
        (b"", "not a mapping"),
        (b"records: none\n", "records is not a list"),
        (b"\xff\xfe\x00", "cannot be read"),
        (b"records:\n  - condition: [G2.5\n", "YAML error at line 3"),
    ],
    ids=["a-list", "empty", "records-no-list", "not-utf8", "no-yaml"],
)
def test_done_means_an_unreadable_record_file_gets_one_line(repo, capsys, held, reason):
    repo.write(RECORD, held)
    printed = show(repo, capsys)
    assert printed.problems == [f"{PROBLEM}unreadable record: {RECORD} ({reason})"]
    assert printed.conditions() == [DONE, DONE, TO_DO, DONE, TO_DO]
    agree(repo, capsys, printed)


def test_done_means_g2s_problem_lines_follow_g1s_in_one_order(repo, capsys):
    repo.feature(OTHER)
    repo.config(
        ("G0", "G1", "G2"),
        g1={"exempt": ["ghost-one"]},
        g2={"exempt": ["ghost-b", "ghost-a"]},
    )
    repo.write(DECL, "- no mapping\n")
    (line,) = check_lines(repo, capsys)
    repo.write(f".sdlc/g1/{ID}.yaml", "- no mapping\n")
    repo.write(f".sdlc/g2/{OTHER}.yaml", "records: none\n")
    repo.write(RECORD, "- no mapping\n")
    assert show(repo, capsys).problems == [
        PROBLEM + text
        for text in (
            "g1.exempt names no feature: ghost-one",
            f"unreadable record: .sdlc/g1/{ID}.yaml (not a mapping)",
            "g2.exempt names no feature: ghost-b",
            "g2.exempt names no feature: ghost-a",
            line,
            f"unreadable record: {RECORD} (not a mapping)",
            f"unreadable record: .sdlc/g2/{OTHER}.yaml (records is not a list)",
        )
    ]


def test_done_means_an_absent_file_gets_no_line(repo, capsys):
    repo.declare([boundary()])  # its threat model is not written
    repo.remove(RECORD)
    printed = show(repo, capsys)
    assert printed.conditions() == [DONE, DONE, TO_DO, FAILED, TO_DO]
    assert printed.problems == []
    repo.remove(DECL)
    repo.remove(COMPONENTS)
    printed = show(repo, capsys)
    assert printed.conditions() == [TO_DO, FAILED, TO_DO, FAILED, TO_DO]
    assert printed.problems == []


# === a reading that ends on an error ============================================================


def raises(*args, **kwargs):
    raise RuntimeError("no such\nreading")


READERS = [
    ("read_hard_cores", "G2.1"),
    ("read_baselines", "G2.2"),
    ("read_review", "G2.3"),
    ("read_threats", "G2.4"),
    ("read_red", "G2.5"),
]


@pytest.mark.parametrize("reader, condition", READERS, ids=[row[1] for row in READERS])
def test_done_means_a_g2_reader_that_raises_reads_to_do_with_one_line_last(
    repo, capsys, monkeypatch, reader, condition
):
    repo.reds()
    repo.feature(OTHER, scope=("other/",))
    repo.write(f".sdlc/g2/{OTHER}.yaml", "- no mapping\n")
    repo.config(g2={"exempt": ["ghost"]})
    before = show(repo, capsys)
    assert before.conditions() == [DONE] * 5
    monkeypatch.setattr(g2, reader, raises)
    printed = show(repo, capsys)
    for cid in (ID, OTHER):
        assert printed.row(f"{cid}/G2/{condition}")["line"] == (
            f"    {cid}/G2/{condition} {CONDITIONS[condition]} [to do]"
        )
        assert printed.row(f"{cid}/G2/{condition}")["diagnostics"] == []
    for key in CONDITIONS:
        if key != condition:  # each other condition keeps its reading
            assert (
                printed.row(f"{ID}/G2/{key}")["line"]
                == before.row(f"{ID}/G2/{key}")["line"]
            )
    assert printed.row(f"{ID}/G2")["line"] == f"  {ID}/G2 Design / Architecture [doing]"
    assert printed.problems[: len(before.problems)] == before.problems
    assert printed.problems[len(before.problems) :] == [
        f"{PROBLEM}unreadable G2 reading: {cid}/G2/{condition} (RuntimeError: no such reading)"
        for cid in (ID, OTHER)
    ]


def test_done_means_whatever_g2s_part_ends_on_outside_a_reader_g1_keeps_its_readings(
    repo, capsys, monkeypatch
):
    repo.config(("G0", "G1", "G2"), g1={"schemas": []})
    repo.pass_g1()
    repo.reds()
    before = show(repo, capsys)
    assert before.conditions() == [DONE] * 5
    assert before.tag(f"{ID}/G1") == DONE
    monkeypatch.setattr(g1, "read_lint", raises)
    lint_down = show(repo, capsys)
    g1_line = (
        f"{PROBLEM}unreadable G1 reading: {ID}/G1/G1.1 (RuntimeError: no such reading)"
    )
    assert lint_down.problems == [g1_line]
    monkeypatch.setattr(g2, "is_active", raises)
    printed = show(repo, capsys)
    assert printed.gate(ID, "G2") == g2_lines(ID, TO_DO)
    assert printed.gate(ID, "G1") == lint_down.gate(ID, "G1")
    assert printed.row("gates/G1") == lint_down.row("gates/G1")
    assert printed.problems == [
        g1_line,
        f"{PROBLEM}unreadable G2 reading: G2 (RuntimeError: no such reading)",
    ]


def test_done_means_an_error_inside_g2s_readings_but_outside_a_reader_leaves_g2_to_do(
    repo, capsys, monkeypatch
):
    """The feature's scope is read before any reader is called."""
    repo.config(("G0", "G1", "G2"), g1={"exempt": [ID]})  # G1 reads no scope then
    repo.reds()
    before = show(repo, capsys)
    assert before.conditions() == [DONE] * 5
    accepted(repo, capsys)
    before = show(repo, capsys)
    monkeypatch.setattr(tree, "contract_scope", raises)
    printed = show(repo, capsys)
    assert printed.gate(ID, "G2") == g2_lines(ID, TO_DO)
    assert printed.gate(ID, "G1") == before.gate(ID, "G1")
    assert printed.problems == [
        f"{PROBLEM}unreadable G2 reading: G2 (RuntimeError: no such reading)"
    ]
    refused(repo, capsys, "G2.1")


def test_done_means_the_build_after_g1s_whole_reading_ended_reads_g2_and_ends_on_its_lines(
    repo, capsys, monkeypatch
):
    repo.config(("G0", "G1", "G2"), g1={"schemas": []}, g2={"exempt": ["ghost"]})
    repo.pass_g1()
    repo.reds()
    before = show(repo, capsys)
    assert before.conditions() == [DONE] * 5
    ghost = f"{PROBLEM}g2.exempt names no feature: ghost"
    assert before.problems == [ghost]
    monkeypatch.setattr(tree, "g1_problems", raises)
    printed = show(repo, capsys)
    assert printed.tag(f"{ID}/G1") == TO_DO  # the second build reads no G1 reading
    assert printed.gate(ID, "G2") == before.gate(ID, "G2")
    assert printed.problems == [
        f"{PROBLEM}unreadable G1 reading: G1 (RuntimeError: no such reading)",
        ghost,
    ]


def test_done_means_each_g1_reading_line_stands_before_each_g2_reading_line(
    repo, capsys, monkeypatch
):
    repo.config(("G0", "G1", "G2"), g1={"schemas": []})
    repo.feature(OTHER)
    assert show(repo, capsys).problems == []
    monkeypatch.setattr(g1, "read_lint", raises)
    monkeypatch.setattr(g2, "read_hard_cores", raises)
    ended = "(RuntimeError: no such reading)"
    assert show(repo, capsys).problems == [
        f"{PROBLEM}unreadable {gate} reading: {cid}/{gate}/{gate}.1 {ended}"
        for gate in ("G1", "G2")
        for cid in (ID, OTHER)
    ]


@pytest.fixture
def int_limit():
    """Python's limit on an integer's text, as it ships: 4300 digits."""
    if not hasattr(sys, "set_int_max_str_digits"):
        pytest.skip("this Python sets no limit on an integer's text")
    held = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(4300)
    yield
    sys.set_int_max_str_digits(held)


def test_done_means_an_exempt_entry_python_cannot_turn_into_text_never_stops_the_print(
    repo, capsys, int_limit
):
    repo.config(("G0", "G1", "G2"), g1={"schemas": []})
    repo.pass_g1()
    before = passes(repo, capsys)
    repo.write(
        CONFIG,
        "active_gates: [G0, G1, G2]\ng1: {schemas: []}\n"
        f"g2: {{exempt: [0x{'F' * 4000}]}}\n",
    )
    printed = show(repo, capsys)
    assert printed.row(f"{ID}/G2")["line"].endswith(
        "]"
    )  # exempts nothing: no `inactive`
    assert printed.gate(ID, "G1") == before.gate(ID, "G1")
    assert len(printed.problems) <= 1, printed.problems
    assert all("G2" in text or "g2.exempt" in text for text in printed.problems)


def test_done_means_an_exempt_entry_with_no_text_gets_no_line_and_the_next_one_gets_its_own(
    repo, capsys, int_limit
):
    before = passes(repo, capsys)
    repo.write(
        CONFIG, f"active_gates: [G0, G2]\ng2: {{exempt: [0x{'F' * 4000}, ghost]}}\n"
    )
    printed = show(repo, capsys)
    assert printed.gate(ID, "G2") == before.gate(ID, "G2")
    assert printed.problems == [f"{PROBLEM}g2.exempt names no feature: ghost"]


# === G2.5 from the same build, the pane, the codes ==============================================


@pytest.mark.parametrize("closes", ["the-unit", "the-contract"])
def test_done_means_g2_5_takes_each_units_state_from_the_one_build(
    repo, capsys, monkeypatch, closes
):
    repo.reds()
    repo.write(unit_file(OTHER_U), TEST_TEXT + "# a later unit\n")
    # another contract's closed unit of the same id closes nothing here
    repo.feature(OTHER)
    assert mark(repo, capsys, "done", f"{OTHER}/{OTHER_U}") == (
        0,
        f"{OTHER}/{OTHER_U}: done\n",
        "",
    )
    printed = show(repo, capsys)
    assert printed.conditions() == [DONE, DONE, DONE, DONE, TO_DO]
    agree(repo, capsys, printed)
    rid = f"{ID}/{OTHER_U}" if closes == "the-unit" else ID
    assert mark(repo, capsys, "done", rid) == (0, f"{rid}: done\n", "")
    with monkeypatch.context() as patched:  # the fixture's isolation stays
        builds = counted_builds(patched)
        printed = show(repo, capsys)
    assert len(builds) == 1, "the tree builds no second tree for G2.5"
    assert printed.conditions() == [DONE] * 5
    assert printed.tag(f"{ID}/G2") == DONE
    assert printed.problems == []
    assert check_states(repo, capsys)[0]["G2.5"] == DONE


def test_done_means_a_closed_unit_with_no_red_record_does_not_read_done(repo, capsys):
    repo.reds(U)
    assert mark(repo, capsys, "done", f"{ID}/{OTHER_U}") == (
        0,
        f"{ID}/{OTHER_U}: done\n",
        "",
    )
    printed = show(repo, capsys)
    assert printed.conditions() == PASSED
    agree(repo, capsys, printed)


def test_done_means_the_pane_watches_the_g2_record_folder(repo):
    assert ".sdlc/g2" in tree_view.WATCHED
    repo.remove(RECORD)
    before = tree_view.scan(repo.root)
    repo.records(design_review())
    after = tree_view.scan(repo.root)
    assert set(after) - set(before) == {RECORD}


def test_done_means_the_gate_list_gives_each_g2_condition_its_codes():
    (gate,) = [held for held in tree.gate_list() if held["id"] == "G2"]
    assert {c["id"]: c.get("rules") for c in gate["conditions"]} == {
        "G2.1": [],
        "G2.2": ["DA201", "DA202"],
        "G2.3": ["DA301"],
        "G2.4": ["DA401", "DA402", "DA403"],
        "G2.5": ["DA501", "DA502", "DA503", "DA504"],
    }


# === three edges of the declarations ============================================================


def commit(root: Path) -> None:
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "x")


@pytest.mark.parametrize(
    "written", ["a-file-with-slashes", "a-file-as-the-system-writes-it", "a-folder"]
)
def test_done_means_an_absolute_baseline_inside_the_repository_reads_from_the_root(
    repo, capsys, written
):
    repo.write(BASELINE, "openapi: 3.1.0\n")
    commit(repo.root)
    repo.declare([], [public(baseline=BASELINE)])
    assert check_states(repo, capsys)[0]["G2.2"] == DONE
    path = repo.root / BASELINE
    named = {
        "a-file-with-slashes": path.as_posix(),
        "a-file-as-the-system-writes-it": str(path),
        "a-folder": path.parent.as_posix(),
    }[written]
    repo.declare([], [public(baseline=named)])
    code, out, err = cli(capsys, "g2-check", ID, "--root", repo.root)
    assert (code, err) == (0, ""), (out, err)
    passes(repo, capsys)
    accepted(repo, capsys)


@pytest.mark.parametrize(
    "name",
    ["Apply-Discount", "APPLY-DISCOUNT", f"{ID}.", "Refund-Order"],
    ids=["capitals", "all-capitals", "a-dot-after", "another-contract"],
)
def test_done_means_an_abuse_cases_contract_is_matched_to_its_folder_letter_for_letter(
    repo, capsys, name
):
    repo.feature(OTHER, scope=("other/",))
    exact = OTHER if name == "Refund-Order" else ID
    repo.declare([boundary()])
    repo.dump(THREATS, threat_model(BOUNDARY, case(check=f"{exact}/SC1.1")))
    assert check_states(repo, capsys)[0]["G2.4"] == DONE
    accepted(repo, capsys)
    repo.dump(THREATS, threat_model(BOUNDARY, case(check=f"{name}/SC1.1")))
    statuses, messages = check_states(repo, capsys)
    assert statuses["G2.4"] == FAILED
    assert messages["G2.4"] == [f"G2.4: abuse case AC1 of {BOUNDARY} names no check"]
    agree(repo, capsys, show(repo, capsys))
    held_at(repo, capsys, "G2.4")


@pytest.mark.parametrize("blank", ["", "   ", "\t"], ids=["empty", "spaces", "a-tab"])
def test_done_means_a_blank_threat_model_names_no_file_and_gets_no_line(
    repo, capsys, blank
):
    repo.declare([boundary(model=blank)])
    code, out, err = cli(capsys, "g2-check", ID, "--root", repo.root)
    assert (code, err) == (1, ""), (out, err)
    assert out.splitlines()[0] == f"{ID}: DA401 {NO_MODEL}"
    printed = show(repo, capsys)
    assert printed.row(f"{ID}/G2/G2.4")["diagnostics"] == [NO_MODEL]
    assert printed.problems == []
