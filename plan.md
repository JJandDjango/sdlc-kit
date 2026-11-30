# Session 182 plan: a restarted session goes on with Next

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** session-loop, its story "work goes on without my hand-run `/clear` and `/resume-session` until a decision needs me".
**Unit:** none. One line in the user-global `/resume-session` skill, then a live trial.

## 1. The deliverable

A restarted session starts Next in its first turn, asking nothing: the line in `~/.claude/skills/resume-session/SKILL.md`, and a live receipt in `RECEIPT_loop-goes-on_2026-11-30/manual.md`.

## 2. Where this sits

The launcher types two commands and no more. `/resume-session` said to wait for direction after its report, so a restarted session would stop there. No receipt of session-loop covers going on: SC1.1 checked only that the report names Next.

## 3. The steps

1. Edit the skill by a script (the guard refuses Edit under `.claude/skills/`); `prompt_lang` reads 12 errors before and after.
2. Backlog: the trial's grading first in Next, the intake after it; push.
3. `/sdlc loop on` in this repo; the launcher on `w9:p1` from a new herdr tab, unfocused; read its `watching pane` line.
4. Wrap by the loop's rules (`flows/loop.md`, L5). The launcher clears and resumes `w9:p1`: restart 1.
5. The restarted session grades restart 1 and writes the receipt (backlog Next 34), takes `plan.md` out, opens the PR, and wraps: restart 2 starts the intake, Next 35.

## 4. Where Claude stops for the user

At the PR's review, and at intake's own questions after restart 2.

## 5. Where Claude goes on alone, and by what rule

The edit and the trial: the user's "Yes" of 2026-11-30. Commits and pushes: no approval stands before the PR review (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

None.

## 7. What could go wrong, already ruled

- The restarted session stops on its report: that is the trial's FAIL. The launcher's hang check, or a stop's timer, ends the loop within 60 minutes.
- A `self-wrap` or `pick` sentinel left behind ends the next launcher at once: delete `.git/sdlc-loop/sentinel.json` first (0.24.0 fixes it).

## 8. This session's cost, with its basis

No agent tokens: one edit and two restarts in the main session.

## 9. Not in this session

- The same rule in the kit's SessionStart line (`hooks/loop_on.py`), for a user whose `/resume-session` lacks it: a Next action on the backlog.
- The intake and the build of session-loop-sidebar, beyond the start that restart 2 shows.
- A commit in `~/.claude`: its `SKILL.md` already held uncommitted changes and its master is ahead 1.

## 10. Words

- **loop**: on while `loop.json` sits in `{git folder}/sdlc-loop/`.
- **launcher**: `herdr/herdr_loop.py`, the process that restarts a loop's pane and stops the loop.
- **sentinel**: `sentinel.json` in the loop's folder, written at each wrap; `continue` restarts the pane.
- **Next**: the first unfinished step in `docs/backlog.md`'s Next, as `/cairn status` prints it.
- **going on**: the restarted session's first turn starts Next's work and ends on no question.
