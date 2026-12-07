# Session 202 plan: intake launcher-finds-pane

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop's launcher (`herdr_loop`, kit 0.24.0): it watches one herdr pane and restarts the Claude session there after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the repo's Claude pane itself, follows it to another pane, and starts from `/resume-session` when none runs.
**Unit:** none: this session turns the signed pair into a contract; G1 and the units lf1 to lf4 come later.

## 1. The deliverable

`specs/launcher-finds-pane/contract.yaml`, ready-green under `python -m taskcontract validate --profile ready`, with one `Ready:` row in each document's revision table, committed and pushed to draft PR #230.

## 2. Where this sits

Backlog Next 40. Requirements signed at r8 (PO seat), design signed at r8 against requirements r8 (engineer seat, session 201, `a28a1eb`). Intake has not run. `.sdlc/config.yaml` decides whether G1 follows.

## 3. The steps

1. This plan, commit.
2. `/sdlc intake docs/features/launcher-finds-pane.md`, I1 to I2: the seat roster, then the pair read for refusals and stops. A refusal parks the pair with one `Parked:` row each and ends the session's intake.
3. I3 to I4: scaffold and author the contract, every field from its one source in the pair.
4. I5: the unit graph and each unit's `done_means` shown; the user answers keep, change or strike per unit, and confirms the plan answers, the seats and the entities.
5. I6 to I7: write the contract, validate to ready-green (5 tries at most), add the two `Ready:` rows.
6. Commit with `Contract: launcher-finds-pane`, push to #230, take `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

The per-unit answers at I5 (intake requires a person's answer on each unit), and a refusal or stop at I2.

## 5. Where Claude goes on alone, and by what rule

Authoring the contract from the pair, the validate loop, the rows, the commits and the push: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

- Each unit, lf1 to lf4: keep (recommended, as the signed design reads), change or strike.
- The seats that answered (recommended: `user`, as at session-loop-sidebar's intake).

## 7. What could go wrong, already ruled

- A ready-check gap or an OPEN mark at I2: the pair parks; the seat fixes it through its own run, then intake runs again.
- A TC010/TC011 (a term not ratified): fork the term or drop the ref, never ratify to turn green.
- Past 20% of the context at a natural stop: wrap with this plan's step named.

## 8. This session's cost, with its basis

No agent tokens: intake runs in the main session, as session-loop-sidebar's did (`RECEIPT_session-loop-sidebar-intake_2026-11-30`).

## 9. Not in this session

- G1 for launcher-finds-pane (`/sdlc g1 launcher-finds-pane`), and the build.
- planned-wrap's design (Next 42 on PR #226).

## 10. Words

- **intake**: the G0 venue (gate 0): `/sdlc intake` turns a signed requirements and design pair into a task contract.
- **contract**: `specs/{id}/contract.yaml`, the task's fixed terms; development starts only from one that validates ready-green.
- **ready-green**: `taskcontract validate --profile ready` exits with no diagnostic.
- **`Ready:` / `Parked:` row**: the line intake adds to each document's revision table when it writes the contract, or refuses to.
- **PO seat / engineer seat**: who answered and signed the requirements half / the design half.
- **G1**: the gate after intake: lint, model and an 11-item human review of the contract.
