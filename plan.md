# Session 204 plan: `/sdlc loop on` starts the launcher too

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop's launcher (`herdr_loop`, kit 0.24.0): it watches one herdr pane and restarts the Claude session there after each wrap.
**Feature:** launcher-finds-pane, reopened a second time: besides `/resume-session`, the user's `/sdlc loop on` starts the launcher in a new herdr tab of the space.
**Unit:** none: this session amends the feature's two documents; intake, G1 and the units come later.

## 1. The deliverable

`docs/features/launcher-finds-pane.md` and `docs/features/launcher-finds-pane.design.md` amended for the start below, each half signed again by its seat, committed on branch `session-204-loop-on-starts-launcher`.

## 2. Where this sits

Backlog Next 44, ahead of Next 43 (the build) by the user's word, 2026-12-07: "if you open a new tab for the python launcher as part of the /sdlc loop on command that should survive /clears", then "make that the top backlog item". Both halves are signed (requirements r7, design r7), intake is ready-green and G1 passed (`f20566f`); this reopen makes both stale. Session 204 did the start by hand: `loop.py on`, `herdr tab create --workspace w9 --cwd E:\sdlc_development_kit --label launcher --no-focus`, then `herdr_loop.py w9:pW` typed into the new pane `w9:pX`; the launcher printed `watching pane w9:pW`.

## 3. The steps

1. This plan, commit.
2. The requirements' reopening by `/sdlc:product-specification-interview launcher-finds-pane`: the non-goal "No first start" (`launcher-finds-pane.md:66`) struck, SC5 and its checks widened to `/sdlc loop on`, each answer drafted with its source; the checks, the PO seat's signature.
3. The design's reopening by `/sdlc:product-specification-interview launcher-finds-pane design`: where `loop on` calls the start (ADR 0043 keeps herdr commands out of the kit's core), which unit carries it (lf4 by the backlog line); the checks, the engineer seat's signature.
4. Commit, push, open a draft PR on main, take `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

Each interview question Claude cannot answer from the signed documents, the code or the user's words above, and both signatures. The loop is on, so each stop runs L3 (`flows/loop.md`): an issue, a 55-minute timer, a plain question.

## 5. Where Claude goes on alone, and by what rule

Drafting each answer, writing it into the document, the checks, the commits and the push: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

- `/sdlc loop on` outside a herdr pane (recommended: the loop turns on as today, with one line that no launcher started).
- `/sdlc loop on` with a launcher already running for the repo (recommended: no second tab, as SC5.2).
- Both signatures.

## 7. What could go wrong, already ruled

- session-loop's non-goal "No new window or tab per session" (`docs/features/session-loop.md:67`): `loop on` opens one tab when no launcher runs, not one each session.
- A tab that steals focus: `--no-focus` (a background spawn never takes focus, the user's standing rule).
- Past 20% of the context at a natural stop: wrap with the interview's state file naming the step to resume at.

## 8. This session's cost, with its basis

No agent tokens: the interviews run in the main session, as sessions 191, 198 and 200 did.

## 9. Not in this session

- Intake and G1 again, then the build of lf1 to lf4 (Next 43).
- planned-wrap's design (Next 42 on PR #226).

## 10. Words

- **launcher**: `herdr_loop`, the script in a second herdr pane that reads the wrap's sentinel and types `/clear` and `/resume-session` into the watched pane.
- **loop is on**: `loop.json` exists under the repo's git folder (`/sdlc loop on` writes it; every stop deletes it).
- **tab**: a herdr tab in the current space (workspace); a new one opens a PowerShell at its `--cwd`.
- **PO seat / engineer seat**: who answers and signs the requirements half / the design half.
