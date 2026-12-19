# Session 242 plan: resume-session's ks1

**Deliverable:** unit `ks1-resume-mode` built and Two-Key PASS by `/sdlc execute resume-session ks1-resume-mode`, with a draft PR; on `session-242-resume-session-ks1`, stacked on PR #290's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, the first of three units; Next 41 and 42 wait on the user.

## 1. The deliverable
`herdr_start.py --resume [--no-loop]` green on its tests (SC2.1 to SC3.2), graded PASS by both verifiers, in a draft PR.

## 2. Where this sits
Session 241 passed G1 (PR #290, stacked on #288, #286, #282). This session's `/resume-session` found the loop on and the launcher running.

## 3. Steps
1. Done before the plan: resume; the launcher already runs.
2. E1 to E2: the contract validates ready, the node and test command show, `task.py restart` reads the unit's state.
3. E3 to E5: QA drafts the test list (with G1 item 8's two edges: a failed `loop.py on` or herdr call under `--resume`; `--no-loop` with `loop.json` and no launcher), the QA verifier approves it and proves it red.
4. E6 to E7: the Developer makes the tests green; receipts run the suite.
5. E8 to E9: the commit, then the Dev verifier and the QA verifier grade it; the push and the draft PR.
6. Wrap: backlog Next 45 moves to ks2, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only where a member returns a question or an error, or a round fails three times: one L3 stop.

## 5. Where Claude goes on alone
Every task of the flow, the rounds after a FAIL, the commits, the push, the draft PR and the wrap.

## 6. Rulings
The draft PR is retargeted to #290's branch after `gh pr create`, so it shows ks1 alone.

## 7. What could go wrong, already ruled
The suite runs past the 600 s foreground cap: receipts run in the background, and the session waits on its notification.

## 8. Cost
One session; four agent roles in workflows (QA, QA verifier, Developer, Dev verifier).

## 9. Not in this session
ks2 and ks3, Next 41 and 42, the merge of the stack.

## 10. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Two-Key:** a unit is done only when the Dev verifier and the QA verifier each grade it PASS.
- **Receipts:** the test runs `receipts.py` records, which the verifiers read.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
