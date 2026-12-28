"""G2.1, G2.2 and G2.4 suite: the declarations (contract: g2-design-architecture,
unit gd4-declarations; checks SC4.1, SC4.2 and SC4.3).

run: python -m pytest tests/test_g2_declarations.py -q

What the unit pins:

- specs/boundaries.yaml declares the trust boundaries and the public contracts,
  and specs/threats/{boundary}.yaml holds a threat model. Each shape is a JSON
  schema of the package.
- `g2-check` reads G2.1 from specs/components.yaml, G2.2 from each public
  contract in scope and its baseline in `HEAD`, and G2.4 from each trust
  boundary in scope and its threat model. It exits 0 when G2.1 to G2.4 read
  `done`.
- a file that stands and cannot be used gives one line on stderr and counts as
  absent.
- the kit declares its own public contract and trust boundary.

The fixture repository reads `done` at G2.1 to G2.4: no component, two empty
lists and a design review that checks the 7 items. A test makes a git
repository only where a baseline must be committed. A test that expects
`failed` or `to do` first shows `done` from files that read well, and then
changes one of them.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

import taskcontract
from conftest import write_seat_roster
from taskcontract.__main__ import main

KIT = Path(__file__).resolve().parent.parent
PACKAGE = Path(taskcontract.__file__).resolve().parent
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows

ID, OTHER = "apply-discount", "refund-order"
U, OTHER_U = "u1-greet", "u2-other"
CONTRACT = f"specs/{ID}/contract.yaml"
RECORD = f".sdlc/g2/{ID}.yaml"
DECL = "specs/boundaries.yaml"
COMPONENTS = "specs/components.yaml"
BOUNDARY, API = "payment-webhook", "orders-api"
THREATS = f"specs/threats/{BOUNDARY}.yaml"
BASELINE = "specs/baselines/openapi.yaml"
DECL_SCHEMA = "boundary-declaration.schema.json"
THREAT_SCHEMA = "threat-model.schema.json"
KINDS = [
    "spoofing",
    "tampering",
    "repudiation",
    "information disclosure",
    "denial of service",
    "elevation of privilege",
]
ITEMS = [
    "Why articulated",
    "Alternatives recorded",
    "Consequences name the enforcing artifact",
    "No conflict",
    "Trigger coverage",
    "Structural rules have teeth",
    "Typestate applicability",
]

NO_CONTRACT = (
    f"{ID}: DA202 G2.2: no public contract is declared; declare each one, "
    "or declare none"
)
NO_BOUNDARY = (
    f"{ID}: DA403 G2.4: no trust boundary is declared; declare each one, "
    "or declare none"
)
NAMELESS = (
    f"{ID}: DA504 G2.5: u3-nameless names no check; name each check it delivers "
    "in its acceptance_sketch"
)
UNREADABLE_DECL = f"unreadable boundary declaration: {DECL} ("
DEEP = "[" * 5000 + "]" * 5000  # PyYAML ends on a RecursionError
ABSENT = object()  # a key that is left out


def no_model(boundary: str = BOUNDARY) -> str:
    """Message 7."""
    return f"{ID}: DA401 G2.4: trust boundary {boundary} has no threat model"


def no_check(case: str = "AC1", boundary: str = BOUNDARY) -> str:
    """Message 8."""
    return f"{ID}: DA402 G2.4: abuse case {case} of {boundary} names no check"


def no_baseline(name: str = API) -> str:
    """Message 9."""
    return f"{ID}: DA201 G2.2: public contract {name} has no committed baseline"


def unreadable_model(path: str = THREATS) -> str:
    return f"unreadable threat model: {path} ("


# --- the shapes -----------------------------------------------------------------------


def made(base: dict, keys: dict) -> dict:
    for key, value in keys.items():
        if value is ABSENT:
            base.pop(key, None)
        else:
            base[key] = value
    return base


def boundary(name: str = BOUNDARY, paths=("greeter/",), model=THREATS, **keys) -> dict:
    return made(
        {"id": name},
        {
            "paths": paths if paths is ABSENT else list(paths),
            "threat_model": model,
            **keys,
        },
    )


def public(name: str = API, paths=("greeter/",), baseline=BASELINE, **keys) -> dict:
    return made(
        {"id": name},
        {
            "paths": paths if paths is ABSENT else list(paths),
            "baseline": baseline,
            **keys,
        },
    )


def declaration(trust=(), contracts=()) -> dict:
    return {
        "version": 1,
        "trust_boundaries": list(trust),
        "public_contracts": list(contracts),
    }


def case(name: str = "AC1", **keys) -> dict:
    return made(
        {"id": name, "case": "a caller changes the amount", "check": f"{ID}/SC1.1"},
        keys,
    )


def threats(*cases: dict) -> list[dict]:
    """The six kinds: tampering holds `cases`, each other kind says it has none."""
    return [
        {"kind": kind, "abuse_cases": list(cases)}
        if kind == "tampering" and cases
        else {"kind": kind, "none": "the gateway signs each call"}
        for kind in KINDS
    ]


def threat_model(name: str = BOUNDARY, cases=None, **keys) -> dict:
    held = threats(*([case()] if cases is None else cases))
    return made({"version": 1, "boundary": name, "threats": held}, keys)


def edited(edit) -> dict:
    """A good threat model with one change."""
    doc = threat_model()
    edit(doc)
    return doc


def kinds_of(doc: dict) -> dict:
    return {entry["kind"]: entry for entry in doc["threats"]}


def without(kind: str):
    return lambda doc: doc["threats"].remove(kinds_of(doc)[kind])


def twice(kind: str):
    return lambda doc: doc["threats"].append(copy.deepcopy(kinds_of(doc)[kind]))


# --- the fixture repository -------------------------------------------------------------


def unit(uid: str, *sketch: str, done: str | None = None) -> dict:
    return {
        "unit": uid,
        "id": uid,
        "confirmed_by": ["po"],
        "done_means": done or f"the work of {uid} is done",
        "acceptance_sketch": list(sketch),
    }


UNITS = [
    unit(U, "verify that greet names the person (SC1.1)"),
    unit(OTHER_U, "verify the other thing (SC2.1)"),
]


def contract_doc(name: str = ID, units=None, scope=("greeter/",)) -> dict:
    return {
        "id": name,
        "title": "A fixture feature",
        "intent": "A contract with a scope of its own and enough words to pass the door.",
        "scope": list(scope),
        "non_goals": ["nothing beyond the scope"],
        "decomposition": list(units or UNITS),
        "dependencies": [],
        "entities": [],
        "provenance": {"origin": "human-request", "ref": f"docs/features/{name}.md"},
    }


def document(revision: int) -> str:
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
        + "\n## Statement\n\nWords.\n"
    )


def design_review(unchecked: dict | None = None) -> dict:
    unchecked = unchecked or {}
    held = []
    for n, name in enumerate(ITEMS, start=1):
        entry = {"n": n, "name": name, "checked": n not in unchecked}
        if n in unchecked:
            entry["section"] = unchecked[n]
        held.append(entry)
    return {
        "condition": "G2.3",
        "at": "2026-12-26T09:00:00Z",
        "head": "3f2a1b0",
        "by": "Ann Lee",
        "seat": "engineer",
        "requirements": "r5",
        "design": "r4",
        "items": held,
    }


def red(uid: str, file: str, text: str) -> dict:
    return {
        "condition": "G2.5",
        "at": "2026-12-26T10:00:00Z",
        "head": "3f2a1b0",
        "unit": uid,
        "base": "3f2a1b0",
        "file": file,
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "tests": [{"name": "test_one", "checks": [], "result": "red"}],
        "receipts": [],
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
    )
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")


class Repo:
    """One repository at <tmp>/repo with G2 active; never the working directory."""

    def __init__(self, tmp: Path, root: Path | None = None):
        self.tmp = tmp
        self.root = root or tmp / "repo"
        self.root.mkdir(parents=True, exist_ok=True)
        write_seat_roster(self.root, values=("po", "engineer"))
        self.dump(
            ".sdlc/config.yaml",
            {"active_gates": ["G0", "G2"], "g2": {"exempt": ["another-feature"]}},
        )
        self.contract()
        self.dump(COMPONENTS, {"version": 1, "components": []})
        self.declare()
        self.write(f"docs/features/{ID}.md", document(5))
        self.write(f"docs/features/{ID}.design.md", document(4))
        self.dump(RECORD, {"records": [design_review()]})

    def write(self, rel: str, text) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        return path

    def dump(self, rel: str, doc) -> Path:
        return self.write(rel, yaml.safe_dump(doc, sort_keys=False))

    def remove(self, rel: str) -> None:
        (self.root / rel).unlink()

    def contract(
        self, *more: dict, name: str = ID, units=None, scope=("greeter/",)
    ) -> None:
        self.dump(
            f"specs/{name}/contract.yaml",
            contract_doc(name, [*(units or UNITS), *more], scope),
        )

    def declare(self, trust=(), contracts=()) -> None:
        self.dump(DECL, declaration(trust, contracts))

    def modelled(self, doc: dict | None = None) -> None:
        """One trust boundary in scope with a threat model that reads well."""
        self.dump(THREATS, doc or threat_model())
        self.declare([boundary()])

    def commit(self) -> None:
        """Commit everything under the root."""
        if not (self.root / ".git").exists():
            git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "x")

    def baselined(self, baseline: str = BASELINE) -> None:
        """One public contract in scope with its baseline committed."""
        self.write(BASELINE, "openapi: 3.1.0\n")
        self.declare([], [public(baseline=baseline)])
        self.commit()

    def files(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in self.root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        }


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)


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


def check(repo: Repo, capsys, *extra: str):
    return cli(capsys, "g2-check", ID, "--root", repo.root, *extra)


def state(g2_1="done", g2_2="done", g2_3="done", g2_4="done", g2_5="to do") -> str:
    return f"G2.1 {g2_1}, G2.2 {g2_2}, G2.3 {g2_3}, G2.4 {g2_4}, G2.5 {g2_5}"


def reads(repo: Repo, capsys, *findings: str, err: str | None = "", **states) -> str:
    """`g2-check` prints these findings and these states and no other line, with
    `g2-green` first and exit 0 when G2.1 to G2.4 read done, else exit 1. The
    stderr comes back, and is empty unless `err` is None."""
    line = state(**states)
    green = line.split(", G2.5")[0] == state().split(", G2.5")[0]
    lines = [*([f"g2-green: {ID}"] if green else []), *findings, f"{ID}: {line}"]
    code, out, got = check(repo, capsys)
    assert (code, out.splitlines()) == (0 if green else 1, lines), (out, got)
    if err is not None:
        assert got == err
    return got


def fails_2_2(repo: Repo, capsys, *findings: str) -> None:
    reads(repo, capsys, *findings, g2_2="failed")


def fails_2_4(repo: Repo, capsys, *findings: str, err: str | None = "") -> str:
    return reads(repo, capsys, *findings, g2_4="failed", err=err)


def undeclared(repo: Repo, capsys, err: str | None = "") -> str:
    """Both conditions read the declaration as absent: messages 11 and 10."""
    return reads(
        repo, capsys, NO_CONTRACT, NO_BOUNDARY, g2_2="failed", g2_4="failed", err=err
    )


def warned(err: str, *starts: str) -> list[str]:
    """stderr holds one line for each start, in this order, each closed by `)`;
    the reasons come back."""
    lines = err.splitlines()
    assert len(lines) == len(starts) and err.endswith("\n"), err
    for line, start in zip(lines, starts, strict=True):
        assert (
            line.startswith(start)
            and line.endswith(")")
            and line[len(start) : -1].strip()
        ), err
    return [line[len(start) : -1] for line, start in zip(lines, starts, strict=True)]


# === the two shapes =========================================================================


def schema(name: str) -> dict:
    path = PACKAGE / "schemas" / name
    assert path.is_file(), f"the package holds no schemas/{name}"
    return json.loads(path.read_text(encoding="utf-8"))


def fits(name: str, doc) -> bool:
    return jsonschema.Draft202012Validator(schema(name)).is_valid(doc)


@pytest.mark.parametrize("name", [DECL_SCHEMA, THREAT_SCHEMA])
def test_done_means_each_new_schema_is_a_draft_2020_12_schema_with_a_title(name):
    held = schema(name)
    assert held["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert isinstance(held.get("title"), str) and held["title"].strip()
    jsonschema.Draft202012Validator.check_schema(held)


def test_done_means_the_declaration_schema_takes_the_designs_shape():
    for doc in (
        declaration([boundary()], [public()]),
        declaration(),
        {"version": 1},
        {"version": 1, "trust_boundaries": []},
        {"version": 1, "public_contracts": []},
        declaration([boundary(threat_model=ABSENT)], [public(baseline=ABSENT)]),
        {**declaration([boundary(owner="po")]), "note": "words"},
        declaration([boundary("abc")], [public("a" + "-1" * 31)]),
    ):
        assert fits(DECL_SCHEMA, doc), doc


BAD_ENTRIES = {
    "no-id": {"id": ABSENT},
    "no-paths": {"paths": ABSENT},
    "empty-paths": {"paths": []},
    "paths-a-text": {"paths": "greeter/"},
    "an-empty-path": {"paths": [""]},
    "a-path-a-number": {"paths": [7]},
    "a-short-id": {"id": "ab"},
    "a-capital-id": {"id": "Orders"},
    "a-long-id": {"id": "a" * 65},
    "an-id-that-ends-in-a-line-break": {"id": "orders-api\n"},
}


@pytest.mark.parametrize("keys", BAD_ENTRIES.values(), ids=BAD_ENTRIES)
def test_done_means_the_declaration_schema_refuses_a_bad_entry(keys):
    for doc in (
        declaration([made(boundary(), keys)]),
        declaration([], [made(public(), keys)]),
    ):
        assert not fits(DECL_SCHEMA, doc), doc


def test_done_means_the_declaration_schema_refuses_another_shape():
    for doc in (
        {},
        {"trust_boundaries": []},
        {"version": 2},
        {"version": "1"},
        [],
        {"version": 1, "trust_boundaries": "none"},
        {"version": 1, "public_contracts": None},
        {"version": 1, "trust_boundaries": ["payment-webhook"]},
        declaration([boundary(model=7)]),
        declaration([], [public(baseline=7)]),
    ):
        assert not fits(DECL_SCHEMA, doc), doc


def test_sc4_1_the_threat_model_schema_takes_the_designs_shape():
    every = [{"kind": kind, "abuse_cases": [case()]} for kind in KINDS]
    for doc in (
        threat_model(),
        threat_model(cases=[]),
        threat_model(threats=every),
        threat_model(threats=every[::-1]),
        threat_model(cases=[case(check=ABSENT)]),
        threat_model(cases=[case(check=None)]),
    ):
        assert fits(THREAT_SCHEMA, doc), doc


BAD_MODELS = {
    "no-version": lambda d: d.pop("version"),
    "version-2": lambda d: d.update(version=2),
    "no-boundary": lambda d: d.pop("boundary"),
    "no-threats": lambda d: d.pop("threats"),
    **{f"{kind.replace(' ', '-')}-absent": without(kind) for kind in KINDS},
    **{f"{kind.replace(' ', '-')}-twice": twice(kind) for kind in KINDS},
    "an-unknown-kind": lambda d: d["threats"].append(
        {"kind": "phishing", "none": "no mail"}
    ),
    "another-kind-in-one-place": lambda d: d["threats"][0].update(kind="phishing"),
    "a-kind-in-capitals": lambda d: d["threats"][0].update(kind="Spoofing"),
    "both-cases-and-none": lambda d: kinds_of(d)["tampering"].update(
        none="and yet none"
    ),
    "neither-cases-nor-none": lambda d: kinds_of(d)["spoofing"].pop("none"),
    "no-abuse-case-in-the-list": lambda d: kinds_of(d)["tampering"].update(
        abuse_cases=[]
    ),
    "an-empty-reason": lambda d: kinds_of(d)["spoofing"].update(none=""),
    "a-case-with-no-id": lambda d: kinds_of(d)["tampering"]["abuse_cases"][0].pop("id"),
    "a-case-with-no-case": lambda d: kinds_of(d)["tampering"]["abuse_cases"][0].pop(
        "case"
    ),
    "an-empty-case": lambda d: kinds_of(d)["tampering"]["abuse_cases"][0].update(
        case=""
    ),
    "a-case-that-ends-in-a-line-break": lambda d: kinds_of(d)["tampering"][
        "abuse_cases"
    ][0].update(case="one\n"),
    "a-case-of-two-lines": lambda d: kinds_of(d)["tampering"]["abuse_cases"][0].update(
        case="one\ntwo"
    ),
    "a-case-id-of-two-lines": lambda d: kinds_of(d)["tampering"]["abuse_cases"][
        0
    ].update(id="AC1\nAC2"),
    "a-case-id-that-ends-in-a-line-break": lambda d: kinds_of(d)["tampering"][
        "abuse_cases"
    ][0].update(id="AC1\n"),
    "an-empty-case-id": lambda d: kinds_of(d)["tampering"]["abuse_cases"][0].update(
        id=""
    ),
}


@pytest.mark.parametrize("edit", BAD_MODELS.values(), ids=BAD_MODELS)
def test_sc4_1_the_threat_model_schema_refuses_another_shape(edit):
    assert not fits(THREAT_SCHEMA, edited(edit))


# === SC4.3: none declared passes, nothing declared fails ======================================


def test_sc4_3_a_repository_that_declares_none_reads_done_at_g2_2_and_g2_4(
    repo, capsys
):
    reads(repo, capsys)


def test_sc4_3_with_no_declaration_file_both_conditions_fail_with_messages_11_and_10(
    repo, capsys
):
    reads(repo, capsys)
    repo.remove(DECL)
    undeclared(repo, capsys)  # an absent file gets no stderr line


def test_sc4_3_with_no_trust_boundaries_key_g2_4_alone_fails_with_message_10(
    repo, capsys
):
    reads(repo, capsys)
    repo.dump(DECL, {"version": 1, "public_contracts": []})
    fails_2_4(repo, capsys, NO_BOUNDARY)


def test_sc4_3_with_no_public_contracts_key_g2_2_alone_fails_with_message_11(
    repo, capsys
):
    reads(repo, capsys)
    repo.dump(DECL, {"version": 1, "trust_boundaries": []})
    fails_2_2(repo, capsys, NO_CONTRACT)


def test_sc4_3_a_declaration_with_neither_key_reads_and_fails_both(repo, capsys):
    reads(repo, capsys)
    repo.dump(DECL, {"version": 1})
    undeclared(repo, capsys)


def test_sc4_3_an_unknown_extra_key_is_no_fault(repo, capsys):
    repo.dump(THREATS, threat_model())
    repo.dump(DECL, {**declaration([boundary(owner="po")]), "note": "words"})
    reads(repo, capsys)


def test_sc4_3_one_id_may_stand_once_in_each_list(repo, capsys):
    repo.declare(
        [boundary("same-id", paths=["elsewhere/"])],
        [public("same-id", paths=["elsewhere/"])],
    )
    reads(repo, capsys)


def entries(*held: dict) -> str:
    return yaml.safe_dump(declaration(held), sort_keys=False)


FAR = ["elsewhere/"]
BAD_DECLARATIONS = {
    "no-yaml": b"version: [1\n",
    "not-utf8": b"\xff\xfe\x00",
    "a-yaml-list": b"- version: 1\n",
    "an-empty-file": b"",
    "no-version": b"trust_boundaries: []\npublic_contracts: []\n",
    "version-2": b"version: 2\ntrust_boundaries: []\npublic_contracts: []\n",
    "a-version-of-two-lines": b'version: "1\\n2"\n',
    "a-list-that-is-a-text": b"version: 1\ntrust_boundaries: none\npublic_contracts: []\n",
    "an-entry-with-no-paths": entries(boundary(paths=ABSENT)),
    "an-id-that-ends-in-a-line-break": entries(
        boundary("payment-webhook\n", paths=FAR)
    ),
    "a-boundary-id-twice": entries(boundary(paths=FAR), boundary(paths=["other/"])),
    "a-contract-id-twice": yaml.safe_dump(
        declaration([], [public(paths=FAR), public(paths=["other/"])])
    ),
    "an-unknown-tag": b"version: !nothing 1\n",
    "deep-nesting": f"version: 1\ntrust_boundaries: {DEEP}\n",
}


@pytest.mark.parametrize("text", BAD_DECLARATIONS.values(), ids=BAD_DECLARATIONS)
def test_sc4_3_a_declaration_that_cannot_be_used_counts_as_absent_and_gets_one_line(
    repo, capsys, text
):
    reads(repo, capsys)
    repo.write(DECL, text)
    warned(undeclared(repo, capsys, err=None), UNREADABLE_DECL)


@pytest.mark.parametrize("key", ["threat_model", "baseline"])
@pytest.mark.parametrize("how", ["above-the-root", "absolute", "of-two-lines"])
def test_sc4_3_a_path_outside_the_repository_makes_the_whole_declaration_unreadable(
    repo, capsys, key, how
):
    """The file stands, and the entry is out of the feature's scope."""
    outside = repo.tmp / "outside.yaml"
    outside.write_text("version: 1\n", encoding="utf-8")
    path = {
        "above-the-root": "../outside.yaml",
        "absolute": outside.as_posix(),
        "of-two-lines": "../a\nb.yaml",
    }[how]
    reads(repo, capsys)
    if key == "threat_model":
        repo.declare([boundary(paths=FAR, model=path)])
    else:
        repo.declare([], [public(paths=FAR, baseline=path)])
    warned(undeclared(repo, capsys, err=None), UNREADABLE_DECL)


