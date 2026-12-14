# Session 213 plan: lf4's SC5.2 fix, by the launcher's pid

**Deliverable:** on draft PR #237, the start reads a live launcher on Windows (SC5.2), with Two-Key PASS.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: a launcher in its own herdr tab restarts Claude sessions in this repo.
- **Feature:** launcher-finds-pane (`docs/features/launcher-finds-pane.md`): the launcher finds the Claude pane it watches, and `/resume-session` or `/sdlc loop on` starts it.
- **Unit:** `lf4-resume-start`, the release unit (kit 0.25.0): the start script `herdr/herdr_start.py`.

## 1. The deliverable
The start opens no second launcher when one runs (SC5.2: "no tab opens and no second launcher starts"). Today it misses a live launcher on Windows: herdr 0.9.5's `pane process-info` lists only the launcher pane's shell (`pwsh`), never the launcher's `python`.

## 2. Where this sits
lf1 to lf4 are built and graded (PRs #234 to #237, stacked). Session 212 found the defect in the live receipt's part 1; part 2 (`/resume-session` after a self-wrap) passed at this session's start (`RECEIPT_launcher-finds-pane-lf4_2026-12-10/manual.md`).

## 3. Steps
1. Claude's amendment test in `tests/test_herdr_start.py`: a launcher whose pid runs python is alive while its pane shows only the shell; a pid that ended, or that runs another program, reads as none. Prove it red at `b31d80c`.
2. Open a restart at the `green` task with `task.py stop` and keep the test file and an interface note, since lf4's run record ended at done.
3. `/sdlc execute launcher-finds-pane lf4-resume-start`: the restart takes the ruling as the answer; the Developer round, receipts, then both verifiers.
4. On PASS: `progress done`, push to #237, the PR body lists the ruling and the amendment, the metrics row.
5. Wrap: backlog Next 43, `plan.md` out in the last commit.

## 4. Where Claude stops for the user
A verifier FAIL three times, a question no document settles, and the PR review.

## 5. Where Claude goes on alone
The amendment is Claude's when a trial shows each broken copy fails it (`CONTRIBUTING.md`, Delegation). Readings go to the top of the PR body.

## 6. Rulings
Taken (the user, 2026-12-14): a launcher is alive when `launcher.json`'s `pid` is a running python process, checked by ctypes on Windows (never `os.kill(pid, 0)`, which ends the process there); the pane's foreground check stays as a second test.

## 7. What could go wrong, already ruled
A launcher killed hard leaves `launcher.json`; its pid may be reused. The python image check keeps a reused pid from blocking every later start.

## 8. Cost
Session 211's Developer and verifier rounds on this unit took about 420K agent tokens (`handoff.md`, cost); one round here should take less. Receipts run about 13 minutes.

## 9. Not in this session
The design's term "A launcher is alive" and decision 10 still name the foreground check: the text change waits for the engineer seat's signature. Reusing a stopped launcher's tab (reading C). The live `/sdlc loop on` screenshot.

## 10. Words
- **Launcher:** `herdr/herdr_loop.py`, running in its own tab, typing `/resume-session` into the session pane after a wrap.
- **Start:** `herdr/herdr_start.py`, which opens the launcher's tab once.
- **Two-Key:** a unit is done only when a verifier, re-running the tests, grades PASS.
- **Receipts:** the whole test suite, run by `workflows/tools/receipts.py`.
