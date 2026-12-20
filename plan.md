# Session 250 plan: planned-wrap's pw2

**Deliverable:** unit `pw2-restart-flow` built and Two-Key PASS by `/sdlc execute planned-wrap pw2-restart-flow`, with a draft PR; on `session-250-planned-wrap-pw2`, stacked on PR #314's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a unit's run survives the end of a session.
- **Feature:** planned-wrap: a run left by the loop's own wrap restarts in the next session with no question.
- **Step:** Next 42, the second of three units; pw1 is built (PR #314).

## 1. The deliverable
`restart.md` R1 takes a `wrapped` run with no question: progress lines, then the restarted line, then R4 to R6; `execute.md` E2 loads `restart.md` on `wrapped` too. Green on its tests (SC1.2, SC2.1, SC2.2), graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
pw1 (`a438717`) made `task.py` write the mark and read a marked run as `wrapped`; no flow acts on that state yet. The design is `docs/features/planned-wrap.design.md`, the contract `specs/planned-wrap/contract.yaml`.

## 3. Steps
1. Done before the plan: resume; the loop is on and its launcher is live; the contract validates ready-green; the unit has no earlier run.
2. E1 to E2: the node and the test command show; `task.py restart` reads the unit's state.
3. E3 to E5: QA drafts the test list, the QA verifier approves it and proves it red.
4. E6 to E7: the Developer makes the tests green; receipts run the suite.
5. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
6. Wrap: backlog Next 42 moves to pw3, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only where a member returns a question or an error, or a round fails three times: one L3 stop.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
Needed: none. The draft PR is retargeted to PR #314's branch after `gh pr create`, so it shows pw2 alone.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on the notification. No other suite runs beside it. The members' limits on long test runs are backlog Next actions 42.

## 8. Cost
One session; four agent roles in workflows (QA, QA verifier, Developer, Dev verifier), about 634K agent tokens by the design's basis (`run-restart/rs4-abandoned`, `docs/session-metrics.md:68`).

## 9. Not in this session
pw3 and its release, the merge of the stack.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Wrapped run:** a run the loop's own wrap left, read from the mark `wrapped.json`.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
