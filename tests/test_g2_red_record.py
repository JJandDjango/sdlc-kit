"""G2.5 suite: the red record (contract: g2-design-architecture, unit gd1-red-record).

run: python -m pytest tests/test_g2_red_record.py -q

Each test builds a small git repository under tmp_path (a `greeter` package, a
contract under specs/, a .sdlc/config.yaml that turns G2 on) and a scratch
folder, and runs this kit's prove.py with that repository as the working
directory, as QA and the QA verifier do. The draft sits at
scratch/draft/tests/test_toy.py and the test list at scratch/test-list.json.
The repository holds no `taskcontract` package: prove.py takes its own from
the kit it ships in. Two kinds of test command run here: real pytest, and one
script that the kit cannot read test by test.

What the unit pins: a unit gets a red record only when its red run holds
(SC1.3); each check of the unit has a test or a manual receipt (SC2.1); and a
test that passes before the code stands only as a declared behavior pin whose
own test fails under its mutation (SC2.2, SC2.3).

One entry of the test list, under a test's bare name, stands for every
parametrized case of that test: a red entry needs every case to fail on an
assertion, a behavior pin needs every case to pass at the base, and the pin's
mutation is caught when at least one case fails. The bare name of a test inside
a class is Class::name, the id that prove.py prints for it.

A pin is caught only by its own test's failure in the mutation run: a run that
times out reports no such failure, and no number of other failing tests hides it.

A pin proves nothing where its own test cannot be told apart or is not left as
it was: two tests that ran may print one id (a class is in the id only when it is
named Test*, and only the innermost one), so no run shows such a pin alone; a
mutation changes the code and never the test file; and each pin run starts from a
fresh export, so nothing an earlier run left there can fail the pin. A list with
two entries of one name cannot be read, and under a command the kit cannot read
test by test a list with no tests leaves no record.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

PROVE = Path(__file__).resolve().parents[1] / "workflows" / "tools" / "prove.py"

FEATURE = "toy-feature"
TEST = "tests/test_toy.py"
RECORD = f".sdlc/g2/{FEATURE}.yaml"

PYTEST = {
    "command": [sys.executable, "-m", "pytest", "tests", "-q"],
    "file": [sys.executable, "-m", "pytest", "{file}", "-q"],
}
# A command the kit cannot read test by test: it calls each test_ function of
# the file, and an assertion that fails ends it with exit 1.
OTHER = {
    "command": [sys.executable, "run_checks.py"],
    "file": [sys.executable, "run_checks.py", "{file}"],
}
RUN_CHECKS = """import runpy
import sys

sys.path.insert(0, ".")
for name, value in list(runpy.run_path(sys.argv[1]).items()):
    if name.startswith("test_"):
        value()
"""

PACKAGE = """def greet(name):
    return "hello"


def shout(word):
    return word.upper()


def whisper(word):
    return word.strip()
"""

GREETS = "test_sc1_1_greets_by_name"
SHOUTS = "test_sc1_2_shout_is_unchanged"
WHISPERS = "test_sc1_2_whisper_is_unchanged"

# Red before the code: the package still greets with no name.
RED_TEST = f"""

def {GREETS}():
    assert greeter.greet("ana") == "hello ana"
"""
# Each passes before the code.
SHOUT_TEST = f"""

def {SHOUTS}():
    assert greeter.shout("hi") == "HI"
"""
WHISPER_TEST = f"""

def {WHISPERS}():
    assert greeter.whisper(" hi ") == "hi"
