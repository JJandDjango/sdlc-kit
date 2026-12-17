# Session 227 plan: G1 for self-pin

**Deliverable:** `/sdlc g1 self-pin` reads `G1 has passed for self-pin`; on `session-225-self-pin-resign`, in a PR stacked on #255.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** G1, the gate between intake and a unit's first task.
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** none built; this session runs G1.

## 1. The deliverable
G1.1 (schema lint), G1.2 (model check) and G1.3 (the 11-item review, signed by the user) recorded for self-pin, and `g1-check self-pin` exits 0.

## 2. Where this sits
Session 226 took the contract to ready-green (`bab74d5`); `g1-check` reads `G1.1 done, G1.2 done, G1.3 to do`.

## 3. Steps
1. R1 to R2: contract ready-green, declarations present (done at session start).
2. R3 `g1-record lint self-pin`; R4 `g1-record model self-pin`.
3. R5 to R6: the 11 items in one message, each with a recommended answer and its reason, against requirements r9 and design r12 (`Ready:` rows); one L3 stop asks for the user's yes, name and seat.
4. On the yes: `g1-record review self-pin`, then R7 `g1-check self-pin`.
5. Wrap: commit, push, PR stacked on #255, backlog Next 41 moved on to the build; `plan.md` out in the last commit.

## 4. Where Claude stops for the user
The G1.3 review's signature (L3 stop); the PR's merge.

## 5. Where Claude goes on alone
Steps 1, 2, 4 and 5; drafting each item's reading.

## 6. Rulings
Session 185: the 11 items go in one message with recommended answers; Claude never answers an item and never signs.

## 7. What could go wrong, already ruled
An item the user leaves unchecked: the review records it with its section, G1 reads not passed, and the fix goes in the wrap's Next.

## 8. Cost
No agents; G1 once.

## 9. Not in this session
The build of `sp1-read-pins`, `sp2-open-pr`, `sp3-watch-checks`; Next 42. Issue #258 (a launcher stop from before session 226) gets one line at the close.

## 10. Words
- **G1.3:** G1's review: 11 items a person checks against the requirements and design documents, then signs.
- **Stop:** a loop question, filed as a needs-ruling issue with a 55-minute timer.
