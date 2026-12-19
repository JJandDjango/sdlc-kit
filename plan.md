# Session 241 plan: resume-session's G1

**Deliverable:** G1 records for resume-session (G1.1 lint, G1.2 model, G1.3 review) from `/sdlc g1 resume-session`, and `g1-check`'s verdict; on `session-241-resume-session-g1`, stacked on PR #288's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, ahead of Next 41 and 42, which wait on the user.

## 1. The deliverable
A G1 that reads passed for resume-session, so `/sdlc execute` can build ks1 next.

## 2. Where this sits
Session 240 made the contract ready-green with three units, ks1 to ks3 (PR #288, stacked on #286 and #282). This session's `/resume-session` found the loop on and the launcher running.

## 3. Steps
1. Done before the plan: resume; the launcher already runs.
2. G1 R1 to R2: the contract validates ready, G1 is active, both declarations stand.
3. G1 R3 to R4: `g1-record lint` and `g1-record model`.
4. G1 R5 to R6: Claude drafts a reading of each of the 11 items against the pair; one L3 stop shows all 11 with the recommended answer, the name and the seat; the review is written only on the user's word.
5. G1 R7: `g1-check`, and Next 45 becomes the ks1 build when G1 passes.
6. Wrap: session-metrics row, `plan.md` out in the last commit, a stacked PR, `loop.py wrap`.

## 4. Where Claude stops for the user
R5 and R6 alone: one L3 stop, the 11 items, the name, the seat and the word to sign in one message.

## 5. Where Claude goes on alone
R1 to R4, the drafted readings, the writer after the yes, `g1-check`, the backlog line, the commits, the push, the draft PR.

## 6. Rulings
G1 goes on its own branch, stacked on PR #288, so the ready contract stays reviewable alone.

## 7. What could go wrong, already ruled
A missing declaration stops G1 with nothing recorded: the wrap names it, since a person writes a declaration, never the flow.

## 8. Cost
One session, no agents.

## 9. Not in this session
The build of ks1 to ks3, Next 41 and 42.

## 10. Words
- **G1:** the gate between a ready contract and the first unit's tests: lint, model, and an 11-item review a person signs.
- **Pair:** the requirements document and the design document of one feature.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
- **Ready-green:** the contract passes `validate --profile ready`.
