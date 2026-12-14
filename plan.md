# Session 221 plan: self-pin's design document

**Deliverable:** `docs/features/self-pin.design.md`, the design half of backlog Next 41, signed by the user's engineer seat, in a PR stacked on #247.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the kit's release: a PR, a merge commit, a tag at the merge, then a self-pin PR.
- **Feature:** self-pin: after a `v*` tag push, the self-pin PR opens and merges with no click from the user.
- **Unit:** none yet; this document names them, intake records them.

## 1. The deliverable
The requirements document `docs/features/self-pin.md` is signed at r3 (PR #247, open). The design run picks the credential, the workflow's shape and the units. Its command: `/sdlc:product-specification-interview self-pin design`.

## 2. Where this sits
PR #247 is not merged, so this branch stacks on `session-220-self-pin-requirements` and its PR targets that branch. When #247 merges, retarget this PR to main before the lower branch is deleted.

## 3. Steps
1. Design read and opening (O1, O4 to O6): engineer seat, materials, the document as r1.
2. S1 to S12: scope, interfaces, sources, constraints, units, order, risks, consult cases, decisions, links, notes. Each question opens with a drafted answer and is an L3 stop.
3. The checks before signing (E1 to E7), then the engineer seat's signature. Claude never signs for the seat.
4. Commit (no `Contract:` trailer before intake), open the stacked PR.
5. Wrap: backlog Next 41 names intake next, `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
Every interview question, the signature and the PR's merge.

## 5. Where Claude goes on alone
Drafting each answer from the requirements document, `.github/workflows/`, the ruleset and the Actions settings read by `gh api`.

## 6. Rulings
None yet.

## 7. What could go wrong, already ruled
A `Contract: self-pin` trailer before intake fails CI's SC003: document commits carry none. No reply in 55 minutes: self-wrap by L6.

## 8. Cost
One interview in this session; no agent run.

## 9. Not in this session
Intake, G1 and the build. Next 42, planned-wrap's design.

## 10. Words
- **Engineer seat:** the person who signs the design document; here the user.
- **Credential:** what the self-pin workflow uses to open its PR so that `test` and `contracts` run on it.
- **L3 stop:** the loop's rule for a question: an issue, a 55-minute timer and a push notification, then the question as the turn's last line.
- **SC003:** the scope check's finding for a `Contract:` trailer that names no contract.