"""
HEAD_OF_DRAFT = "import greeter\n"

SHOUT_PIN = {
    "file": "greeter/__init__.py",
    "old": "word.upper()",
    "new": "word.lower()",
}
WHISPER_PIN = {
    "file": "greeter/__init__.py",
    "old": "word.strip()",
    "new": "word.lstrip()",
}


def nameless(unit, sketch, done_means="The unit does its work."):
    return {
        "unit": unit,
        "id": unit,
        "confirmed_by": ["user"],
        "done_means": done_means,
        "acceptance_sketch": sketch,
    }


def contract(origin="human-request"):
    return {
        "id": FEATURE,
        "title": "The toy feature",
        "intent": "Greet a person by name.",
        "scope": ["greeter/"],
        "non_goals": ["No other greeting."],
        "decomposition": [
            # SC9.9 stands in done_means alone: no test is owed for it.
            nameless(
                "u1-greet",
                [
                    "verify that greet names the person (SC1.1)",
                    "verify that shout and whisper stay as they are (SC1.2)",
                ],
                "The greeting names the person, as SC9.9 of another page says.",
            ),
            nameless("u2-other", ["verify the other thing (SC2.1)"]),
            nameless(
                "u3-ids",
                [
                    "verify two things at once (SC1.1, SC1.2)",
                    "verify two more things (SC1.10+SC3.4). SC1 is no check",
                ],
            ),
            nameless(
                "u4-nameless",
                ["verify that greet names the person"],
                "The greeting names the person (SC1.1).",
            ),
        ],
        "dependencies": [],
        "provenance": {"origin": origin, "ref": "docs/features/toy-feature.md"},
    }


def config(command=PYTEST, gates=("G0", "G1", "G2"), exempt=("another-feature",)):
    return {
        "test": command,
        "active_gates": list(gates),
        "g2": {"exempt": list(exempt)},
    }


def put(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.com",
            "-c",
            "core.autocrlf=false",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def commit(repo: Path) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "c")


@pytest.fixture
def world(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    put(repo / ".gitattributes", "* -text\n")
    put(repo / ".sdlc" / "config.yaml", yaml.safe_dump(config()))
    put(repo / "specs" / FEATURE / "contract.yaml", yaml.safe_dump(contract()))
    put(repo / "greeter" / "__init__.py", PACKAGE)
    put(repo / "run_checks.py", RUN_CHECKS)
    commit(repo)
    scratch = tmp_path / "scratch"
    return SimpleNamespace(
        repo=repo,
        scratch=scratch,
        draft=scratch / "draft" / "tests" / "test_toy.py",
        list=scratch / "test-list.json",
        record=repo / RECORD,
    )


def configure(world, **changes):
    put(world.repo / ".sdlc" / "config.yaml", yaml.safe_dump(config(**changes)))
    commit(world.repo)


def draft(world, *tests, head=HEAD_OF_DRAFT):
    put(world.draft, head + "".join(tests))


def entry(name, *checks, pin=None):
    return {"name": name, "checks": list(checks), **({"pin": pin} if pin else {})}


def receipt(check, text="a live run on the kit machine"):
    return {"check": check, "receipt": text}


def write_list(world, tests, receipts=()):
    put(
        world.list,
        json.dumps(
            {"tests": list(tests), "receipts": list(receipts)}, ensure_ascii=False
        ),
    )


def prove(world, *args):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"}
    done = subprocess.run(
        [
            sys.executable,
            str(PROVE),
            "--scratch",
            str(world.scratch),
            "--test",
            TEST,
            *args,
        ],
        cwd=world.repo,
        env=env,
        capture_output=True,
        timeout=300,
    )
    text = done.stdout.decode("utf-8")
    return SimpleNamespace(
        code=done.returncode,
        text=text,
        out=json.loads(text) if text.strip() else None,
        err=done.stderr.decode("utf-8", "replace"),
    )


def red_run(world, *args, unit="u1-greet", record=True):
    """One red run with the test list; it must print its result line."""
    run = prove(
        world,
        "--list",
        str(world.list),
        "--unit",
        f"{FEATURE}/{unit}",
        *(["--record"] if record else []),
        *args,
    )
    assert run.out is not None, (
        f"prove.py printed no result (exit {run.code}): {run.err}"
    )
    return run


def records(world):
    assert world.record.is_file(), f"no record file at {RECORD}"
    return yaml.safe_load(world.record.read_text(encoding="utf-8"))["records"]


def by_name(record):
    return {t["name"]: t for t in record["tests"]}


def assert_no_record(world, run):
    assert run.code == 1, run.err
    assert run.out["ok"] is False
    assert run.out["red"]["red_ok"] is False
    assert run.out["record"] is None
    assert not world.record.exists()


def uncovered(check, unit="u1-greet"):
    return f"G2.5: check {check} of {unit} has no test and no manual receipt"


def undeclared(test):
    return f"G2.5: {test} passes before the code and is not declared a behavior pin"


def unproven(test):
    return f"G2.5: no mutation makes the behavior pin {test} fail"


def assert_messages(run, *lines):
    assert sorted(run.out["messages"]) == sorted(lines)
    printed = run.err.splitlines()
    for line in lines:
        assert printed.count(line) == 1, run.err


def covered_by_receipts():
    """Both checks of u1-greet by receipt, so coverage is no reason to refuse."""
    return [receipt("SC1.1"), receipt("SC1.2")]


# --- SC1.3: a run that is not red leaves no record ---------------------------


def test_sc1_3_a_run_with_no_test_leaves_no_record(world):
    draft(world)
    write_list(world, [], covered_by_receipts())
    run = red_run(world)
    assert_no_record(world, run)


@pytest.mark.parametrize(
    "head, bad",
    [
        (
            "import greeter\nimport pytest\n",
            "\n\n@pytest.mark.skip(reason='later')\ndef test_skipped():\n    assert False\n",
        ),
        (HEAD_OF_DRAFT, "\n\ndef test_raises():\n    greeter.no_such_name()\n"),
        (
            "import greeter\nimport pytest\n",
            "\n\n@pytest.fixture\ndef broken():\n    raise ValueError('setup')\n\n\n"
            "def test_in_setup(broken):\n    assert False\n",
        ),
        ("import greeter\nimport greeter.no_such_module\n", ""),
    ],
    ids=["skipped", "exception", "fixture-error", "collection-error"],
)
def test_sc1_3_a_run_that_is_not_red_leaves_no_record(world, head, bad):
    draft(world, RED_TEST, bad, head=head)
    write_list(world, [entry(GREETS, "SC1.1")], covered_by_receipts())
    run = red_run(world)
    assert_no_record(world, run)


def test_sc1_3_a_declared_pin_that_stops_on_another_error_leaves_no_record(world):
    broken = f"\n\ndef {SHOUTS}():\n    greeter.no_such_name()\n"
    draft(world, RED_TEST, broken)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world)
    assert_no_record(world, run)


def test_sc1_3_the_recorded_run_reads_a_run_as_prove_reads_it_today(world):
    draft(
        world,
        RED_TEST,
        "\n\n@pytest.mark.skip(reason='later')\ndef test_skipped():\n    pass\n",
        "\n\ndef test_raises():\n    greeter.no_such_name()\n",
        head="import greeter\nimport pytest\n",
    )
    write_list(world, [entry(GREETS, "SC1.1")], covered_by_receipts())
    today = prove(world)
    assert set(today.out) == {"ok", "scratch", "red"}
    run = red_run(world)
    assert set(run.out) == {"ok", "scratch", "red", "pins", "messages", "record"}
    verdict = {k: v for k, v in run.out["red"].items() if k != "summary"}
    assert verdict == {k: v for k, v in today.out["red"].items() if k != "summary"}
    assert run.code == today.code == 1
    assert run.out["record"] is None and not world.record.exists()


def test_sc1_3_under_another_command_a_run_that_passes_leaves_no_record(world):
    configure(world, command=OTHER)
    draft(world, SHOUT_TEST)
    write_list(world, [entry(SHOUTS, "SC1.2")], covered_by_receipts())
    run = red_run(world)
    assert_no_record(world, run)


# --- SC2.1: each check has a test or a manual receipt ------------------------


def test_sc2_1_a_check_with_no_test_and_no_receipt_is_named_and_leaves_no_record(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1")])
    run = red_run(world)
    # One line alone: SC2.1 is another unit's check, and SC9.9 stands in done_means.
    assert_messages(run, uncovered("SC1.2"))
    assert_no_record(world, run)
    assert run.text.count("\n") <= 1


def test_sc2_1_a_listed_test_that_did_not_run_covers_no_check(world):
    draft(world, RED_TEST)
    write_list(
        world, [entry(GREETS, "SC1.1"), entry("test_sc1_2_not_in_the_file", "SC1.2")]
    )
    run = red_run(world)
    assert_messages(run, uncovered("SC1.2"))
    assert_no_record(world, run)


def test_sc2_1_each_check_of_the_sketch_is_owed_by_its_whole_id(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1")])
    run = red_run(world, unit="u3-ids")
    assert_messages(
        run,
        uncovered("SC1.2", "u3-ids"),
        uncovered("SC1.10", "u3-ids"),
        uncovered("SC3.4", "u3-ids"),
    )
    assert_no_record(world, run)


def test_sc2_1_a_manual_receipt_covers_a_check_and_the_record_holds_it(world):
    draft(world, RED_TEST)
    held = receipt("SC1.2", "a live run at the café, seen by a person")
    write_list(world, [entry(GREETS, "SC1.1")], [held])
    run = red_run(world)
    assert run.code == 0, run.err
    assert_messages(run)
    assert run.out["record"] == RECORD
    assert records(world)[-1]["receipts"] == [held]


def test_sc2_1_a_blank_receipt_covers_nothing(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1")], [receipt("SC1.2", "  ")])
    run = red_run(world)
    assert_messages(run, uncovered("SC1.2"))
    assert_no_record(world, run)


def test_sc2_1_without_record_the_run_reports_and_writes_nothing(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1")])
    short = red_run(world, record=False)
    assert_messages(short, uncovered("SC1.2"))
    assert_no_record(world, short)

    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    whole = red_run(world, record=False)
    assert whole.code == 0, whole.err
    assert whole.out["red"]["red_ok"] is True
    assert whole.out["messages"] == [] and whole.out["record"] is None
    assert not world.record.exists()
    assert git(world.repo, "status", "--porcelain", "--untracked-files=all") == ""


# --- SC2.2: a proven behavior pin is accepted and marked ----------------------


def test_sc2_2_a_behavior_pin_that_its_mutation_makes_red_is_accepted_and_marked(world):
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world)
    assert run.code == 0, run.err
    assert run.out["ok"] is True and run.out["red"]["red_ok"] is True
    assert run.out["pins"] == [
        {"name": SHOUTS, "applied": True, "caught": True, "log": "logs/pin-1.log"}
    ]
    assert (world.scratch / "logs" / "pin-1.log").is_file()
    assert_messages(run)
    assert run.out["record"] == RECORD
    assert by_name(records(world)[-1]) == {
        GREETS: {"name": GREETS, "checks": ["SC1.1"], "result": "red"},
        SHOUTS: {
            "name": SHOUTS,
            "checks": ["SC1.2"],
            "result": "behavior pin",
            "mutation": SHOUT_PIN,
        },
    }


def test_sc2_2_each_pin_is_proven_on_restored_code(world):
    draft(world, RED_TEST, SHOUT_TEST, WHISPER_TEST)
    write_list(
        world,
        [
            entry(GREETS, "SC1.1"),
            entry(SHOUTS, "SC1.2", pin=SHOUT_PIN),
            entry(WHISPERS, "SC1.2", pin=WHISPER_PIN),
        ],
    )
    run = red_run(world)
    assert run.code == 0, run.err
    assert run.out["pins"] == [
        {"name": SHOUTS, "applied": True, "caught": True, "log": "logs/pin-1.log"},
        {"name": WHISPERS, "applied": True, "caught": True, "log": "logs/pin-2.log"},
    ]
    # The red test and the second pin's own test, not the first pin's again.
    assert "2 failed" in (world.scratch / "logs" / "pin-2.log").read_text(
        encoding="utf-8"
    )
    exported = world.scratch / "export" / "greeter" / "__init__.py"
    assert (
        exported.read_bytes() == (world.repo / "greeter" / "__init__.py").read_bytes()
    )
    assert (
        git(
            world.repo,
            "status",
            "--porcelain",
            "--untracked-files=all",
            "--",
            "greeter",
        )
        == ""
    )


def test_sc2_2_a_declared_pin_that_fails_before_the_code_is_recorded_as_red(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world)
    assert run.code == 0, run.err
    assert_messages(run)
    assert by_name(records(world)[-1])[GREETS]["result"] == "red"


# --- SC2.3: a pass that nothing proves leaves no record ----------------------


@pytest.mark.parametrize(
    "tests",
    [
        [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2")],
        [entry(GREETS, "SC1.1", "SC1.2")],
    ],
    ids=["listed-with-no-pin", "not-listed"],
)
def test_sc2_3_a_pass_before_the_code_with_no_declaration_is_named(world, tests):
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(world, tests)
    run = red_run(world)
    assert_messages(run, undeclared(SHOUTS))
    assert run.out["pins"] == []
    assert_no_record(world, run)


def test_sc2_3_every_undeclared_pass_is_named_however_many_there_are(world):
    names = [f"test_unchanged_{n}" for n in range(12)]
    passing = "".join(
        f"\n\ndef {name}():\n    assert greeter.greet('a') == 'hello'\n"
        for name in names
    )
    # The declared pin stands last, after all of them.
    draft(world, RED_TEST, passing, SHOUT_TEST)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world)
    assert_messages(run, *[undeclared(name) for name in names])
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, True, True)
    ]
    assert_no_record(world, run)


@pytest.mark.parametrize(
    "pin, applied",
    [
        (
            {
                "file": "greeter/__init__.py",
                "old": "word.upper()",
                "new": "word.upper( )",
            },
            True,
        ),
        (
            {
                "file": "greeter/__init__.py",
                "old": "word.title()",
                "new": "word.lower()",
            },
            False,
        ),
        (
            {
                "file": "greeter/__init__.py",
                "old": "return word",
                "new": "return None and word",
            },
            False,
        ),
        (
            {
                "file": "greeter/__init__.py",
                "old": "word.upper()",
                "new": "word.upper(",
            },
            True,
        ),
        (
            {
                "file": "greeter/__init__.py",
                "old": "def shout",
                "new": "import no_such_module\n\n\ndef shout",
            },
            True,
        ),
    ],
    ids=["changes-nothing", "old-absent", "old-twice", "syntax-error", "failed-import"],
)
def test_sc2_3_a_behavior_pin_that_no_mutation_makes_red_is_named(world, pin, applied):
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=pin)])
    run = red_run(world)
    assert_messages(run, unproven(SHOUTS))
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, applied, False)
    ]
    assert_no_record(world, run)


@pytest.mark.parametrize(
    "other", [WHISPERS, f"{SHOUTS}_too"], ids=["another-name", "a-longer-name"]
)
def test_sc2_3_a_mutation_that_fails_another_test_and_not_the_pins_own_is_not_caught(
    world, other
):
    draft(world, RED_TEST, SHOUT_TEST, WHISPER_TEST.replace(WHISPERS, other))
    write_list(
        world,
        [
            entry(GREETS, "SC1.1"),
            entry(SHOUTS, "SC1.2", pin=WHISPER_PIN),
            entry(other, "SC1.2", pin=WHISPER_PIN),
        ],
    )
    run = red_run(world)
    assert_messages(run, unproven(SHOUTS))
    assert [(p["name"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, False),
        (other, True),
    ]
    assert_no_record(world, run)


def test_sc2_3_a_behavior_pin_whose_mutation_run_times_out_is_not_caught(world):
    # The mutated test would fail, but the run is stopped before it reports that.
    hangs = {
        "file": "greeter/__init__.py",
        "old": "word.upper()",
        "new": "__import__('time').sleep(120) or word.lower()",
    }
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=hangs)])
    run = red_run(world, "--timeout", "20")
    assert_messages(run, unproven(SHOUTS))
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, True, False)
    ]
    assert_no_record(world, run)


def test_sc2_2_a_pin_is_caught_when_many_other_tests_fail_before_its_own(world):
    names = [f"test_red_{n}" for n in range(12)]
    red = "".join(
        f"\n\ndef {name}():\n    assert greeter.greet('ana') == 'hello ana'\n"
        for name in names
    )
    draft(world, red, SHOUT_TEST)
    write_list(world, [entry(names[0], "SC1.1"), entry(SHOUTS, "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world)
    assert run.code == 0, run.err
    assert_messages(run)
    assert run.out["pins"] == [
        {"name": SHOUTS, "applied": True, "caught": True, "log": "logs/pin-1.log"}
    ]
    written = by_name(records(world)[-1])
    assert set(written) == {*names, SHOUTS}
    assert written[SHOUTS]["result"] == "behavior pin"


def test_sc2_3_under_another_command_a_behavior_pin_is_never_proven(world):
    configure(world, command=OTHER)
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world)
    assert_messages(run, unproven(SHOUTS))
    assert_no_record(world, run)


def test_sc2_every_message_of_a_run_prints_in_that_run(world):
    harmless = {
        "file": "greeter/__init__.py",
        "old": "word.strip()",
        "new": "word.strip( )",
    }
    draft(world, RED_TEST, SHOUT_TEST, WHISPER_TEST)
    write_list(
        world,
        [
            entry(GREETS, "SC1.1"),
            entry(SHOUTS, "SC1.1"),
            entry(WHISPERS, "SC1.1", pin=harmless),
        ],
    )
    run = red_run(world)
    assert_messages(run, uncovered("SC1.2"), undeclared(SHOUTS), unproven(WHISPERS))
    assert_no_record(world, run)


# --- one list entry, under the bare name, for every parametrized case ---------

WITH_PYTEST = "import greeter\nimport pytest\n"
GREETS_EACH = "test_sc1_1_greets_each"
SHOUTS_EACH = "test_sc1_2_shout_each_is_unchanged"

# Every case is red before the code.
GREETS_EACH_TEST = f"""

