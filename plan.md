# Session 203 plan: G1 for launcher-finds-pane

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop's launcher (`herdr_loop`, kit 0.24.0): it watches one herdr pane and restarts the Claude session there after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the repo's Claude pane itself, follows it to another pane, and starts from `/resume-session` when none runs.
**Unit:** none: this session runs the feature's G1; the units lf1 to lf4 come after it.

## 1. The deliverable

`/sdlc g1 launcher-finds-pane` ending on `G1 has passed for launcher-finds-pane`, its records committed and pushed to draft PR #230.

## 2. Where this sits

Backlog Next 40. Session 202 ran intake: the contract validates ready-green (`e85103c`) and each document's revision table carries a `Ready:` row. G1 has not run.

## 3. The steps

1. This plan, commit.
2. R1: validate the contract at the ready profile; `g1-check` says whether G1 is active.
3. R2: read the two declarations (`g1:` in `.sdlc/config.yaml`, `specs/components.yaml`).
4. R3 and R4: `g1-record lint` and `g1-record model` record G1.1 and G1.2.
5. R5 and R6: the 11 review items in one message, each with a drafted reading and its reason, and one signing question with name, seat and revisions filled in; on the user's yes, `g1-record review`.
6. R7: `g1-check`, the verdict.
7. Commit with `Contract: launcher-finds-pane`, push to #230, backlog Next 40 moved to the build, `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

Once, at R5 and R6: the user answers the 11 items and gives the word to sign. No agent answers an item or signs.

## 5. Where Claude goes on alone, and by what rule

R1 to R4, R7, the commits and the push: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

- The 11 items: checked or unchecked, each with the drafted reading shown.
- The signature: name and seat (recommended: Johnathan Hyden, seat `user`, as at session-loop-sidebar's G1).

## 7. What could go wrong, already ruled

- A declaration absent at R2: the flow stops and the user writes it; Claude proposes no value.
- G1.1 or G1.2 fails: a result, recorded; the review still runs, and the verdict names the fix.
- An unchecked item: recorded with its section; a gap goes on the backlog.
- Past 20% of the context at a natural stop: wrap with this plan's step named.

## 8. This session's cost, with its basis

No agent tokens: G1 runs in the main session, as session-loop-sidebar's did (session 185). The pair and contract read once, about 53 KB.

## 9. Not in this session

- The build of lf1 to lf4 (`/sdlc execute launcher-finds-pane {unit}`).
- planned-wrap's design (Next 42 on PR #226).

## 10. Words

- **G1**: the gate after intake: G1.1 lints the boundary schemas, G1.2 checks the hard cores' models, G1.3 is an 11-item human review of the requirements and design.
- **contract**: `specs/{id}/contract.yaml`, the task's fixed terms; development starts only from one that validates ready-green.
- **ready-green**: `taskcontract validate --profile ready` exits with no diagnostic.
- **`Ready:` row**: the line intake added to each document's revision table; it names the revision the G1 signature stands on.
- **declaration**: a person-written file G1 reads: boundary schemas in `.sdlc/config.yaml`, components in `specs/components.yaml`.
- **seat**: the role a signer answers as, one of the `intake-seat` term's values.
