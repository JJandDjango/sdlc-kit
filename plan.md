# Session 209 plan: build lf3-follow

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop: a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the Claude pane it watches, follows Claude to another pane, and starts from `/resume-session` or `/sdlc loop on`.
**Unit:** `lf3-follow`, the third of four: when Claude leaves the watched pane, the launcher follows the repo's one Claude pane within 5 minutes; with none or many at 5 minutes, it stops the loop as today.

## 1. The deliverable

One commit with the trailer `Contract: launcher-finds-pane`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR stacked on #235 (lf2).

## 2. Where this sits

Backlog Next 43, its third of four units. lf1 is draft PR #234, lf2 draft PR #235 (`5f770cc`); this branch starts at lf2's head. lf4 is a later session and carries kit 0.25.0.

## 3. The steps

1. Check the contract (ready-green), the execution row and the stop record.
2. Run `/sdlc execute launcher-finds-pane lf3-follow` to its approved test list: QA's draft in `tests/test_herdr_loop_follow.py` (new), then the QA verifier's approval.
3. Claude amends the session-exited tests the design retires (below), each proved red on today's code.
4. Show the test list and the amendments to the user, with the rulings below.
5. The red proof, the Developer's code in `herdr/herdr_loop.py`, the receipts, the commit, Two-Key.
6. Open the draft PR, record the session's metrics row, take `plan.md` out in the last commit.
7. The live receipt (a later sitting if the context is past its target).

## 4. Where Claude stops for the user

Step 4, the test list (the tripwire returned it to the user: `CONTRIBUTING.md`, Delegation). Step 7, for its screenshot. Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 1 to 3, 5 and 6: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

At the test list:

- Decision 6's follow half gets a pin: a failed `herdr pane list` during a follow counts as no Claude pane, so the follow goes on and, at 5 minutes, stops as today.
- The retirements, recommended as Claude's amendments: the session-exited tests of `tests/test_herdr_loop_stops.py` (`:411` to `:449`) and `tests/test_herdr_loop_sidebar.py` (`:889`, `:971`, `:1023`, `:1094`, `:1701`) keep their stop and assert it 300 s after the first poll that reads Claude gone, not at it. QA's draft is one file, so Claude writes these; each must fail on today's code.

## 7. What could go wrong, already ruled

- The 5 minutes run from the first poll that reads Claude gone; the stop comes at the first poll at or past them.
- Two Claude panes of the repo during a follow: the launcher waits, then stops at 5 minutes (SC4.2); it never picks one.
- The old pane counts only while `herdr pane process-info` shows `claude` in its foreground; a failed read does not count it.
- `HERDR_PANE_ID`'s pane stays out of the search, as at lf2; a worktree's pane is another repo's.
- During a follow: no hang check; a `continue` sentinel waits; `self-wrap`, `pick` and loop off end the launcher as today.
- Constraint 4: one `herdr pane list` and one `process-info` a poll; the `git` answer is held for each folder.
- The suite takes about 10 to 13 minutes: receipts run in the background, under the 600 s Bash cap.
- Past 40% of the context at a natural boundary: the run stops and goes on in a new session by a handoff in the RECEIPT folder.

## 8. This session's cost, with its basis

About 400K to 550K agent tokens: lf2 took 436K and lf1 285K (`docs/session-metrics.md`); lf3 adds a fake clock across three test files and a second search loop. The live receipt is about 15 minutes of the user's time (the design's Constraints).

## 9. Not in this session

- lf4, `herdr/README.md:83` (stale, lf4's), the release 0.25.0, its tag and every merge (the user's).
- PR #226 (planned-wrap, Next 41 and 42).

## 10. Words

- **launcher**: `herdr/herdr_loop.py`, run in its own herdr pane; it watches Claude's pane and types the next session's commands.
- **follow**: the launcher's move from the watched pane to the repo's one other Claude pane, within 5 minutes of Claude leaving.
- **Claude pane**: an entry of `herdr pane list` with `agent` `claude` whose folder has the launcher's git folder.
- **sentinel**: `sentinel.json` in the loop folder, a wrap's word to the launcher (`continue`, `self-wrap` or `pick`).
- **fake clock**: the tests' stand-in for time, so 5 minutes pass at once.
- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