def test_sc4_3_the_line_gives_the_class_and_message_of_any_other_exception_of_the_yaml_reader(
    repo, capsys
):
    reads(repo, capsys)
    repo.write(DECL, "version: 1\ntrust_boundaries: !!bool maybe\n")
    undeclared(repo, capsys, err=f"{UNREADABLE_DECL}KeyError: 'maybe')\n")
    repo.write(DECL, "version: 1\ntrust_boundaries: !!timestamp maybe\n")
    (reason,) = warned(undeclared(repo, capsys, err=None), UNREADABLE_DECL)
    assert reason.startswith("AttributeError: "), reason


# === SC4.1: a trust boundary needs a threat model with checks ==================================


@pytest.mark.parametrize(
    "how", ["no-key", "a-path-that-names-nothing", "the-file-removed"]
)
def test_sc4_1_a_boundary_in_scope_with_no_threat_model_gives_message_7(
    repo, capsys, how
):
    repo.modelled()
    reads(repo, capsys)
    if how == "no-key":
        repo.declare([boundary(threat_model=ABSENT)])
    elif how == "a-path-that-names-nothing":
        repo.declare([boundary(model="specs/threats/none.yaml")])
    else:
        repo.remove(THREATS)
    fails_2_4(repo, capsys, no_model())  # an absent file gets no stderr line