@pytest.mark.parametrize("name", ["ana", "bo"])
def {GREETS_EACH}(name):
    assert greeter.greet(name) == f"hello {{name}}"
"""
# Every case passes before the code; lower() in place of upper() fails "word"
# alone, since the empty string reads the same either way.
SHOUT_EACH_TEST = f"""

@pytest.mark.parametrize("word, loud", [("hi", "HI"), ("", "")], ids=["word", "empty"])
def {SHOUTS_EACH}(word, loud):
    assert greeter.shout(word) == loud
"""


def test_sc2_1_one_entry_with_a_bare_name_covers_every_case_of_a_test(world):
    # A longer name that starts with the listed one is another test.
    longer = (
        f"\n\ndef {GREETS_EACH}_time():\n    assert greeter.greet('cy') == 'hello cy'\n"
    )
    draft(world, GREETS_EACH_TEST, longer, head=WITH_PYTEST)
    write_list(world, [entry(GREETS_EACH, "SC1.1", "SC1.2")])
    run = red_run(world)
    assert run.code == 0, run.err
    assert_messages(run)
    cases = [f"{GREETS_EACH}[ana]", f"{GREETS_EACH}[bo]"]
    assert by_name(records(world)[-1]) == {
        **{
            case: {"name": case, "checks": ["SC1.1", "SC1.2"], "result": "red"}
            for case in cases
        },
        f"{GREETS_EACH}_time": {
            "name": f"{GREETS_EACH}_time",
            "checks": [],
            "result": "red",
        },
    }


def test_sc2_3_a_test_with_passing_cases_and_no_pin_is_named_once_by_its_bare_name(
    world,
):
    mixed = f"""

