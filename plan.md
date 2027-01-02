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

## 11. Where sessions 294 and 295 stopped
Session 294 built the unit (`9ab2900` to `e11745c`) and both grades failed. In session 295 the user gave `write-tests` three fresh rounds and accepted rulings 27 to 30 (issue #388).

## 12. Where session 296 stopped
Both grades of `8999ef8` failed on small things (issue #386): git's own path limit, two false docstrings and 3 of 202 mutations. Rulings 33 and 34 answer them.

## 13. Where session 297 stopped
The tests and the fixes for rulings 33 and 34 were committed (`c6e6046`, `5157d86`). Two new behaviors came up (rulings 35 to 38, issue #386), so the run went back to `write-tests`, still round 3 of 3.

## 14. Where session 298 stopped
Rulings 37 and 38 are built and tested (`a2c93c3`, `1a0d841`). The user freed the machine, and the full suite is green (5407). The Dev verifier gave PASS at `1a0d841`. The QA verifier gave **FAIL**: 231 of 233 mutations caught, so two tests are missing while the code is right (issue #386, last comment). That was the third failed round of `write-tests`: the run waits for the user's word on fresh rounds.
To go on, with `/sdlc execute g3-implementation gi3-green-holds` and that word:
1. The scripts are in `~/AppData/Local/Temp/claude/s/928513449429/scratchpad`. In a new session, copy them with `bring.py` (change its two folder names).
2. QA: `bake.py qa qa-baked-11.js qa-args-11.json`, then run that file: two new cases. `after_qa.py OUTPUT 1 reasons-round4.json` starts the approval; `place.py` commits the tests after `prove-red` (write its message anew).
3. No code changes, so the Developer has nothing to build. Then `own_tests.py`, `suite5.py 2` and `to_grades.py 2` (change the commit it grades to the tests' own).
4. Both graders. `mutations.json` holds the 233 entries.
5. `finish.py CAUGHT TOTAL QA_TOKENS` closes the unit: the run, the metrics row, the backlog and the PR text. Add this round to its words and numbers first (agent tokens of session 298 so far: QA 133K, QA verifier 391K, Developer 94K, Dev verifier 186K). Then merge PR #387 on green checks.
