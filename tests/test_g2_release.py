"""The G2 venue and the release of kit 0.28.0 (contract g2-design-architecture,
unit gd6-venue-release).

- The flows: `/sdlc g1` leads to `/sdlc g2 {id}` where G2 is active, and
  `/sdlc g2 {id}` ends on its passed or its not-passed line (SC5.1).
- What the team's flow and workflows still lacked: E2 and E3 of execute.md,
  QA's red run at a commit, a manual receipt at approve-tests.
- `g2-check` prints a repeated threat model line once.
- This repository runs the gate, and kit 0.28.0 and its pages ship it.

Text is compared with its line breaks folded and its Markdown marks removed.
The report's last lines are the exception: each stands word for word, alone
on its line.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from conftest import write_seat_roster

ROOT = Path(__file__).resolve().parent.parent
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # absent off Windows
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not on PATH")

FLOWS = ROOT / "skills" / "sdlc" / "flows"
G1_FLOW = FLOWS / "g1.md"
G2_FLOW = FLOWS / "g2.md"
EXECUTE = FLOWS / "execute.md"
SKILL = ROOT / "skills" / "sdlc" / "SKILL.md"
BOUNDARY_SCHEMA = ROOT / "taskcontract" / "schemas" / "boundary-declaration.schema.json"
CONFIG = ROOT / ".sdlc" / "config.yaml"
USAGE = ROOT / "USAGE.md"
G2_PAGE = ROOT / "docs" / "usage" / "g2.md"
GATE_PAGE = ROOT / "docs" / "gates" / "G2-design-architecture.md"
GATES = ROOT / "docs" / "gates.md"
OPERATORS = ROOT / "docs" / "operators.md"
ADR_NAME = "0045-g2-proves-a-unit-red-and-holds-its-design.md"
ADR = ROOT / "decisions" / ADR_NAME

GREEN = chr(0x1F7E2)
RED = chr(0x1F534)

G1_CHECK = "python -m taskcontract g1-check {id}"
G2_CHECK = "python -m taskcontract g2-check {id}"

# The three ends of G1's R7 and the two ends of G2's R6, word for word.
G1_TO_G2 = "G1 has passed for {id}. Next step: /sdlc g2 {id}."
G1_TO_UNIT = "G1 has passed for {id}. Next step: the first unit's approve-tests."
G1_NOT_PASSED = (
    "G1 has not passed for {id}. Fix each line above, then run /sdlc g1 {id} again."
)
G2_PASSED = (
    "The design of {id} has passed G2. Next step: the first unit's approve-tests."
)
G2_NOT_PASSED = (
    "The design of {id} has not passed G2. Fix each line above, then run "
    "/sdlc g2 {id} again."
)

# What ties an exit code to a report line, word for word in the plain text.
R7_FIRST = "the first on exit 0 or 1 of g2-check"
R7_SECOND = "the second on exit 2 of g2-check"
R7_THIRD = "the third when g1-check does not exit 0"
R6_ENDS = "the first for exit 0 and the second for any other exit"

SKILL_DESCRIPTION = (
    "description: Lay a spec-first SDLC gate spine into a repository (greenfield or "
    "brownfield, no-clobber), then operate it - `intake` (the G0 venue), `new`, `audit`, "
    "`update`, and the `vocab` and `lang` families. Pairs with /cairn. Use when starting, "
    "adopting, or operating gated agent-driven development."
)

G1_EXEMPT = (
    "controlled-language",
    "distribution-reconciliation",
    "document-split",
    "dotnet-profile-g0",
    "dotnet-profile-g3",
    "dotnet-profile-g4",
    "feature-document",
    "g0-declaration",
    "g1-requirements-spec",
    "intake-seats",
    "operator-layer",
    "pane-view",
    "playbook-guardrails",
    "project-tree",
    "spec-interview",
    "tree-first-level",
    "tree-view",
    "unit-dag",
    "vocabulary-layer",
)
# The other features with a G1 record, and this one.
G2_EXEMPT = G1_EXEMPT + (
    "execution-team",
    "launcher-finds-pane",
    "loop-edges",
    "planned-wrap",
    "resume-session",
    "run-restart",
    "self-pin",
    "session-loop",
    "session-loop-sidebar",
    "small-session-flow",
    "g2-design-architecture",
)
NOT_EXEMPT = "glossary-alias-disjointness"
OWN = "g2-design-architecture"


# --- reading text --------------------------------------------------------------------


def read(path: Path) -> str:
    assert path.is_file(), f"{path.relative_to(ROOT).as_posix()} does not stand"
    return path.read_text(encoding="utf-8")


def plain(text: str) -> str:
    """One line: quote marks, links and Markdown marks dropped, whitespace folded."""
    text = re.sub(r"^[ \t]*>[ \t]?", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return " ".join(text.replace("*", "").replace("`", "").split())


def alone(text: str) -> list[str]:
    """Each line of the text without its indent."""
    return [line.strip() for line in text.splitlines()]


def blocks(text: str) -> list[str]:
    """The paragraphs, each table row and each list item on its own."""
    return [
        plain(part)
        for part in re.split(r"\n[ \t]*\n|\n(?=\||- |\d+\. )", text)
        if part.strip()
    ]


def rows(text: str, opening: str) -> list[str]:
    return [line.rstrip() for line in text.splitlines() if line.startswith(opening)]


def instructions(path: Path) -> str:
    found = re.search(r"<instructions>\n(.*?)</instructions>", read(path), re.DOTALL)
    assert found, f"{path.name} holds no instructions block"
    return found[1]


def step(path: Path, label: str) -> str:
    text = instructions(path)
    found = re.search(
        rf"^{label}\. .*?(?=^[A-Z]\d+\. |\Z)", text, re.MULTILINE | re.DOTALL
    )
    assert found, f"{path.name} holds no step {label}"
    return found[0]


def args_of(text: str, member: str) -> str:
    found = re.search(r"args `([^`]*)`", text[text.index("{plugin}:" + member + "`") :])
    assert found, f"no args span for {member}"
    return found[1]


def yaml_fences(text: str) -> list:
    docs = []
    for body in re.findall(
        r"^[ \t]*```ya?ml[^\n]*\n(.*?)^[ \t]*```", text, re.MULTILINE | re.DOTALL
    ):
        docs.append(yaml.safe_load(textwrap.dedent(body)))
    return [doc for doc in docs if isinstance(doc, dict)]


def boundary_forms(text: str) -> list[dict]:
    """Each YAML block of the text that holds `trust_boundaries`, indented or
    fenced: it opens on `version: 1` or on a key of the file and ends at a blank
    line, a fence or a shallower line."""
    lines = text.splitlines()
    docs, at = [], 0
    while at < len(lines):
        if lines[at].strip() not in (
            "version: 1",
            "trust_boundaries:",
            "public_contracts:",
        ):
            at += 1
            continue
        indent = len(lines[at]) - len(lines[at].lstrip())
        end = at
        while (
            end < len(lines)
            and lines[end].strip()
            and not lines[end].strip().startswith("```")
            and len(lines[end]) - len(lines[end].lstrip()) >= indent
        ):
            end += 1
        doc = yaml.safe_load(textwrap.dedent("\n".join(lines[at:end])))
        if isinstance(doc, dict) and "trust_boundaries" in doc:
            docs.append(doc)
        at = end
    return docs


def declares_one_of_each(doc: dict) -> None:
    schema = json.loads(BOUNDARY_SCHEMA.read_text(encoding="utf-8"))
    assert list(Draft202012Validator(schema).iter_errors(doc)) == [], doc
    (boundary,) = doc["trust_boundaries"]
    (contract,) = doc["public_contracts"]
    assert {"id", "paths", "threat_model"} <= set(boundary), boundary
    assert {"id", "paths", "baseline"} <= set(contract), contract


# --- driving the CLI -----------------------------------------------------------------


def cli(*argv, **env) -> subprocess.CompletedProcess:
    """`python -m taskcontract` with the kit's root as its working directory, so
    the code that runs is this tree's."""
    held = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    held.update(COLUMNS="500", PYTHONIOENCODING="utf-8", PYTHONUTF8="1", **env)
    return subprocess.run(
        [sys.executable, "-m", "taskcontract", *map(str, argv)],
        cwd=ROOT,
        env=held,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        creationflags=NO_WINDOW,
    )


