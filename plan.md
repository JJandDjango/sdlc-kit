# Session 207 plan: build lf1-pane-arguments

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop: a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the Claude pane it watches, follows Claude to another pane, and starts from `/resume-session` or `/sdlc loop on`.
**Unit:** `lf1-pane-arguments`, the first of four: the launcher refuses its own `HERDR_PANE_ID` as the pane id, reads any other pane id as today, and exits 2 with `usage: herdr_loop.py [<pane>]` on two or more arguments.

## 1. The deliverable

One commit with the trailer `Contract: launcher-finds-pane`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR on main.

## 2. Where this sits

Backlog Next 43, its first of four units. PR #233 (the contract and G1 record, signed on requirements r14 and design r12) merged at `b4dca4b`; this branch starts there. lf2 to lf4 are later sessions; lf4 carries kit 0.25.0.

## 3. The steps

1. Check the contract (ready-green), the execution row and the stop record.
2. Run `/sdlc execute launcher-finds-pane lf1-pane-arguments` to its approved test list: QA's draft in the new file `tests/test_herdr_loop_pane.py`, then the QA verifier's approval (E3, E4).
3. Show the test list to the user.
4. E5 to E9: the red proof, the Developer's code in `herdr/herdr_loop.py`, the receipts, the commit, Two-Key.
5. Read the draft PR's CI, record the session's metrics row, take `plan.md` out in the last commit.

## 4. Where Claude stops for the user

Step 3, the test list. Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 1, 2, 4 and 5: the signed documents are the gate (`CONTRIBUTING.md`, Delegation). The test list returned to the user by the tripwire, so step 3 is the one approval.

## 6. Rulings needed

The test list. Next actions 32 holds no pin for lf1 (its pins are lf2's and lf4's).

## 7. What could go wrong, already ruled

- The design's retirement: the old usage line `usage: herdr_loop.py <pane>` goes; no test pins its text, so no test retires.
- `tests/test_herdr_loop.py:215` pins that a start with a pane id runs only `git rev-parse`; lf1 keeps it.
- The checkout has CRLF: the QA verifier's prompt says each mutation's `old` is one line.
- Past 40% of the context at a natural boundary: the run stops and goes on in a new session by a handoff in the RECEIPT folder.

## 8. This session's cost, with its basis

About 200K to 350K agent tokens: below sb2's row (382K over 15 tests) in `docs/session-metrics.md`, as lf1 holds two checks and one changed function.

## 9. Not in this session

- lf2 to lf4, the release 0.25.0, its tag and every merge (the user's).
- PR #226 (planned-wrap, Next 41 and 42).

## 10. Words

- **launcher**: `herdr/herdr_loop.py`, run in its own herdr pane; it watches Claude's pane and types the next session's commands.
- **pane id**: herdr's name for one pane, such as `w9:pW`; `HERDR_PANE_ID` is the variable herdr sets to the pane a program runs in.
- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
- **tripwire**: the user's word on a test list, which the build needs before any code.
