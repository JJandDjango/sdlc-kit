"""The kit's /resume-session skill (contract: resume-session, unit ks2-kit-skill).

The skill is prompt-only, so this suite holds the text the contract names:
the plugin's copy and its name, both gates before the one loop step, the
loop step's command, the four spine routes, and the git-alone line word for
word (SC4.1, SC4.2, SC4.3, SC5.2). No test runs a model; the headless
receipts of the unit and `python -m prompt_lang` stay the proofs the text
cannot give. The go-on rule, the launcher's typed command and the pages
belong to ks3-restart-goes-on and are pinned by its tests.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
SKILL = ROOT / "skills" / "resume-session" / "SKILL.md"
ADR = ROOT / "decisions" / "0044-the-kits-resume-session-starts-the-herdr-launcher.md"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"

PROMPTLANG_TAGS = {
    "purpose",
    "instructions",
    "variables",
    "context",
    "constraints",
    "examples",
    "output",
    "criteria",
    "routing",
    "directives",
}
CHAIN_CHARS = ";|&>"
# Coarse token-budget proxy: PromptLang fails a file at 4000 cl100k tokens.
CHAR_CEILING = 12_000

START_CMD = "python {plugin}/herdr/herdr_start.py --resume"
START_CMD_NO_LOOP = "python {plugin}/herdr/herdr_start.py --resume --no-loop"
GIT_ALONE = "No /cairn skill here: the ready state reads git alone."


def _text() -> str:
    assert SKILL.is_file(), "skills/resume-session/SKILL.md is missing"
    return SKILL.read_text(encoding="utf-8")


def _frontmatter(text: str) -> str:
    assert text.startswith("---\n")
    return text.split("---", 2)[1]


def _body(text: str) -> str:
    assert text.startswith("---\n")
    return text.split("---", 2)[2]


def _spans(text: str) -> list[str]:
    """Every inline code span, then every line inside a fenced block."""
    fenced = re.findall(r"```[^\n]*\n(.*?)```", text, flags=re.DOTALL)
    rest = re.sub(r"```[^\n]*\n.*?```", "", text, flags=re.DOTALL)
    spans = re.findall(r"`([^`\n]+)`", rest)
    for block in fenced:
        spans.extend(line.strip() for line in block.splitlines() if line.strip())
    return spans


def _lines_with(text: str, *needles: str) -> list[str]:
    return [
        line for line in text.splitlines() if all(needle in line for needle in needles)
    ]


# --- done_means 1, SC5.2: the plugin ships /resume-session ---


def test_sc5_2_the_plugin_ships_the_skill_under_its_own_name():
    frontmatter = _frontmatter(_text())
    assert "name: resume-session\n" in frontmatter
    assert SKILL.parent.name == "resume-session"
    market = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    plugin = next(p for p in market["plugins"] if p["name"] == "sdlc")
    assert plugin["source"] == "./"  # the whole kit folder, skills/ included


def test_sc5_2_frontmatter_is_plain_safe_and_takes_no_loop():
    frontmatter = _frontmatter(_text())
    description = next(
        line for line in frontmatter.splitlines() if line.startswith("description:")
    )
    value = description[len("description:") :].strip()
    assert value and not value.startswith(('"', "'", ">", "|"))
    assert ": " not in value and " #" not in value
    hint = next(
        line for line in frontmatter.splitlines() if line.startswith("argument-hint:")
    )
    assert "no-loop" in hint


def test_sc5_2_only_promptlang_tags_appear_and_every_tag_closes():
    text = _text()
    opened = re.findall(r"<([a-z][a-z0-9-]*)>", text)
    assert opened
    assert set(opened) <= PROMPTLANG_TAGS, set(opened) - PROMPTLANG_TAGS
    for tag in opened:
        assert f"</{tag}>" in text, tag
    assert "<purpose>" in text and "<instructions>" in text


def test_sc5_2_the_skill_stays_under_the_budget_proxy():
    assert len(_text()) < CHAR_CEILING


def test_sc5_2_no_step_asks_the_user_to_copy_the_skill_by_hand():
    body = _body(_text()).lower()
    assert "~/.claude/skills" not in body
    assert "copy it" not in body and "copy the skill" not in body


# --- done_means 2, SC4.1: the loop step runs only behind both gates ---


def test_sc4_1_the_loop_step_is_the_start_with_resume():
    spans = _spans(_text())
    assert START_CMD in spans
    assert START_CMD_NO_LOOP in spans


def test_sc4_1_the_no_loop_argument_picks_the_no_loop_command():
    lines = _lines_with(_body(_text()), "`no-loop`", "`--no-loop`", "first argument")
    assert lines, "no line ties the first argument `no-loop` to `--no-loop`"


def test_sc4_1_both_gates_are_named_before_the_first_start_command():
    body = _body(_text())
    first = body.index("herdr_start.py")
    assert 0 <= body.find("HERDR_PANE_ID") < first
    assert 0 <= body.find(".sdlc/config.yaml") < first
    assert 0 <= body.find("git rev-parse --show-toplevel") < first


def test_sc4_1_outside_a_gate_the_skill_runs_no_loop_script_and_writes_no_file():
    lines = _lines_with(
        _body(_text()),
        "HERDR_PANE_ID",
        ".sdlc/config.yaml",
        "neither",
        "`loop.py`",
        "`herdr_start.py`",
        "sdlc-loop/",
    )
    assert lines, (
        "no one line says neither script runs and no sdlc-loop/ file is written"
    )
    assert "no loop line" in lines[0]


def test_sc4_1_the_skill_runs_no_loop_script_and_no_herdr_command_itself():
    spans = _spans(_text())
    assert START_CMD in spans  # the check is empty before the skill exists
    for span in spans:
        if span.startswith("python "):
            assert "loop.py" not in span, span
            if "herdr_start.py" in span:
                assert span in (START_CMD, START_CMD_NO_LOOP), span
        assert not span.startswith("herdr "), span
        assert not span.startswith("import ") and " import " not in span, span


def test_sc4_1_every_shell_command_is_one_segment():
    commands = [s for s in _spans(_text()) if s.startswith(("python ", "git "))]
    assert START_CMD in commands  # the check is empty before the skill exists
    for command in commands:
        assert not any(ch in command for ch in CHAIN_CHARS), command


def test_sc4_1_the_plugin_folder_is_two_folders_above_the_skill():
    lines = _lines_with(_body(_text()), "{plugin}", "two folders above", "SKILL.md")
    assert lines, "no line says where {plugin} is"


# --- SC4.2: any project resumes from the first spine it finds ---


def test_sc4_2_the_four_spine_routes_come_in_order():
    body = _body(_text())
    marks = ["ARCHITECTURE.md", "STATE.md", "handoff_report.md", "cold-start"]
    positions = [body.find(mark) for mark in marks]
    assert all(p >= 0 for p in positions), dict(zip(marks, positions, strict=True))
    assert positions == sorted(positions), dict(zip(marks, positions, strict=True))
    assert ".docs-local/" in body
    assert "`/cairn status`" in body


def test_sc4_2_the_cold_start_is_one_line_and_the_report_has_its_three_parts():
    body = _body(_text())
    assert _lines_with(body, "cold-start", "one-line")
    assert "**Resume**" in body
    for part in ("Last done", "Next", "Waiting on you"):
        assert part in body, part


def test_sc4_2_a_repo_without_the_kit_writes_no_loop_file():
    lines = _lines_with(_body(_text()), "no `.sdlc/config.yaml`")
    assert lines and any(
        "no loop line" in line or "no loop file" in line for line in lines
    )


# --- SC4.3: no Cairn skill reads git alone ---


def test_sc4_3_the_git_alone_line_stands_word_for_word():
    assert GIT_ALONE in _body(_text())


def test_sc4_3_git_alone_reports_the_last_three_commits_and_the_working_tree():
    spans = _spans(_text())
    assert "git log -3 --oneline" in spans
    assert "git status --short" in spans
    for span in spans:  # separate calls, never one chain
        assert not ("git log" in span and "git status" in span), span


def test_sc4_3_a_failing_status_call_reads_as_no_cairn_skill():
    lines = _lines_with(_body(_text()), "`cairn`", "`status`", "fails", "no skill")
    assert lines, "no line says a failing `status` call reads as no skill"


# --- design Units table: the ADR rides with ks2 ---


def test_ks2_adr_0044_records_the_one_loop_step_against_adr_0043():
    assert ADR.is_file(), "decisions/0044-... is missing"
    text = ADR.read_text(encoding="utf-8")
    assert text.startswith("# 44. ")
    assert "\nStatus: accepted\n" in text
    for heading in ("## Context", "## Decision", "## Consequences"):
        assert heading in text, heading
    for name in ("0043", "HERDR_PANE_ID", "herdr_start.py", "resume-session"):
        assert name in text, name
