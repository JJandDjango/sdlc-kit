# Session 189 plan: build sb2-sidebar-stops

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** session-loop-sidebar: each loop's position, strike count, waiting state and stop reason show in herdr's sidebar.
**Unit:** `sb2-sidebar-stops`, the second of three: the launcher reports each stop in `$sdlc_status`, and removes the loop's tokens at start.

## 1. The deliverable

One commit with the trailer `Contract: session-loop-sidebar`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR stacked on #201.

## 2. Where this sits

Backlog Next 37, its second of three units. sb1 is done (`d011690`, draft PR #201, stacked on #195, on #187, on main). sb3 and the release of kit 0.24.0 follow.

## 3. The steps

1. Check the contract (ready-green), the execution row (Sonnet, high) and the stop record (none). Done.
2. Run `/sdlc execute session-loop-sidebar sb2-sidebar-stops` to its approved test list: QA's draft, then the QA verifier's approval (E3, E4). QA gets these pins: `force=True` on loop off's clear (Next 37), the space's `$sdlc_loop`, the poll after `loop.json` goes, and an old `self-wrap` or `pick` sentinel set aside at start.
   Session 189: QA round 1 (15 tests, 42 cases, all red), the QA verifier's PASS in round 1.
3. Show the list to the user, whose word it needs (the tripwire). Approved with readings A to E (2026-12-01, issue #202). Session 189 ends here, past its 200K context target; the next session goes on at step 4 by `RECEIPT_session-loop-sidebar-sb2_2026-12-01/handoff.md`.
4. E5 to E9: the red proof, the Developer's code, the receipts, the commit, Two-Key.
5. Read the draft PR's CI, record the session's metrics row, take `plan.md` out in the last commit.

## 4. Where Claude stops for the user

Step 3, the test list. Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 2, 4 and 5: the signed documents are the gate (`CONTRIBUTING.md`, Delegation). The workflows run by the standing word in `CLAUDE.local.md` (the user, 2026-12-01). An amendment of sb1's approved list goes on when a trial shows each broken copy still failing.

## 6. Rulings needed

The test list.

## 7. What could go wrong, already ruled

- No reply in 55 minutes: the loop's self-wrap.
- The contract's scope names one test file, and `prove.py` calls a file red only when every test in it fails. So QA drafts sb2's tests in a scratch file that imports sb1's harness, proves them red there, and the session appends them to `tests/test_herdr_loop_sidebar.py` unchanged but for the import lines (design, Units: "in the same file").
- The clear at start sends a space report, which makes one sb1 test false: `test_sc1_1_a_continue_sentinel_reports_...` wants every report to name the pane. It is amended under section 5's rule.
- Past 40% of the context at a natural boundary: the run stops at the test list and goes on in a new session.

## 8. This session's cost, with its basis

About 300K to 400K agent tokens, from sb1's row and `l3-loop-stops` (315K) in `docs/session-metrics.md`.

## 9. Not in this session

- sb3, the release, the `waiting` token, and the bad-`due` ruling (sb3's, Next actions 28).

## 10. Words

- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
- **token**: a named value the launcher reports to herdr, which shows it as a row in the sidebar.
- **space**: herdr's workspace, which groups panes and has a row of its own.