@pytest.mark.parametrize("want", ["hello ana", "hello", "hello"], ids=["new", "old", "same"])
def {GREETS_EACH}(want):
    assert greeter.greet("ana") == want
"""
    draft(world, mixed, head=WITH_PYTEST)
    write_list(world, [entry(GREETS_EACH, "SC1.1", "SC1.2")])
    run = red_run(world)
    assert_messages(run, undeclared(GREETS_EACH))
    assert run.out["pins"] == []
    assert_no_record(world, run)


@pytest.mark.parametrize(
    "marks, body",
    [
        ("pytest.mark.skip(reason='later')", "assert False"),
        ("", "greeter.no_such_name()"),
    ],
    ids=["skipped", "exception"],
)
def test_sc1_3_one_case_that_is_not_red_on_an_assertion_leaves_no_record(
    world, marks, body
):
    second = f"pytest.param('bo', marks={marks})" if marks else "'bo'"
    bad = f"""

@pytest.mark.parametrize("name", ["ana", {second}])
def {GREETS_EACH}(name):
    if name == "bo":
        {body}
    assert greeter.greet(name) == "hello " + name
"""
    draft(world, bad, head=WITH_PYTEST)
    write_list(world, [entry(GREETS_EACH, "SC1.1", "SC1.2")])
    run = red_run(world)
    assert_no_record(world, run)


def test_sc2_2_a_parametrized_pin_is_caught_when_one_of_its_cases_fails(world):
    draft(world, RED_TEST, SHOUT_EACH_TEST, head=WITH_PYTEST)
    write_list(
        world, [entry(GREETS, "SC1.1"), entry(SHOUTS_EACH, "SC1.2", pin=SHOUT_PIN)]
    )
    run = red_run(world)
    assert run.code == 0, run.err
    assert run.out["red"]["red_ok"] is True
    assert_messages(run)
    assert run.out["pins"] == [
        {"name": SHOUTS_EACH, "applied": True, "caught": True, "log": "logs/pin-1.log"}
    ]
    # Both cases are marked, the one that the mutation leaves green as well.
    cases = [f"{SHOUTS_EACH}[word]", f"{SHOUTS_EACH}[empty]"]
    assert by_name(records(world)[-1]) == {
        GREETS: {"name": GREETS, "checks": ["SC1.1"], "result": "red"},
        **{
            case: {
                "name": case,
                "checks": ["SC1.2"],
                "result": "behavior pin",
                "mutation": SHOUT_PIN,
            }
            for case in cases
        },
    }


def test_sc2_3_a_parametrized_pin_that_no_case_reports_is_named(world):
    harmless = {
        "file": "greeter/__init__.py",
        "old": "word.upper()",
        "new": "word.upper( )",
    }
    draft(world, RED_TEST, SHOUT_EACH_TEST, head=WITH_PYTEST)
    write_list(
        world, [entry(GREETS, "SC1.1"), entry(SHOUTS_EACH, "SC1.2", pin=harmless)]
    )
    run = red_run(world)
    assert_messages(run, unproven(SHOUTS_EACH))
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS_EACH, True, False)
    ]
    assert_no_record(world, run)


def test_sc2_2_a_parametrized_pin_needs_every_case_to_pass_at_the_base(world):
    # "now" passes and the mutation would fail it; "later" is red. Neither a pin nor red.
    half = f"""

