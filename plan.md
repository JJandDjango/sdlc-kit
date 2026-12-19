# Session 243 plan: resume-session's ks2

**Deliverable:** unit `ks2-kit-skill` built and Two-Key PASS by `/sdlc execute resume-session ks2-kit-skill`, with a draft PR; on `session-243-resume-session-ks2`, stacked on PR #295's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, the second of three units; Next 41 and 42 wait on the user.

## 1. The deliverable
`skills/resume-session/SKILL.md` and ADR 0044, green on the tests for SC4.1, SC4.2+SC4.3 and SC5.2, graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
Session 242 built ks1 (PR #295, stacked on #290, #288, #286, #282). This session's `/resume-session` found the loop off and turned it on; the launcher runs in tab w9:tK.

## 3. Steps
1. Done before the plan: resume; `loop.py on`; the branch.
2. E1 to E2: the contract validates ready, the node and test command show, `task.py restart` reads the unit's state.
3. E3 to E5: QA drafts the test list (with G1 item 8's edge: a `cairn` `status` call that fails), the QA verifier approves it and proves it red.
4. E6 to E7: the Developer makes the tests green; receipts run the suite.
5. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
6. Wrap: backlog Next 45 moves to ks3, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only where a member returns a question or an error, or a round fails three times: one L3 stop.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
The draft PR is retargeted to #295's branch after `gh pr create`, so it shows ks2 alone.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on its notification. The kit has no `plugin.json`, so under `--plugin-dir` the namespace may not be `sdlc`: a receipt reads the run's skill list first and uses the name it shows (design, Risks).

## 8. Cost
One session; four agent roles in workflows (QA, QA verifier, Developer, Dev verifier), about 380K to 540K agent tokens (design, Risks and cost).

## 9. Not in this session
ks3, Next 41 and 42, the merge of the stack.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
