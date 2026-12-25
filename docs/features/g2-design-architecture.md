| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-24 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-24 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 62 findings (CL006 50, CL008 12); ready checks 1 to 8: 0 OPEN |
| 2026-12-24 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-24 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-24 | intake | r5: Ready: contract `g2-design-architecture` validates ready-green, derived from r3; the PO seat (Johnathan Hyden) signed the request half at r3 (r4) |

# g2-design-architecture - The design locked and each unit proven red before its code

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `g2-design-architecture`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As a developer, I want a design gate, so that before a unit's code is written its design has been reviewed, its trust boundaries and public contracts are fixed, and each of its tests is known to fail without that code.

## Description

`[PO seat · authored]`

G2, the design gate, takes four of its five conditions into force, and the red run (G2.5) comes first. A red run that holds leaves a committed red record: the tests that ran, that each failed, and the hash of the test file. A unit's `green` task cannot start without a current one. Each check of the unit, such as SC1.1, needs a test. A test that passes before the code is allowed only when the unit's test list declares it a behavior pin and a mutation makes it fail. Before a feature's first task, a named person reviews the design against G2.3's 7 items. Each trust boundary has a threat model whose abuse cases are checks of the contract (G2.4), and each public contract has a committed baseline (G2.2); a repository may declare none of either. `/sdlc g2 {id}` is the venue, `g2-check` reads the verdict, the tree shows each condition, and an exempt list leaves out the features whose work started before the gate.

## Background

`[PO seat · authored]`

In session 263 (2026-12-24) the user ranked the gates that are only specified above every other backlog feature, in order from G2 (`docs/backlog.md`, Next 51). G2's page ratified its five conditions on 2026-07-24, and none is built. In session 264 the user ruled the feature list (`NOTES_g2-feature-list_2026-12-24.md`): nine features kept, and F8, a design-level model check, struck for now. The red run comes first because `prove.py` already does most of it. Its proof stays in a scratch folder, and a task's status in `.sdlc/progress/`, which git ignores, so no commit shows that a unit was red. loop-edges' `le3-pins`, whose tests pin what the code does today, was built outside the team for want of a path (Next actions 43).

### Existing behavior touched

1. `prove.py` without `--mutations` holds red when every pytest test fails on an assertion, or when another command exits 1. A test that passes, is skipped or ends on another error fails the run. It writes nothing outside its scratch folder. Source: `workflows/tools/prove.py:10-11`, `:21-25`, `:226-244`. Regression check: SC1.3.
2. Nothing enforces the order of a unit's seven tasks. The one refusal is G1's, on a task's start and on a done: `{unit} cannot start: G1 has not passed for {feature}`. Source: `taskcontract/data/tasks.yaml:1-6`; `taskcontract/progress.py:243-255`. Regression check: SC5.2.
3. The QA verifier reads a test that asserts only what the code does today as a defect. Source: `workflows/qa-verifier.js:134`; backlog Next actions 43. Regression check: SC2.3.
4. QA's test list names the check each test proves, and no script reads the list for a check that has no test. Source: `workflows/qa.js:40`, `:102`. Regression check: SC2.1.
5. `/sdlc g1` ends a passed gate on `G1 has passed for {id}. Next step: the first unit's approve-tests.` Source: `skills/sdlc/flows/g1.md:64`. Regression check: SC5.1.
6. The tree shows G2 as the inactive next gate after an active G1, its five conditions `to do`. A feature that `g1.exempt` names prints as under G0 alone. Source: `taskcontract/tree.py:48-59`; `taskcontract/data/gates.yaml:35-43`. Regression check: SC5.3.

## Success criteria

`[PO seat · authored]`