def dumped(edit) -> str:
    return yaml.safe_dump(edited(edit), sort_keys=False)


UNUSABLE_MODELS = {
    "no-yaml": b"threats: [unclosed\n",
    "not-utf8": b"\xff\xfe\x00",
    "a-yaml-list": b"- version: 1\n",
    "an-empty-file": b"",
    "an-unknown-tag": b"version: !nothing 1\n",
    "deep-nesting": f"version: 1\nthreats: {DEEP}\n",
    "another-boundarys": yaml.safe_dump(threat_model("refund-webhook")),
    **{
        name: dumped(BAD_MODELS[name])
        for name in (
            "version-2",
            "no-boundary",
            "tampering-absent",
            "spoofing-twice",
            "another-kind-in-one-place",
            "both-cases-and-none",
            "neither-cases-nor-none",
            "no-abuse-case-in-the-list",
            "an-empty-reason",
            "a-case-with-no-id",
            "a-case-of-two-lines",
            "a-case-id-that-ends-in-a-line-break",
        )
    },
}


@pytest.mark.parametrize("text", UNUSABLE_MODELS.values(), ids=UNUSABLE_MODELS)
def test_sc4_1_a_threat_model_that_cannot_be_used_gives_message_7_and_one_line(
    repo, capsys, text
):
    repo.modelled()
    reads(repo, capsys)
    repo.write(THREATS, text)
    warned(fails_2_4(repo, capsys, no_model(), err=None), unreadable_model())


