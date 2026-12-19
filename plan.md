# Session 245 plan: resume-session's ks3, restarted

**Deliverable:** unit `ks3-restart-goes-on` built and Two-Key PASS by `/sdlc execute resume-session ks3-restart-goes-on`, restarted at task green (E6, round 1), with a draft PR; on `session-244-resume-session-ks3`, stacked on PR #298's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, the last of three units; Next 41 and 42 wait on the user.

## 1. The deliverable
The skill's go-on rule, the launcher typing `/sdlc:resume-session`, the pages and kit 0.26.0, green on QA's 19 approved tests in `tests/test_resume_session_restart.py`, graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
Session 244 ran E1 to E5 (the test list approved and proved red) and stopped the Developer at E6 at the user's word, to free the machine. Its partial edits stand uncommitted in eight files. This session's `/resume-session` found the loop off and turned it on; a launcher runs in tab w9:tM for pane w9:pW.

## 3. Steps
1. Done before the plan: resume; the loop turned on; the branch kept.
2. Restart: `task.py restart` reads the run as abandoned at E6, round 1, and the flow goes on from there.
3. E6 to E7: the Developer makes the 19 tests green on top of the partial edits, with the retirements in the five `test_herdr_loop*` files; receipts run the suite.
4. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
5. Wrap: backlog Next 45 closes, the next Next shows, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Where a member returns a question or an error, a round fails three times, or the live herdr restart needs the user's sitting: one L3 stop each.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
The draft PR is retargeted to #298's branch after `gh pr create`, so it shows ks3 alone. The restart keeps session 244's branch: the partial edits and the approved tests are there.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on its notification. The suite on every core cost frames in a game in session 244: if the user says so again, the Developer stops at their word and the session wraps at the next stop. Under `--plugin-dir` the namespace may not be `sdlc`: a receipt reads the run's skill list first.

## 8. Cost
One session; three agent roles left in workflows (Developer, Dev verifier, QA verifier's mutation grade), about 250K to 350K agent tokens (session 244's 380K to 540K for the whole unit, less QA's draft and the red proof), plus one live sitting of about 15 minutes (design, Risks and cost).

## 9. Not in this session
Next 41 and 42, the merge of the stack, the self-pin.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
