# Session 214 plan: lf4's restart at two-key, with the equivalent-mutant answer

**Deliverable:** on draft PR #237, lf4 graded Two-Key PASS after the SC5.2 fix, marked done, pushed.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: a launcher in its own herdr tab restarts Claude sessions in this repo.
- **Feature:** launcher-finds-pane (`docs/features/launcher-finds-pane.md`): the launcher finds the Claude pane it watches, and `/resume-session` or `/sdlc loop on` starts it.
- **Unit:** `lf4-resume-start`, the release unit (kit 0.25.0): the start script `herdr/herdr_start.py`.

## 1. The deliverable
The QA verifier stopped at 7 of 8 on the exit-status mutant of `python_running` (`669d9f5`). This session answers it and lets both verifiers grade again.

## 2. Where this sits
Session 213 built the fix (amendment `905b3e4`, fix `669d9f5`), receipts 3869 passed, Dev verifier PASS. Only the QA verifier's two-key is open.

## 3. Steps
1. `/sdlc execute launcher-finds-pane lf4-resume-start --answer "..."`, the answer as backlog Next 43 words it: an equivalent mutant, since `QueryFullProcessImageNameW` fails on an ended process (measured, error 31); the exit-status check stays as a guard.
2. Both verifiers again.
3. On PASS: `progress done`, push to #237, the PR body lists the ruling, the amendment and the readings; the metrics row.
4. Wrap: backlog Next 43, `plan.md` out in the last commit.

## 4. Where Claude stops for the user
A verifier FAIL three times, a question no document settles, and the PR review.

## 5. Where Claude goes on alone
The equivalent-mutant answer is Claude's: the measurement settles it (`CONTRIBUTING.md`, Delegation). Readings go to the top of the PR body.

## 6. Rulings
Taken (the user, 2026-12-14): a launcher is alive when `launcher.json`'s `pid` is a running python process, checked by ctypes on Windows; the pane's foreground check stays.

## 7. What could go wrong, already ruled
A reused pid that runs python reads alive: the image check bounds it to python processes, as ruled.

## 8. Cost
Session 213's verifier rounds took part of a session; two verifiers again should take less than one Developer round. Receipts run about 13 minutes.

## 9. Not in this session
The design text (term, case 2, decision 10) and `herdr/README.md:113`: they wait for the engineer seat's signature. The release (kit 0.25.0). Reusing a stopped launcher's tab (reading C).

## 10. Words
- **Launcher:** `herdr/herdr_loop.py`, running in its own tab, typing `/resume-session` into the session pane after a wrap.
- **Start:** `herdr/herdr_start.py`, which opens the launcher's tab once.
- **Two-Key:** a unit is done only when a verifier, re-running the tests, grades PASS.
- **Equivalent mutant:** a broken copy of the code that behaves the same as the real one, so no test can fail it.