def test_sc4_1_a_threat_model_that_is_a_folder_gives_message_7(repo, capsys):
    repo.modelled()
    reads(repo, capsys)
    repo.declare([boundary(model="specs/threats")])
    fails_2_4(repo, capsys, no_model(), err=None)


@pytest.mark.parametrize("fault", [without, twice], ids=["absent", "twice"])
@pytest.mark.parametrize("kind", KINDS, ids=[k.replace(" ", "-") for k in KINDS])
def test_sc4_1_the_reason_names_the_kind_that_is_absent_or_stands_twice(
    repo, capsys, fault, kind
):
    repo.modelled()
    reads(repo, capsys)
    repo.dump(THREATS, edited(fault(kind)))
    (reason,) = warned(
        fails_2_4(repo, capsys, no_model(), err=None), unreadable_model()
    )
    assert [k for k in KINDS if k in reason] == [kind], reason


def test_sc4_1_a_threat_model_the_yaml_reader_ends_on_gives_its_class_and_message(
    repo, capsys
):
    repo.modelled()
    reads(repo, capsys)
    repo.write(THREATS, "version: !!bool maybe\n")
    fails_2_4(repo, capsys, no_model(), err=f"{unreadable_model()}KeyError: 'maybe')\n")


def test_sc4_1_the_lines_and_the_findings_keep_the_declarations_order(repo, capsys):
    """`mid-hook` is out of scope: its broken file gives no line."""
    names = ["zeta-hook", "mid-hook", "gone-hook", "alpha-hook"]
    paths = {name: f"specs/threats/{name}.yaml" for name in names}
    held = [
        boundary(
            name, paths=FAR if name == "mid-hook" else ["greeter/"], model=paths[name]
        )
        for name in names
    ]
    for name in names:
        repo.dump(paths[name], threat_model(name))
    repo.declare(held)
    reads(repo, capsys)
    for name in ("zeta-hook", "mid-hook", "alpha-hook"):
        repo.write(paths[name], "threats: [unclosed\n")
    repo.remove(paths["gone-hook"])
    err = fails_2_4(
        repo,
        capsys,
        no_model("zeta-hook"),
        no_model("gone-hook"),
        no_model("alpha-hook"),
        err=None,
    )
    warned(
        err, unreadable_model(paths["zeta-hook"]), unreadable_model(paths["alpha-hook"])
    )


