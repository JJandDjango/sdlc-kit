# Session 225 plan: self-pin, both halves signed again

**Deliverable:** `docs/features/self-pin.md` re-signed by the PO seat with ready check 4's OPEN gone, and if the session allows, the design confirmed and re-signed against it, then `/sdlc intake docs/features/self-pin.md` again; in a PR stacked on #255.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the requirements interview's checks before signing (`signing.md`, P1 to P7 and E1 to E7).
- **Feature:** self-pin: after a release tag push the self-pin PR opens and merges with no click.
- **Unit:** none built; this session signs documents and runs intake.

## 1. The deliverable
The requirements document stands signed at a new revision with 0 OPEN: its Non-goals line 52 ("No authorization beyond what the self-pin needs...") bounds the new authorization, which ready check 4 now accepts (`891f682`).

## 2. Where this sits
The user's ruling on issue #251: fix ready check 4 first (done, PR #255), then re-sign both halves and run intake again. This branch, `session-225-self-pin-resign`, stacks on `session-222-self-pin-intake` (#255).

## 3. Steps
1. Requirements run, way back from `complete`: the Non-goals section named, its text unchanged; state `phase: request`, `next: P1`.
2. P1 to P5 by the branch's `signing.md`: the draft check, existing behavior, ready checks 1 to 8, stale blocks, the `Measured:` row.
3. P6: stop for the PO seat's word to sign (L3 stop).
4. On yes: P7's text and `Signed:` rows, then output W1 and W2.
5. Design run: DESIGN CONFIRM against the new revision, E1 to E5, then E6: stop for the engineer seat's word.
6. On yes: E7, then `/sdlc intake docs/features/self-pin.md`.
7. Wrap: commit, push, PR stacked on #255, backlog Next 41 moved on; `plan.md` out in the last commit.

## 4. Where Claude stops for the user
P6 and E6, each seat's word to sign; the PR's merge.

## 5. Where Claude goes on alone
Steps 1, 2, 4, 5 (to E5), 6 and 7: the flows and the ruling on #251 answer every choice.

## 6. Rulings
Issue #251 (session 222): re-sign both halves after the fix, then intake again.

## 7. What could go wrong, already ruled
A new finding at P1 to P5 or E1 to E5: the checks advise, the seat's word stands; it goes in the stop's message.

## 8. Cost
No agents; the draft check twice and intake once.

## 9. Not in this session
G1 of self-pin and the build of `sp1-read-pins`, `sp2-open-pr`, `sp3-watch-checks`; Next 42.

## 10. Words
- **Standing line:** the non-goal "No new authorizations are added.", which Q9 asks about first.
- **Bounding line:** a non-goal that limits a new authorization to what the feature needs.
- **Way back:** the interview's route from `complete` to a section, so the checks run again and the seat signs again.
