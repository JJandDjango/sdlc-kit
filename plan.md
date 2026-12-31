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
No reply came on issue #391 (is the machine free for the full suite and the mutation run?), so the session wrapped. The tests for rulings 33 and 34 are committed with their red record (`c6e6046`). The Developer built both and mended the docstrings; that code is committed too, and it passes the 211 cases of `c6e6046` and the 183 of the files beside it. **Not run on it: the full suite and both grades.** Two new behaviors then came up, so the run went back to `write-tests` with no failed round (still round 3 of 3): rulings 35 to 38 on issue #386. Rulings 37 and 38 need code: a unit that removes a nested folder cannot finish `green` today.
To go on, with `/sdlc execute g3-implementation gi3-green-holds`:
1. The scripts are in `~/AppData/Local/Temp/claude/s/786486588178/scratchpad`. Copy them to the new scratch folder with `bring.py` (change its two folder names, and let it copy `qa-args-10.json`). QA's draft (95 tests, 221 cases) is there under `draft/`, and in the run folder.
2. QA: `bake.py qa qa-baked-10.js qa-args-10.json`, then run that file. It adds one case, for ruling 38 (a file in the place of a removed folder). `after_qa.py OUTPUT 3 reasons-round3d.json` takes the result and starts the approval.
3. After `prove-red`, `place.py` commits the tests; its message is ready.
4. The Developer: rulings 37 and 38 alone, on top of the committed code. Write its reasons and mend the section WHAT STANDS of `make_dev.py`. Then `own_tests.py`, `suite5.py 1` and `to_grades.py 1` (write `commit-code.txt` anew first).
5. The graders run side by side. `make_verify.py` names rulings 33 and 34 for new mutations: add 36 to 38.
6. Ask about the machine again before the full suite (16 workers, 6 minutes) and the mutation run (14 workers, 45 minutes).
7. At the close: the metrics row (agent tokens of session 296: QA 621K, QA verifier 750K, Developer 229K, Dev verifier 180K; of session 297: QA 599K, QA verifier 218K, Developer 105K), the PR text (`pr-body.md`), and one parked line for the backlog: a file name that holds U+0085 does not survive the record's YAML.