def test_sc4_1_a_line_on_stderr_leaves_the_json_envelope_and_the_exit_code(
    repo, capsys
):
    repo.modelled()
    reads(repo, capsys)
    repo.write(THREATS, "threats: [unclosed\n")
    code, out, err = check(repo, capsys, "--json")
    assert code == 1, (out, err)
    assert json.loads(out)["findings"] == [
        {
            "feature": ID,
            "condition": "G2.4",
            "rule": "DA401",
            "message": no_model().split("DA401 ")[1],
        }
    ]
    warned(err, unreadable_model())


@pytest.mark.parametrize("value", [ABSENT, None], ids=["absent", "null"])
def test_sc4_1_an_abuse_case_with_no_check_gives_message_8(repo, capsys, value):
    repo.modelled()
    reads(repo, capsys)
    repo.dump(THREATS, threat_model(cases=[case(check=value)]))
    fails_2_4(repo, capsys, no_check())


NO_CHECKS = {
    "no-contract": "SC1.1",
    "an-absent-contract": "no-such-feature/SC1.1",
    "a-check-no-unit-names": f"{ID}/SC9.9",
    "a-longer-id": f"{ID}/SC1.10",
    "no-check": f"{ID}/",
    "a-contract-alone": ID,
    "an-empty-contract": "/SC1.1",
    "a-third-part": f"{ID}/SC1.1/x",
    "words": "the amount is checked",
    "a-very-long-name": "x" * 300 + "/SC1.1",
    "a-null-byte": "\0/SC1.1",
}


@pytest.mark.parametrize("text", NO_CHECKS.values(), ids=NO_CHECKS)
def test_sc4_1_a_text_that_names_no_check_of_a_contract_gives_message_8(
    repo, capsys, text
):
    repo.modelled()
    reads(repo, capsys)
    repo.dump(THREATS, threat_model(cases=[case(check=text)]))
    fails_2_4(repo, capsys, no_check())


def test_sc4_1_a_check_is_matched_whole(repo, capsys):
    repo.modelled()
    reads(repo, capsys)
    repo.contract(
        units=[unit(U, "verify that greet names the person (SC1.10)"), UNITS[1]]
    )
    fails_2_4(repo, capsys, no_check())


def test_sc4_1_a_check_that_stands_in_done_means_alone_is_not_named(repo, capsys):
    repo.modelled()
    reads(repo, capsys)
    repo.contract(
        units=[
            unit(U, "verify that greet names the person (SC4.4)", done="SC1.1 holds"),
            UNITS[1],
        ]
    )
    fails_2_4(repo, capsys, no_check())


def test_sc4_1_a_check_of_any_contract_under_specs_resolves(repo, capsys):
    repo.contract(
        name=OTHER,
        units=[
            unit("u1-refund", "verify the refund (SC7.1)"),
            unit("u2-refund", "verify the limit (SC7.2)"),
        ],
    )
    repo.modelled(threat_model(cases=[case(check=f"{OTHER}/SC7.2")]))
    reads(repo, capsys)


@pytest.mark.parametrize(
    "folder, stands",
    [("..", "contract.yaml"), (".", "specs/contract.yaml")],
    ids=["dot-dot", "dot"],
)
def test_sc4_1_a_folder_name_that_is_no_contract_gives_message_8(
    repo, capsys, folder, stands
):
    """A file stands where that path leads, and names the check."""
    repo.dump(stands, contract_doc(OTHER, [unit("u1-x", "verify it (SC5.5)")]))
    repo.modelled()
    reads(repo, capsys)
    repo.dump(THREATS, threat_model(cases=[case(check=f"{folder}/SC5.5")]))
    fails_2_4(repo, capsys, no_check())


BROKEN_CONTRACTS = {
    "no-yaml": b"decomposition: [unclosed\n",
    "not-utf8": b"\xff\xfe\x00",
    "a-yaml-list": b"- SC7.1\n",
    "an-empty-file": b"",
    "a-KeyError": b"decomposition: !!bool maybe\n",
    "an-AttributeError": b"decomposition: !!timestamp maybe\n",
    "deep-nesting": f"decomposition: {DEEP}\n",
}


@pytest.mark.parametrize("text", BROKEN_CONTRACTS.values(), ids=BROKEN_CONTRACTS)
def test_sc4_1_a_contract_the_yaml_reader_fails_on_gives_message_8(repo, capsys, text):
    repo.contract(name=OTHER, units=[unit("u1-refund", "verify the refund (SC7.1)")])
    repo.modelled(threat_model(cases=[case(check=f"{OTHER}/SC7.1")]))
    reads(repo, capsys)
    repo.write(f"specs/{OTHER}/contract.yaml", text)
    fails_2_4(repo, capsys, no_check())


def test_sc4_1_a_threat_model_with_no_abuse_case_at_all_reads_done(repo, capsys):
    repo.modelled(threat_model(cases=[]))
    reads(repo, capsys)


def test_sc4_1_each_abuse_case_is_named_in_the_files_order_one_id_twice_included(
    repo, capsys
):
    """tampering stands before spoofing in this file, so its cases are named first."""
    repo.modelled()
    reads(repo, capsys)
    held = threats(case("AC9", check=None), case("AC3"), case("AC9", check="SC1.1"))
    by_kind = {entry["kind"]: entry for entry in held}
    by_kind["spoofing"] = {
        "kind": "spoofing",
        "abuse_cases": [case("AC2", check=ABSENT)],
    }
    first = [by_kind.pop("tampering"), by_kind.pop("spoofing")]
    repo.dump(THREATS, threat_model(threats=[*first, *by_kind.values()]))
    fails_2_4(repo, capsys, no_check("AC9"), no_check("AC9"), no_check("AC2"))


# === SC4.2: a public contract needs a committed baseline =======================================


