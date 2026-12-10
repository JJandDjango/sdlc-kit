# Session 210 plan: lf3-follow's live receipt

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop: a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the Claude pane it watches, follows Claude to another pane, and starts from `/resume-session` or `/sdlc loop on`.
**Unit:** `lf3-follow`, built in session 209 (draft PR #236): this session takes its manual receipt on a live herdr.

## 1. The deliverable

`RECEIPT_launcher-finds-pane-lf3_2026-12-09/manual.md` (untracked, like every RECEIPT folder) holding the moved line, the tokens before and after, and the user's screenshot of both panes' sidebar entries; one commit on this branch closing the receipt in backlog Next 43.

## 2. Where this sits

Backlog Next 43, after lf3 (`3e70f0f`, `4116e99`) and before `lf4-resume-start`, which a later session builds on a branch from this one.

## 3. The steps

1. Add a detached worktree of this branch's head under `.claude/worktrees/lf3-receipt`: its git folder is its own, so this session's pane (`w9:pW`) never counts as a Claude pane of its repo.
2. In a new unfocused herdr tab in `w9`: pane A runs `claude` in the worktree; a second pane runs `loop.py on` there, then `herdr_loop.py` with no argument.
3. Write `waiting.json` by hand (due in 60 minutes, no issue filed) so pane A shows `waiting {N}m left`.
4. `/exit` in pane A; start `claude` in a new pane B of the worktree. Read the launcher's lines and `herdr pane list`'s tokens.
5. Start `claude` again in pane A, so both panes have a sidebar entry; the user takes the screenshot.
6. Tear down: remove `loop.json` (the launcher prints the loop is off), exit both, close the tab, remove the worktree.
7. Write `manual.md`, close the receipt in the backlog, the metrics row, `plan.md` out, push.

## 4. Where Claude stops for the user

Step 5, the screenshot. Then any surprise that changes what the receipt can claim.

## 5. Where Claude goes on alone, and by what rule

Every other step: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

None. Two readings, for the receipt: `waiting.json` is hand-written to carry a state across the move without typing into Claude; Claude back in pane A after the follow shows its cleared tokens.

## 7. What could go wrong, already ruled

- Pane B later than 5 minutes after A's exit: the launcher would stop and file a `needs-ruling` issue. Removing `loop.json` ends the launcher first, with no issue.
- A trust prompt in the worktree: it sits under the trusted kit folder; if one shows, Claude answers it in the pane.
- No restart is run, so Claude A and B never get a prompt: no model call.

## 8. This session's cost, with its basis

About 15 minutes of the user's time for the screenshot (the design's Constraints); no agent run.

## 9. Not in this session

- `lf4-resume-start` and the release 0.25.0; every merge (the user's).
- PR #226 (planned-wrap, Next 41 and 42).

## 10. Words

- **launcher**: `herdr/herdr_loop.py`, run in its own herdr pane; it watches Claude's pane and types the next session's commands.
- **follow**: the launcher's move from the watched pane to the repo's one other Claude pane, within 5 minutes of Claude leaving.
- **worktree**: a second checkout of the repo with a git folder of its own, so its panes are another repo's to the launcher.
- **manual receipt**: evidence a test cannot give, taken on a live herdr and kept in the unit's RECEIPT folder.