@pytest.mark.parametrize("loud", ["HI", "HI!"], ids=["now", "later"])
def {SHOUTS_EACH}(loud):
    assert greeter.shout("hi") == loud
"""
    draft(world, RED_TEST, half, head=WITH_PYTEST)
    write_list(
        world, [entry(GREETS, "SC1.1"), entry(SHOUTS_EACH, "SC1.2", pin=SHOUT_PIN)]
    )
    run = red_run(world)
    assert_no_record(world, run)


# --- a test inside a class goes by Class::name ---------------------------------

GREETS_IN_CLASS = f"TestGreet::{GREETS}"
SHOUTS_IN_CLASS = f"TestShout::{SHOUTS_EACH}"
CLASSED_TESTS = f"""

class TestGreet:
    def {GREETS}(self):
        assert greeter.greet("ana") == "hello ana"


class TestShout:
    @pytest.mark.parametrize("word, loud", [("hi", "HI"), ("", "")], ids=["word", "empty"])
    def {SHOUTS_EACH}(self, word, loud):
        assert greeter.shout(word) == loud
"""


def test_sc2_2_a_test_in_a_class_goes_by_its_class_and_name(world):
    draft(world, CLASSED_TESTS, head=WITH_PYTEST)
    write_list(
        world,
        [
            entry(GREETS_IN_CLASS, "SC1.1"),
            entry(SHOUTS_IN_CLASS, "SC1.2", pin=SHOUT_PIN),
        ],
    )
    run = red_run(world)
    assert run.code == 0, run.err
    assert_messages(run)
    assert run.out["pins"] == [
        {
            "name": SHOUTS_IN_CLASS,
            "applied": True,
            "caught": True,
            "log": "logs/pin-1.log",
        }
    ]
    cases = [f"{SHOUTS_IN_CLASS}[word]", f"{SHOUTS_IN_CLASS}[empty]"]
    assert by_name(records(world)[-1]) == {
        GREETS_IN_CLASS: {
            "name": GREETS_IN_CLASS,
            "checks": ["SC1.1"],
            "result": "red",
        },
        **{
            case: {
                "name": case,
                "checks": ["SC1.2"],
                "result": "behavior pin",
                "mutation": SHOUT_PIN,
            }
            for case in cases
        },
    }


def test_sc2_3_a_list_entry_without_the_class_names_no_test_in_a_class(world):
    draft(world, CLASSED_TESTS, head=WITH_PYTEST)
    write_list(
        world, [entry(GREETS, "SC1.1"), entry(SHOUTS_EACH, "SC1.2", pin=SHOUT_PIN)]
    )
    run = red_run(world)
    assert_messages(
        run, uncovered("SC1.1"), uncovered("SC1.2"), undeclared(SHOUTS_IN_CLASS)
    )
    assert run.out["pins"] == []
    assert_no_record(world, run)


# --- done_means: what a record holds, and when it is written ------------------


def test_the_record_names_the_unit_the_file_its_hash_and_each_test_that_ran(world):
    unlisted = (
        "\n\ndef test_not_listed():\n    assert greeter.greet('bo') == 'hello bo'\n"
    )
    listed = "\n\ndef test_of_done_means_alone():\n    assert greeter.greet('cy') == 'hello cy'\n"
    text = HEAD_OF_DRAFT + RED_TEST + unlisted + listed
    put(world.draft, text.replace("\n", "\r\n"))
    write_list(
        world, [entry(GREETS, "SC1.1", "SC1.2"), entry("test_of_done_means_alone")]
    )
    run = red_run(world)
    assert run.code == 0, run.err
    assert run.out["record"] == RECORD
    written = records(world)
    assert len(written) == 1
    record = written[0]
    head = git(world.repo, "rev-parse", "--short", "HEAD")
    assert (record["condition"], record["unit"], record["file"]) == (
        "G2.5",
        "u1-greet",
        TEST,
    )
    assert (record["head"], record["base"]) == (head, head)
    # CRLF reads as LF, so a checkout on Windows makes no record stale.
    assert record["sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", str(record["at"])), record[
        "at"
    ]
    assert by_name(record) == {
        GREETS: {"name": GREETS, "checks": ["SC1.1", "SC1.2"], "result": "red"},
        "test_not_listed": {"name": "test_not_listed", "checks": [], "result": "red"},
        "test_of_done_means_alone": {
            "name": "test_of_done_means_alone",
            "checks": [],
            "result": "red",
        },
    }
    assert record["receipts"] == []
    assert b"\r\n" not in world.record.read_bytes()
    assert (
        git(world.repo, "status", "--porcelain", "--untracked-files=all")
        == f"?? {RECORD}"
    )


def test_the_record_names_the_commit_the_red_run_exported_as_its_base(world):
    base = git(world.repo, "rev-parse", "--short", "HEAD")
    put(world.repo / "notes.txt", "a later commit\n")
    commit(world.repo)
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    run = red_run(world, "--at", "HEAD~1")
    assert run.code == 0, run.err
    record = records(world)[-1]
    assert record["base"] == base
    assert record["head"] == git(world.repo, "rev-parse", "--short", "HEAD")


def test_the_record_file_only_grows_and_a_run_that_does_not_hold_leaves_it(world):
    review = {
        "condition": "G2.3",
        "at": "2026-12-26T09:40:02Z",
        "head": "3f2a1b0",
        "by": "A Person",
        "seat": "engineer",
        "requirements": "r3",
        "design": "r3",
        "items": [{"n": 1, "name": "Why articulated", "checked": True}],
    }
    put(world.record, yaml.safe_dump({"records": [review]}, sort_keys=False))
    draft(world, RED_TEST)
    for text in ("the first run", "the second run"):
        write_list(world, [entry(GREETS, "SC1.1")], [receipt("SC1.2", text)])
        run = red_run(world)
        assert run.code == 0, run.err
    written = records(world)
    assert written[0] == review
    assert [r["receipts"][0]["receipt"] for r in written[1:]] == [
        "the first run",
        "the second run",
    ]

    held = world.record.read_bytes()
    write_list(world, [entry(GREETS, "SC1.1")])
    run = red_run(world)
    assert run.code == 1, run.err
    assert run.out["record"] is None
    assert world.record.read_bytes() == held


def test_a_record_file_that_cannot_be_read_is_not_written_over(world):
    put(world.record, "records: [unclosed\n")
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    run = prove(
        world, "--list", str(world.list), "--unit", f"{FEATURE}/u1-greet", "--record"
    )
    assert "unrecognized arguments" not in run.err
    assert run.code != 0
    assert world.record.read_bytes() == b"records: [unclosed\n"


def test_under_another_command_exit_1_is_red_and_the_record_holds_the_files_one_result(
    world,
):
    configure(world, command=OTHER)
    second = f"\n\ndef {SHOUTS}():\n    assert greeter.shout('hi') == 'HI!'\n"
    draft(world, RED_TEST, second)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2")])
    run = red_run(world)
    assert run.code == 0, run.err
    assert_messages(run)
    assert run.out["record"] == RECORD
    (one,) = records(world)[-1]["tests"]
    assert (one["name"], sorted(one["checks"]), one["result"]) == (
        TEST,
        ["SC1.1", "SC1.2"],
        "red",
    )


# --- message 15, the two exit-2 lines and the calls prove.py refuses ----------


def test_a_unit_whose_sketch_names_no_check_runs_nothing_and_exits_1(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1")])
    run = prove(
        world, "--list", str(world.list), "--unit", f"{FEATURE}/u4-nameless", "--record"
    )
    line = "G2.5: u4-nameless names no check; name each check it delivers in its acceptance_sketch"
    assert line in run.err.splitlines(), run.err
    assert run.code == 1
    assert not (world.scratch / "logs" / "red.log").exists()
    assert not world.record.exists()


def listed(**changes):
    return json.dumps(
        {"tests": [{"name": GREETS, "checks": ["SC1.1"], **changes}], "receipts": []}
    )


@pytest.mark.parametrize(
    "text",
    [
        None,
        "{not json",
        "[]",
        '{"receipts": []}',
        '{"tests": "test_sc1_1", "receipts": []}',
        '{"tests": [{"checks": ["SC1.1"]}], "receipts": []}',
        listed(checks="SC1.10"),
        listed(pin={"file": "greeter/__init__.py", "old": "word.upper()"}),
        '{"tests": [], "receipts": [{"receipt": "a live run"}]}',
    ],
    ids=[
        "absent",
        "not-json",
        "not-an-object",
        "no-tests",
        "tests-not-a-list",
        "no-name",
        "checks-not-a-list",
        "pin-with-no-new",
        "receipt-with-no-check",
    ],
)
def test_a_test_list_that_cannot_be_read_exits_2_with_one_line(world, text):
    draft(world, RED_TEST)
    if text is not None:
        put(world.list, text)
    run = prove(
        world, "--list", str(world.list), "--unit", f"{FEATURE}/u1-greet", "--record"
    )
    lines = run.err.splitlines()
    start = f"prove.py: cannot read the test list {world.list}: "
    assert len(lines) == 1 and lines[0].startswith(start), run.err
    assert lines[0][len(start) :].strip()
    assert run.code == 2
    assert run.text == ""
    assert not (world.scratch / "logs" / "red.log").exists()
    assert not world.record.exists()


INACTIVE = {
    "gate-not-active": ({"gates": ("G0", "G1")}, "human-request"),
    "exempt": ({"exempt": ("another-feature", FEATURE)}, "human-request"),
    "born-of-an-escape": ({}, "g8-escape"),
    "born-of-maintenance": ({}, "g9-maintenance"),
}


def deactivate(world, case):
    changes, origin = INACTIVE[case]
    put(
        world.repo / "specs" / FEATURE / "contract.yaml",
        yaml.safe_dump(contract(origin)),
    )
    configure(world, **changes) if changes else commit(world.repo)


@pytest.mark.parametrize("case", list(INACTIVE))
def test_record_for_a_feature_g2_is_not_active_for_exits_2_with_one_line(world, case):
    deactivate(world, case)
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    run = prove(
        world, "--list", str(world.list), "--unit", f"{FEATURE}/u1-greet", "--record"
    )
    assert run.err.splitlines() == [f"prove.py: {FEATURE}: G2 is not active"]
    assert run.code == 2
    assert run.text == ""
    assert not (world.scratch / "logs" / "red.log").exists()
    assert not world.record.exists()


@pytest.mark.parametrize("case", list(INACTIVE))
def test_without_record_a_feature_g2_is_not_active_for_still_gets_its_red_run(
    world, case
):
    deactivate(world, case)
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    run = red_run(world, record=False)
    assert run.code == 0, run.err
    assert run.out["red"]["red_ok"] is True and run.out["record"] is None
    assert not world.record.exists()


@pytest.mark.parametrize("record", [True, False], ids=["record", "no-record"])
@pytest.mark.parametrize(
    "feature, unit",
    [
        (FEATURE, "u9-none"),
        (FEATURE, "u1"),
        ("no-such-feature", "u1-greet"),
    ],
    ids=["no-such-unit", "part-of-a-unit-name", "no-such-contract"],
)
def test_a_unit_that_no_contract_holds_exits_2_with_one_line(
    world, feature, unit, record
):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    run = prove(
        world,
        "--list",
        str(world.list),
        "--unit",
        f"{feature}/{unit}",
        *(["--record"] if record else []),
    )
    assert run.err.splitlines() == [
        f"prove.py: no unit {unit} in specs/{feature}/contract.yaml"
    ]
    assert run.code == 2
    assert run.text == ""
    assert not (world.scratch / "logs" / "red.log").exists()
    assert git(world.repo, "status", "--porcelain", "--untracked-files=all") == ""


def test_a_unit_value_with_no_contract_part_is_refused_before_anything_runs(world):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    run = prove(world, "--list", str(world.list), "--unit", "u1-greet", "--record")
    assert "unrecognized arguments" not in run.err, run.err
    assert run.code == 2
    assert run.text == ""
    assert not (world.scratch / "logs" / "red.log").exists()
    assert not world.record.exists()


@pytest.mark.parametrize(
    "options",
    [
        ["list"],
        ["unit"],
        ["record"],
        ["list", "record"],
        ["unit", "record"],
        ["list", "unit", "mutations"],
    ],
    ids="+".join,
)
def test_the_new_options_are_refused_apart_and_beside_mutations(world, options):
    draft(world, RED_TEST)
    write_list(world, [entry(GREETS, "SC1.1", "SC1.2")])
    put(world.scratch / "mutations.json", json.dumps([{"name": "m", **SHOUT_PIN}]))
    words = {
        "list": ["--list", str(world.list)],
        "unit": ["--unit", f"{FEATURE}/u1-greet"],
        "record": ["--record"],
        "mutations": ["--mutations", str(world.scratch / "mutations.json")],
    }
    run = prove(world, *[word for option in options for word in words[option]])
    assert "unrecognized arguments" not in run.err, run.err
    assert run.code == 2
    assert run.text == ""
    assert not (world.scratch / "logs" / "red.log").exists()
    assert not world.record.exists()


# --- a behavior pin whose printed id two tests share is not proven -------------

WITH_UNITTEST = "import unittest\nimport greeter\n"
SHARED = "test_it"
SHARED_NESTED = "TestWord::test_it"
ALONE = "test_sc1_2_whisper_alone"

# A unittest class with a name of its own for each test: its pin can be proven.
ALONE_SUITE = f"""