def test_sc4_2_a_public_contract_with_no_baseline_key_gives_message_9(repo, capsys):
    repo.baselined()
    reads(repo, capsys)
    repo.declare([], [public(baseline=ABSENT)])
    fails_2_2(repo, capsys, no_baseline())


@pytest.mark.parametrize("how", ["names-nothing", "written", "staged"])
def test_sc4_2_a_baseline_that_head_does_not_hold_gives_message_9(repo, capsys, how):
    repo.baselined()
    reads(repo, capsys)
    later = "specs/baselines/later.yaml"
    repo.declare([], [public(baseline=later)])
    if how != "names-nothing":
        repo.write(later, "openapi: 3.1.0\n")
    if how == "staged":
        git(repo.root, "add", later)
    fails_2_2(repo, capsys, no_baseline())


def test_sc4_2_a_baseline_committed_and_then_deleted_still_stands(repo, capsys):
    repo.baselined()
    repo.remove(BASELINE)
    reads(repo, capsys)
    git(repo.root, "add", "-A")  # the deletion staged and not committed
    reads(repo, capsys)
    git(repo.root, "commit", "-q", "-m", "x")
    fails_2_2(repo, capsys, no_baseline())


@pytest.mark.parametrize(
    "named",
    ["specs/baselines/api/", "specs/baselines/api"],
    ids=["with-a-slash", "with-no-slash"],
)
def test_sc4_2_a_committed_folder_is_a_baseline(repo, capsys, named):
    repo.write("specs/baselines/api/orders.yaml", "openapi: 3.1.0\n")
    repo.declare([], [public(baseline=named)])
    repo.commit()
    reads(repo, capsys)
    repo.write("specs/baselines/new/orders.yaml", "openapi: 3.1.0\n")
    repo.declare([], [public(baseline=named.replace("api", "new"))])
    fails_2_2(repo, capsys, no_baseline())


def test_sc4_2_with_no_git_repository_there_is_no_baseline(repo, capsys):
    repo.baselined()
    reads(repo, capsys)
    (repo.root / ".git").rename(repo.tmp / "moved-git")
    fails_2_2(repo, capsys, no_baseline())


def test_sc4_2_with_no_commit_there_is_no_baseline(repo, capsys):
    repo.baselined()
    reads(repo, capsys)
    (repo.root / ".git").rename(repo.tmp / "moved-git")
    git(repo.root, "init", "-q")
    git(repo.root, "add", "-A")
    fails_2_2(repo, capsys, no_baseline())


def test_sc4_2_with_a_git_that_cannot_run_there_is_no_baseline(
    repo, capsys, monkeypatch
):
    repo.baselined()
    reads(repo, capsys)
    empty = repo.tmp / "no-tools"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(OSError):
        subprocess.run(
            ["git", "--version"], capture_output=True, creationflags=NO_WINDOW
        )
    fails_2_2(repo, capsys, no_baseline())


@pytest.mark.parametrize("named", [".", "./"], ids=["dot", "dot-slash"])
def test_sc4_2_a_baseline_that_names_the_root_is_none(repo, capsys, named):
    repo.baselined()
    reads(repo, capsys)
    repo.declare([], [public(baseline=named)])
    fails_2_2(repo, capsys, no_baseline())


def test_sc4_2_the_baseline_is_read_from_the_root_the_call_names(tmp_path, capsys):
    """The root is a folder below the top of its git repository."""
    top = tmp_path / "mono"
    repo = Repo(tmp_path, top / "app")
    repo.write(BASELINE, "openapi: 3.1.0\n")
    repo.declare([], [public()])
    (top / "specs" / "baselines").mkdir(parents=True)
    (top / "specs" / "baselines" / "top-only.yaml").write_text(
        "a: 1\n", encoding="utf-8"
    )
    git(top, "init", "-q")
    git(top, "add", "-A")
    git(top, "commit", "-q", "-m", "x")
    reads(repo, capsys)
    repo.declare([], [public(baseline="specs/baselines/top-only.yaml")])
    fails_2_2(repo, capsys, no_baseline())


# === done_means: the gate names each one, for what is in the feature's scope ===================


@pytest.mark.parametrize(
    "scope, path",
    [
        ("greeter/", "greeter/"),
        ("greeter/", "greeter/core/"),
        ("greeter/core.py", "greeter/*.py"),
        ("greeter/", "Greeter/Core.py"),
        ("greeter/core.py", "greeter\\"),
    ],
    ids=[
        "the-same-folder",
        "a-folder-under-it",
        "a-pattern",
        "letter-case",
        "a-backslash",
    ],
)
def test_done_means_an_entry_whose_path_overlaps_the_scope_is_read(
    repo, capsys, scope, path
):
    repo.contract(scope=["docs/", scope])
    far = ["far/"]
    repo.declare(
        [boundary(paths=far, threat_model=ABSENT)], [public(paths=far, baseline=ABSENT)]
    )
    reads(repo, capsys)
    repo.declare(
        [boundary(paths=[*far, path], threat_model=ABSENT)],
        [public(paths=[*far, path], baseline=ABSENT)],
    )
    reads(repo, capsys, no_baseline(), no_model(), g2_2="failed", g2_4="failed")


def test_done_means_an_entry_outside_the_scope_gives_no_finding_and_no_file_is_read(
    repo, capsys
):
    repo.write(THREATS, "threats: [unclosed\n")
    repo.declare(
        [
            boundary(paths=["greeter2/", "greeter.py"]),
            boundary("refund-webhook", paths=["docs/*.md"], threat_model=ABSENT),
        ],
        [public(paths=["greeter2/"], baseline=ABSENT)],
    )
    reads(repo, capsys)


def test_done_means_each_boundary_and_each_contract_is_named_in_the_files_order(
    repo, capsys
):
    reads(repo, capsys)
    repo.declare(
        [
            boundary("zeta-hook", threat_model=ABSENT),
            boundary("alpha-hook", threat_model=ABSENT),
        ],
        [public("zeta-api", baseline=ABSENT), public("alpha-api", baseline=ABSENT)],
    )
    reads(
        repo,
        capsys,
        no_baseline("zeta-api"),
        no_baseline("alpha-api"),
        no_model("zeta-hook"),
        no_model("alpha-hook"),
        g2_2="failed",
        g2_4="failed",
    )


