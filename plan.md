# Session 249 plan: planned-wrap's pw1

**Deliverable:** unit `pw1-mark` built and Two-Key PASS by `/sdlc execute planned-wrap pw1-mark`, with a draft PR; on `session-249-planned-wrap-pw1`, stacked on PR #276's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a unit's run survives the end of a session.
- **Feature:** planned-wrap: a run left by the loop's own wrap restarts in the next session with no question.
- **Step:** Next 42, the first of three units; the user put it ahead of Next 41's tag (session 248, issue #310).

## 1. The deliverable
`task.py wrap` writes the mark, `restart` reads a marked run as `wrapped`, and each `restart --go` removes the mark: green on its tests (SC3.1, SC3.2, SC4.1, SC4.2, SC4.3), graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
G1 passed in session 236; main (kit 0.26.1) was merged into PR #276's branch in session 248 (`36faec2`). The design is `docs/features/planned-wrap.design.md`, the contract `specs/planned-wrap/contract.yaml`.

## 3. Steps
1. Done before the plan: resume; the loop is on and its launcher is live; the contract validates ready-green; the unit has no earlier run.
2. E1 to E2: the node and the test command show; `task.py restart` reads the unit's state.
3. E3 to E5: QA drafts the test list, the QA verifier approves it and proves it red.
4. E6 to E7: the Developer makes the tests green; receipts run the suite.
5. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
6. Wrap: backlog Next 42 moves to pw2, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only where a member returns a question or an error, or a round fails three times: one L3 stop.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
Needed: none. Two readings: G1 item 8's two edges with no check id (a mark that does not parse reads as absent; `task.py wrap` with no git repository exits 1) are checked against the test list, since pw1 writes the code of both. The draft PR is retargeted to #276's branch after `gh pr create`, so it shows pw1 alone.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on the notification. No other suite runs beside it.

## 8. Cost
One session; four agent roles in workflows (QA, QA verifier, Developer, Dev verifier), about 634K agent tokens by the design's basis (`run-restart/rs4-abandoned`, `docs/session-metrics.md:68`).

## 9. Not in this session
pw2 and pw3, Next 41's tag, the merge of the stack.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Mark:** `wrapped.json`, the file that says the loop's own wrap left this run.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