class WhisperSuite(unittest.TestCase):
    def {ALONE}(self):
        assert greeter.whisper(" hi ") == "hi"
"""


def suite(name, check):
    """A unittest class that is not named Test*, so its test prints as test_it."""
    return f"""

class {name}(unittest.TestCase):
    def {SHARED}(self):
        assert {check}
"""


SHOUT_SUITE = suite("ShoutSuite", 'greeter.shout("hi") == "HI"')
SHARED_DRAFTS = {
    # SHOUT_PIN fails ShoutSuite's test_it and leaves the other one green.
    "the-mutation-fails-one": suite("GreetSuite", 'greeter.greet("ana") == "hello"')
    + SHOUT_SUITE,
    "the-mutation-fails-both": suite("GreetSuite", 'greeter.shout("yo") == "YO"')
    + SHOUT_SUITE,
    "one-of-the-two-is-red": suite("GreetSuite", 'greeter.greet("ana") == "hello ana"')
    + SHOUT_SUITE,
    "a-module-test-and-a-method": f'\n\ndef {SHARED}():\n    assert greeter.greet("ana") == "hello"\n'
    + SHOUT_SUITE,
}


@pytest.mark.parametrize("shared", list(SHARED_DRAFTS))
def test_sc2_3_a_behavior_pin_whose_id_two_unittest_tests_share_is_not_proven(
    world, shared
):
    draft(world, RED_TEST, SHARED_DRAFTS[shared], ALONE_SUITE, head=WITH_UNITTEST)
    write_list(
        world,
        [
            entry(GREETS, "SC1.1"),
            entry(SHARED, "SC1.2", pin=SHOUT_PIN),
            entry(ALONE, "SC1.2", pin=WHISPER_PIN),
        ],
    )
    run = red_run(world)
    assert_messages(run, unproven(SHARED))
    # The pin whose id is its own is still proven; the shared one never is.
    assert [p["name"] for p in run.out["pins"] if p["caught"]] == [ALONE]
    assert_no_record(world, run)


@pytest.mark.parametrize(
    "greet_check",
    [
        'greeter.greet("ana") == "hello"',
        'greeter.shout("yo") == "YO"',
    ],
    ids=["the-mutation-fails-one", "the-mutation-fails-both"],
)
def test_sc2_3_a_behavior_pin_whose_id_two_nested_classes_share_is_not_proven(
    world, greet_check
):
    nested = "".join(
        f"""