def every_finding(repo: Repo) -> list[str]:
    """A repository in which G2.2 to G2.5 each have a finding; the lines in order."""
    repo.contract(unit("u3-nameless", "verify that the thing works"))
    repo.dump(RECORD, {"records": [design_review({6: "Constraints"})]})
    repo.dump(THREATS, threat_model(cases=[case(check=None)]))
    repo.declare(
        [boundary(), boundary("refund-webhook", threat_model=ABSENT)],
        [public(baseline=ABSENT)],
    )
    review = (
        f"{ID}: DA301 G2.3: item 6 Structural rules have teeth is unchecked "
        "in Constraints"
    )
    return [no_baseline(), review, no_check(), no_model("refund-webhook"), NAMELESS]


def test_done_means_the_findings_print_in_condition_order(repo, capsys):
    reads(repo, capsys)
    lines = every_finding(repo)
    reads(
        repo, capsys, *lines, g2_2="failed", g2_3="failed", g2_4="failed", g2_5="failed"
    )


def test_done_means_the_json_envelope_holds_each_finding_and_the_five_states(
    repo, capsys
):
    lines = every_finding(repo)
    code, out, err = check(repo, capsys, "--json")
    assert (code, err) == (1, ""), (out, err)
    answer = json.loads(out)
    assert set(answer) == {"note", "findings"}
    assert answer["note"] == state(
        g2_2="failed", g2_3="failed", g2_4="failed", g2_5="failed"
    )
    want = []
    for line in lines:
        rule, message = line.removeprefix(f"{ID}: ").split(" ", 1)
        want.append(
            {
                "feature": ID,
                "condition": message.split(":")[0],
                "rule": rule,
                "message": message,
            }
        )
    assert answer["findings"] == want


# === G2.1: no hard core in scope ===============================================================


def component(path: str = "greeter/", hard: bool = True) -> dict:
    return {
        "version": 1,
        "components": [
            {
                "id": "greeter",
                "paths": [path],
                "hard_core": hard,
                "oracle": "concurrency",
                "model": "specs/models/greeter.tla",
                "model_config": "specs/models/greeter.cfg",
                "checker": "tlc",
            }
        ],
    }


@pytest.mark.parametrize(
    "doc",
    [
        {"version": 1, "components": []},
        component("elsewhere/"),
        component(hard=False),
    ],
    ids=["no-component", "a-hard-core-outside", "no-hard-core-inside"],
)
def test_done_means_g2_1_reads_done_with_no_hard_core_in_scope(repo, capsys, doc):
    repo.dump(COMPONENTS, doc)
    reads(repo, capsys)


@pytest.mark.parametrize(
    "text",
    [
        yaml.safe_dump(component()),
        None,
        "components: [unclosed\n",
        "- a\n",
        "components: !!bool maybe\n",
    ],
    ids=["a-hard-core-in-scope", "no-file", "no-yaml", "a-yaml-list", "a-KeyError"],
)
def test_done_means_g2_1_reads_to_do_with_a_hard_core_in_scope_or_no_record_of_them(
    repo, capsys, text
):
    reads(repo, capsys)
    if text is None:
        repo.remove(COMPONENTS)
    else:
        repo.write(COMPONENTS, text)
    reads(repo, capsys, g2_1="to do")  # no stderr line for the component file


# === no readable scope =========================================================================


def unscoped(repo: Repo, how: str) -> None:
    doc = contract_doc()
    if how == "no-scope":
        del doc["scope"]
    else:
        doc["scope"] = "greeter/"
    repo.dump(CONTRACT, doc)


@pytest.mark.parametrize("how", ["no-scope", "a-scope-that-is-a-text"])
def test_done_means_with_no_readable_scope_a_list_that_holds_an_entry_reads_to_do(
    repo, capsys, how
):
    reads(repo, capsys)
    unscoped(repo, how)
    reads(repo, capsys, g2_1="to do")  # two empty lists still read done
    repo.declare([boundary(threat_model=ABSENT)])
    reads(repo, capsys, g2_1="to do", g2_4="to do")
    repo.declare([], [public(baseline=ABSENT)])
    reads(repo, capsys, g2_1="to do", g2_2="to do")


@pytest.mark.parametrize("how", ["no-scope", "a-scope-that-is-a-text"])
def test_done_means_with_no_readable_scope_an_absent_list_still_fails(
    repo, capsys, how
):
    reads(repo, capsys)
    unscoped(repo, how)
    repo.remove(DECL)
    reads(
        repo,
        capsys,
        NO_CONTRACT,
        NO_BOUNDARY,
        g2_1="to do",
        g2_2="failed",
        g2_4="failed",
    )


# === exit 0 when G2.1 to G2.4 read done ========================================================


def test_done_means_exit_0_prints_g2_green_then_each_g2_5_finding_then_the_states(
    repo, capsys
):
    reads(repo, capsys)
    repo.contract(unit("u3-nameless", "verify that the thing works"))
    assert check(repo, capsys) == (
        0,
        f"g2-green: {ID}\n{NAMELESS}\n{ID}: {state(g2_5='failed')}\n",
        "",
    )
    repo.contract()
    files = [(U, "tests/test_a.py"), (OTHER_U, "tests/test_b.py")]
    for _, file in files:
        repo.write(file, "def test_one():\n    assert False\n")
    repo.dump(
        RECORD,
        {
            "records": [
                design_review(),
                *(
                    red(uid, file, "def test_one():\n    assert False\n")
                    for uid, file in files
                ),
            ]
        },
    )
    assert check(repo, capsys) == (
        0,
        f"g2-green: {ID}\n{ID}: {state(g2_5='done')}\n",
        "",
    )


def test_done_means_exit_0_with_json_prints_the_envelope_alone(repo, capsys):
    code, out, err = check(repo, capsys, "--json")
    assert (code, err) == (0, ""), (out, err)
    assert json.loads(out) == {"note": state(), "findings": []}


@pytest.mark.parametrize("condition", ["G2.1", "G2.2", "G2.3", "G2.4"])
def test_done_means_one_of_g2_1_to_g2_4_alone_keeps_the_exit_at_1(
    repo, capsys, condition
):
    reads(repo, capsys)
    if condition == "G2.1":
        repo.dump(COMPONENTS, component())
        reads(repo, capsys, g2_1="to do")
    elif condition == "G2.2":
        repo.declare([], [public(baseline=ABSENT)])
        fails_2_2(repo, capsys, no_baseline())
    elif condition == "G2.3":
        repo.remove(RECORD)
        reads(repo, capsys, g2_3="to do")
    else:
        repo.declare([boundary(threat_model=ABSENT)])
        fails_2_4(repo, capsys, no_model())


# === a record file the YAML reader ends on with another exception ==============================

ENDS_ON = {
    "a-KeyError": "records: !!bool maybe\n",
    "an-AttributeError": "records: !!timestamp maybe\n",
    "deep-nesting": f"records: {DEEP}\n",
}


