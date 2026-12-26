# Sessions 276 to 278 plan: g2-design-architecture's gd5-tree-refusal

**Deliverable:** unit `gd5-tree-refusal`, built and graded, with its PR; on `session-276-gd5-tree-refusal`. It stands at `approve-commit` after a planned wrap: the code is committed at `59ccde6`, and the whole suite has not run on it.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the fifth of six units.

## 1. The deliverable
`tests/test_g2_tree.py`, approved. It pins two things. No task of a feature starts while one of G2.1 to G2.4 is not done (SC5.2). The tree shows the five conditions of an active G2, and prints an exempt feature as today (SC5.3).

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3), the contract `specs/g2-design-architecture/contract.yaml`. This branch is cut from `session-274-gd4-declarations` (PR #363, on top of PR #361; both green, both wait for the user's merge).

## 3. Steps
1. The contract's scope gains `tests/test_tree_conditions.py` and `taskcontract/tree_view.py`. Done (`815699a`).
2. `write-tests`: QA drafts `tests/test_g2_tree.py`. Done: 42 tests, 104 cases, two rounds.
3. `approve-tests`: the QA verifier. Done: FAIL on two tests that contradict each other and on one unpinned case, then PASS. Session 276 wraps here.
4. `prove-red`: PASS, 104 of 104 fail on an assertion. The draft is placed and rulings 16 and 17 are applied.
5. `green`, `approve-commit` and `commit`: three rounds, `ff56c97`, `40f4cb9`, `6f6f7be`; the suite is green each time (5,011 tests).
6. `two-key`, the Dev verifier: FAIL three times. Rounds 1 and 2: false docstring sentences alone. Round 3: a feature with the id `gates` that neither gate refused, and one more docstring sentence. Session 277 stops here, issue #365.
7. The user ruled yes on issue #365 (session 278): three fresh rounds, both gates fixed here. QA added 5 tests (7 cases, 111 in all); `approve-tests` failed once on a wrong fix that no test caught, then PASS; `prove-red` PASS: 111 of 111 fail at the base `815699a`, and at `c9afcca` the two `gates` tests alone. The Developer's `green` is done: `59ccde6`.
   - **Next: `approve-commit`.** Run the whole suite with `suite5.py 1` (about 5 minutes). The user stopped it in session 278 before any part ended, so no result stands.
   - `commit`: the code is committed, so this task adds nothing: keep `59ccde6`.
   - `two-key`: the Dev verifier on `ff56c97, 40f4cb9, 6f6f7be, 59ccde6`, then the QA verifier with its mutations, which have never run. Round 1 of 3.
8. The push and the PR, on top of PR #363 while that is open.
9. Wrap: backlog Next 51 moves to `gd6-venue-release`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
The merges of PRs #361 and #363 and of this unit's PR: the tripwire of `docs/session-metrics.md` fired on `gd1`'s escaped defect. Else only on a real concern. The user delegated the rest on 2026-12-25, until all gate items are resolved.

## 5. Where Claude goes on alone
Each task of the run, the rulings on open readings, the commits, the push, the PR and the wrap.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. `g2.read_red` builds the tree today, so a tree that calls it as it stands never ends: the interface note says so. The Developer cannot run the whole suite in one call: Claude runs it and sends back the failing assertions.

## 7. Cost
About 634K agent tokens by the design's estimate; `gd1` to `gd4` took more than twice that. So far, for the metrics row: QA 447K (316, 131), QA verifier 375K (approve-tests 200, 150, prove-red 25), Developer 490K (218, 60, 213), Dev verifier 688K (206, 249, 233). Session 278 adds QA 234K (88, 65, 81), QA verifier 256K (approve-tests 112, 119, prove-red 25) and Developer 200K (160, 40).

## 8. Not in this session
`gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Exempt list:** the features in `.sdlc/config.yaml` that a gate does not hold, since they started before it.
- **The tree:** `python -m taskcontract tree`, which prints each feature, its gates and their conditions.
- **Condition:** one numbered requirement of a gate, such as G2.3, the design review.

## 10. What stands open
Nothing is known to be wrong. `59ccde6` is not graded: the suite and both verifiers have still to run on it. The 27 rulings are on issue #364.

The helper scripts stand in `C:/Users/hyden/AppData/Local/Temp/claude/s/326248950666/scratchpad`:
- `suite5.py ROUND` runs the suite in four parts at once and joins the receipts in `receipts-joined-ROUND.json`; `keep_file.py receipts FILE` keeps them.
- `make_verify.py "SHA, SHA" RECEIPTS` bakes `grade.js` (Dev verifier) and `mutate.js` (QA verifier); start each by its path.
- `make_dev2.py OUT REASONS` bakes the Developer's brief, `probe_gates.py` compares a feature named `gates` with a plain one, and `commit-message.txt` holds the last message.
- The PR's drafted body is `pr-body.md` in `C:/Users/hyden/AppData/Local/Temp/claude/s/186664132644/scratchpad`; it says 20 rulings, now 27.