class {outer}:
    class TestWord:
        def test_it(self):
            assert {check}
"""
        for outer, check in (
            ("TestGreet", greet_check),
            ("TestShout", 'greeter.shout("hi") == "HI"'),
        )
    )
    draft(world, RED_TEST, nested)
    write_list(
        world, [entry(GREETS, "SC1.1"), entry(SHARED_NESTED, "SC1.2", pin=SHOUT_PIN)]
    )
    run = red_run(world)
    assert_messages(run, unproven(SHARED_NESTED))
    assert [p["name"] for p in run.out["pins"] if p["caught"]] == []
    assert_no_record(world, run)


# --- under another command, a list with no test names no test ------------------


@pytest.mark.parametrize("record", [True, False], ids=["record", "no-record"])
def test_sc1_3_under_another_command_a_list_with_no_test_leaves_no_record(
    world, record
):
    configure(world, command=OTHER)
    # The file exits 1 and the receipts cover every check.
    draft(world, RED_TEST)
    write_list(world, [], covered_by_receipts())
    run = red_run(world, record=record)
    assert_no_record(world, run)
    assert_messages(run)


# --- a pin's mutation changes the code, never the test -------------------------

# The mutation that would make SHOUT_TEST fail by rewriting what it asserts.
OF_THE_TEST = {"old": '== "HI"', "new": '== "hi"'}
OTHER_CASE = [(TEST, "Tests/Test_Toy.py")] if os.name == "nt" else []
TEST_FILE_SPELLINGS = [
    (TEST, TEST),
    (TEST, f"./{TEST}"),
    (TEST, f"greeter/../{TEST}"),
    (f"./{TEST}", TEST),
    *OTHER_CASE,
]


@pytest.mark.parametrize(
    "test_as, pin_as",
    TEST_FILE_SPELLINGS,
    ids=[f"test={t}-pin={p}" for t, p in TEST_FILE_SPELLINGS],
)
def test_sc2_3_a_behavior_pin_that_mutates_the_test_file_is_refused(
    world, test_as, pin_as
):
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(
        world,
        [
            entry(GREETS, "SC1.1"),
            entry(SHOUTS, "SC1.2", pin={"file": pin_as, **OF_THE_TEST}),
        ],
    )
    run = red_run(world, "--test", test_as)
    assert_messages(run, unproven(SHOUTS))
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, False, False)
    ]
    assert_no_record(world, run)


# --- each pin run starts from a fresh export ------------------------------------

WITH_OS = "import os\nimport greeter\n"
# Passes once in a folder: a second run in the same export stops at mkdir.
MADE_TEST = f"""

