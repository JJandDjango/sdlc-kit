# Session 234 plan: planned-wrap's design, drafted to the signature

**Deliverable:** `docs/features/planned-wrap.design.md` and its state file, drafted through the design interview up to the engineer seat's signature, in a draft PR; on `session-234-planned-wrap-design`, off `main`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: what a wrap leaves for the next session.
- **Feature:** planned-wrap: a unit run left by the loop's own wrap restarts unasked in the next session.
- **Step:** Next 42, the design run of `/sdlc:product-specification-interview planned-wrap design`.

## 1. The deliverable
The design document answers the requirements signed at r3 (r4): scope, interfaces, units and order, risks and cost, consult cases, and the unit that writes run-restart's amendment line (requirements Decision 1).

## 2. Where this sits
Next 41 (the 0.25.1 release) waits on the user: no `SELF_PIN_APP_ID` or `SELF_PIN_APP_KEY` secret, and the stack #247 to #270 is open (issue #271). Next 42 needs neither, so this session takes it.

## 3. Steps
1. Opening: design read (done: r3 signed), O1 state file, O4 engineer seat, O5 materials, O6 document as r1.
2. S1 to S12: each section drafted from the requirements and the code, one question a stop.
3. E1 to E7: the checks before signing, then the engineer seat's signature.
4. Draft PR off `main`.
5. Wrap: backlog Next 42 moved on, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Each interview question (an L3 stop with its `needs-ruling` issue), and the signature.

## 5. Where Claude goes on alone
The drafts, the reads of the code, the commits, the push and the draft PR.

## 6. Rulings
Requirements Decisions 1 to 3 (signed). A blanket "go with your recommendations" drafts through to the signature (the user, sessions 166, 185, 191).

## 7. What could go wrong, already ruled
A design run writes no line of `docs/features/planned-wrap.md`. A commit of a document carries no `Contract:` trailer before intake (CI's SC003, session 219).

## 8. Cost
One session, no agents: the interview runs in the main session.

## 9. Not in this session
Intake, G1 and the build of planned-wrap. Next 41's release. Issue #258.

## 10. Words
- **Planned wrap:** the loop's own wrap of a session with a team run in flight, which marks the run.
- **Wrapped run:** a run left mid-task by a planned wrap, with no stop written.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
- **Engineer seat:** the person who answers and signs the design half.
