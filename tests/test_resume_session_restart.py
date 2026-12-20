"""Spec tests for unit ks3-restart-goes-on of the resume-session contract (SC1.1, SC1.2, SC1.3, SC5.1).

Four things are pinned here:

  * the launcher's restart types `/clear`, then `/sdlc:resume-session`, each followed by Enter
    (SC1.1), through the real `herdr_loop.restart` with fake `run` and `sleep`, and in the
    docstrings and the five launcher test files that name the typed command;
  * the skill's go-on rule, word for word (SC1.2): with the loop on and Next not `(none)`, the
    report holds no question and the same turn starts the first Next; the loop reads as on from
    `loop.json` after the loop step;
  * the skill's wrap rule (SC1.3): with the loop on and Next `(none)`, the session starts no
    work and runs the loop's wrap (L5), which files the pick issue;
  * the pages (SC5.1): the herdr README and the usage pages name the kit's
    `/sdlc:resume-session` and hold no step for a user to add to their own skill.

The skill is prompt-only, so its tests read its text, as `tests/test_resume_session_skill.py`
does for ks2. No test runs a model; the live restart receipt of the unit is the proof the text
cannot give. No test pins the release files (the version, the changelog, `docs/components.md`).
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "resume-session" / "SKILL.md"
README = ROOT / "herdr" / "README.md"
USAGE = ROOT / "docs" / "usage" / "session-loop.md"
LAUNCHER_PY = ROOT / "herdr" / "herdr_loop.py"
LAUNCHER_TESTS = [
    "test_herdr_loop.py",
    "test_herdr_loop_follow.py",
    "test_herdr_loop_pane.py",
    "test_herdr_loop_sidebar.py",
    "test_herdr_loop_stops.py",
]

TYPED = "/sdlc:resume-session"
ON_LINE = "session loop on; a launcher may now restart this repo's sessions"
STARTED_RE = re.compile(r"^herdr-loop: launcher started in tab \S+, watching pane \S+$")


# --- helpers ---

def _text() -> str:
    assert SKILL.is_file(), "skills/resume-session/SKILL.md is missing"
    return SKILL.read_text(encoding="utf-8")


def _body(text: str) -> str:
    assert text.startswith("---\n")
    return text.split("---", 2)[2]


def _lines_with(text: str, *needles: str) -> list[str]:
    return [line for line in text.splitlines()
            if all(needle in line for needle in needles)]


def _spans(text: str) -> list[str]:
    fenced = re.findall(r"```[^\n]*\n(.*?)```", text, flags=re.DOTALL)
    rest = re.sub(r"```[^\n]*\n.*?```", "", text, flags=re.DOTALL)
    spans = re.findall(r"`([^`\n]+)`", rest)
    for block in fenced:
        spans.extend(line.strip() for line in block.splitlines() if line.strip())
    return spans


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _load_launcher():
    try:
        import herdr_loop
    except ImportError:
        pytest.fail("herdr_loop.py does not exist in herdr/")
    return herdr_loop


# --- SC1.1: the launcher's restart runs the kit's skill ---

def test_sc1_1_restart_types_clear_then_the_kits_namespaced_skill_each_with_enter():
    launcher = _load_launcher()
    events: list = []

    def run(argv):
        events.append(("run", list(argv)))
        return 0, ""

    def sleep(seconds):
        events.append(("sleep", seconds))

    launcher.restart(run, sleep, "herdr", "w9:p1")
    assert events == [
        ("run", ["herdr", "pane", "send-text", "w9:p1", "/clear"]),
        ("run", ["herdr", "pane", "send-keys", "w9:p1", "Enter"]),
        ("sleep", launcher.GAP),
        ("run", ["herdr", "pane", "send-text", "w9:p1", TYPED]),
        ("run", ["herdr", "pane", "send-keys", "w9:p1", "Enter"]),
    ]


def test_sc1_1_restart_types_no_bare_name_and_uses_the_binary_and_pane_it_is_given():
    launcher = _load_launcher()
    calls: list = []
    launcher.restart(lambda argv: calls.append(list(argv)) or (0, ""), lambda s: None,
                     "C:/tools/herdr.exe", "ws-7:p8")
    typed = [argv[4] for argv in calls if argv[2] == "send-text"]
    assert typed == ["/clear", TYPED]
    assert all(argv[0] == "C:/tools/herdr.exe" and argv[3] == "ws-7:p8" for argv in calls)
    assert "/resume-session" not in typed


def test_sc1_1_the_launcher_docstrings_name_the_namespaced_skill():
    launcher = _load_launcher()
    assert TYPED in launcher.restart.__doc__
    assert "/resume-session" not in launcher.restart.__doc__.replace(TYPED, "")
    module_doc = launcher.__doc__
    assert f"types `/clear` and `{TYPED}` into it" in _flat(module_doc)
    assert "`/resume-session`" not in module_doc
    source = LAUNCHER_PY.read_text(encoding="utf-8")
    assert not re.search(r"(?<!sdlc:)/resume-session", source)


@pytest.mark.parametrize("name", LAUNCHER_TESTS)
def test_sc1_1_the_launcher_tests_pin_the_namespaced_command_not_the_bare_one(name):
    text = (ROOT / "tests" / name).read_text(encoding="utf-8")
    assert f'"{TYPED}"' in text, f"{name} does not pin {TYPED}"
    assert '"/resume-session"' not in text, f"{name} still pins the bare /resume-session"


# --- SC1.2: with the loop on and Next not (none), no question and the first Next ---

GO_ON = ("loop is on", "Next is not `(none)`", "no question", "same turn", "first Next")
WRAP = ("loop is on", "Next is `(none)`", "no work", "wrap (L5)", "pick issue",
        "{plugin}/skills/sdlc/flows/loop.md")


def test_sc1_2_with_the_loop_on_and_next_not_none_the_report_asks_nothing_and_starts_the_first_next():
    assert _lines_with(_body(_text()), *GO_ON), (
        "no one line says: loop is on, Next is not `(none)`, no question, "
        "the same turn starts the first Next")


def test_sc1_2_the_go_on_rule_stands_inside_instructions_after_the_report_is_named():
    text = _text()
    lines = _lines_with(_body(text), *GO_ON)
    assert lines, "no go-on line"
    line = lines[0]
    at = text.index(line)
    assert text.index("<instructions>") < at < text.index("</instructions>")
    assert text.index("**Resume**") < at, "the go-on rule must follow the report it goes on from"


def test_sc1_1_the_report_is_written_before_the_first_tool_call_of_nexts_work():
    # The live restart of 2026-12-20: the session started Next's work and wrote no report.
    body = _body(_text())
    assert _lines_with(body, "**Resume**", "before any work", "also when the loop is on",
                       "no tool call of Next's work comes before it"), "step 7 sets no order"
    go_on = _lines_with(body, *GO_ON)
    assert go_on and "Write the whole report of step 7 first" in go_on[0], (
        "the go-on rule does not put the report first")


def test_sc1_2_the_loop_reads_as_on_from_loop_json_after_the_loop_step():
    body = _body(_text())
    lines = _lines_with(body, "`loop.json`", "sdlc-loop/", "after the loop step", "loop is on")
    assert lines, "no one line says the loop is on when `loop.json` stands in sdlc-loop/, read after the loop step"
    assert body.index("herdr_start.py") < body.index(lines[0]), "loop.json is read after the loop step"


def test_sc1_2_the_git_folder_comes_from_one_single_segment_command():
    spans = _spans(_text())
    assert "git rev-parse --absolute-git-dir" in spans
    for span in spans:
        if "git rev-parse" in span:
            assert not any(ch in span for ch in ";|&>"), span


def test_sc1_2_the_file_wins_over_the_session_start_line():
    assert _lines_with(_body(_text()), "`loop.json`", "SessionStart", "wins"), (
        "no one line says `loop.json` wins over the SessionStart line")


# --- SC1.3: with the loop on and Next (none), no work and the wrap ---

def test_sc1_3_with_the_loop_on_and_next_none_the_session_starts_no_work_and_runs_the_wrap():
    assert _lines_with(_body(_text()), *WRAP), (
        "no one line says: loop is on, Next is `(none)`, starts no work, runs the wrap (L5) "
        "in {plugin}/skills/sdlc/flows/loop.md, which files the pick issue")


def test_sc1_3_the_go_on_and_wrap_rules_are_two_lines_that_do_not_cross():
    body = _body(_text())
    go_on = _lines_with(body, *GO_ON)
    wrap = _lines_with(body, *WRAP)
    assert go_on and wrap
    assert go_on[0] != wrap[0]
    assert "wrap" not in go_on[0].replace("(none)", "")
    assert "first Next" not in wrap[0]


# --- SC5.1: the pages name the kit's skill and hold no step for the user's own ---

def _prompts(path: Path) -> list[tuple[str, list[str]]]:
    """Each fenced prompt line that names resume-session, with the output lines under it."""
    found = []
    for block in re.findall(r"```[^\n]*\n(.*?)```", path.read_text(encoding="utf-8"),
                            flags=re.DOTALL):
        lines = block.splitlines()
        for i, line in enumerate(lines):
            if line.lstrip().startswith(">") and "resume-session" in line:
                out = []
                for nxt in lines[i + 1:]:
                    if nxt.lstrip().startswith((">", "PS>")):
                        break
                    if nxt.strip():
                        out.append(nxt.strip())
                found.append((_flat(line.strip()), out))
    return found


def test_sc5_1_the_readme_names_the_kits_namespaced_skill():
    text = _flat(README.read_text(encoding="utf-8"))
    assert f"kit's `{TYPED}`" in text


def test_sc5_1_the_usage_page_names_the_kits_namespaced_skill():
    text = _flat(USAGE.read_text(encoding="utf-8"))
    assert f"kit's `{TYPED}`" in text


def test_sc5_1_the_readme_types_the_namespaced_skill_at_the_restart():
    text = _flat(README.read_text(encoding="utf-8"))
    assert f"3 seconds later `{TYPED}` and Enter" in text


def test_sc5_1_the_usage_page_types_the_namespaced_skill_at_the_restart():
    text = _flat(USAGE.read_text(encoding="utf-8"))
    assert f"with `/clear` and `{TYPED}`" in text


STEP_VERB = re.compile(r"\b(add|adds|adding|patch|patches|paste|insert|copy)\b", re.I)
OWNER = re.compile(r"\b(you|your|yours|their|user's|own)\b", re.I)
PAGES = [README, USAGE]


@pytest.mark.parametrize("page", PAGES, ids=["herdr-README", "usage-session-loop"])
def test_sc5_1_no_page_holds_a_step_to_add_to_a_users_own_resume_session(page):
    text = _flat(page.read_text(encoding="utf-8"))
    sentences = re.split(r"(?<=[.!?])\s+", text)
    steps = [s for s in sentences
             if "resume-session" in s and STEP_VERB.search(s) and OWNER.search(s)]
    assert not steps, f"{page.name} still holds a step for the user's own skill: {steps[0]}"
    if page == README:  # the Start feature is where the old step stood, so it must be there
        assert f"`{TYPED}`" in text


def test_sc5_1_the_readme_says_a_bare_name_still_reaches_a_skill_of_the_users_own():
    text = _flat(README.read_text(encoding="utf-8"))
    sentences = re.split(r"(?<=[.!?])\s+", text)
    assert any("bare" in s and "resume-session" in s for s in sentences), (
        "the README must say the bare `/resume-session` still reaches a skill of the user's own")


def test_sc5_1_after_loop_off_the_usage_page_shows_resume_session_turning_the_loop_on():
    prompts = _prompts(USAGE)
    after_off = [(p, out) for p, out in prompts
                 if TYPED in p and "(after /sdlc loop off)" in p]
    assert after_off, f"no `> {TYPED}` prompt marked `(after /sdlc loop off)` in a fenced block"
    _, out = after_off[0]
    assert out[:1] == [ON_LINE]
    assert len(out) == 2 and STARTED_RE.match(out[1]), out
    assert "starts none" not in _flat(USAGE.read_text(encoding="utf-8"))


def test_sc5_1_no_resume_session_example_on_the_usage_page_ends_in_a_no_launcher_line():
    prompts = _prompts(USAGE)
    assert any(TYPED in p for p, _ in prompts)
    for prompt, out in prompts:
        assert not any("no launcher started" in line for line in out), (prompt, out)
