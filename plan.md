# Session 270 plan: g2-design-architecture's gd1-red-record

**Deliverable:** unit `gd1-red-record` built by the execution team, both verifiers PASS, with a draft PR; on `session-263-gates-next`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the first of six units.

## 1. The deliverable
`workflows/tools/prove.py` takes `--list`, `--unit` and `--record`. A red run that holds writes one record to `.sdlc/g2/{contract}.yaml`, through the new `taskcontract/g2.py`. A check with no test and no manual receipt, or a behavior pin that no mutation makes fail, leaves no record.

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3), the contract `specs/g2-design-architecture/contract.yaml`. G1 passed in session 268.

## 3. Steps
1. `write-tests`: QA drafts `tests/test_g2_red_record.py`. It also pins the gaps G1's readings found: message 15 and the two exit-2 lines of `prove.py`.
2. `approve-tests` and `prove-red`: the QA verifier.
3. `green`: the Developer, from QA's interface note alone.
4. `approve-commit`: the full suite, run by `receipts.py`.
5. `commit`, then `two-key`: the Dev verifier and the QA verifier.
6. The push and the draft PR.
7. Wrap: backlog Next 51 moves to `gd2-green-holds`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only on a real concern: a change to ratified text with no clear winner, a failed check with no honest fix, or a recommendation Claude is unsure of. The user delegated the rest on 2026-12-25, until all gate items are resolved: Claude merges green PRs, takes its own recommended answers and signs in the user's name.

## 5. Where Claude goes on alone
Each task of the run, the commits, the push, the draft PR, the merges and the wrap. Issue #354 is ruled: its three recommended answers stand, and QA's 54-test draft of session 269 is the start of `write-tests`. PR #331 (kit 0.27.1) merges once an independent verifier passes `le3-pins`, its one unit with no grade.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. The suite can run past the 600 s foreground cap; it then runs in the background.

## 7. Cost
About 634K agent tokens, by the design's estimate from `run-restart/rs4-abandoned`.

## 8. Not in this session
`gd2-green-holds` to `gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Red run:** the run that shows a unit's tests fail before its code exists.
- **Red record:** the committed proof of a red run that held.
- **Behavior pin:** a test of what the code does today, proven by a mutation.
- **Mutation:** a deliberate break of one line, which the test must report.
