# Session 186 plan: build sb1-sidebar-tokens

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** session-loop-sidebar: each loop's position, strike count, waiting state and stop reason show in herdr's sidebar.
**Unit:** `sb1-sidebar-tokens`, the first of three: the launcher reports `$sdlc_position` and `$sdlc_strikes`, and removes the loop's tokens at loop off.

## 1. The deliverable

One commit with the trailer `Contract: session-loop-sidebar`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR.

## 2. Where this sits

Backlog Next 37, its first of three units. G1 passed in session 185 (PR #195, stacked on PR #187, stacked on main). sb2, sb3 and the release of kit 0.24.0 follow.

## 3. The steps

1. Check the contract (ready-green), the execution row (Sonnet, high) and the stop record (none). Done before the first stop.
2. Ask for the word to run the workflows.
3. Run `/sdlc execute session-loop-sidebar sb1-sidebar-tokens`: QA's test list, its approval, the red proof, the Developer's code, the receipts, the commit, Two-Key. QA gets Next actions 28's sb1 part as its pins: the failed report (one line once per run of failures, 5 seconds counts as exit 124, retried at the next poll), and the property that a token is reported only when its value changes or its last report failed.
   Split at the test list: session 186 ran E1 to E4 (QA 2 rounds, 21 tests, 86 red); session 187 ran E5 (PASS) and the Developer's round 1 (84 of 86 cases green, not committed). It stopped at E6 on a question: two cases compare two folders' paths, and the one-line amendment waits for the user (issue #199). The next session goes on by `RECEIPT_session-loop-sidebar-sb1_2026-11-30/handoff.md`, with its own word to run the workflows.
4. Read the draft PR's CI, record the session's metrics row, take `plan.md` out in the last commit.

## 4. Where Claude stops for the user

Step 2 (given in session 186), and the test list, while the tripwire stands (approved in session 186 with readings A to D). Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 3 and 4: the signed documents are the gate, and no approval stands before the PR review (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

The word to run the workflows.

## 7. What could go wrong, already ruled

- No reply in 55 minutes: the loop's self-wrap. Nothing of the unit has run, so the next session starts at step 2.
- An older launcher test made false by the unit: the contract's scope names one new test file, so it needs a re-intake.
- Past 40% of the context at a natural boundary: the run stops at the test list and goes on in a new session.

## 8. This session's cost, with its basis

About 300K to 360K agent tokens, from `l3-loop-stops` (315K) and l4's stop-entry fix (357K) in `docs/session-metrics.md`.

## 9. Not in this session

- sb2, sb3, the release, and the bad-`due` ruling (sb3's, Next actions 28).

## 10. Words

- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
- **token**: a named value the launcher reports to herdr, which shows it as a row in the sidebar.
