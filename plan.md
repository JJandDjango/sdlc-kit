# Session 276 plan: g2-design-architecture's gd5-tree-refusal, up to its approved test list

**Deliverable:** the readings of unit `gd5-tree-refusal` ruled, and its test list drafted by QA and approved by the QA verifier; on `session-276-gd5-tree-refusal`. The build goes on in the next session.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the fifth of six units.

## 1. The deliverable
`tests/test_g2_tree.py`, approved. It pins two things. No task of a feature starts while one of G2.1 to G2.4 is not done (SC5.2). The tree shows the five conditions of an active G2, and prints an exempt feature as today (SC5.3).

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3), the contract `specs/g2-design-architecture/contract.yaml`. This branch is cut from `session-274-gd4-declarations` (PR #363, on top of PR #361; both green, both wait for the user's merge).

## 3. Steps
1. The contract's scope gains `tests/test_tree_conditions.py` and `taskcontract/tree_view.py`.
2. `write-tests`: QA drafts `tests/test_g2_tree.py`.
3. `approve-tests`: the QA verifier. Session 276 wraps here.
4. `prove-red`: the QA verifier. The Orchestrator then places the draft and makes the amendments to three standing test files that the last ruling names.
5. `green`: the Developer, from QA's interface note alone.
6. `approve-commit`: the full suite in two halves, run by `receipts.py`.
7. `commit`, then `two-key`: the Dev verifier and the QA verifier.
8. The push and the PR, on top of PR #363 while that is open.
9. Wrap: backlog Next 51 moves to `gd6-venue-release`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
The merges of PRs #361 and #363 and of this unit's PR: the tripwire of `docs/session-metrics.md` fired on `gd1`'s escaped defect. Else only on a real concern. The user delegated the rest on 2026-12-25, until all gate items are resolved.

## 5. Where Claude goes on alone
Each task of the run, the rulings on open readings, the commits, the push, the PR and the wrap.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. `g2.read_red` builds the tree today, so a tree that calls it as it stands never ends: the interface note says so. The Developer cannot run the whole suite in one call: Claude runs it and sends back the failing assertions.

## 7. Cost
About 634K agent tokens by the design's estimate; `gd1` to `gd4` took more than twice that.

## 8. Not in this session
The code of `gd5-tree-refusal`, and `gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Exempt list:** the features in `.sdlc/config.yaml` that a gate does not hold, since they started before it.
- **The tree:** `python -m taskcontract tree`, which prints each feature, its gates and their conditions.
- **Condition:** one numbered requirement of a gate, such as G2.3, the design review.

## 10. Deferred
Nothing yet.
