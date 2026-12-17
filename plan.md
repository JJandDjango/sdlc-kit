# Session 230 plan: self-pin's G1.3 signed, G1 read

**Deliverable:** G1.3 of `self-pin` signed by a person on requirements r12 and design r16, and `g1-check self-pin` reading passed; on `session-225-self-pin-resign`, PR #262.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** G1, the gate between intake and a unit's first task.
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** none built; G1 comes before the first unit's approve-tests.

## 1. The deliverable
The 11 items of G1.3 answered by the user on the two signed documents, the review recorded, and `g1-check self-pin` exits 0.

## 2. Where this sits
Session 229 recorded G1.1 and G1.2 as done and asked for the signature (stop #266); the timer ran out with no reply. The record on file is the older review (r7 and r10), with items 7 and 8 unchecked.

## 3. Steps
1. R1 and R2: the contract validates ready-green; the two declarations stand.
2. Read the 11 items again against requirements r12 and design r16.
3. One L3 stop: the 11 readings in one list, name and seat filled in.
4. On the yes: `g1-record review`, then `g1-check`; close #266.
5. Wrap: commit, push, backlog Next 41 moved on; `plan.md` out in the last commit.

## 4. Where Claude stops for the user
The G1.3 signature (one L3 stop); the PR's merge.

## 5. Where Claude goes on alone
The reads, the drafted readings, the writer once the user has said yes.

## 6. Rulings
Session 228's signatures (stop #264) and intake on the user's word (stop #265).

## 7. What could go wrong, already ruled
An item left unchecked is recorded as the user gives it; the fix goes in the wrap's Next.

## 8. Cost
No agents; `g1-record review` and `g1-check` once each.

## 9. Not in this session
The build of `sp1-read-pins`, `sp2-open-pr`, `sp3-watch-checks`. Issue #258 (a launcher stop of 2026-12-16).

## 10. Words
- **G1:** the gate after intake: G1.1 lints boundary schemas, G1.2 checks hard-core models, G1.3 is a person's 11-item review.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a 55-minute timer.
- **`g1-check`:** the reader that gives G1's verdict from the records; it writes nothing.
