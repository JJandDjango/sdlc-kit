# Session 291 plan: G3's first unit, gi1-declaration, from green

**Deliverable:** `gi1-declaration` is built, graded PASS by both verifiers and merged; on `session-290-g3-gi1`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the first of seven units, at `green`. Its tests are approved, red and committed.

## 1. The deliverable
A repository declares its commands for G3.1, G3.2 and G3.3, and `python -m taskcontract g3-check` shows which of the three the code passes. Checks SC1.1, SC1.2 and SC1.3, in `tests/test_g3_check.py`.

## 2. Where this sits
Session 290 ruled 23 readings (issue #382), had the test list approved in round 3, and committed it with its red record. That commit is the receipt that G3 owed G2 (SC1.1 of G2). `gi2-format` comes next, and it needs `gi1` done and merged.

## 3. Steps
1. Follow the repository's own flow, `skills/sdlc/flows/execute.md`, with `workflows/` started by `scriptPath`: the installed kit 0.27.0 knows no red record. `task.py restart --unit g3-implementation/gi1-declaration` reads `wrapped`, so load `flows/restart.md`. It prints the whole draft, about 8K tokens.
2. Copy the helpers of section 6 into the new scratch folder, then run `make_dev.py` and `bake.py developer dev.js dev-args.json`, and start `dev.js`. The Developer writes `taskcontract/g3.py`, `taskcontract/data/g3-profiles.yaml` and the command in `taskcontract/__main__.py`.
3. Run the suite in four parts at once (`suite5.py 1`, about 6 minutes, in the background).
4. Commit the code, then run both verifiers at once: `make_verify.py "SHA" receipts-joined-1.json`, then `bake.py dev-verifier grade.js grade-args.json` and `bake.py qa-verifier mutate.js mutate-args.json`.
5. After both PASS: `progress done`, the unit's row in `docs/session-metrics.md`, a commit that removes this plan, the PR, its merge on green checks, backlog Next 51 to `gi2-format`, and the wrap.

## 4. Where Claude stops for the user
Nowhere before the PR, by the delegation (issue #372). Two cases stop it: a third failed round, or a change to ratified text with no clear winner. The channel `write-tests` has failed twice, so one more fail there is the user's; `green` has not failed yet.

## 5. Where Claude goes on alone
The rulings (on issue #382), the build, the commits, the PR and its merge on green checks.

## 6. What could go wrong
- The helpers stand in `C:/Users/hyden/AppData/Local/Temp/claude/s/031804886978/scratchpad`: `bake.py`, `make_dev.py`, `make_verify.py`, `next_task.py`, `defects.py`, `suite5.py`, `merge_receipts4.py`, `prove_parallel.py`, `times.json`, `draft.json`, `rulings.md`, `comment1.md`, `comment2.md`. If the folder is gone, the draft is in `.git/sdlc-run/` and the rulings are on the issue.
- The tests have not run against any code yet. A test that is wrong goes back to QA with its reason, never to the Developer.
- `!!bool maybe` ends G1's own reader with a `KeyError`: the guard belongs in `g3.py`, not in `g1.py` (ruling 16).

## 7. Cost
Session 290: 620K agent tokens for three rounds of QA and its verifier. About 634K a unit is the mean (`docs/session-metrics.md`), so this unit ends above it.

## 8. Not in this session
`gi2-format` and later units, a JSON schema for `.sdlc/config.yaml`, this repository's own `g3` block, and the slow tree (Next actions 51).

## 9. Words
- **G3 declaration:** the `g3` block of `.sdlc/config.yaml`.
- **Verify command:** the command whose exit code says whether a condition passes.
- **Pin:** the files that hold a tool's rules, with its version.
- **Red record:** the committed proof that a unit's tests failed before its code existed.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). `gi7-tree-release` trims it.
- SC3.1 of G2 is half met: the design review was one list, not one item at a time.
- Before `gi2` starts: who changes the test files, since the wall closes `tests/` to the Developer (Next actions 50).
