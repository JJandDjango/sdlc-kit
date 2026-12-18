# Session 235 plan: planned-wrap's intake, to a ready-green contract

**Deliverable:** `specs/planned-wrap/contract.yaml` validated ready-green, with one `Ready:` row in each document's revision table, in draft PR #276; on `session-234-planned-wrap-design`, off `main`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: what a wrap leaves for the next session.
- **Feature:** planned-wrap: a unit run left by the loop's own wrap restarts unasked in the next session.
- **Step:** Next 42, `/sdlc intake docs/features/planned-wrap.md`.

## 1. The deliverable
The pair (requirements signed at r3, design signed at r3 against requirements r3) becomes the contract `planned-wrap`, three units in order: `pw1-mark`, `pw2-restart-flow`, `pw3-loop-wrap`.

## 2. Where this sits
Next 41 (the 0.25.1 release) waits on the user: no `SELF_PIN_APP_ID` or `SELF_PIN_APP_KEY` secret, and the stack #247 to #270 is open (issue #271). Intake and G1 need neither; the build waits for Next 41's merge.

## 3. Steps
1. I1: the `intake-seat` roster.
2. I2: the pair read: OPEN marks, ready checks 1 to 8 and 11 to 15, the Units assignment, the signatures and staleness.
3. I3 to I4: scaffold, then the contract from the pair, `done_means` word for word.
4. I5 to I6: the graph, each unit kept, changed or struck by a seat (one stop).
5. I7: validate to ready-green, the two `Ready:` rows.
6. I9: report; G1 next if active.
7. Wrap: backlog Next 42 moved on, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
I5's per-unit answers and the seats, and the PO seat's `entities` if the list is empty (one L3 stop with its `needs-ruling` issue).

## 5. Where Claude goes on alone
The reads, the contract draft, the validate loop, the commits, the push.

## 6. Rulings
Requirements Decisions 1 to 3 and the design (signed). Ready check 4: the unasked restart is no new authorization (the design's Constraints).

## 7. What could go wrong, already ruled
Ready check 4 parked self-pin at r5 on a like line; a gap here parks the pair with one `Parked:` row each and no contract. A `Contract: planned-wrap` trailer is legal only once the contract exists (CI's SC003).

## 8. Cost
One session, no agents.

## 9. Not in this session
G1.3's review, the build, Next 41's release, issue #258.

## 10. Words
- **Intake:** the G0 venue: a signed pair in, a ready contract out.
- **Ready-green:** `taskcontract validate --profile ready` exits clean.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
- **Planned wrap:** the loop's own wrap of a session with a team run in flight, which marks the run.