@pytest.mark.parametrize("text", ENDS_ON.values(), ids=ENDS_ON)
def test_done_means_such_a_record_file_reads_g2_3_and_g2_5_to_do(repo, capsys, text):
    repo.write(RECORD, text)
    code, out, err = check(repo, capsys)
    assert (code, err) == (1, ""), (code, out, err)
    assert out.splitlines() == [f"{ID}: {state(g2_3='to do')}"]


def test_done_means_g2_record_review_refuses_such_a_file_and_keeps_its_bytes(
    repo, capsys, monkeypatch
):
    monkeypatch.chdir(repo.root)  # the writer works in the working directory
    path = repo.write(RECORD, ENDS_ON["a-KeyError"])
    before = path.read_bytes()
    got = cli(
        capsys,
        "g2-record",
        "review",
        ID,
        "--by",
        "Ann Lee",
        "--seat",
        "engineer",
        "--checked",
        "1,2,3,4,5,6,7",
    )
    assert got == (
        2,
        "",
        f"taskcontract g2-record: unreadable record: {RECORD} (KeyError: 'maybe')\n",
    )
    assert path.read_bytes() == before


# === a file of the kit's own that cannot be read ===============================================


@pytest.mark.parametrize(
    "damaged, condition",
    [
        ([DECL_SCHEMA], "G2.2"),
        ([THREAT_SCHEMA], "G2.4"),
        ([THREAT_SCHEMA, DECL_SCHEMA], "G2.2"),
    ],
    ids=["the-declarations", "the-threat-models", "both"],
)
def test_done_means_a_kit_schema_that_is_no_json_ends_g2_check_with_one_line(
    repo, damaged, condition
):
    """A copy of the package, run as a child process with one of its files broken."""
    repo.modelled()
    kit = repo.tmp / "kit"
    shutil.copytree(
        PACKAGE, kit / "taskcontract", ignore=shutil.ignore_patterns("__pycache__")
    )

    def child():
        done = subprocess.run(
            [
                sys.executable,
                "-m",
                "taskcontract",
                "g2-check",
                ID,
                "--root",
                str(repo.root),
            ],
            cwd=repo.tmp / "cwd",
            env={**os.environ, "PYTHONPATH": str(kit)},
            capture_output=True,
            creationflags=NO_WINDOW,
        )
        return (
            done.returncode,
            done.stdout.decode("utf-8", "replace").replace("\r\n", "\n"),
            done.stderr.decode("utf-8", "replace").replace("\r\n", "\n"),
        )

    assert child() == (0, f"g2-green: {ID}\n{ID}: {state()}\n", "")
    for name in damaged:
        (kit / "taskcontract" / "schemas" / name).write_text("{", encoding="utf-8")
    code, out, err = child()
    assert (code, out) == (2, ""), (code, out, err)
    assert re.fullmatch(
        re.escape(f"{ID}: unreadable G2 reading: {condition} (JSONDecodeError: ")
        + r"[^\n]+\)\n",
        err,
    ), err


# === the kit's own declaration =================================================================

COMMANDS = [
    "taskcontract/declaration.py",
    "taskcontract/g1.py",
    "taskcontract/pane.py",
    "workflows/tools/prove.py",
    "workflows/tools/receipts.py",
    "workflows/tools/loop.py",
]
SCHEMA_NAMES = [
    "component-declaration",
    "constraint-registry",
    "dictionary",
    "glossary-term",
    "task-contract",
    "boundary-declaration",
    "threat-model",
]


def kits_declaration() -> dict:
    path = KIT / DECL
    assert path.is_file(), f"the kit holds no {DECL}"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_done_means_the_kit_declares_its_public_contract_and_its_trust_boundary():
    """By id: a later feature may add an entry, a path or a threat model."""
    held = kits_declaration()
    assert held["version"] == 1
    contracts = {entry["id"]: entry for entry in held["public_contracts"]}
    boundaries = {entry["id"]: entry for entry in held["trust_boundaries"]}
    assert "file-schemas" in contracts and "declared-commands" in boundaries, held
    assert "taskcontract/schemas/" in contracts["file-schemas"]["paths"]
    assert contracts["file-schemas"]["baseline"] == "specs/baselines/schemas/"
    assert set(COMMANDS) <= set(boundaries["declared-commands"]["paths"])
    assert all((KIT / path).is_file() for path in COMMANDS)


def test_done_means_the_kits_baseline_holds_each_of_its_seven_schemas():
    for name in SCHEMA_NAMES:
        path = KIT / "specs" / "baselines" / "schemas" / f"{name}.schema.json"
        assert path.is_file(), path.name
        held = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(held, dict) and held.get("$schema"), path.name


def test_done_means_the_gate_reads_the_kits_own_declaration(repo, capsys):
    """On two entries alone: a later feature may add one that this scope would touch."""
    held = kits_declaration()
    held["public_contracts"] = [
        e for e in held["public_contracts"] if e["id"] == "file-schemas"
    ]
    held["trust_boundaries"] = [
        e for e in held["trust_boundaries"] if e["id"] == "declared-commands"
    ]
    for entry in held["trust_boundaries"]:
        entry.pop("threat_model", None)  # the fixture holds none of the kit's models
    shutil.copytree(
        KIT / "specs" / "baselines" / "schemas",
        repo.root / "specs" / "baselines" / "schemas",
    )
    repo.dump(DECL, held)
    repo.contract(scope=["taskcontract/schemas/"])
    repo.commit()
    reads(repo, capsys)
    for path in COMMANDS:
        repo.contract(scope=[path])
        fails_2_4(repo, capsys, no_model("declared-commands"))


# === g2-check reads: it writes nothing and runs no tool but git ================================


def test_done_means_g2_check_writes_nothing_and_runs_no_tool_but_git(
    repo, capsys, monkeypatch
):
    repo.dump(THREATS, threat_model())
    repo.write(BASELINE, "openapi: 3.1.0\n")
    repo.declare([boundary()], [public()])
    repo.commit()
    started = []

    class Spy(subprocess.Popen):
        def __init__(self, args, *more, **keys):
            started.append(args)
            super().__init__(args, *more, **keys)

    before = repo.files()
    monkeypatch.setattr(subprocess, "Popen", Spy)
    reads(repo, capsys)
    assert repo.files() == before, "g2-check wrote under the root"
    assert list((repo.tmp / "cwd").iterdir()) == []
    assert started, "no git was asked for the baseline"
    for argv in started:
        assert not isinstance(argv, str) and Path(argv[0]).stem.lower() == "git", argv
