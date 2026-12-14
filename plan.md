# Session 216 plan: G1 again for launcher-finds-pane

**Deliverable:** G1 for launcher-finds-pane reads passed again (`g1-check` exit 0), on the design at r19 and requirements at r17, recorded on draft PR #237's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: a launcher in its own herdr tab restarts Claude sessions in this repo.
- **Feature:** launcher-finds-pane (`docs/features/launcher-finds-pane.design.md`): the launcher finds the Claude pane it watches, and `/resume-session` or `/sdlc loop on` starts it.
- **Unit:** none; G1 is per feature. All four units are done.

## 1. The deliverable
Session 215 signed the design after ruling K and ran intake again; the G1 record still names design r12, so `g1-check` reads G1.3 to do. This session records G1.1, G1.2 and G1.3 again against the current `Ready:` rows.

## 2. Where this sits
Contract ready-green, unchanged since PR #233. `g1-check` now: G1.1 done, G1.2 done, G1.3 to do.

## 3. Steps
1. R3 and R4: `g1-record lint` and `g1-record model`.
2. R5 and R6: the 11 items drafted with a reading each, against requirements r17 and design r19, shown as one list with name and seat filled in; the user's yes is an L3 stop (issue, timer, push notification).
3. On the yes: `g1-record review`, then R7's `g1-check`.
4. Wrap: backlog Next 43 updated, #237's body notes G1 again, `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
The word to sign G1.3 (R6). Nothing else, unless an item reads unchecked.

## 5. Where Claude goes on alone
Drafting the 11 readings: only ruling K's five places changed since the last G1 (session 206), all 11 checked then.

## 6. Rulings
None needed beyond the signature.

## 7. What could go wrong, already ruled
An agent never answers or signs an item (`SKILL.md` constraints); the drafts are readings only.

## 8. Cost
Engine calls and one message; no agent run.

## 9. Not in this session
The release (kit 0.25.0): merging #234 to #237 and the tag are the user's click. Reusing a stopped launcher's tab (reading C). `gh pr create` opening a second PR on a stacked branch (backlog).

## 10. Words
- **G1:** the gate between intake and the first unit's tests: G1.1 lints boundary schemas, G1.2 checks hard-core models, G1.3 is a person's 11-item review.
- **Ruling K:** the user's 2026-12-14 ruling on SC5.2: a launcher is alive when `launcher.json`'s `pid` is a running python process.
- **Engineer seat:** the person who signs the design document's solution half; here the user.
