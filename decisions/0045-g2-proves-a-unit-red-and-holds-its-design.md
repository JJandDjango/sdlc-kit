# 45. G2 proves a unit red and holds its design

Status: accepted
Date: 2026-12-27

## Context

G2's page holds five conditions: design-level model checking (G2.1),
baseline locks (G2.2), a person's review of the decision records (G2.3),
threat models (G2.4) and the spec suite's red run (G2.5). The page ratified
them on 2026-07-24, and none was built. It left their venue and their
records to the enforcement pass. `prove.py` already proved a test file red,
but its proof stayed in a scratch folder, and a task's status stays in the
progress files, which git ignores. No commit showed that a unit was red
before its code.

The request is the pair `docs/features/g2-design-architecture.md` and
`docs/features/g2-design-architecture.design.md`.

Bound by: the progress file is local (0024, 0031); a gate may refuse a
task, and a person signs a review (0038); baselines live in
`specs/baselines/` (0010); the hard-core criteria (0007); and the contract
schema, which the feature leaves at 1.5.0.

Alternatives rejected: a red run of a whole feature at once (the red run
goes unit by unit); `criteria.yaml` and `REQ-` ids (a check already has an
id in its contract); a design-level model check now (struck for now: a
declared hard core reads `to do`); a list of public contracts derived by a
tool (the kit ships no tool that reads one from code); and an agent's
signature on a design review.

## Decision

- **G2 reads committed records.** The red record and the design review stand
  in `.sdlc/g2/{contract}.yaml`, in a `records` list that only grows.
  `prove.py --record` writes a red record after a run that holds, and
  `g2-record review` writes a review on a named person's word. The last
  record of a unit, or of G2.3, counts. A red record counts while its test
  file holds the record's hash, with CRLF read as LF.
- **A unit is red on failed assertions.** Each test of the unit's run fails
  on an assertion, but for a behavior pin. A behavior pin passes before the
  code and has one mutation that makes it fail. Each check of the unit has a
  test or a manual receipt.
- **A person declares.** `specs/boundaries.yaml` lists the trust boundaries
  and the public contracts, and an empty list says none. Threat models stand
  in `specs/threats/`, and baselines in `specs/baselines/`.
- **G2 refuses in two places.** While one of G2.1 to G2.4 is not `done`,
  `progress start` and `done` refuse each task of the feature, after G1's
  refusal. A `green` task also waits on a current red record. G2.5 shows and
  never counts for `g2-check`'s exit code.
- **G2 is active by feature**, as G1 is: `active_gates` lists `G2`, and
  `g2.exempt` does not name the feature. A contract of origin `g8-escape` or
  `g9-maintenance` has no G2.
- **The venue is `/sdlc g2 {id}`.** It asks a person G2.3's 7 items, one at
  a time, and ends on whether the design has passed.

This amends 0011: a criterion is a check of the contract and keeps its id,
such as `SC1.1`, with no `REQ-` id and no `criteria.yaml`.

This amends 0031: the sentence that no gate, check, audit or hook reads the
progress files no longer holds. G2.5 reads from them whether a unit is done.

This amends 0038 in the same way: its gates do not read the progress file,
and G2.5 does. The progress file stays local (0024), and no refusal of G2
rests on what G2.5 reads there.

## Consequences

- `g2-design-architecture` carries the change in six units, `gd1-red-record`
  to `gd6-venue-release`, as kit 0.28.0.
- The kit turns G2 on for itself in the release unit. Its exempt list names
  the features that started before the gate, this one included.
- The kit declares one public contract, `file-schemas`, with a copy of
  `taskcontract/schemas/` as its baseline. It declares one trust boundary,
  `declared-commands`, with no threat model yet: the first feature that
  touches one of its files writes the model.
- A unit is committed with its red record, so a commit shows that the unit
  was red before its code.
- Harder: a person writes the declarations and the threat models and signs a
  review; a new revision of a feature document needs a new review, once
  intake has written the `Ready:` row that names it; and a change to a unit's
  test file needs a new red run until the unit is done.
- G2.1 has the refusal alone: a hard core in scope stops the feature until
  the model check is built.
- A baseline is only looked for. Comparing it with the code is G4.5's work,
  and protecting the records from the agent that writes code is G4.6's.
