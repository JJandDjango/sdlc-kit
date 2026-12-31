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
The code stands at `8999ef8`: suite green (5380), pushed, 82 tests (195 cases), rulings 27 to 32 closed. Both grades failed again, on small things; both are on issue #386 with rulings 33 and 34. Dev verifier: one hole (a path past 260 characters with `core.longpaths` unset) and two false docstring sentences. QA verifier: 199 of 202 mutations caught. The run stands at `write-tests`, round 3: one more failed list or mutation run stops it for the user. To go on, with `/sdlc execute g3-implementation gi3-green-holds`:
1. The scripts are in `~/AppData/Local/Temp/claude/s/127948068350/scratchpad`. A new session copies them to its own scratch folder with `bring.py` (change its two folder names).
2. QA's round 3: `reasons-round3-qa.json` and ruling 33 and 34. Write its brief as `round3.py` does, from `qa-args-6.json`. Two tests change: the folder that git cannot open is made by denying its listing, no longer by `core.longpaths=false`. `after_qa.py OUTPUT ROUND REASONS` then takes the result and starts the approval.
3. After `prove-red`, `place.py` commits the tests (write its message anew). At `8999ef8` only the long-path cases may fail.
4. The Developer: `reasons-round3-dev.json`, with a brief as in `dev_brief2.py`. Then `own_tests.py` (1 minute), `suite5.py ROUND` (6.5 minutes, 16 workers) and `to_grades.py ROUND`, which commits, pushes and bakes both graders' briefs.
5. The graders run side by side. The mutation run took 43 minutes with up to 14 workers; `mutations.json` holds its 202 entries.
6. The user said yes to the full suite and the mutation run at full speed in session 296 (issue #390). Ask again in a new session before either.
7. At the close: the metrics row (this session's agent tokens: QA 621K, QA verifier 750K, Developer 229K, Dev verifier 180K), the PR text (`pr-body.md`), and one parked line for the backlog: a file name that holds U+0085 does not survive the record's YAML.