- SC1: No code of a unit is written before its tests are proven red, and the proof is committed with the unit.
- SC2: Each check of a unit has a test, and a test that passes before the code stands only as a behavior pin that a mutation makes fail.
- SC3: Before a feature's first task starts, a named person has reviewed its design against G2.3's 7 items.
- SC4: Before a feature's first task starts, each trust boundary it touches has a threat model, and each public contract it touches has a committed baseline.
- SC5: One command takes a feature through G2, and the tree shows each of its five conditions as the gate reads it.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No design-level model check (F8, Next actions 47): a declared hard core reads `to do` at G2.1 and keeps G2 shut for the features that touch it.
- No red run of a whole feature at once: the red run goes unit by unit (F2).
- No `criteria.yaml` and no `REQ-` ids: a check keeps its id, such as SC1.1, in the contract (F10).
- No agent signs a design review: an agent may draft a reading of an item, and only a person signs.
- No bundled tool that extracts or compares a public contract, and no comparison with its baseline: that is G4.5's.
- No lock on a red record, a threat model or a baseline against the agent that writes the code: that is G4.6's.
- No G2 for a feature whose first task started before the gate: the exempt list names each one.

## Prerequisites

`[PO seat · authored]`

- `prove.py`, which proves a test file red and mutations caught (`workflows/tools/prove.py`): exists.
- G2's page, with its five conditions and G2.3's 7 items (`docs/gates/G2-design-architecture.md`): exists.
- G1's venue, records, exempt list and refusal, the pattern for G2's (`taskcontract/g1.py`, ADR 0038): exists.
- A record of hard cores (`specs/components.yaml`): exists.
- A home for baselines (`specs/baselines/`, ADR 0010): exists.
- A declaration of trust boundaries and public contracts, and a home for threat models: missing; owner: this feature, in its design.
- A person to sign a design review (the user): exists.
- Kit 0.27.1 released, before this feature's own release: missing; owner: the user, PR #331.

## Acceptance criteria

`[PO seat · authored]`

### Checks

SC1: No code of a unit is written before its tests are proven red, and the proof is committed with the unit.
- SC1.1: verify that a unit's commit holds its red record, which names the test file, the file's hash, each test that ran and that each one but a behavior pin failed.
- SC1.2: verify that a start or a done of a unit's `green` task is refused with message 1 while the unit has no red record, and with message 2 while its test file no longer matches the record's hash.
- SC1.3: verify that a red run with no test, or with a test that is skipped or fails on anything but an assertion, leaves no red record, as `prove.py` reads such a run today.

SC2: Each check of a unit has a test, and a test that passes before the code stands only as a behavior pin that a mutation makes fail.
- SC2.1: verify that a unit with a check that its test list gives neither a test nor a manual receipt gets no red record, and message 3 names the check.
- SC2.2: verify that a test that passes before the code is accepted when the test list declares it a behavior pin and a mutation makes it fail, and the red record marks it as a behavior pin.
- SC2.3: verify that a test that passes before the code with no such declaration leaves no red record and prints message 4, and a behavior pin that no mutation makes fail prints message 5.

SC3: Before a feature's first task starts, a named person has reviewed its design against G2.3's 7 items.
- SC3.1: verify that the design review asks a person each of G2.3's 7 items, one at a time, and records the person's name, the seat and the revisions the contract was derived from.
- SC3.2: verify that an item left unchecked shows message 6 under G2.3, which reads failed until a later review checks every item.
- SC3.3: verify that a design review of older revisions than the contract's counts as absent, and G2.3 then reads to do.

SC4: Before a feature's first task starts, each trust boundary it touches has a threat model, and each public contract it touches has a committed baseline.
- SC4.1: verify that G2.4 fails with message 7 for a trust boundary in the feature's scope with no threat model, and with message 8 for an abuse case that names no check of the contract.
- SC4.2: verify that G2.2 fails with message 9 for a public contract in the feature's scope with no committed baseline.
- SC4.3: verify that a repository that declares no trust boundary and no public contract passes G2.4 and G2.2, and one with a declaration absent fails that condition with message 10 or 11.

SC5: One command takes a feature through G2, and the tree shows each of its five conditions as the gate reads it.
- SC5.1: verify that `/sdlc g1` names `/sdlc g2 {id}` as the next step where G2 is active, and `/sdlc g2 {id}` ends on message 13 when G2.1 to G2.4 read done, else on message 14.
- SC5.2: verify that a start or a done of any task is refused with message 12 while one of G2.1 to G2.4 is not done, and that G1's refusal comes first, word for word as today.
- SC5.3: verify that the tree shows an active G2 with its five conditions and the messages of each that failed, and that a feature on the exempt list, or a repository with no active G2, prints as today.

