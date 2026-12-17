# Session 231 plan: self-pin's sp1-read-pins, built to its Two-Key grade

**Deliverable:** unit `sp1-read-pins` of `self-pin` built, graded PASS by both verifiers, in a draft PR; on `session-231-self-pin-sp1`, stacked on PR #262.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the kit's own release: the step after a release tag.
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** `sp1-read-pins`, the first of three: the script reads the tag and the pins, and refuses before any write.

## 1. The deliverable
`.github/scripts/self_pin.py` reads the pushed tag and the pin in each pinned file, prints one line for each refusal (SC4.1, SC4.2, SC4.3), and files a `needs-ruling` issue when a pinned file holds no pin (SC3.3). `tests/test_self_pin.py` checks each through a fake `run`.

## 2. Where this sits
G1 passed in session 230 (`868409c`) on requirements r12 and design r16. The contract is ready-green at `1ce688e`.

## 3. Steps
1. E1 and E2 of `/sdlc execute self-pin sp1-read-pins`: ready check, node, run state.
2. QA drafts the tests; the QA verifier approves the list and proves it red.
3. The Developer makes the tests green.
4. Receipts run the full suite; the commit carries `Contract: self-pin`.
5. The Dev verifier and the QA verifier grade the commit (Two-Key).
6. Draft PR, based on #262's branch.
7. Wrap: backlog Next 41 moved on, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
A member's question, a third FAIL on one channel, or an open case the design does not settle; the PR's merge.

## 5. Where Claude goes on alone
Every task of the execute flow, the commits, the push and the draft PR.

## 6. Rulings
G1.3 signed (stop #267). The sessions of a loop may run the execute workflows (the user, 2026-12-01).

## 7. What could go wrong, already ruled
A FAIL goes back to its own channel, up to three rounds. The workflow file itself is `sp3-watch-checks`' work, not this unit's.

## 8. Cost
About 380K to 540K agent tokens (the design's Risks and cost, from `docs/session-metrics.md`).

## 9. Not in this session
`sp2-open-pr`, `sp3-watch-checks`, the GitHub App, the release of 0.25.1. Issue #258 (a launcher stop of 2026-12-16).

## 10. Words
- **Pin:** a line that installs the kit from its git URL at a tag.
- **Two-Key:** a commit is done only when two verifiers, each on its own evidence, grade it PASS.
- **Receipts:** the test commands `receipts.py` runs, with their exit codes kept as files.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