def put(root: Path, rel: str, doc) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    text = doc if isinstance(doc, str) else yaml.safe_dump(doc, sort_keys=False)
    path.write_text(text, encoding="utf-8")


def contract(name: str) -> dict:
    return {
        "id": name,
        "title": "A fixture feature",
        "intent": "A contract with a scope of its own and enough words to pass the door.",
        "scope": ["greeter/"],
        "non_goals": ["nothing beyond the scope"],
        "decomposition": [
            {
                "unit": "u1-greet",
                "id": "u1-greet",
                "confirmed_by": ["po"],
                "done_means": "greet names the person",
                "acceptance_sketch": ["verify that greet names them (SC1.1)"],
            }
        ],
        "dependencies": [],
        "entities": [],
        "provenance": {"origin": "human-request", "ref": f"docs/features/{name}.md"},
    }


def feature_document(name: str, revision: int) -> str:
    held = "".join(
        f"| 2026-10-07 | Ann Lee | r{n}: the text at r{n} |\n"
        for n in range(1, revision + 1)
    )
    ready = (
        f"| 2026-10-07 | intake | r{revision + 1}: Ready: contract `{name}` validates "
        f"ready-green, derived from r{revision} |\n"
    )
    return (
        f"# {name} - A fixture feature\n\n| Date | Revised By | Changes |\n"
        f"| :-- | :-- | :-- |\n{held}{ready}\n## Statement\n\nWords.\n"
    )


def design_review() -> dict:
    names = [
        "Why articulated",
        "Alternatives recorded",
        "Consequences name the enforcing artifact",
        "No conflict",
        "Trigger coverage",
        "Structural rules have teeth",
        "Typestate applicability",
    ]
    return {
        "condition": "G2.3",
        "at": "2026-12-26T09:00:00Z",
        "head": "3f2a1b0",
        "by": "Ann Lee",
        "seat": "engineer",
        "requirements": "r5",
        "design": "r4",
        "items": [
            {"n": n, "name": name, "checked": True}
            for n, name in enumerate(names, start=1)
        ],
    }


