# Session 232 plan: self-pin's sp2-open-pr, built to its Two-Key grade

**Deliverable:** unit `sp2-open-pr` of `self-pin` built, graded PASS by both verifiers, in a draft PR; on `session-232-self-pin-sp2`, stacked on PR #268.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the kit's own release: the step after a release tag.
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** `sp2-open-pr`, the second of three: the script moves the pins on a new branch, opens the PR and turns on auto-merge for it alone.

## 1. The deliverable
`.github/scripts/self_pin.py` moves each pin older than the pushed tag on the branch `self-pin/{tag}` (SC1.1, SC1.2), opens the self-pin PR with its title and body (SC1.3), turns on auto-merge for that PR alone (SC2.3), and closes a self-pin PR of an older tag. `tests/test_self_pin.py` checks each through a fake `run`.

## 2. Where this sits
`sp1-read-pins` has its Two-Key PASS (`b424bee`, `e4b09f8`, PR #268). G1 passed in session 230 on requirements r12 and design r16.

## 3. Steps
1. E1 and E2 of `/sdlc execute self-pin sp2-open-pr`: ready check, node, run state.
2. QA drafts the tests; the QA verifier approves the list and proves it red.
3. The Developer makes the tests green.
4. Receipts run the full suite; the commit carries `Contract: self-pin`.
5. The Dev verifier and the QA verifier grade the commit (Two-Key).
6. Draft PR, based on #268's branch.
7. Wrap: backlog Next 41 moved on, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
A member's question the design does not settle, a third FAIL on one channel, or an open case; the PR's merge.

## 5. Where Claude goes on alone
Every task of the execute flow, the commits, the push and the draft PR.

## 6. Rulings
G1.3 signed (stop #267). The sessions of a loop may run the execute workflows (the user, 2026-12-01).

## 7. What could go wrong, already ruled
A FAIL goes back to its own channel, up to three rounds. `prove.py` places the scratch draft over the committed test file, so an amended test file is copied to the scratch draft before the two-key. The test file already holds sp1's tests: QA's draft keeps them.

## 8. Cost
About 380K to 540K agent tokens (the design's Risks and cost, from `docs/session-metrics.md`).

## 9. Not in this session
`sp3-watch-checks` with the workflow file, the watch and SC3.2's issue; the GitHub App; the release of 0.25.1. Issue #258 (a launcher stop of 2026-12-16).

## 10. Words
- **Pin:** a line that installs the kit from its git URL at a tag.
- **Two-Key:** a commit is done only when two verifiers, each on its own evidence, grade it PASS.
- **Receipts:** the test commands `receipts.py` runs, with their exit codes kept as files.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
