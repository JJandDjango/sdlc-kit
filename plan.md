# Session 273 plan: g2-design-architecture's gd3-design-review

**Deliverable:** unit `gd3-design-review` built by the execution team, both verifiers PASS, with a PR that waits for the user's review; on `session-273-gd3-design-review`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the third of six units.

## 1. The deliverable
`python -m taskcontract g2-record review` records a person's answer to each of the 7 items of G2.3, with the name, the seat and the two documents' revisions. `g2-check` reads only the last design review of the current revisions.

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3), the contract `specs/g2-design-architecture/contract.yaml`. `gd1-red-record` merged in PR #356, `gd2-green-holds` in PR #359.

## 3. Steps
1. `write-tests`: QA drafts `tests/test_g2_review.py`.
2. `approve-tests` and `prove-red`: the QA verifier.
3. `green`: the Developer, from QA's interface note alone.
4. `approve-commit`: the full suite, run by `receipts.py`.
5. `commit`, then `two-key`: the Dev verifier and the QA verifier.
6. The push and the PR.
7. Wrap: backlog Next 51 moves to `gd4-declarations`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
The merge of this unit's PR: the tripwire of `docs/session-metrics.md` fired on `gd1`'s escaped defect. Else only on a real concern: a change to ratified text with no clear winner, a failed check with no honest fix, or a recommendation Claude is unsure of. The user delegated the rest on 2026-12-25, until all gate items are resolved.

## 5. Where Claude goes on alone
Each task of the run, the commits, the push, the PR and the wrap.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. The suite can run past the 600 s foreground cap, so it runs in the background or in two halves. The Developer cannot run the whole suite in one call: Claude runs it and sends back the failing assertions.

## 7. Cost
About 634K agent tokens, by the design's estimate from `run-restart/rs4-abandoned`.

## 8. Not in this session
`gd4-declarations` to `gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Design review:** a person's recorded answers to the 7 items of G2.3.
- **Seat:** the role a person signs in, such as engineer.
- **Revision:** the `r{n}` row of a document's table that a review was made at.

## 10. Deferred
Nothing yet.
