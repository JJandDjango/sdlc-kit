# Session 226 plan: self-pin's design confirmed, then intake

**Deliverable:** `docs/features/self-pin.design.md` confirmed against requirements r7 and signed again, then `/sdlc intake docs/features/self-pin.md` again; on `session-225-self-pin-resign`, in a PR stacked on #255.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the design interview's DESIGN CONFIRM (`opening.md`) and intake (G0).
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** none built; this session signs the design and runs intake.

## 1. The deliverable
The design names requirements r7 and carries a signature on that text row, so intake reads a pair with 0 OPEN.

## 2. Where this sits
Session 225 re-signed the requirements (r8 signs r7, issue #256) and self-wrapped on #257, the design's confirmation. The user answered "Confirmed" in session (stop #259; #257 asked the same).

## 3. Steps
1. Design rows r6 `Confirmed against requirements r7` and r7 `Signed: solution half. The engineer seat signs r6`; the design state file's `requirements_revision` moves to r7, its terms copied again.
2. Close #257 with a comment naming #259's answer.
3. `/sdlc intake docs/features/self-pin.md`. Found at I4: `sp1-read-pins` holds four checks and no `+`, past the contract's three sketch entries (schema `maxItems: 3`). Way back to the design's Units: SC4.2+SC4.3 joined (r8), E1 to E5 again (r9, 0 OPEN), E6 stops for the engineer seat's signature, E7, then intake again.
4. Wrap: commit, push, PR stacked on #255, backlog Next 41 moved on; `plan.md` out in the last commit.

## 4. Where Claude stops for the user
A question intake's flow asks the user (L3 stop); the PR's merge.

## 5. Where Claude goes on alone
Steps 1, 2 and 4, and intake's mechanical steps.

## 6. Rulings
Issue #251 (session 222): re-sign both halves after the fix, then intake again. Stop #259 (2026-12-16): "Confirmed".

## 7. What could go wrong, already ruled
Intake parks the pair again on a new OPEN: the `Parked:` row stands, and the OPEN goes in the wrap's Next.

## 8. Cost
No agents; intake once.

## 9. Not in this session
G1 of self-pin and the build of `sp1-read-pins`, `sp2-open-pr`, `sp3-watch-checks`; Next 42.

## 10. Words
- **DESIGN CONFIRM:** the design interview's step that checks the design against a newer requirements revision before anything else.
- **Stop:** a loop question, filed as a needs-ruling issue with a 55-minute timer.