def declared(root: Path, trust=()) -> None:
    put(
        root,
        "specs/boundaries.yaml",
        {"version": 1, "trust_boundaries": list(trust), "public_contracts": []},
    )


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    """One repository with G2 active: `apply-discount` has its design review,
    `refund-order` has none, and `old-feature` is exempt. No unit is red."""
    root = tmp_path_factory.mktemp("g2-release") / "repo"
    write_seat_roster(root, values=("po", "engineer"))
    put(
        root,
        ".sdlc/config.yaml",
        {"active_gates": ["G0", "G2"], "g2": {"exempt": ["old-feature"]}},
    )
    put(root, "specs/components.yaml", {"version": 1, "components": []})
    declared(root)
    for name in ("apply-discount", "refund-order", "old-feature"):
        put(root, f"specs/{name}/contract.yaml", contract(name))
        put(root, f"docs/features/{name}.md", feature_document(name, 5))
        put(root, f"docs/features/{name}.design.md", feature_document(name, 4))
    put(root, ".sdlc/g2/apply-discount.yaml", {"records": [design_review()]})
    return root


def g2_check(root: Path, feature: str) -> subprocess.CompletedProcess:
    return cli(
        "g2-check", feature, "--root", root, GIT_CEILING_DIRECTORIES=str(root.parent)
    )


@pytest.fixture(scope="module")
def kit_tree():
    """The kit's own tree, printed once."""
    done = cli("tree", "--root", ROOT)
    assert done.returncode == 0, done.stderr
    return {"lines": done.stdout.splitlines(), "problems": done.stderr.splitlines()}


# === SC5.1: /sdlc g1 leads to /sdlc g2 ================================================


def test_sc5_1_r7_holds_three_ends_and_names_sdlc_g2_as_the_next_step_first():
    lines = alone(step(G1_FLOW, "R7"))
    for end in (G1_TO_G2, G1_TO_UNIT, G1_NOT_PASSED):
        assert lines.count(end) == 1, f"R7 does not hold alone on one line: {end}"
    assert lines.index(G1_TO_G2) < lines.index(G1_TO_UNIT) < lines.index(G1_NOT_PASSED)
    assert instructions(G1_FLOW).rstrip().endswith(G1_NOT_PASSED)


def test_sc5_1_r7_reads_g2_check_only_after_g1_passes_and_keeps_its_lines_back():
    r7 = step(G1_FLOW, "R7")
    assert f"`{G1_CHECK}`" in r7 and f"`{G2_CHECK}`" in r7, "R7 does not run g2-check"
    assert r7.index(f"`{G1_CHECK}`") < r7.index(f"`{G2_CHECK}`")
    words = plain(r7).lower()
    for phrase in (R7_FIRST, R7_SECOND, R7_THIRD):
        assert phrase in words, phrase
    assert "{id}: g2 is not active" in words
    for phrase in (
        "do not run g2-check",
        "on exit 0 or 1 show none of its lines",
        "on another exit 2 show its line first",
    ):
        assert phrase in words, phrase


# === SC5.1: the G2 flow's ends ========================================================


def test_sc5_1_once_g2_is_active_every_end_of_the_g2_flow_goes_through_r6():
    for label in ("R1", "R2"):
        assert "STOP" in step(G2_FLOW, label), f"the stops of {label} stay"
    for label in ("R3", "R4", "R5", "R6"):
        assert "STOP" not in step(G2_FLOW, label), f"{label} still stops before R6"
    r3 = plain(step(G2_FLOW, "R3"))
    for phrase in ("ASK no item", "the review needs that document", "go on to R6"):
        assert phrase in r3, phrase
    r5 = plain(step(G2_FLOW, "R5"))
    refused = re.search(r"Exit 2 (.*?)A person who declines", r5)
    assert refused and "SHOW its line and go on to R6" in refused[1], r5[-600:]
    assert "run no writer, and go on to R6" in r5


def test_sc5_1_r6_shows_g2_checks_lines_and_ends_the_report_on_one_of_two_lines():
    r6 = step(G2_FLOW, "R6")
    lines = alone(r6)
    for end in (G2_PASSED, G2_NOT_PASSED):
        assert lines.count(end) == 1, f"R6 does not hold alone on one line: {end}"
    assert lines.index(G2_PASSED) < lines.index(G2_NOT_PASSED)
    assert f"`{G2_CHECK}`" in r6 and "SHOW its lines" in plain(r6)
    assert R6_ENDS in plain(r6).lower()
    assert instructions(G2_FLOW).rstrip().endswith(G2_NOT_PASSED)


def test_sc5_1_r2_shows_the_form_of_boundaries_yaml_when_a_list_is_not_declared():
    r2 = step(G2_FLOW, "R2")
    words = plain(r2)
    for phrase in (
        "G2.4: no trust boundary is declared",
        "G2.2: no public contract is declared",
        "specs/boundaries.yaml",
    ):
        assert phrase in words, phrase
    shown = "when they hold either, show the form of specs/boundaries.yaml before any item is asked"
    assert shown in words.lower(), "R2 does not say when it shows the form"
    before = words[: words.lower().index(shown)]
    assert "G2.4: no trust boundary is declared" in before, "`either` names message 10"
    assert "G2.2: no public contract is declared" in before, "`either` names message 11"
    for phrase in (
        "an empty list declares none",
        "a person writes the file, never the flow",
    ):
        assert phrase in words.lower(), phrase
    forms = boundary_forms(r2)
    assert len(forms) == 1, "R2 holds one YAML form of specs/boundaries.yaml"
    declares_one_of_each(forms[0])
    assert alone(read(G2_FLOW)).count("trust_boundaries:") == 1


