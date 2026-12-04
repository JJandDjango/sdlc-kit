# Session 200 plan: `/resume-session` starts the launcher when none runs

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop's launcher (`herdr_loop`, kit 0.24.0): it watches one herdr pane and restarts the Claude session there after each wrap.
**Feature:** launcher-finds-pane, reopened: besides finding its pane, the launcher starts without the user, from `/resume-session`, in a new herdr tab of the space.
**Unit:** none yet: this session amends the feature's two documents; intake, G1 and the units come later.

## 1. The deliverable

`docs/features/launcher-finds-pane.md` and `docs/features/launcher-finds-pane.design.md` amended for the start below, each half signed again by its seat, committed on this branch (draft PR #230).

## 2. Where this sits

Backlog Next 40. Both halves are signed (requirements r3, design r4), intake has not run. The user, 2026-12-04: "I would expect that calling /resume-session would check whether the loop is running. If it's not simply opening a new tab in this herdr space will automatically open a powershell window, and from there the loop can be launched." Today every loop stop deletes `loop.json` and ends the launcher, so each restart is four steps by hand. The requirements' non-goal 2 ("No automatic start", `launcher-finds-pane.md:54`) was Claude's recommendation and goes. Measured: `herdr tab create [--workspace] [--cwd PATH] [--label TEXT] [--no-focus]` exists (herdr 0.9.5).

## 3. The steps

1. This plan, commit.
2. The requirements' reopening by `/sdlc:product-specification-interview launcher-finds-pane`: non-goal 2 struck, a criterion and checks for the start, each answer drafted with its source; the checks, the PO seat's signature.
3. The design's reopening by `/sdlc:product-specification-interview launcher-finds-pane design`: where the check lives (`/resume-session` is the user's global skill; ADR 0043 keeps herdr commands out of the kit's core), the units; the checks, the engineer seat's signature.
4. Commit, push to #230, take `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

Each interview question Claude cannot answer from the signed documents or the code, and both signatures.

## 5. Where Claude goes on alone, and by what rule

Drafting each answer, writing it into the document, the checks, the commits and the push: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

- Whether `/resume-session` also turns the loop on when it is off (recommended: yes, since the launcher exits 2 on a loop that is off, and the user's `/resume-session` is the restart).
- Which repos it acts in (recommended: a repo with the kit's loop, in a herdr pane only).
- Both signatures.

## 7. What could go wrong, already ruled

- session-loop's non-goal "No new window or tab per session" (`docs/features/session-loop.md:67`): the start opens one tab when no launcher runs, not one each session; the requirements say so.
- A tab that steals focus: `--no-focus` (a background spawn never takes focus, the user's standing rule).
- Past 20% of the context at a natural stop: wrap with the state file naming the step to resume at.

## 8. This session's cost, with its basis

No agent tokens: the interviews run in the main session, as sessions 191 and 198 did.

## 9. Not in this session

- Intake, G1 and the build of launcher-finds-pane.
- planned-wrap's design (Next 42 on PR #226).

## 10. Words

- **launcher**: `herdr_loop`, the script in a second herdr pane that reads the wrap's sentinel and types `/clear` and `/resume-session` into the watched pane.
- **loop is on**: `loop.json` exists under the repo's git folder (`/sdlc loop on` writes it; every stop deletes it).
- **tab**: a herdr tab in the current space (workspace); a new one opens a PowerShell at its `--cwd`.
- **PO seat / engineer seat**: who answers and signs the requirements half / the design half.
