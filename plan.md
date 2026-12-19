# Session 240 plan: resume-session's intake, to a ready-green contract

**Deliverable:** `specs/resume-session/contract.yaml`, ready-green, from `/sdlc intake docs/features/resume-session.md`, with one `Ready:` row in each document of the pair; on `session-240-resume-session-intake`, stacked on PR #286's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, ahead of Next 41 and 42, which wait on the user.

## 1. The deliverable
A ready-green contract for resume-session's two units, so `/sdlc execute` can build ks1 next.

## 2. Where this sits
Session 238 signed the request half at r4 on r3 (PR #282). Session 239 signed the design half at r4 on r3 (PR #286, stacked on #282). This session's `/resume-session` found the loop on and the launcher running.

## 3. Steps
1. Done before the plan: resume; the launcher already runs.
2. Intake I1 to I2: the seat roster, then the pair's refusals and stops.
3. Intake I3 to I4: the scaffold, then the contract from the pair.
4. Intake I5: the graph and each unit's `done_means` shown; one L3 stop asks the seats per unit and the plan answers.
5. Intake I6 to I7: the confirmed contract, validated to ready-green, and a `Ready:` row in each document.
6. Backlog: Next 45 becomes G1 or the ks1 build, as I9 says.
7. Wrap: session-metrics row, `plan.md` out in the last commit, a stacked PR, `loop.py wrap`.

## 4. Where Claude stops for the user
I5 alone: one L3 stop, every unit and the plan answers in one message, each with Claude's recommended answer.

## 5. Where Claude goes on alone
The pair reading, the scaffold, the contract from the documents, the validate loop, the rows, the commits, the push, the draft PR.

## 6. Rulings
The intake goes on its own branch, stacked on PR #286, so the signed design stays reviewable alone.

## 7. What could go wrong, already ruled
A refusal in the pair parks it: intake writes one `Parked:` row in each table and no contract, and the wrap names the fix.

## 8. Cost
One session, no agents.

## 9. Not in this session
G1, the build, Next 41 and 42.

## 10. Words
- **Intake:** the G0 venue: a signed pair in, a ready contract out.
- **Pair:** the requirements document and the design document of one feature.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
- **Ready-green:** the contract passes `validate --profile ready`.