# === done_means: one command takes a feature through G2 ===============================


def test_done_means_skill_md_dispatches_sdlc_g2_and_lists_its_flow_file():
    assert "does not dispatch" not in plain(read(G2_FLOW))
    lines = read(SKILL).splitlines()
    g2 = [line for line in lines if line.startswith("   - `g2` - ")]
    assert len(g2) == 1, "SKILL.md dispatches no `g2`"
    assert g2[0].startswith(
        "   - `g2` - LOAD {skill-dir}/flows/g2.md and EXECUTE the G2 flow (R1-R6)"
    )
    assert "the second argument is the feature's id" in g2[0]
    g1 = next(n for n, line in enumerate(lines) if line.startswith("   - `g1` - "))
    assert lines.index(g2[0]) == g1 + 1
    context = plain(read(SKILL).split("<context>", 1)[1].split("</context>", 1)[0])
    assert "g1.md, g2.md," in context


def test_done_means_skill_md_holds_g2s_constraint_and_criterion_under_the_same_description():
    lines = read(SKILL).splitlines()
    rule = [line for line in lines if line.startswith("- No agent signs a G2.3 review")]
    assert len(rule) == 1, "no constraint that no agent signs a G2.3 review"
    for phrase in (
        "`g2-record review` only on the person's word",
        "all 7 items",
        "never answers one",
    ):
        assert phrase in rule[0], phrase
    criterion = [line for line in lines if line.startswith("- [ ] G2 flow:")]
    assert len(criterion) == 1, "no criterion for the G2 flow"
    for phrase in ("7 items", "person", "word to sign", "`g2-check`"):
        assert phrase in criterion[0], phrase
    g1_rule = next(
        n for n, line in enumerate(lines) if line.startswith("- No agent signs a G1.3")
    )
    g1_crit = next(
        n for n, line in enumerate(lines) if line.startswith("- [ ] G1 flow:")
    )
    assert (
        lines.index(rule[0]) == g1_rule + 1 and lines.index(criterion[0]) == g1_crit + 1
    )
    assert lines[2] == SKILL_DESCRIPTION
    assert len(read(SKILL)) < 12_000


# === SC5.1: g2-check's exit code picks the line =======================================


def test_sc5_1_exit_0_with_g2_5_not_done_ends_on_the_passed_line(small):
    r6 = step(G2_FLOW, "R6")
    assert G2_PASSED in alone(r6), "R6 holds no passed line"
    assert R6_ENDS in plain(r6).lower(), "R6 does not end exit 0 on the passed line"
    r7 = step(G1_FLOW, "R7")
    assert G1_TO_G2 in alone(r7)
    assert R7_FIRST in plain(r7).lower(), "R7 does not lead exit 0 to /sdlc g2"
    done = g2_check(small, "apply-discount")
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.splitlines()[0] == "g2-green: apply-discount"
    assert "G2.5 to do" in done.stdout


def test_sc5_1_exit_1_with_one_of_g2_1_to_g2_4_not_done_ends_on_the_not_passed_line(
    small,
):
    r6 = step(G2_FLOW, "R6")
    assert G2_NOT_PASSED in alone(r6), "R6 holds no not-passed line"
    assert R6_ENDS in plain(r6).lower(), "R6 does not end exit 1 on the not-passed line"
    r7 = step(G1_FLOW, "R7")
    assert G1_TO_G2 in alone(r7)
    assert R7_FIRST in plain(r7).lower(), "R7 does not lead exit 1 to /sdlc g2"
    done = g2_check(small, "refund-order")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "G2.3 to do" in done.stdout


def test_sc5_1_exit_2_not_active_keeps_g1s_end_on_the_first_units_approve_tests(small):
    r7 = step(G1_FLOW, "R7")
    assert "{id}: G2 is not active" in plain(r7), "R7 does not read an inactive G2"
    assert G1_TO_UNIT in alone(r7)
    assert R7_SECOND in plain(r7).lower(), "R7 does not lead exit 2 to approve-tests"
    done = g2_check(small, "old-feature")
    assert (done.returncode, done.stdout) == (2, ""), done.stderr
    assert done.stderr.splitlines() == ["old-feature: G2 is not active"]


# === done_means: the team's flow and workflows under an active G2 =====================


def test_done_means_e2_holds_g2_by_the_exit_code_and_says_what_scratch_is():
    e2 = plain(step(EXECUTE, "E2"))
    assert "HOLD {g2}: true on exit 0 or 1, else false" in e2
    assert "this session's scratch folder" in e2
    assert len(read(EXECUTE)) < 12_000


def test_done_means_e3_gives_qa_the_base_commit():
    assert '"at": "{base}"' in args_of(step(EXECUTE, "E3"), "qa")
    assert len(read(EXECUTE)) < 12_000


