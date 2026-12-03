# Session 198 plan: the design document for a launcher that finds its pane

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop's launcher (`herdr_loop`, kit 0.24.0): it watches one herdr pane and restarts the Claude session there after each wrap.
**Feature:** launcher-finds-pane: with no argument the launcher finds the repo's one Claude pane, and follows Claude to another pane of the repo within 5 minutes.
**Unit:** none yet: this session writes the feature's design document; intake, G1 and the units come later.

## 1. The deliverable

`docs/features/launcher-finds-pane.design.md`, with the solution half signed by the engineer seat, in a commit on this branch and a draft PR on main.

## 2. Where this sits

Backlog Next 40. The requirements document `docs/features/launcher-finds-pane.md` is signed at r3 (session 191, draft PR #216). This branch starts at main and merges #216's branch, so the design reads sb3's launcher (merged in #220) beside the signed requirements. Decision 4 there (a 5-minute wait before the stop) changes the `stopped: session exited` stop that sb2 built.

## 3. The steps

1. Branch, merge #216's branch, this plan, commit. Done.
2. The interview by `/sdlc:product-specification-interview launcher-finds-pane design`: the design read and its confirmation, the opening, then the solution half one question at a time, each with a drafted answer citing its source.
3. The checks before signing, the engineer seat's signature, the output step.
4. Commit, push, draft PR on main (to merge after #216), take `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

Every interview question and the signature. The loop is on, so each stop runs L3: an issue, a 55-minute timer and a push notification.

## 5. Where Claude goes on alone, and by what rule

Reading the launcher, writing each answered section into the document, the checks, the commits, the push and the draft PR: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

Each interview answer, the unit split, and the solution half's signature.

## 7. What could go wrong, already ruled

- Claude drafts a section from its own reading: each drafted answer cites the requirements document or the launcher's code by `file:line`.
- "Go with your recommendations": Claude drafts through to the signature, notes the delegation in the document's Notes, and shows every unseen part at the signature question; it never signs for the seat.
- No reply in 55 minutes: the timer self-wraps (L6) with the state file naming the step to resume at.
- Past 20% of the context at a natural stop: wrap with the state file naming the step to resume at.

## 8. This session's cost, with its basis

No agent tokens: the interview runs in the main session, as session 191's did for the requirements.

## 9. Not in this session

- Intake, G1 and the build of launcher-finds-pane.
- planned-wrap's design (Next 42 on PR #226).

## 10. Words

- **launcher**: `herdr_loop`, the script in a second herdr pane that reads the wrap's sentinel and types `/clear` and `/resume-session` into the watched pane.
- **pane**: one terminal split in herdr; `HERDR_PANE_ID` names the one a process runs in.
- **wrap**: a session's close: commit, push, then the sentinel the launcher reads.
- **engineer seat**: the person who answers and signs the design document's solution half.
- **unit**: one buildable slice of a feature's contract; `/sdlc execute` runs it as tasks.
