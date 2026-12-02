# Session 192 plan: build sb3-sidebar-waiting

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** session-loop-sidebar: each loop's position, strike count, waiting state and stop reason show in herdr's sidebar.
**Unit:** `sb3-sidebar-waiting`, the last of three: the launcher reports the minutes before `due` in `$sdlc_status` while `waiting.json` exists, and clears it at the reply. It carries kit 0.24.0.

## 1. The deliverable

One commit with the trailer `Contract: session-loop-sidebar`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR stacked on #203.

## 2. Where this sits

Backlog Next 37, its third of three units. sb1 is done (`d011690`, PR #201), sb2 is done (`8e6329e`, PR #203). This branch starts at sb2's head (`5dffecb`). The tag `v0.24.0` and the merges are the user's.

## 3. The steps

1. Check the contract (ready-green), the execution row and the stop record. Done.
2. Run `/sdlc execute session-loop-sidebar sb3-sidebar-waiting` to its approved test list: QA's draft, then the QA verifier's approval (E3, E4). QA gets these pins (Next actions 28): a `due` in the past shows `waiting 0m left`; a half-written `waiting.json` keeps the last value for one poll; for any `due` and clock, the minutes are the whole minutes left, never below 0; loop off while a stop waits clears the state within 10 seconds.
3. Show the list to the user, with a reading for a whole `waiting.json` whose `due` is bad (stated nowhere; Next actions 28 asks for a ruling here).
4. E5 to E9: the red proof, the Developer's code (with the 0.24.0 bump in the four files the design names), the receipts, the commit, Two-Key.
5. Read the draft PR's CI, record the session's metrics row, take `plan.md` out in the last commit.

## 4. Where Claude stops for the user

Step 3, the test list and the bad-`due` ruling, in one message. Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 2, 4 and 5: the signed documents are the gate (`CONTRIBUTING.md`, Delegation). The workflows run by the standing word in `CLAUDE.local.md` (the user, 2026-12-01). An amendment of an earlier unit's approved test goes on when a trial shows each broken copy still failing.

## 6. Rulings needed

The test list, and the bad `due`.

## 7. What could go wrong, already ruled

- No reply in 55 minutes: the loop's self-wrap.
- `prove.py` calls a file red only when every test in it fails. So QA drafts sb3's tests in a scratch file that imports the harness, proves them red there, and the session appends them to `tests/test_herdr_loop_sidebar.py` as sb2's were.
- The checkout has CRLF: the QA verifier's prompt says each mutation's `old` is one line.
- Past 40% of the context at a natural boundary: the run stops at the test list and goes on in a new session.

## 8. This session's cost, with its basis

About 350K to 550K agent tokens, from sb1's row (543K) and sb2's (382K) in `docs/session-metrics.md`.

## 9. Not in this session

- The tag `v0.24.0`, the self-pin PR, and every merge (the user's).
- launcher-finds-pane's design run (Next 40).

## 10. Words

- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
- **token**: a named value the launcher reports to herdr, which shows it as a row in the sidebar.
- **`waiting.json`**: the file an L3 stop writes in `sdlc-loop/`, holding the question's issue and its `due`, the time the self-wrap timer fires.
- **tripwire**: the user's word on a test list, which the build needs before any code.
