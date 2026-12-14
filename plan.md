# Session 217 plan: sign G1.3 for launcher-finds-pane

**Deliverable:** G1 for launcher-finds-pane reads passed (`g1-check` exit 0), on requirements r14 and design r17, recorded on draft PR #237's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: a launcher in its own herdr tab restarts Claude sessions in this repo.
- **Feature:** launcher-finds-pane (`docs/features/launcher-finds-pane.design.md`): the launcher finds the Claude pane it watches, and `/resume-session` or `/sdlc loop on` starts it.
- **Unit:** none; G1 is per feature. All four units are done.

## 1. The deliverable
Session 216 recorded G1.1 and G1.2 again and asked G1.3 on issue #240, which got no reply; it self-wrapped. This session asks again with the 11 readings shown in the session.

## 2. Where this sits
`g1-check` now: G1.1 done, G1.2 done, G1.3 to do. Contract ready-green, unchanged since PR #233.

## 3. Steps
1. R5 and R6: the 11 readings as one list, name and seat filled in; the user's yes is an L3 stop (a new issue; #240 closed as asked again).
2. On the yes: `g1-record review`, then R7's `g1-check`.
3. Wrap: backlog Next 43 updated, #237's body notes G1 signed, `plan.md` out in the last commit, pushed.

## 4. Where Claude stops for the user
The word to sign G1.3 (R6). Nothing else, unless the user unchecks an item.

## 5. Where Claude goes on alone
Drafting the readings: only ruling K's five places changed since session 206's G1, which checked all 11.

## 6. Rulings
None needed beyond the signature.

## 7. What could go wrong, already ruled
An agent never answers or signs an item (`flows/g1.md` R6); the drafts are readings only. No reply in 55 minutes: self-wrap by L6, as in session 216.

## 8. Cost
Engine calls and one message; no agent run.

## 9. Not in this session
The release (kit 0.25.0): merging #234 to #237 and the tag are the user's click. Reusing a stopped launcher's tab (reading C).

## 10. Words
- **G1:** the gate between intake and the first unit's tests: G1.1 lints boundary schemas, G1.2 checks hard-core models, G1.3 is a person's 11-item review.
- **Ruling K:** the user's 2026-12-14 ruling on SC5.2: a launcher is alive when `launcher.json`'s `pid` is a running python process.
- **L3 stop:** the loop's rule for a question: an issue, a 55-minute timer and a push notification, then the question as the turn's last line.
