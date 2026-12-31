# Session 294 plan: G3's third unit, gi3-green-holds

**Deliverable:** `gi3-green-holds` is built, graded PASS by both verifiers and merged; on `session-294-g3-gi3`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the third of seven units, after `gi2-format` (PR #385).

## 1. The deliverable
The `green` task of a unit is done only with a current clean record. A later change to a done unit's code does not open it again. Checks SC2.1, SC2.2 and SC2.3, in `tests/test_g3_green.py`.

## 2. Where this sits
`gi1` runs the three conditions and `gi2` gave this repository its layout. This unit makes their result count. `gi4-team` then tells the Developer and QA to use it.

## 3. Steps
1. Record the rulings on one issue, the open one first: what a failed `git` call says.
2. Run `/sdlc execute g3-implementation gi3-green-holds`: the test list, its approval, its red record; commit.
3. The Developer builds `g3-check --unit [--record]` and the refusal in `progress`; the suite; commit.
4. Both verifiers grade the commit.
5. Open the PR, merge it on green checks, move backlog Next 51 to `gi4-team`, and wrap.

## 4. Where Claude stops for the user
Nowhere before the PR, by the delegation (issue #372). Two cases stop it: a third failed round, or a change to ratified text with no clear winner.

## 5. Where Claude goes on alone
The rulings, the test list, the build, the commits, the PR and its merge on green checks.

## 6. What could go wrong
- A way for `green` to end with no clean run: QA lists each one in round 1 and pins it.
- Today's refusals move or change their words: the tests hold each one ahead of messages 6 and 7.
- Two uncommitted-file rules drift apart: `g3-check` and `progress` read the change through one function.
- The new Python file lacks the formatter's layout: QA and the Developer run both ruff commands before they return.

## 7. Cost
About 634K agent tokens a unit (`docs/session-metrics.md`). Slow commands run as parts at the same time.

## 8. Not in this session
The team's use of the commands (`gi4`), suppressions and pins (`gi5`), this repository's own `g3` block (`gi6`), the tree and the usage page (`gi7`).

## 9. Words
- **Clean run:** a `g3-check` run in which all three conditions read done.
- **Clean record:** the committed proof of a unit's clean run, with the hash of each file the unit changed.
- **Base:** the commit that a unit started from.
- **Red record:** the committed proof that a unit's tests failed before its code existed.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). `gi7-tree-release` trims it.
- SC3.1 of G2 is half met: the design review was one list, not one item at a time.

## 11. Where session 294 stopped
Steps 1 to 3 are done, in three commits, `9ab2900` to `e11745c`; the suite and CI are green, and PR #387 is a draft. Step 4 failed: the Dev verifier found one hole and four false sentences, and the QA verifier caught 139 of 154 broken lines. That was the third failed round of `write-tests`, so the run waits for the user. Both grades and the proposed rulings 27 to 30 are the last comment on issue #386. With fresh rounds allowed:
1. `/sdlc execute g3-implementation gi3-green-holds` restarts at `write-tests`, with fresh rounds.
2. QA adds a test for each of the 15 lines and for rulings 27 to 29. The list is proven red at `9ab2900`, and at `e11745c` the tests of rulings 27 and 28 alone fail.
3. The Developer fixes the hole and the four sentences; then the suite and both verifiers.
4. The scratch folder of session 294 holds the scripts, the drafts and the mutations: `~/AppData/Local/Temp/claude/s/644581906671/scratchpad`. The mutations took 111 minutes there, since the whole test file ran for each line: give each group a `-k` for its own tests.

## 12. Where session 295 stopped
The user said yes to three fresh rounds and to rulings 27 to 30. QA's round 1 began and was stopped, since the user needed the machine: the draft is unchanged, and no round failed. The loop is off. Section 11's steps 2 and 3 stand. To go on:
1. `/sdlc execute g3-implementation gi3-green-holds` restarts at `write-tests`.
2. The scratch folder `~/AppData/Local/Temp/claude/s/922928344541/scratchpad` holds the scripts, ready for this round: `round4.py` bakes QA's brief, `take_qa.py` takes its result, `make_dev.py reasons-dev.json` and `make_verify.py` write the next briefs. If a new session has its own scratch folder, copy them there and change the folder's name in them.
3. `prove_fast.py` runs the mutations: each with its own tests first, then each miss on the whole file. It gave session 294's result on three of them. It uses up to 14 workers; `--jobs 3` uses 6.
4. The full suite uses 16 workers. Ask the user first whether the machine is free.