def {SHOUTS}():
    os.mkdir("made")
    assert greeter.shout("hi") == "HI"
"""


def test_sc2_3_the_folder_the_red_run_left_does_not_catch_a_pins_mutation(world):
    harmless = {
        "file": "greeter/__init__.py",
        "old": "word.upper()",
        "new": "word.upper( )",
    }
    draft(world, RED_TEST, MADE_TEST, head=WITH_OS)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=harmless)])
    run = red_run(world)
    assert_messages(run, unproven(SHOUTS))
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, True, False)
    ]
    assert_no_record(world, run)


def test_sc2_2_a_pin_run_fails_by_its_mutation_on_a_fresh_export_of_the_same_commit(
    world,
):
    # A later commit holds no `word.upper()`: the pin run must export the --at commit.
    put(
        world.repo / "greeter" / "__init__.py",
        PACKAGE.replace("word.upper()", "str.upper(word)"),
    )
    commit(world.repo)
    draft(world, RED_TEST, MADE_TEST, head=WITH_OS)
    write_list(world, [entry(GREETS, "SC1.1"), entry(SHOUTS, "SC1.2", pin=SHOUT_PIN)])
    run = red_run(world, "--at", "HEAD~1")
    assert run.code == 0, run.err
    assert_messages(run)
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, True, True)
    ]
    log = (world.scratch / "logs" / "pin-1.log").read_text(
        encoding="utf-8", errors="replace"
    )
    # The mutation fails the pin, not the folder that the red run made.
    assert "FileExistsError" not in log
    assert by_name(records(world)[-1])[SHOUTS]["result"] == "behavior pin"


def test_sc2_3_what_an_earlier_pin_run_left_does_not_catch_a_later_pins_mutation(world):
    # Only the first pin's mutation writes `left`; the red run never does.
    leaves = {
        "file": "greeter/__init__.py",
        "old": "word.upper()",
        "new": "open('left', 'w').close() or word.lower()",
    }
    harmless = {
        "file": "greeter/__init__.py",
        "old": "word.strip()",
        "new": "word.strip( )",
    }
    whisper = f"""

def {WHISPERS}():
    assert not os.path.exists("left")
    assert greeter.whisper(" hi ") == "hi"
"""
    draft(world, RED_TEST, SHOUT_TEST, whisper, head=WITH_OS)
    write_list(
        world,
        [
            entry(GREETS, "SC1.1"),
            entry(SHOUTS, "SC1.2", pin=leaves),
            entry(WHISPERS, "SC1.2", pin=harmless),
        ],
    )
    run = red_run(world)
    assert_messages(run, unproven(WHISPERS))
    assert [(p["name"], p["applied"], p["caught"]) for p in run.out["pins"]] == [
        (SHOUTS, True, True),
        (WHISPERS, True, False),
    ]
    assert_no_record(world, run)


# --- two entries of one name ----------------------------------------------------


@pytest.mark.parametrize(
    "entries, record",
    [
        ([entry(GREETS, "SC1.1", "SC1.2"), entry(GREETS, "SC1.1", "SC1.2")], True),
        (
            [
                entry(GREETS, "SC1.1"),
                entry(SHOUTS, "SC1.2", pin=SHOUT_PIN),
                entry(GREETS, "SC1.2"),
            ],
            True,
        ),
        (
            [
                entry(GREETS, "SC1.1"),
                entry(SHOUTS, "SC1.2", pin=WHISPER_PIN),
                entry(SHOUTS, "SC1.2", pin=SHOUT_PIN),
            ],
            True,
        ),
        (
            [
                entry(GREETS, "SC1.1"),
                entry(SHOUTS, "SC1.2", pin=SHOUT_PIN),
                entry(SHOUTS, "SC1.2"),
            ],
            False,
        ),
    ],
    ids=[
        "the-same-twice",
        "apart-with-other-checks",
        "two-pins",
        "a-pin-and-none-without-record",
    ],
)
def test_a_test_list_with_two_entries_of_one_name_cannot_be_read(
    world, entries, record
):
    draft(world, RED_TEST, SHOUT_TEST)
    write_list(world, entries)
    run = prove(
        world,
        "--list",
        str(world.list),
        "--unit",
        f"{FEATURE}/u1-greet",
        *(["--record"] if record else []),
    )
    lines = run.err.splitlines()
    start = f"prove.py: cannot read the test list {world.list}: "
    assert len(lines) == 1 and lines[0].startswith(start), run.err
    assert lines[0][len(start) :].strip()
    assert run.code == 2
    assert run.text == ""
    assert not (world.scratch / "logs" / "red.log").exists()
    assert not world.record.exists()
