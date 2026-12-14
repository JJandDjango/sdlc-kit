# Session 218 plan: release launcher-finds-pane as kit 0.25.0

**Deliverable:** the stack #234 to #237 ready for the user's merge (every check green, out of draft), then on the user's word merged into main in order, tag `v0.25.0` at the merge and the self-pin PR open.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: a launcher in its own herdr tab restarts Claude sessions in this repo.
- **Feature:** launcher-finds-pane (`docs/features/launcher-finds-pane.design.md`): the launcher finds the Claude pane it watches, and `/resume-session` or `/sdlc loop on` starts it.
- **Unit:** none; all four units are done and G1 passed (session 217).

## 1. The deliverable
Backlog Next 43 names the release: the user merges #234 to #237, then the tag and the self-pin PR.

## 2. Where this sits
#234 to #236 read green. #237's `contracts` check failed SC002: commit `e863617` (session 215) touched `herdr/README.md` with no `Contract:` trailer. Reworded as `503a808` with the trailer, the seven later commits replayed (same tree), force-pushed at `6fa5745`; scope check green on #237's range and on main..HEAD.

## 3. Steps
1. Wait for #237's checks on `6fa5745`.
2. Mark #234 to #237 ready; give #234 a title that names lf1.
3. L3 stop: the merge is the user's click, or the user's word for Claude to merge in order.
4. On a merge: tag `v0.25.0` at #237's merge commit, push the tag, open the self-pin PR.
5. Wrap: backlog Next 43 updated, `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
The merge (step 3).

## 5. Where Claude goes on alone
The reword of `e863617`: a message change with the tree unchanged, the same fix as 0.24.0's SC002.

## 6. Rulings
None yet.

## 7. What could go wrong, already ruled
Deleting a lower branch by hand closes the PR stacked on it: GitHub's auto-delete retargets it, a `gh` delete does not (retarget first). No reply in 55 minutes: self-wrap by L6.

## 8. Cost
CI runs and a few `gh` calls; no agent run.

## 9. Not in this session
Reusing a stopped launcher's tab (reading C). execute.md's E9 opening a duplicate PR on main (backlog).

## 10. Words
- **SC002:** the scope check's finding for a commit with no `Contract:` trailer that touches a path a contract binds.
- **Self-pin PR:** the PR that moves the kit's own workflow and usage page to the new tag.
- **L3 stop:** the loop's rule for a question: an issue, a 55-minute timer and a push notification, then the question as the turn's last line.
