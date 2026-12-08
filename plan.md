# Session 206 plan: intake and G1 again for launcher-finds-pane

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop's launcher (`herdr_loop`, kit 0.24.0): it watches one herdr pane and restarts the Claude session there after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the repo's Claude pane itself, follows it to another pane, and starts from `/resume-session` or `/sdlc loop on` when none runs.
**Unit:** none: this session turns the re-signed pair into a contract again and passes G1 again; the units lf1 to lf4 come later.

## 1. The deliverable

`specs/launcher-finds-pane/contract.yaml` ready-green against requirements r15 and design r13, with a `Ready:` row in each document, then G1 passed again on it, committed and pushed to draft PR #233.

## 2. Where this sits

Backlog Next 44. Session 204 reopened the requirements for `/sdlc loop on` starting the launcher; session 205 signed requirements at r15 on r14 (`9cfa0e7`) and design at r13 on r12 (`d135408`). The contract and G1 from sessions 202 and 203 read the r8 pair, so both run again. The build (Next 43) follows.

## 3. The steps

1. This plan, commit.
2. `/sdlc intake docs/features/launcher-finds-pane.md`, I1 to I2: the seat roster, then the pair read for refusals and stops. A refusal parks the pair and ends this session's intake.
3. I3 to I4: author the contract again, every field from its one source in the pair.
4. I5: each unit's `done_means` shown; the user answers keep, change or strike per unit.
5. I6 to I7: write, validate to ready-green (5 tries at most), add the two `Ready:` rows; commit with `Contract: launcher-finds-pane`, push.
6. `/sdlc g1 launcher-finds-pane`: lint and model, then the 11 review items as one list with recommended answers; sign only after the user's yes.
7. Commit, push to #233, take `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

The per-unit answers at I5, a refusal or stop at I2, and the G1 review list.

## 5. Where Claude goes on alone, and by what rule

Authoring the contract, the validate loop, the rows, the G1 lint and model runs, the commits and pushes: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

- Each unit, lf1 to lf4: keep (recommended, as the signed design reads), change or strike.
- The 11 G1 items: the drafted readings (recommended: as drafted, each checked against contract, terms and design first).

## 7. What could go wrong, already ruled

- A ready-check gap or an OPEN mark at I2: the pair parks; the seat fixes it through its own run, then intake runs again.
- A TC010/TC011 (a term not ratified): fork the term or drop the ref, never ratify to turn green.
- A G1 edge left open: it goes on the backlog; the build waits until G1 lists none open.
- Past 20% of the context at a natural stop: wrap with this plan's step named.

## 8. This session's cost, with its basis

No agent tokens: intake and G1 run in the main session, as sessions 202 and 203 did.

## 9. Not in this session

- The build, lf1 to lf4 (Next 43).
- planned-wrap's design (Next 42 on PR #226).

## 10. Words

- **intake**: the G0 venue (gate 0): `/sdlc intake` turns a signed requirements and design pair into a task contract.
- **contract**: `specs/{id}/contract.yaml`, the task's fixed terms; development starts only from one that validates ready-green.
- **ready-green**: `taskcontract validate --profile ready` exits with no diagnostic.
- **`Ready:` / `Parked:` row**: the line intake adds to each document's revision table when it writes the contract, or refuses to.
- **PO seat / engineer seat**: who answered and signed the requirements half / the design half.
- **G1**: the gate after intake: lint, model and an 11-item human review of the contract.
