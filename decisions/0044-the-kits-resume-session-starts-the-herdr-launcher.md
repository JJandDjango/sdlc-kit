# 44. The kit's resume-session starts the herdr launcher

Status: accepted
Date: 2026-12-19

## Context

ADR 0043 moved the herdr tools into the kit's `herdr/` folder and kept
ADR 0031's line: the kit's core imports nothing from `herdr/` and runs no
herdr command. The launcher restarts a session by typing `/resume-session`,
but the kit shipped no such skill. Each user wrote their own and added the
start of the launcher to it by hand.

The kit now ships `skills/resume-session/SKILL.md`, which the plugin names
`sdlc:resume-session`. Its job is the loop in every kit repo: turn the loop
on after each resume, and start a launcher when none is live. The gate for
that is `HERDR_PANE_ID`, and only the skill can read it before the loop step
runs (SC4.1).

## Decision

- **One loop step.** The skill reads `HERDR_PANE_ID` and, behind both gates
  (`HERDR_PANE_ID` set, `.sdlc/config.yaml` at the repo root), runs
  `herdr/herdr_start.py --resume`, with `--no-loop` for the argument
  `no-loop`. ADR 0043's core line gives way for this step only.
- **Nothing else names herdr.** The skill imports nothing from `herdr/` and
  runs no herdr command itself. No other core file names herdr.
- **The gates come first.** Outside a pane, or outside a kit repo, the
  skill runs neither `loop.py` nor `herdr_start.py` and writes no loop file.
- **The launcher types `/sdlc:resume-session`.** The namespaced name always
  reaches the kit's skill, where a user-global `resume-session` wins the
  bare name.

## Consequences

- Every herdr pane of every kit repo turns the loop on at resume.
  `no-loop` keeps it off for one resume; `/sdlc loop off` holds until the
  next one.
- A user needs no skill of their own and no step to add to one.
- No test pins the line above beyond the skill's own text; a second core
  file that names herdr is caught in review.
- ADR 0043 stays as written; this ADR gives way one line of it.
