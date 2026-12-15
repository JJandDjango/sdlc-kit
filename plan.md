# Session 224 plan: ready-check-4, built

**Deliverable:** unit `rc4-bounded-line` of `specs/ready-check-4/contract.yaml`, built with a Two-Key PASS, in a PR stacked on #249.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the requirements interview's checks before signing (`signing.md`, P3).
- **Feature:** ready check 4 accepts a non-goal that bounds each new authorization when the standing line does not hold.
- **Unit:** `rc4-bounded-line`, the contract's one unit.

## 1. The deliverable
Ready check 4 asks: "Does Non-goals hold the standing line, or, when it does not hold, a line that bounds each new authorization, and at least one line specific to this feature?" The other twelve checks stand word for word.

## 2. Where this sits
Session 222's ruling (issue #251, steps 6a of plan `ec370a0`): the fix goes first, then self-pin's seats sign again and intake runs again. This branch, `session-222-self-pin-intake`, stacks on `session-221-self-pin-design` (#249).

## 3. Steps
1. I5 answered (issue #254, the user: yes); I6 and I7: `confirmed_by: [user]`, ready-green (`908b492`).
2. Build: the two test pins red, then `signing.md:64`, green (`891f682`).
3. Two-Key: receipts (the full suite and the contract's validation), then the dev verifier's workflow.
4. On PASS: push, open the PR stacked on #249.
5. Wrap: backlog Next 41 names self-pin's PO seat run next; `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
The PR's merge.

## 5. Where Claude goes on alone
Steps 1 to 5: the contract answers every choice.

## 6. Rulings
None new this session.

## 7. What could go wrong, already ruled
A dev verifier FAIL: fix and grade again, up to three rounds, then stop for the user.

## 8. Cost
One dev verifier run (Sonnet at high effort, one agent); the suite in the background.

## 9. Not in this session
self-pin's PO seat run, the engineer seat's confirmation, intake of self-pin again, G1 and its build; Next 42.

## 10. Words
- **Standing line:** the non-goal "No new authorizations are added.", which Q9 asks about first.
- **Bounding line:** a non-goal that limits a new authorization to what the feature needs.
- **Receipts:** the commands `receipts.py` runs and records; the dev verifier grades on them.
