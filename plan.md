# Session 236 plan: planned-wrap's G1, to a signed review

**Deliverable:** `/sdlc g1 planned-wrap` run to its verdict: G1.1 and G1.2 recorded, G1.3's 11 items answered and signed by the user's word, `g1-check` read; on `session-234-planned-wrap-design` (draft PR #276), off `main`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: what a wrap leaves for the next session.
- **Feature:** planned-wrap: a unit run left by the loop's own wrap restarts unasked in the next session.
- **Step:** Next 42, `/sdlc g1 planned-wrap`.

## 1. The deliverable
The ready-green contract `planned-wrap` (intake, session 235) passes G1: its lint and model records, and a G1.3 review signed over requirements r3 and design r3 at their `Ready:` rows.

## 2. Where this sits
Next 41 (the 0.25.1 release) still waits on the user: no `SELF_PIN_APP_ID` or `SELF_PIN_APP_KEY` secret, and issue #271 has no answer. G1 needs neither; the build waits for Next 41's merge, as session 235 ruled.

## 3. Steps
1. R1: `taskcontract validate --profile ready`, then `g1-check` for G1's activity.
2. R2: the `g1:` declaration in `.sdlc/config.yaml` and `specs/components.yaml`.
3. R3 to R4: `g1-record lint`, then `g1-record model`.
4. R5 to R6: the 11 items, each with Claude's drafted reading, in one list; the user's answers, name, seat and word to sign (one L3 stop).
5. R6: `g1-record review` on the user's word only.
6. R7: `g1-check`, the verdict.
7. Wrap: backlog Next 42 moved on, session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
G1.3's answers and the signature: one L3 stop with its `needs-ruling` issue.

## 5. Where Claude goes on alone
R1 to R4, the drafted readings, the commits, the push.

## 6. Rulings
The pair is signed (requirements r3, design r3); intake found nothing standing. An agent drafts a reading of an item but never answers or signs one.

## 7. What could go wrong, already ruled
A missing declaration stops at R2: a person writes it, never the flow. An unchecked item records with exit 1 and G1 reads not passed: fix, then run G1 again.

## 8. Cost
One session, no agents.

## 9. Not in this session
The build (`pw1-mark` onward), Next 41's release, issue #258.

## 10. Words
- **G1:** the gate between intake and a unit's first task: lint (G1.1), model (G1.2), review (G1.3).
- **Ready-green:** `taskcontract validate --profile ready` exits clean.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
