# Session 271 plan: g2-design-architecture's gd2-green-holds

**Deliverable:** unit `gd2-green-holds` built by the execution team, both verifiers PASS, with a PR; on `session-271-gd2-green-holds`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the second of six units.

## 1. The deliverable
`taskcontract progress start` and `done` refuse the `green` task of a unit that has no red record, or whose test file changed after it. The team's flow and its two QA scripts write that record and commit it with the unit.

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3), the contract `specs/g2-design-architecture/contract.yaml`. `gd1-red-record` merged in PR #356.

## 3. Steps
1. `write-tests`: QA drafts `tests/test_g2_green.py`.
2. `approve-tests` and `prove-red`: the QA verifier.
3. `green`: the Developer, from QA's interface note alone.
4. `approve-commit`: the full suite, run by `receipts.py`.
5. `commit`, then `two-key`: the Dev verifier and the QA verifier.
6. The push and the PR, merged when its checks are green.
7. Wrap: backlog Next 51 moves to `gd3-design-review`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

**Where it stands (session 271, wrapped on the user's word):** steps 1 to 3 are done, `green` in round 2. Step 4 is next: `approve-commit`, round 2. Half of the suite passed after the last edit and the other half was stopped mid-run, so both halves run again. The session loop is off.

## 4. Where Claude stops for the user
Only on a real concern: a change to ratified text with no clear winner, a failed check with no honest fix, or a recommendation Claude is unsure of. The user delegated the rest on 2026-12-25, until all gate items are resolved.

## 5. Where Claude goes on alone
Each task of the run, the commits, the push, the PR, its merge on green checks, and the wrap. Issue #354 is ruled: the changes to `workflows/qa.js` and `workflows/qa-verifier.js` belong to this unit.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. The suite can run past the 600 s foreground cap; it then runs in the background.

## 7. Cost
About 634K agent tokens, by the design's estimate from `run-restart/rs4-abandoned`.

## 8. Not in this session
`gd3-design-review` to `gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Red run:** the run that shows a unit's tests fail before its code exists.
- **Red record:** the committed proof of a red run that held.
- **Behavior pin:** a test of what the code does today, proven by a mutation.
- **Mutation:** a deliberate break of one line, which the test must report.

## 10. Deferred
Nothing yet.