HARNESS = r"""
const fs = require('fs')
const [file, cfg] = process.argv.slice(2)
const { args, responses } = JSON.parse(fs.readFileSync(cfg, 'utf8'))
const src = fs.readFileSync(file, 'utf8').replace(/^export const meta/m, 'const meta')
const calls = []
let next = 0
const agent = async (prompt, opts) => {
  calls.push({ prompt, opts })
  return next < responses.length ? responses[next++] : null
}
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const run = new AsyncFunction('args', 'agent', 'log', 'phase', src)
run(args, agent, () => {}, () => {})
  .then(result => console.log(JSON.stringify({ result: result === undefined ? null : result, calls })))
  .catch(err => console.log(JSON.stringify({ thrown: String((err && err.stack) || err) })))
"""

BASE = {
    "model": "m-from-args",
    "effort": "e-from-args",
    "agentType": "t-from-args",
    "unit": "u1",
    "contract": "contract-1",
    "repo": "/r",
    "scratch": "/s",
    "pluginRoot": "/p",
}
QA = {
    **BASE,
    "test": {"command": ["run-all.bat"], "file": ["run-one.bat", "{file}"]},
    "wall": {"functional": ["tests/"]},
    "sources": ["specs/contract-1/contract.yaml"],
}
TEST_FILE = "tests/run_x.bat"
DRAFT = {
    "test_file": TEST_FILE,
    "interface": "NOTE-TEXT",
    "tests": [{"name": "t1", "proves": "SC1.1", "intent": "x", "checks": ["SC1.1"]}],
    "receipts": [{"check": "SC3.1", "receipt": "a live run"}],
    "red_proof": {
        "command": "prove",
        "summary": "red",
        "every_failure_on_the_missing_behavior": True,
    },
    "details_fixed": [],
    "questions": [],
}
APPROVE = {
    **BASE,
    "testFile": TEST_FILE,
    "task": "approve-tests",
    "contractPath": "specs/c1/contract.yaml",
    "requestPath": "docs/features/c1.md",
    "draft": DRAFT,
}
APPROVE_REPLY = {
    "sketches": [{"sketch": "S1", "pinned": True, "tests": ["t"]}],
    "done_means_held": True,
    "defects": [],
    "summary": "s",
    "questions": [],
}
AT = "9f8e7d6"

# sha256 of each prompt for these args as it stood before this unit (commit 6d9bc82).
# A later unit that changes a prompt on purpose renews its value here.
QA_BEFORE = "ce94bb26c2496d43197d921fa0001aa8abdc5a9e5907125790649228071932ce"
VERIFIER_BEFORE = "9b38150a4ba7054a506f5031302fb76f16e31eb7f99e61ac4024057c6aa90f02"


