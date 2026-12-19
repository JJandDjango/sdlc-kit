# Session 244 plan: resume-session's ks3

**Deliverable:** unit `ks3-restart-goes-on` built and Two-Key PASS by `/sdlc execute resume-session ks3-restart-goes-on`, with a draft PR; on `session-244-resume-session-ks3`, stacked on PR #298's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, the last of three units; Next 41 and 42 wait on the user.

## 1. The deliverable
The skill's go-on rule, the launcher typing `/sdlc:resume-session`, the pages and kit 0.26.0, green on the tests for SC1.1, SC1.2+SC1.3 and SC5.1, graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
Session 243 built ks2 (PR #298, stacked on #295, #290, #288, #286, #282). This session's `/resume-session` found the loop on; a launcher runs for pane w9:pW.

## 3. Steps
1. Done before the plan: resume; the launcher check; the branch.
2. E1 to E2: the contract validates ready, the node and test command show, `task.py restart` reads the unit's state.
3. E3 to E5: QA drafts the test list (with the Dev verifier's four wording advisories from ks2), the QA verifier approves it and proves it red.
4. E6 to E7: the Developer makes the tests green, with the retirements in five `test_herdr_loop*` files; receipts run the suite.
5. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
6. Wrap: backlog Next 45 closes, the next Next shows, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Where a member returns a question or an error, a round fails three times, or the live herdr restart needs the user's sitting: one L3 stop each.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
The draft PR is retargeted to #298's branch after `gh pr create`, so it shows ks3 alone.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on its notification. Under `--plugin-dir` the namespace may not be `sdlc`: a receipt reads the run's skill list first and uses the name it shows (design, Risks). This repo runs the pinned 0.25.0 plugin until the self-pin after 0.26.0, so its own launcher types the old name until then.

## 8. Cost
One session; four agent roles in workflows (QA, QA verifier, Developer, Dev verifier), about 380K to 540K agent tokens, plus one live sitting of about 15 minutes (design, Risks and cost).

## 9. Not in this session
Next 41 and 42, the merge of the stack, the self-pin.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
