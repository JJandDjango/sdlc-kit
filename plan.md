# Session 290 plan: G3's first unit, gi1-declaration

**Deliverable:** `gi1-declaration` is built, graded PASS by both verifiers and merged; on `session-290-g3-gi1`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the first of seven units, after both reviews (PR #381).

## 1. The deliverable
A repository declares its commands for G3.1, G3.2 and G3.3, and `python -m taskcontract g3-check` shows which of the three the code passes. Checks SC1.1, SC1.2 and SC1.3, in `tests/test_g3_check.py`.

## 2. Where this sits
G1 and G2 are green for `g3-implementation` (session 289). `gi2-format` comes next, and it needs `gi1` done and merged, since a new layout changes the hash in an open red record.

## 3. Steps
1. Check that PR #381 is merged and that this branch holds it (`7465f66`).
2. Read by section: `gi1`'s row and the Interfaces of `docs/features/g3-implementation.design.md`, SC1 and messages 1 to 5 of `docs/features/g3-implementation.md`, and backlog Next actions 50.
3. Run `/sdlc execute g3-implementation gi1-declaration`. Put the four cases of section 6 into QA's `notes`.
4. Commit the red record with its test file: it is the receipt that G3 owes G2 (SC1.1 of G2).
5. After both verifiers PASS: open the PR, merge it on green checks, move backlog Next 51 to `gi2-format`, and wrap.

## 4. Where Claude stops for the user
Nowhere before the PR, by the delegation (issue #372). Two cases stop it: a third failed round, or a change to ratified text with no clear winner.

## 5. Where Claude goes on alone
The test list, the rulings (on one issue for this unit), the build, the commits, the PR and its merge on green checks.

## 6. What could go wrong
Four cases that the reviews found and no check names; `gi1`'s test list pins each:
- A command that cannot start gives message 1 with the system's reason.
- `python -m` with no such module gives message 2 with `unknown`, so the version is read from stdout alone.
- A file name and an argument that hold shell text run as plain text (the abuse case `shell-text`).
- Any YAML value under `g3` gives a message, never a traceback.

## 7. Cost
About 634K agent tokens a unit (`docs/session-metrics.md`). The readings alone have passed 200K in the main session: split at the test list when they do.

## 8. Not in this session
`gi2-format` and later units, a JSON schema for `.sdlc/config.yaml`, and this repository's own `g3` block, which `gi6` and `gi7` bring.

## 9. Words
- **G3 declaration:** the `g3` block of `.sdlc/config.yaml`.
- **Verify command:** the command whose exit code says whether a condition passes.
- **Pin:** the files that hold a tool's rules, with its version.
- **Red record:** the committed proof that a unit's tests failed before its code existed.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). `gi7-tree-release` trims it.
- SC3.1 of G2 is half met: the design review was one list, not one item at a time.
- Before `gi2` starts: who changes the test files, since the wall closes `tests/` to the Developer (Next actions 50).
