# Session 220 plan: self-pin's requirements document

**Deliverable:** `docs/features/self-pin.md`, the requirements half of backlog Next 41, signed by the user's PO seat, in a PR into main.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the kit's release: a PR, a merge commit, a tag at the merge, then a self-pin PR.
- **Feature:** self-pin (new): after a `v*` tag push, the self-pin PR opens and merges with no click from the user.
- **Unit:** none; units come from the design and intake.

## 1. The deliverable
Backlog Next 41 asks for the self-pin PR with no click. It has no feature document, and its workflow file would sit outside every contract's scope (the scope check, G4.12, fails such a commit). The kit's rule: a feature starts as a feature document from `/sdlc:product-specification-interview`. This session writes the requirements half.

## 2. Where this sits
The last self-pin PR, #243, moved two pins by hand: `.github/workflows/sdlc.yml:20` and `docs/usage/restricted-environments.md:40`. The repo's Actions token is read-only and may not open PRs (`can_approve_pull_request_reviews: false`), and a PR it opens starts no `pull_request` workflow, so `test` and `contracts` never run.

## 3. Steps
1. Run `/sdlc:product-specification-interview self-pin requirements`.
2. Each question opens with a drafted answer and is an L3 stop.
3. The signature is the user's; Claude never signs for the seat.
4. Commit the document (no `Contract:` trailer: no contract exists before intake), open the PR into main.
5. Wrap: backlog Next 41 updated, the design run next, `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
Every interview question, the signature and the PR's merge.

## 5. Where Claude goes on alone
Drafting each answer from Next 41's text, the release recipe in `CONTRIBUTING.md` and PR #243.

## 6. Rulings
None yet.

## 7. What could go wrong, already ruled
A `Contract: self-pin` trailer before intake fails CI's SC003 (session 219's lesson): document commits carry none. No reply in 55 minutes: self-wrap by L6.

## 8. Cost
One interview in this session; no agent run.

## 9. Not in this session
The design (token or repo setting, the workflow's shape), intake, G1 and the build. Next 42, planned-wrap's design.

## 10. Words
- **Self-pin PR:** the PR that moves the kit's own workflow and usage page to the new tag.
- **PO seat:** the requester who signs the requirements document; here the user.
- **L3 stop:** the loop's rule for a question: an issue, a 55-minute timer and a push notification, then the question as the turn's last line.
- **SC003:** the scope check's finding for a `Contract:` trailer that names no contract.
