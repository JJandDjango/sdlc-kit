# Sessions 276 and 277 plan: g2-design-architecture's gd5-tree-refusal

**Deliverable:** unit `gd5-tree-refusal`, built and graded, with its PR; on `session-276-gd5-tree-refusal`. It stands stopped at `green` after three failed rounds and waits for the user's ruling on issue #365.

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
6. `two-key`, the Dev verifier: FAIL three times. Rounds 1 and 2: false docstring sentences alone. Round 3: the two defects of section 10. Session 277 stops here, issue #365.
7. After the ruling, `/sdlc execute g2-design-architecture gd5-tree-refusal` asks for the answer and goes on at `green`. First QA adds the tests of section 10, proven red or proven to hold; then the Developer, the suite, the commit, the Dev verifier, and the QA verifier with its mutations.
8. The push and the PR, on top of PR #363 while that is open.
9. Wrap: backlog Next 51 moves to `gd6-venue-release`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
The merges of PRs #361 and #363 and of this unit's PR: the tripwire of `docs/session-metrics.md` fired on `gd1`'s escaped defect. Else only on a real concern. The user delegated the rest on 2026-12-25, until all gate items are resolved.

## 5. Where Claude goes on alone
Each task of the run, the rulings on open readings, the commits, the push, the PR and the wrap.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. `g2.read_red` builds the tree today, so a tree that calls it as it stands never ends: the interface note says so. The Developer cannot run the whole suite in one call: Claude runs it and sends back the failing assertions.

## 7. Cost
About 634K agent tokens by the design's estimate; `gd1` to `gd4` took more than twice that. So far, for the metrics row: QA 447K (316, 131), QA verifier 375K (approve-tests 200, 150, prove-red 25), Developer 490K (218, 60, 213), Dev verifier 688K (206, 249, 233).

## 8. Not in this session
`gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Exempt list:** the features in `.sdlc/config.yaml` that a gate does not hold, since they started before it.
- **The tree:** `python -m taskcontract tree`, which prints each feature, its gates and their conditions.
- **Condition:** one numbered requirement of a gate, such as G2.3, the design review.

## 10. What stands open
Two defects, both confirmed:
- `progress.py`, `_g2_holds`: a feature whose contract id is `gates` is never refused, since `_find` meets the repository's gate item `gates/G2` before the feature's verdict of the same id. `_g1_holds` has the same hole, older than this unit. Recommended: both look under the item of level `contract` whose id is the feature, and G1's line stays word for word.
- `tree.py`, the module docstring: `each threat model once` is false when two boundaries in scope name one threat model of neither. Say: each such line once.

Tests that QA adds in the next round: the id `gates` at G2 and at G1, and three behaviors that hold (probed in session 277) and that no test pins:
- A refusal reads the feature's own G2 conditions, not the repository's `gates/G2` lines: a feature that has passed starts while another one fails.
- When G2's part of a build ends on an exception outside one reader, a start is refused too, at G2.1.
- `unreadable G1 reading` lines stand before the `unreadable G2 reading: {id}/G2/{condition}` lines.

The helper scripts stand in `C:/Users/hyden/AppData/Local/Temp/claude/s/186664132644/scratchpad`: `make_dev.py` and `make_verify.py` bake the briefs, `suite5.py` runs the suite in four parts, `prove_parallel.py` runs the mutations in twelve groups at once, and `probe/` holds the probes.
