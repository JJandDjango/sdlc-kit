# Session 229 plan: self-pin's G1 run again, to passed

**Deliverable:** `/sdlc g1 self-pin` run again on requirements r12 and design r16, with G1.3 signed by a person and `g1-check` reading passed; on `session-225-self-pin-resign`, PR #262.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** G1, the gate between intake and a unit's first task.
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** none built; G1 comes before the first unit's approve-tests.

## 1. The deliverable
G1.1 and G1.2 recorded again, G1.3's 11 items read against the fixed documents and signed, and `g1-check self-pin` exits 0.

## 2. Where this sits
Session 228 fixed G1.3 items 7 and 8 and made intake ready-green again (`f42ebcf`). The old G1.3 record names revisions r9 and r12, so `g1-check` should read it as stale or failed.

## 3. Steps
1. R1: `validate --profile ready` on the contract, then `g1-check self-pin`.
2. R2: the two declarations, `.sdlc/config.yaml` `g1:` and `specs/components.yaml`, stand from session 227.
3. R3 and R4: `g1-record lint` and `g1-record model`.
4. Draft a reading of each of the 11 items against requirements r12 and design r16; items 7 and 8 against session 228's fixes.
5. One L3 stop: the 11 items with recommended readings in one list, name and seat filled in.
6. On the yes: `g1-record review`, then `g1-check`.
7. Wrap: commit, push, backlog Next 41 moved on to the build of `sp1-read-pins`; `plan.md` out in the last commit.

## 4. Where Claude stops for the user
The G1.3 signature (one L3 stop); the PR's merge.

## 5. Where Claude goes on alone
R1 to R4, the drafted readings, the writer once the person has said yes.

## 6. Rulings
Session 228's signatures (stop #264) and intake on the user's word (stop #265).

## 7. What could go wrong, already ruled
An item left unchecked is recorded as the person gives it; the fix goes in the wrap's Next.

## 8. Cost
No agents; the G1 engines once each.

## 9. Not in this session
The build of `sp1-read-pins`, `sp2-open-pr`, `sp3-watch-checks`. Issue #258 (a launcher stop from before session 226) gets one line at the close.

## 10. Words
- **G1:** the gate after intake: G1.1 lints boundary schemas, G1.2 checks hard-core models, G1.3 is a person's 11-item review.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
- **`g1-check`:** the reader that gives G1's verdict from the records; it writes nothing.
