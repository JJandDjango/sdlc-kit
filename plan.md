# Session 251 plan: planned-wrap's pw3

**Deliverable:** unit `pw3-loop-wrap` built and Two-Key PASS by `/sdlc execute planned-wrap pw3-loop-wrap`, with a draft PR; on `session-251-planned-wrap-pw3`, stacked on PR #315's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a unit's run survives the end of a session.
- **Feature:** planned-wrap: a run left by the loop's own wrap restarts in the next session with no question.
- **Step:** Next 42, the last of three units; pw1 (PR #314) and pw2 (PR #315) are built.

## 1. The deliverable
The loop's wrap (L5) runs `task.py wrap` for a team run at a task, before the sentinel; a wrap with no team run writes no mark. run-restart's amendment lines point here. Kit 0.27.0 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py`. Green on its tests (SC1.1, SC1.3), graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
pw1 (`a438717`) made `task.py wrap` write the mark; pw2 (`39ab190`) made the restart take a wrapped run with no question. Nothing writes a mark yet: pw3 does. The design is `docs/features/planned-wrap.design.md`, the contract `specs/planned-wrap/contract.yaml`.

## 3. Steps
1. Done before the plan: resume; the loop is on and its launcher is live.
2. E1 to E2: the node and the test command show; `task.py restart` reads the unit's state.
3. E3 to E5: QA drafts the test list (appended to `tests/test_planned_wrap.py`, drafted alone, with pw1's two advisories, Next actions 41), the QA verifier approves it and proves it red.
4. E6 to E7: the Developer makes the tests green; receipts run the suite.
5. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
6. Wrap: backlog Next 42 moves to the stack's merge and the 0.27.0 tag, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only where a member returns a question or an error, or a round fails three times: one L3 stop.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
Claude's reading, no stop: the signed design names kit 0.26.0, which resume-session shipped; self-pin took 0.26.1, so pw3 takes the next minor, 0.27.0, as the design set planned-wrap one minor above self-pin. The draft PR is retargeted to PR #315's branch after `gh pr create`, so it shows pw3 alone.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on the notification. QA's tests join pw1's file, drafted alone; the draft moves out of scratch before the QA verifier's two-key. The Developer runs no suite; the QA verifier's two-key runs with `PYTEST_ADDOPTS="-n auto"` from a session copy of `qa-verifier.js` (Next actions 42).

## 8. Cost
One session; four agent roles in workflows (QA, QA verifier, Developer, Dev verifier), about 634K agent tokens by the design's basis (`run-restart/rs4-abandoned`, `docs/session-metrics.md:68`).

## 9. Not in this session
The merge of the stack (#276, #314, #315 and this PR), the 0.27.0 tag and its self-pin PR.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Mark:** `wrapped.json`, which `task.py wrap` writes beside a run's `run.json`.
- **Wrapped run:** a run the loop's own wrap left, read from the mark.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
