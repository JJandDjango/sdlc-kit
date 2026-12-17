# Session 233 plan: self-pin's sp3-watch-checks, built to its Two-Key grade

**Deliverable:** unit `sp3-watch-checks` of `self-pin` built, graded PASS by both verifiers, in a draft PR; on `session-233-self-pin-sp3`, stacked on PR #269.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the kit's own release: the step after a release tag.
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** `sp3-watch-checks`, the last of three: the workflow file, the watch on `test` and `contracts`, and the issue for a failed run.

## 1. The deliverable
`.github/workflows/self-pin.yml` runs the script as the App on every tag push. `.github/scripts/self_pin.py` watches `test` and `contracts` on the self-pin PR for up to 25 minutes and files a `needs-ruling` issue when one does not pass (SC3.1). It waits up to 5 minutes for the merge and exits 1 when none comes. The workflow's last step files the issue of a failed run (SC3.2). The unit also carries the release files of kit 0.25.1 and the release lines of `CONTRIBUTING.md`.

## 2. Where this sits
`sp1-read-pins` (PR #268) and `sp2-open-pr` (PR #269) have their Two-Key PASS. G1 passed in session 230 on requirements r12 and design r16.

## 3. Steps
1. E1 and E2 of `/sdlc execute self-pin sp3-watch-checks`: ready check, node, run state.
2. QA drafts this unit's tests alone; the QA verifier approves the list and proves it red.
3. The draft is appended to `tests/test_self_pin.py`; the Developer makes the tests green.
4. Receipts run the full suite; the commit carries `Contract: self-pin`.
5. The Dev verifier and the QA verifier grade the commit (Two-Key).
6. Draft PR, based on #269's branch.
7. Wrap: backlog Next 41 moved on, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
A member's question the design does not settle, a third FAIL on one channel, or an open case; the PR's merge, the GitHub App and the 0.25.1 tag.

## 5. Where Claude goes on alone
Every task of the execute flow, the commits, the push and the draft PR.

## 6. Rulings
G1.3 signed (stop #267). The sessions of a loop may run the execute workflows (the user, 2026-12-01).

## 7. What could go wrong, already ruled
A FAIL goes back to its own channel, up to three rounds. `prove.py` reads red only when every test of the file fails, so the draft holds sp3's tests alone until placement. A green run of sp1 once rewrote the repo's real pins: `git status` is read after each run.

## 8. Cost
About 380K to 540K agent tokens (the design's Risks and cost, from `docs/session-metrics.md`).

## 9. Not in this session
The GitHub App, the 0.25.1 tag and its live receipt (SC2.1, SC2.2). The merge of the stack. Issue #258 (a launcher stop of 2026-12-16).

## 10. Words
- **Pin:** a line that installs the kit from its git URL at a tag.
- **Two-Key:** a commit is done only when two verifiers, each on its own evidence, grade it PASS.
- **Receipts:** the test commands `receipts.py` runs, with their exit codes kept as files.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