### Error messages, verbatim

1. `{unit} cannot start green: it has no red record; prove its tests red first` (SC1.2)
2. `{unit} cannot start green: {file} changed after its red record; prove its tests red again` (SC1.2)
3. `G2.5: check {check} of {unit} has no test and no manual receipt` (SC2.1)
4. `G2.5: {test} passes before the code and is not declared a behavior pin` (SC2.3)
5. `G2.5: no mutation makes the behavior pin {test} fail` (SC2.3)
6. `G2.3: item {n} {item} is unchecked in {section}` (SC3.2)
7. `G2.4: trust boundary {boundary} has no threat model` (SC4.1)
8. `G2.4: abuse case {case} of {boundary} names no check` (SC4.1)
9. `G2.2: public contract {contract} has no committed baseline` (SC4.2)
10. `G2.4: no trust boundary is declared; declare each one, or declare none` (SC4.3)
11. `G2.2: no public contract is declared; declare each one, or declare none` (SC4.3)
12. `{unit} cannot start: {condition} has not passed for {feature}` (SC5.2)
13. `The design of {id} has passed G2. Next step: the first unit's approve-tests.` (SC5.1)
14. `The design of {id} has not passed G2. Fix each line above, then run /sdlc g2 {id} again.` (SC5.1)

## Decisions and open questions

`[PO seat · authored]`

