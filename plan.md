# Session 292 plan: G3's second unit, gi2-format

**Deliverable:** `gi2-format` is built, graded PASS by both verifiers and merged; on `session-292-g3-gi2`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the second of seven units, after `gi1-declaration` (PR #383).

## 1. The deliverable
Each Python file of this repository has the formatter's layout and passes the analyzer, and `git blame` skips the commit that changed the layout. Check SC5.2, in `tests/test_g3_format.py`.

## 2. Where this sits
`gi1` is merged and no other branch is in flight, which this unit needs: it changes 136 of 139 Python files. `gi3-green-holds` comes next.

## 3. Steps
1. Record the rulings on one issue, the open one first: who changes the test files.
2. QA's seat fixes the analyzer's 60 errors in `tests/`; commit.
3. Run `/sdlc execute g3-implementation gi2-format`: the test list, its red record, then the Developer's pin and 30 fixes; commit.
4. Run the formatter over the tree and commit the layout alone.
5. Add `.git-blame-ignore-revs` with that commit's sha; commit.
6. After both verifiers PASS: open the PR, merge it on green checks by a merge commit, move backlog Next 51 to `gi3-green-holds`, and wrap.

## 4. Where Claude stops for the user
Nowhere before the PR, by the delegation (issue #372). Two cases stop it: a third failed round, or a change to ratified text with no clear winner.

## 5. Where Claude goes on alone
The rulings, the test list, the build, the commits, the PR and its merge on green checks.

## 6. What could go wrong
- A fix in a test weakens it: the Dev verifier reads that commit's whole diff.
- The layout changes behavior: each file's syntax tree is compared before and after, and the suite runs on the result.
- A test pins the text of a source file, which the layout moves: a trial in a throwaway clone finds it first.
- An `include` that matches nothing passes: a test compares the files that the pin reads with the files on disk.

## 7. Cost
About 634K agent tokens a unit (`docs/session-metrics.md`). Slow commands run as parts at the same time.

## 8. Not in this session
The clean record (`gi3`), the team's use of the commands (`gi4`), mypy and this repository's own `g3` block (`gi6`).

## 9. Words
- **Pin:** the files that hold a tool's rules, with its version; here `ruff.toml`.
- **Layout commit:** the commit that the formatter alone wrote.
- **Ignore file:** `.git-blame-ignore-revs`, the commits that `git blame` skips.
- **Red record:** the committed proof that a unit's tests failed before its code existed.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). `gi7-tree-release` trims it.
- SC3.1 of G2 is half met: the design review was one list, not one item at a time.

## 11. Where session 292 stopped
Steps 1 to 5 are done, in six commits, `5aceb71` to `9207d64`. The user turned the loop off and asked for the wrap while the Dev verifier graded. Left of step 6:
1. Read the verdict: the last line of `~/.claude/projects/E--sdlc-development-kit/09af2ee8-6aaa-49af-984e-616d587a3752/subagents/workflows/wf_c614ad90-518/journal.jsonl`. With no result there, run it again: `~/AppData/Local/Temp/claude/s/277797971994/scratchpad/grade.js` by `scriptPath`.
2. On PASS: close the `two-key` task, `progress done`, the PR (its body stands in the same scratch folder, `pr-body.md`, with two `@@` marks to fill), and the merge by a merge commit.
3. The metrics row (`metrics-row.txt` there, four `@@` marks), backlog Next 51 to `gi3-green-holds`, and this plan off the branch.
