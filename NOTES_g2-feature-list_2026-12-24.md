# G2 feature list, for the user to strike

Status: proposed 2026-12-24 (after session 263), not ruled. Backlog Next 51.
Source: `docs/gates/G2-design-architecture.md`, whose five conditions are
only specified. What survives the strike goes into G2's feature document
through its own interview.

## What stands today

- `/sdlc execute` proves each unit red with `workflows/tools/prove.py`. The
  proof stays in a scratch folder, and the task's status in
  `.sdlc/progress/`, which git ignores. No commit shows that a unit was red.
- The task order is shown and not enforced (`taskcontract/data/tasks.yaml`):
  a unit can go green with no red proof.
- `prove.py` wants every test to fail, so a test that pins today's behavior
  has no path. The session built `le3-pins` outside the team for that reason
  (backlog Next actions 43).
- The kit declares no component, and the engine declares two, neither a hard
  core. The engine has no boundary schema. The kit has its own JSON schemas.

## The list

| # | Condition | Feature | Claude's pick |
|---|---|---|---|
| F1 | G2.5 | A committed red record for each unit: the tests that ran, that each failed, and the hash of the test file | keep |
| F2 | G2.5 | A refusal: a unit's `green` task cannot start while its red record is absent or stale | keep |
| F3 | G2.5 | Coverage: each check of the unit (`SC1.1`) has at least one test, and a check with none is named | keep |
| F4 | G2.5 | Declared pins: a test that passes today is allowed when the unit lists it as a pin and a mutation proves it | keep |
| F5 | G2.3 | A design review: a named person answers the page's 7 items, recorded as G1.3's review is | keep |
| F6 | G2.4 | Trust boundaries declared, or declared none: each has a threat model, and each abuse case has a test | keep |
| F7 | G2.2 | Public surfaces declared, or declared none: each has a committed baseline before the code | keep |
| F8 | G2.1 | A design-level model that TLC or the P checker passes, for each hard core | strike for now |
| F9 | all | The venue: `/sdlc g2 {id}`, `g2-check`, the tree's lines and an exempt list, each as G1 has it | keep |
| F10 | G2.5 | Check ids stay `SC1.1`, in the contract | keep |

F8: neither repo has a hard core. With F8 struck, no hard core reads `done`,
and a declared one reads `to do`, so the gate stays shut until F8 is built.

## What the list changes in ratified text

- F2 moves the red run from the whole feature to the unit. The page wants
  every suite red before any code. The kit writes a unit's tests after the
  units it depends on are built.
- F4 amends "zero criterion tests pass" on the page: a declared pin passes.
- F10 amends ADR 0011, which fixes `REQ-<task>-<nnn>` ids in a
  `criteria.yaml`. No contract in this repo has either.

## Order

One feature, F1 to F4 first with F9 and F10, then F5, then F6 and F7. The
red run comes first because `prove.py` already does most of it, and each
unit that the team builds goes through it.
