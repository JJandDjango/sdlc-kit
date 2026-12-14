# Session 222 plan: self-pin's intake

**Deliverable:** `specs/self-pin/contract.yaml`, ready-green, with one `Ready:` row in each document of the pair, in a PR stacked on #249.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the kit's release: a PR, a merge commit, a tag at the merge, then a self-pin PR.
- **Feature:** self-pin: after a `v*` tag push, the self-pin PR opens and merges with no click from the user.
- **Unit:** `sp1-read-pins`, `sp2-open-pr`, `sp3-watch-checks`, as the design document names them.

## 1. The deliverable
The pair `docs/features/self-pin.md` (requirements, signed r3, PR #247) and `docs/features/self-pin.design.md` (design, signed r3, PR #249) go through `/sdlc intake docs/features/self-pin.md` to a ready-green contract.

## 2. Where this sits
PRs #247 and #249 are open and stacked, so this branch stacks on `session-221-self-pin-design` and its PR targets that branch. Merge order: #247, then retarget #249 to main, then this PR.

## 3. Steps
1. I1: the `intake-seat` roster is ratified.
2. I2: read the pair: refusals, then signatures and staleness. A refusal parks the pair with one `Parked:` row in each table.
3. I3 and I4: scaffold the contract, then author it from the pair.
4. I5: the graph, every unit's `done_means`, the three plan answers and the seats, asked in one message (an L3 stop).
5. I6 and I7: write the confirmed contract, validate to ready-green, add the `Ready:` rows.
6. Commit with `Contract: self-pin`, open the stacked PR.
7. Wrap: backlog Next 41 names G1 next, `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
The I5 confirmation and the PR's merge.

## 5. Where Claude goes on alone
I1 to I4, I6 and I7: the pair answers every contract field.

## 6. Rulings
1. Intake parked the pair on ready check 4's OPEN (`e769c81`): Q9 lets the standing line not hold, ready check 4 still asks for it. The user, issue #251: fix ready check 4 first through a small maintenance contract, then both seats sign again and intake runs again.

## 6a. Steps for the ruling
1. Intake `ready-check-4` (origin `g9-maintenance`, no G1): ready check 4 accepts a non-goal that bounds each new authorization when the standing line does not hold. Scope: `signing.md`, `tests/test_g1_flow.py`, `tests/test_interview_signing.py`.
2. Build it in-session; Two-Key by the dev verifier's workflow.
3. self-pin's PO seat runs its checks again (P1 to P7): the OPEN goes, a new text row and `Signed:` row. The engineer seat confirms the design against that revision.
4. Intake self-pin again (steps 3 to 7 above). If context runs past ~200K first, steps 3 and 4 go to the next session.

## 7. What could go wrong, already ruled
A refusal in either document parks the pair: the seat fixes it through its own run, not this session. No reply in 55 minutes: self-wrap by L6.

## 8. Cost
One intake in this session; no agent run.

## 9. Not in this session
G1 for self-pin, the build of sp1 to sp3, and Next 42, planned-wrap's design.

## 10. Words
- **Pair:** a requirements document and its design document, read together by intake.
- **Ready-green:** `taskcontract validate --profile ready` passes; development starts only from it.
- **L3 stop:** the loop's rule for a question: an issue, a 55-minute timer and a push notification, then the question as the turn's last line.
- **`Ready:` row:** intake's revision-table row saying the contract validates, and from which signed revision.