def digest(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def prompt_of(tmp_path: Path, name: str, args: dict, reply) -> str:
    """The one prompt of workflows/NAME.js, run under node with a mock agent."""
    (tmp_path / "harness.js").write_text(HARNESS, encoding="utf-8")
    (tmp_path / "cfg.json").write_text(
        json.dumps({"args": args, "responses": [reply]}), encoding="utf-8"
    )
    done = subprocess.run(
        [
            NODE,
            str(tmp_path / "harness.js"),
            str(ROOT / "workflows" / f"{name}.js"),
            str(tmp_path / "cfg.json"),
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        creationflags=NO_WINDOW,
    )
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert "thrown" not in out, out["thrown"]
    assert len(out["calls"]) == 1, out
    return out["calls"][0]["prompt"]


@needs_node
def test_done_means_qa_proves_red_at_the_commit_it_is_given(tmp_path):
    for g2 in (True, False):
        without = prompt_of(tmp_path, "qa", {**QA, "g2": g2}, DRAFT)
        given = prompt_of(tmp_path, "qa", {**QA, "g2": g2, "at": AT}, DRAFT)
        assert "--at" not in without and "exports HEAD" in without
        assert re.search(rf"prove\.py[^\n]*--at {AT}", given), (
            "the red run takes no --at"
        )
        assert f"exports {AT}" in given
        # Nothing else changes: undo the swap of the commit.
        assert given.replace(f" --at {AT}", "").replace(AT, "HEAD") == without
    off = prompt_of(tmp_path, "qa", {**QA, "g2": False}, DRAFT)
    assert digest(off) == QA_BEFORE, (
        "with no `at` and no G2 the prompt is not as before"
    )


@needs_node
def test_done_means_qa_is_told_a_methods_bare_name_under_g2(tmp_path):
    active = prompt_of(tmp_path, "qa", {**QA, "g2": True}, DRAFT)
    assert "Class::name" in active
    off = prompt_of(tmp_path, "qa", {**QA, "g2": False}, DRAFT)
    assert off == prompt_of(tmp_path, "qa", QA, DRAFT)
    assert "Class::name" not in off
    assert digest(off) == QA_BEFORE, "without G2 the prompt is not as before"


@needs_node
def test_done_means_the_qa_verifier_counts_a_manual_receipt_as_a_pin_under_g2(tmp_path):
    active = plain(
        prompt_of(tmp_path, "qa-verifier", {**APPROVE, "g2": True}, APPROVE_REPLY)
    )
    assert "pinned by that manual receipt" in active
    assert "name the receipt" in active
    off = prompt_of(tmp_path, "qa-verifier", {**APPROVE, "g2": False}, APPROVE_REPLY)
    assert off == prompt_of(tmp_path, "qa-verifier", APPROVE, APPROVE_REPLY)
    assert "manual receipt" not in off
    assert digest(off) == VERIFIER_BEFORE, "without G2 the prompt is not as before"


# === done_means: g2-check says each threat model line once ============================


def test_done_means_g2_check_prints_a_repeated_threat_model_line_once(tmp_path):
    root = tmp_path / "repo"
    put(root, ".sdlc/config.yaml", {"active_gates": ["G0", "G2"]})
    put(root, "specs/apply-discount/contract.yaml", contract("apply-discount"))

    def boundary(name: str, model: str) -> dict:
        return {
            "id": name,
            "paths": ["greeter/"],
            "threat_model": f"specs/threats/{model}.yaml",
        }

    for model in ("shared", "other"):
        put(root, f"specs/threats/{model}.yaml", "threats: [unclosed\n")
    declared(
        root,
        [
            boundary("alpha", "shared"),
            boundary("beta", "other"),
            boundary("gamma", "shared"),
        ],
    )
    done = g2_check(root, "apply-discount")
    assert done.stdout.count("DA401") == 3, (
        done.stdout
    )  # each boundary keeps its finding
    said = done.stderr.splitlines()
    assert [line.split(" (")[0] for line in said] == [
        "unreadable threat model: specs/threats/shared.yaml",
        "unreadable threat model: specs/threats/other.yaml",
    ], done.stderr
    # One file, two reasons: it names another boundary than each of the two.
    kinds = [
        "spoofing",
        "tampering",
        "repudiation",
        "information disclosure",
        "denial of service",
        "elevation of privilege",
    ]
    put(
        root,
        "specs/threats/shared.yaml",
        {
            "version": 1,
            "boundary": "third",
            "threats": [{"kind": kind, "none": "no case"} for kind in kinds],
        },
    )
    declared(root, [boundary("alpha", "shared"), boundary("beta", "shared")])
    said = g2_check(root, "apply-discount").stderr.splitlines()
    assert len(said) == 2 and len(set(said)) == 2, said


# === done_means: this repository runs the gate ========================================


def test_done_means_the_kits_config_runs_g2_and_exempts_its_30_started_features():
    config = yaml.safe_load(read(CONFIG))
    assert config["active_gates"] == ["G0", "G1", "G2"]
    section = config.get("g2")
    assert isinstance(section, dict), "the config holds no g2 key"
    exempt = section["exempt"]
    assert len(exempt) == len(set(exempt)) == 30
    assert set(exempt) == set(G2_EXEMPT)
    assert set(config["g1"]["exempt"]) == set(G1_EXEMPT), "g1 does not change"


def test_done_means_g2_check_reads_the_kit_on_each_side_of_the_exempt_list():
    done = cli("g2-check", NOT_EXEMPT)
    # Exit 0 or 1 is a reading; which one is not pinned, since a review changes it.
    assert done.returncode in (0, 1) and done.stderr == "", (
        done.returncode,
        done.stderr,
    )
    done = cli("g2-check", OWN)
    assert (done.returncode, done.stdout) == (2, "")
    assert done.stderr.splitlines() == [f"{OWN}: G2 is not active"]


def test_done_means_the_kits_tree_shows_g2_active_for_one_feature_and_inactive_for_an_exempt_one(
    kit_tree,
):
    opening = f"  {NOT_EXEMPT}/G2 Design / Architecture ["
    held = [line for line in kit_tree["lines"] if line.startswith(opening)]
    assert len(held) == 1, held
    assert not held[0].endswith(" inactive"), held[0]
    assert f"  {OWN}/G2 Design / Architecture [to do] inactive" in kit_tree["lines"]
    for form in (
        "unreadable g2.exempt",
        "g2.exempt names no feature",
        "unreadable boundary declaration",
        "unreadable threat model",
        "unreadable record: .sdlc/g2/",
    ):
        assert not [line for line in kit_tree["problems"] if form in line], form


# === done_means: kit 0.28.0 ships the gate ============================================


def version(path: Path, pattern: str) -> str:
    found = re.search(pattern, read(path), re.MULTILINE)
    assert found, f"{path.name} names no version"
    return found[1]


def test_done_means_the_kit_version_reads_0_28_0_or_later_in_each_place():
    project = version(ROOT / "pyproject.toml", r'^version\s*=\s*"(\d+\.\d+\.\d+)"')
    kit = version(
        ROOT / "skills" / "sdlc" / "init.py", r'^KIT_VERSION\s*=\s*"(\d+\.\d+\.\d+)"'
    )
    assert tuple(map(int, project.split("."))) >= (0, 28, 0), project
    assert kit == project


def test_done_means_the_two_pins_that_the_app_moves_name_one_version():
    """After a tag the self-pin App moves both, and it moves neither once one of them
    names the tag. So a release commit that moves one leaves the other behind."""
    pins = {
        path: set(re.findall(r"sdlc-kit\.git@v(\d+\.\d+\.\d+)", read(ROOT / path)))
        for path in (
            ".github/workflows/sdlc.yml",
            "docs/usage/restricted-environments.md",
        )
    }
    assert all(len(found) == 1 for found in pins.values()), pins
    assert len(set.union(*pins.values())) == 1, pins


def test_done_means_the_changelog_holds_one_dated_0_28_0_entry_above_0_27_1():
    text = read(ROOT / "CHANGELOG.md")
    headings = [line.rstrip() for line in text.splitlines() if line.startswith("## ")]
    found = [n for n, line in enumerate(headings) if line.startswith("## 0.28.0 ")]
    assert len(found) == 1, "one entry heads 0.28.0"
    heading = headings[found[0]]
    dated = re.fullmatch(
        r"## 0\.28\.0 - (\d{4}-\d{2}-\d{2}) \(tag `v0\.28\.0`\)", heading
    )
    assert dated, heading
    datetime.date.fromisoformat(dated[1])
    assert headings[found[0] + 1].startswith("## 0.27.1 ")
    entry = plain(text.split(heading, 1)[1].split("\n## ", 1)[0])
    for fact in (
        "g2-design-architecture",
        "/sdlc g2",
        "g2.exempt",
        "1.5.0",
        "Delta note",
    ):
        assert fact in entry, fact


def test_done_means_sdlc_md_reads_g2_live_here_and_starts_its_rest_row_at_g3():
    lines = read(ROOT / "SDLC.md").splitlines()
    g1 = next(
        n for n, line in enumerate(lines) if line.startswith("| G1 requirements/spec |")
    )
    assert lines[g1 + 1].startswith("| G2 design/architecture |"), lines[g1 + 1]
    assert f"| {GREEN} live here since kit 0.28.0" in lines[g1 + 1]
    assert "/sdlc g2" in lines[g1 + 1]
    assert lines[g1 + 2] == (
        f"| G3-G10 + PL-DOC + PL-PIPE | see the kit registry | {RED} "
        "aspirational - enforcement lands via the kit's activation program |"
    )
    template = read(ROOT / "skills" / "sdlc" / "templates" / "SDLC.md.template")
    assert "0.28.0" not in template and "| G2-G10 + " in template


def test_done_means_the_readme_has_a_shipped_sdlc_g2_row():
    held = [
        line for line in rows(read(ROOT / "README.md"), "|") if "`/sdlc g2`" in line
    ]
    assert held, "README.md has no /sdlc g2 row"
    assert any("0.28.0" in line and line.endswith(f"| {GREEN} |") for line in held), (
        held
    )


def test_done_means_the_usage_index_has_a_row_for_the_g2_page():
    held = [line for line in rows(read(USAGE), "|") if "(docs/usage/g2.md)" in line]
    assert len(held) == 1, "USAGE.md has no row for docs/usage/g2.md"
    assert "/sdlc g2" in held[0]
    assert G2_PAGE.is_file()


def test_done_means_the_g1_page_ends_on_sdlc_g2_where_g2_is_active_and_as_today_where_not():
    text = read(ROOT / "docs" / "usage" / "g1.md")
    lines = alone(text)
    led = [
        line
        for line in lines
        if re.fullmatch(r"G1 has passed for (\S+)\. Next step: /sdlc g2 \1\.", line)
    ]
    assert led, "docs/usage/g1.md does not show the end that leads to /sdlc g2"
    assert [
        line
        for line in lines
        if re.fullmatch(
            r"G1 has passed for \S+\. Next step: the first unit's approve-tests\.", line
        )
    ], "today's end stays"
    words = plain(text)
    for fact in ("G2 is active", "G2 is not active"):
        assert fact in words, fact


def test_done_means_the_g2_page_shows_how_to_turn_g2_on_and_declare():
    docs = yaml_fences(read(G2_PAGE))
    config = [doc for doc in docs if "G2" in (doc.get("active_gates") or [])]
    assert config and isinstance(config[0].get("g2", {}).get("exempt"), list), config
    declarations = [doc for doc in docs if "trust_boundaries" in doc]
    assert len(declarations) == 1, "one yaml fence draws specs/boundaries.yaml"
    declares_one_of_each(declarations[0])
    words = plain(read(G2_PAGE))
    for fact in ("specs/boundaries.yaml", "specs/threats/"):
        assert fact in words, fact
    # The threat model: its six STRIDE kinds, each with abuse cases or a reason.
    for fact in (
        "spoofing",
        "tampering",
        "repudiation",
        "information disclosure",
        "denial of service",
        "elevation of privilege",
        "abuse_cases",
    ):
        assert fact in words.lower(), fact
    assert re.search(r"\{contract\}/\{check\}|[a-z0-9-]+/SC\d+\.\d+", words), (
        "a check's name"
    )


def test_done_means_the_g2_page_holds_the_review_the_red_record_the_refusals_and_both_ends():
    text = read(G2_PAGE)
    words = plain(text)
    for fact in (
        "python -m taskcontract g2-record review",
        "python -m taskcontract g2-check",
        ".sdlc/g2/",
    ):
        assert fact in words, fact
    # The red record: the run that writes it, and what it holds beside the red tests.
    for fact in (
        "prove.py",
        "--list",
        "--unit",
        "--record",
        "behavior pin",
        "manual receipt",
    ):
        assert fact in words, fact
    for refusal in (
        r"cannot start: \S+ has not passed for \S+",
        r"cannot start green: it has no red record; prove its tests red first",
        r"cannot start green: \S+ changed after its red record; prove its tests "
        r"red again",
    ):
        assert re.search(refusal, words), refusal
    lines = alone(text)
    passed = [
        line
        for line in lines
        if re.fullmatch(
            r"The design of \S+ has passed G2\. Next step: the first unit's approve-tests\.",
            line,
        )
    ]
    failed = [
        line
        for line in lines
        if re.fullmatch(
            r"The design of (\S+) has not passed G2\. Fix each line above, then run /sdlc g2 \1 "
            r"again\.",
            line,
        )
    ]
    assert passed and failed, "the two ends of /sdlc g2 stand alone on their lines"


def test_done_means_the_g2_page_says_the_baseline_the_pins_mutation_and_the_free_path():
    held = blocks(read(G2_PAGE))
    for facts in (
        ("specs/baselines/", "before the first task", "only looks"),
        ("mutation", "question", "{file, old, new}", "Orchestrator"),
        ("scope_check.free_paths", ".sdlc/", "out of scope"),
    ):
        assert any(all(fact in block for fact in facts) for block in held), facts


def test_done_means_the_g2_page_reads_each_condition_enforced_here_since_kit_0_28_0():
    text = read(GATE_PAGE)
    for opening in (
        "### G2.1 Design-level",
        "### G2.2 Breaking-change",
        "### G2.3 ADR review",
        "### G2.4 Threat-model",
        "### G2.5 Spec-suite",
    ):
        section = (
            opening
            + re.split(r"^##+ ", text.split(opening, 1)[1], flags=re.MULTILINE)[0]
        )
        assert re.search(
            r"Lifecycle: .*enforced here since kit 0\.28\.0", plain(section)
        ), opening
        if opening.startswith("### G2.1"):
            assert "to do" in plain(section), (
                "G2.1 does not say a hard core reads to do"
            )


def test_done_means_the_g2_gate_page_takes_the_changes_with_adr_0045_as_their_reason():
    text = read(GATE_PAGE)
    assert ADR_NAME in text, "the page does not name ADR 0045"
    baseline = plain(text.split("### G2.2 Breaking-change", 1)[1].split("\n### ", 1)[0])
    assert "specs/boundaries.yaml" in baseline
    assert "not hand-declared" not in baseline
    red = plain(text.split("### G2.5 Spec-suite", 1)[1].split("\n## ", 1)[0])
    for fact in ("unit", "behavior pin", "manual receipt", "SC{n}.{m}"):
        assert fact in red, fact
    for gone in (
        "fail or error - both count",
        "zero criterion tests pass",
        "fail-or-error",
    ):
        assert gone not in red, gone


def test_done_means_gates_md_says_g2s_enforcement_shipped_as_it_says_for_g1():
    held = [
        block
        for block in (plain(part) for part in re.split(r"\n[ \t]*\n", read(GATES)))
        if "Deep page: gates/G2-design-architecture.md" in block
    ]
    assert len(held) == 1
    assert held[0].endswith(
        "Enforcement shipped in kit 0.28.0 (0045): the venue is /sdlc g2, and enforced flips "
        "per target at first live use, here with the 0.28.0 release."
    ), held[0][-300:]


def test_done_means_adr_0045_amends_0011_0031_and_0038():
    text = read(ADR)
    lines = text.splitlines()
    assert lines[0].startswith("# 45. ")
    assert "Status: accepted" in lines
    assert re.search(r"^Date: \d{4}-\d{2}-\d{2}$", text, re.MULTILINE)
    for heading in ("## Context", "## Decision", "## Consequences"):
        assert heading in lines, heading
    words = plain(text)
    for number in ("0011", "0031", "0038"):
        assert re.search(rf"[Aa]mends(?:(?!\. ).)*?\b{number}\b", words), number
    assert "G2.5" in words and "progress" in words


def test_done_means_three_pages_say_that_g2_5_reads_whether_a_unit_is_done():
    held = [
        block
        for block in blocks(read(ROOT / "docs" / "usage" / "the-tree.md"))
        if ".sdlc/progress/<contract>.yaml" in block
    ]
    assert held and "G2.5" in held[0], "the-tree.md"
    tree = rows(read(ROOT / "docs" / "components.md"), "| work tree |")
    assert len(tree) == 1 and "G2.5" in tree[0], "components.md"
    assert any(
        "G2.5" in block and "progress" in block for block in blocks(read(OPERATORS))
    ), "operators.md"


def test_done_means_the_pane_page_no_longer_says_the_kit_computes_nothing_at_g2():
    words = plain(read(ROOT / "docs" / "usage" / "the-pane.md"))
    assert (
        "A feature's conditions at G3 to G10 read to do: the kit computes none of them "
        "yet."
    ) in words
    assert "G2's conditions" in words


def test_done_means_operators_md_reads_g2s_venue_live_and_the_qa_verifier_writing_the_record():
    text = read(OPERATORS)
    assert rows(text, "| G2 design |") == [
        "| G2 design | `sdlc-spec` authors; G2.3 human | conversation flow + human sign-off | "
        f"{GREEN} venue live (/sdlc g2, kit 0.28.0, [0045](../decisions/{ADR_NAME})); "
        "def registered |"
    ]
    (verifier,) = rows(text, "| QA verifier |")
    assert "red record" in verifier and "G2" in verifier, verifier
    assert "writes nothing" not in verifier
    # The definition still waits: each row and list entry on it names the third live flow.
    (spec,) = rows(text, "| `sdlc-spec` |")
    assert "first bound G2 authoring surface" in spec and "/sdlc g2" in spec, spec
    waiting = [block for block in blocks(text) if block.startswith("- sdlc-spec def")]
    assert len(waiting) == 1 and "/sdlc g2" in waiting[0], waiting
