# Session 184 plan: session-loop-sidebar's intake

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** session-loop-sidebar: each loop's position, strike count, waiting state and stop reason show in herdr's sidebar.
**Unit:** none yet. This session takes the signed pair in and writes its contract.

## 1. The deliverable

`specs/session-loop-sidebar/contract.yaml`, ready-green, with a `Ready:` row in both documents.

## 2. Where this sits

Backlog Next 35. The requirements are signed at r3 (merged, PR #186), the design at r4 (PR #187, open). G1 follows the intake, then the build and kit 0.24.0.

## 3. The steps

1. Grade the loop's restart 2 in the receipt (done: PASS; PR #188 merged).
2. Read the pair against intake's refusals (done: no OPEN mark, no gap, each check in one unit, both signed, not stale).
3. Draft the contract in a scratch root and check it (done: ready-green, lang-green, vocab-green with the split of section 6).
4. The engineer seat rules the split of section 6 and signs the design again.
5. Ratify the three terms, write the contract, add the `Ready:` rows, open the PR.

## 4. Where Claude stops for the user

Step 4, one stop for all of section 6; then the PR's review, G1.3's 11 items and the build's opt-in.

## 5. Where Claude goes on alone, and by what rule

Every step after the ruling: no approval stands before the PR review (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

`sb1-sidebar-tokens` holds seven checks in six sketch entries (`SC1.1+SC1.2, SC1.3, SC3.1, SC3.2, SC3.3, SC4.1`). A contract unit holds one to three (`taskcontract/schemas/task-contract.schema.json:99`), and `+` joins two, so one unit carries six checks at most. Recommended: split sb1 at its own seam, SC3's stops.

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `sb1-sidebar-tokens` | SC1.1+SC1.2, SC1.3, SC4.1 | The launcher reports `$sdlc_position` and `$sdlc_strikes`, and removes the loop's tokens at loop off. | All automated, through a fake `run` and clock in `tests/test_herdr_loop_sidebar.py`; SC1.3 pins that every report names only the launcher's own pane or that pane's space, source sdlc-loop, and that no `report-agent` is sent | none |
| `sb2-sidebar-stops` | SC3.1, SC3.2, SC3.3 | The launcher reports each stop in `$sdlc_status`, and removes the loop's tokens at start. | All automated, in the same file; SC3.1 adds the space's `$sdlc_loop` at the session-exited stop; SC3.2 adds the poll after `loop.json` goes; SC3.3 adds an old `self-wrap` or `pick` sentinel set aside at start | none |
| `sb3-sidebar-waiting` | SC2.1, SC2.2, SC4.2 | unchanged | unchanged (the release unit) | none |

With it, in the design: Order reads sb1, sb2, sb3 (sb1 lays down the token reporter, its change-only rule and loop off's clear; sb2 adds the stops and the clear at start; sb3 reuses all of it, and its manual receipt needs sb1's running and sb2's stopped states); the manual receipt in Risks and the release unit in Decision 6 read sb3; the cost reads three units, about 1M agent tokens in all.

Not recommended, two units at about 700K: sb1 `SC1.1+SC1.2, SC3.1+SC3.2, SC3.3+SC4.1` and sb2 `SC1.3, SC2.1+SC2.2, SC4.2`. It is valid, but sb1 keeps six checks, which the three-entry limit exists to stop.

Also: ratify the requirements' three terms `sidebar-entry`, `waiting-state` and `stop-reason` in their signed words (the contract's `entities` names them), and I5's answers: keep each unit, its scope, order and tests, seat `user`.

## 7. What could go wrong, already ruled

- No reply in 55 minutes: the loop's self-wrap. The checked draft contract stays in `RECEIPT_session-loop-sidebar-intake_2026-11-30/` (untracked).
- PR #187 merges first: this branch holds its commits; the PR goes to `main`.

## 8. This session's cost, with its basis

No agent tokens: the intake runs in the main session.

## 9. Not in this session

- The check before signing that would have found this: a unit of more than three sketch entries (the fifth time intake has found one; `docs/backlog.md`, Next 30 and G1's edges).
- G1 of session-loop-sidebar, and the build.

## 10. Words

- **pair**: a feature's requirements document and its design document.
- **sketch entry**: one line of a contract unit's `acceptance_sketch`, holding one check or two joined by `+`.
- **intake**: the flow that reads a signed pair and writes its contract.
- **seat**: the person who answers for a document; here the user holds both.