- Ruled by the user (session 264, issues #346 and #347): F1 to F7, F9 and F10 are kept, and F8 is struck for now. The build order is F1 to F4 with F9 and F10, then F5, then F6 and F7.
- Origin: a feature, not a bug fix (Claude's recommendation on issue #348, taken by the PO seat's delegation).
- Three rulings of the list change ratified text: the red run goes by unit, not by feature (F2, the page's G2.5); a behavior pin passes before the code (F4, the page's "zero criterion tests pass"); and a check keeps its SC id (F10, ADR 0011).
- Found in this interview: F7 also changes ratified text. G2.2 says the list of surfaces is "mechanically derived, not hand-declared"; F7 has a person declare each public contract, or none. G2.3's item 5 is where a person catches one left out.
- Drafted by Claude, a change to G2.5's coverage clause: a check that the test list proves by a manual receipt counts as covered. Units such as launcher-finds-pane's lf3 and lf4 need a live run that no test can make.
- Drafted by Claude, a change to G2.5's "fail or error - both count": only a failed assertion is red, as `prove.py` reads a pytest run today. For a test command the kit cannot read test by test, exit 1 is red, and the record holds the file's one result.
- Drafted by Claude: G2.1 to G2.4 refuse a feature's first task, not `green` alone, so a design finding comes back before any test is written. G2.5 refuses `green` alone, since a unit's red run needs its tests.
- Drafted by Claude: a unit's red record is held to its test file's hash until the unit is done. A later unit may change that file, and the done unit stays done.
- Drafted by Claude: the exempt list names each feature whose first task started before G2 is active, this one included, as G1's list did. A contract of origin `g8-escape` or `g9-maintenance` has no G2, as it has no G1.
- The word pin is ratified as a tool's version and settings, so F4's test takes the name behavior pin. The page's public surface is the ratified term public contract, and this document uses that name.
- Open, for the design: where the red record, the design review, the declarations and the threat models stand, and which command writes each.
- Open, for the design: `prove.py --mutations` first wants every test in the file to pass, so a file that holds red tests and behavior pins needs a way to prove the pins alone.

## Notes

`[PO seat · authored]`

- O2 to Q15 were drafted by Claude on the PO seat's "Go with all of your recommendations" (session 265, 2026-12-24); every drafted part is shown at the signature.

## Appendix

### Gherkin

`[PO seat · derived from r3]`

```gherkin
Scenario: SC1.1 The commit holds the red record
  Given a unit whose red run held
  When the unit is committed
  Then the commit holds its red record, which names the test file, the file's hash, each test that ran and that each one but a behavior pin failed

Scenario: SC1.2 Green waits for a current red record
  Given a unit with no red record, or one whose test file no longer matches the record's hash
  When a start or a done of its `green` task is recorded
  Then the call is refused with message 1 where there is no record, and with message 2 where the file changed

Scenario: SC1.3 A run that is not red leaves no record
  Given a red run with no test, or with a test that is skipped or fails on anything but an assertion
  When the run ends
  Then it leaves no red record

Scenario: SC2.1 A check with no test is named
  Given a unit with a check that its test list gives neither a test nor a manual receipt
  When the red run ends
  Then the unit gets no red record, and message 3 names the check

Scenario: SC2.2 A proven behavior pin is accepted
  Given a test that passes before the code, declared a behavior pin in the test list, and a mutation that makes it fail
  When the red run ends
  Then the test is accepted, and the red record marks it as a behavior pin

Scenario: SC2.3 An unproven pass is refused
  Given a test that passes before the code with no declaration, or a behavior pin that no mutation makes fail
  When the red run ends
  Then the unit gets no red record, and message 4 names the undeclared test or message 5 the behavior pin

Scenario: SC3.1 A person answers the 7 items
  Given a feature at its design review
  When the review runs
  Then it asks a person each of G2.3's 7 items, one at a time, and records the person's name, the seat and the revisions the contract was derived from

Scenario: SC3.2 An unchecked item fails G2.3
  Given a design review that leaves an item unchecked
  When G2.3 is read
  Then it shows message 6 and reads failed until a later review checks every item

Scenario: SC3.3 An older review counts as absent
  Given a design review of older revisions than the contract's
  When G2.3 is read
  Then the review counts as absent, and G2.3 reads to do

Scenario: SC4.1 A trust boundary needs a threat model with checks
  Given a trust boundary in the feature's scope with no threat model, or an abuse case that names no check of the contract
  When G2.4 is read
  Then it fails with message 7 for the trust boundary, or message 8 for the abuse case

Scenario: SC4.2 A public contract needs a baseline
  Given a public contract in the feature's scope with no committed baseline
  When G2.2 is read
  Then it fails with message 9

Scenario: SC4.3 None declared passes, nothing declared fails
  Given one repository that declares no trust boundary and no public contract, and one with a declaration absent
  When G2.4 and G2.2 are read
  Then the first passes both, and the second fails the condition with message 10 or 11

Scenario: SC5.1 G1 leads to G2, and G2 to the first unit
  Given a feature for which G2 is active
  When `/sdlc g1` passes, and then `/sdlc g2 {id}` runs
  Then the first names `/sdlc g2 {id}` as the next step, and the second ends on message 13 when G2.1 to G2.4 read done, else on message 14

Scenario: SC5.2 No task starts before the design passes
  Given a feature with one of G2.1 to G2.4 not done
  When a start or a done of any task is recorded
  Then the call is refused with message 12, and where G1 has not passed either, with G1's line first, word for word as today

Scenario: SC5.3 The tree shows G2
  Given one feature with G2 active, one on the exempt list, and a repository with no active G2
  When the tree is printed
  Then the first shows G2 with its five conditions and the messages of each that failed, and the other two print as today
```

### Terms

`[PO seat · authored]`

- red run: One run of a unit's tests before its code, which holds when each test but a behavior pin fails on an assertion.
- red record: The committed proof of a unit's red run: the test file, its hash, each test and its result.
- test list: The tests drafted for one unit, each with the check it proves, and the checks a manual receipt proves.
- behavior pin: A test that passes before the unit's code, that the test list declares, and that a mutation makes fail.
- mutation: One change to a line of code, made on a copy to see whether a test fails.
- manual receipt: The record of a live run by which a person or a session proves a check that no test can prove.
- design review: A person's pass over G2.3's 7 items against a feature's design document and its decision records, at the revisions its contract was derived from, signed with the name and the seat.
- trust boundary: A place where data or control passes between two parts, one of which does not trust the other.
- threat model: The threats to one trust boundary under the six STRIDE kinds, each with its abuse cases.
- abuse case: One way to misuse a trust boundary, which a check of the contract proves the system refuses.
- baseline: The committed copy of a public contract as it stood before the feature's code.
