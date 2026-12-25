| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-24 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-24 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-24 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-24 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-24 | intake | r5: Ready: contract `g2-design-architecture` validates ready-green, derived from r3, against requirements r3; the engineer seat (Johnathan Hyden) signed the solution half at r3 (r4) |

# g2-design-architecture - The design locked and each unit proven red before its code

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/g2-design-architecture.md` · contract: `g2-design-architecture`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `taskcontract/g2.py` (new): who G2 is active for, the red record's writer, the design review's writer, the readers of G2.1 to G2.5, and `g2-check`.
- `taskcontract/g1.py`: `last_record`, `_existing` and `_write` take the gate's folder, G1's by default; no G1 line changes.
- `taskcontract/__main__.py`: `g2-record review` and `g2-check`.
- `taskcontract/progress.py`: message 12, then messages 1 and 2, after G1's refusal.
- `taskcontract/tree.py`: an active G2 read as an active G1 is, with G2's exempt list and problem lines.
- `taskcontract/data/g2-items.yaml` (new): G2.3's 7 items. `taskcontract/data/gates.yaml`: the `DA` codes of G2's conditions. `taskcontract/data/tasks.yaml`: its note on refusals.
- `taskcontract/schemas/boundary-declaration.schema.json` and `taskcontract/schemas/threat-model.schema.json` (both new).
- `workflows/tools/prove.py`: `--list`, `--unit` and `--record`.
- `workflows/qa.js` and `workflows/qa-verifier.js`: behavior pins and manual receipts in the test list, and the recorded red run.
- `skills/sdlc/flows/g2.md` (new), `skills/sdlc/flows/g1.md` (its last line), `skills/sdlc/flows/execute.md` (E2 to E5 and E8), `skills/sdlc/SKILL.md` (the dispatch).
- `specs/boundaries.yaml` and `specs/baselines/schemas/` (both new): the kit's own declaration and its first baseline.
- `.sdlc/config.yaml`: `G2` under `active_gates`, and `g2.exempt`.
- `docs/usage/g2.md` (new), `docs/usage/g1.md`, `docs/gates.md`, `docs/gates/G2-design-architecture.md`, `docs/conventions/prove-py.md`, `SDLC.md`, `README.md`, and `decisions/0045-g2-proves-a-unit-red-and-holds-its-design.md` (new).
- `tests/test_g2_red_record.py`, `tests/test_g2_green.py`, `tests/test_g2_review.py`, `tests/test_g2_declarations.py`, `tests/test_g2_tree.py` and `tests/test_g2_release.py` (all new).
- `tests/test_g1_flow.py`, `tests/test_g1_release.py` and `tests/test_g1_tree.py`: the lines that pin G1's next step and an inactive G2 in this repository.
- `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.28.0, from `gd6-venue-release`.

### Out of scope

- The engine repository: it takes G2 when it pins a kit release that carries it. From the requirements, confirmed.
- `workflows/developer.js` and `workflows/dev-verifier.js`: the Developer still never reads the tests, and the Dev verifier's grade is unchanged.
- `workflows/tools/task.py`: it already keeps the whole draft, and its `start` already prints the line of a refused `progress start`.
- `prove.py` with none of the three new options: each call reads and prints as today.
- `skills/sdlc/templates/`: a new consumer starts with no G2 and turns it on by hand, as with G1.
- The vocabulary: intake drafts the requirements' eleven terms; the build writes no term.

### Interfaces

**The test list.** QA returns it in its draft. The Orchestrator writes it to `{scratch}/test-list.json`, so the script reads the list that the QA verifier approved:

```json
{"tests": [
   {"name": "test_sc1_1_report_ends", "checks": ["SC1.1"]},
   {"name": "test_sc1_2_line_unchanged", "checks": ["SC1.2"],
    "pin": {"file": "herdr/herdr_loop.py", "old": "print(line)", "new": "print(line + '.')"}}],
 "receipts": [{"check": "SC3.1", "receipt": "a live run on the kit machine"}]}
```

A test with a `pin` is a behavior pin, and `pin` is its one mutation. `checks` may be empty, for a test of `done_means` alone. The draft keeps its free-text `proves` beside them, which seven team tests use.

**The red run.**

```
python workflows/tools/prove.py --scratch DIR --test PATH [--at REV]
    [--list FILE --unit {contract}/{unit} [--record]]
```

QA runs it with `--list` and `--unit`, so a missing test shows before the hand-off. The QA verifier adds `--record`. `--list` and `--unit` go together, `--record` needs both, and none of them goes with `--mutations`. The run, in order:

1. It reads the unit's checks: each `SC{n}.{m}` in the unit's `acceptance_sketch`. With none it prints message 15 and runs nothing.
2. It runs the file once. Each behavior pin must pass, and every other test must fail on an assertion. A test that is skipped, or that fails on anything else, fails the run as today.
3. For each behavior pin it applies the mutation, runs the file and restores it. The pin's own test must fail in that run. A run that breaks before the tests start (a syntax error, a failed import) catches nothing.
4. It reads coverage: a check counts when a test that ran names it, or a manual receipt does.

Each message goes to stderr on its own line, and all of them print in one run. stdout stays one JSON line, with three new keys:

```json
{"ok":false,"scratch":"C:/t/s","red":{"summary":"1 failed, 1 passed","red_ok":false,"log":"logs/red.log"},
 "pins":[{"name":"test_sc1_2_line_unchanged","applied":true,"caught":true,"log":"logs/pin-1.log"}],
 "messages":["G2.5: check SC2.1 of le1-launcher has no test and no manual receipt"],"record":null}
```

`record` is `.sdlc/g2/{contract}.yaml` when the run wrote one. The exit codes stay: 0 the red run holds, 1 it does not, 2 usage, 254 nothing started. A list that cannot be read, and `--record` for a feature G2 is not active for, exit 2 with one line:

```
prove.py: cannot read the test list {file}: {reason}
prove.py: {contract}: G2 is not active
```

A declared behavior pin that fails on an assertion at the base commit is an ordinary red test, and the record says so. Under a test command that the kit cannot read test by test, the file has one result, and a behavior pin gets message 5, since no run can show it alone.

**The record file**, `.sdlc/g2/{contract}.yaml`, committed; its `records` list only grows, and the last record of a unit, or of G2.3, wins:

```yaml
records:
  - condition: G2.5
    at: "2026-12-26T10:12:44Z"
    head: 3f2a1b0
    unit: le1-launcher
    base: 3f2a1b0
    file: tests/test_loop_edges_launcher.py
    sha256: 9c1e...
    tests:
      - {name: test_sc1_1_report_ends, checks: [SC1.1], result: red}
      - {name: test_sc1_2_line_unchanged, checks: [SC1.2], result: behavior pin, mutation: {file: herdr/herdr_loop.py, old: print(line), new: print(line + '.')}}
    receipts:
      - {check: SC3.1, receipt: a live run on the kit machine}
  - condition: G2.3
    at: "2026-12-26T09:40:02Z"
    head: 3f2a1b0
    by: Johnathan Hyden
    seat: engineer
    requirements: r3
    design: r3
    items:
      - {n: 1, name: Why articulated, checked: true}
      - {n: 6, name: Structural rules have teeth, checked: false, section: Constraints}
```

**The declarations**, `specs/boundaries.yaml`. An empty list says none; an absent key, or an absent file, gives message 10 or 11:

```yaml
version: 1
trust_boundaries:
  - id: payment-webhook
    paths: [src/webhook/]
    threat_model: specs/threats/payment-webhook.yaml
public_contracts:
  - id: orders-api
    paths: [api/openapi.yaml]
    baseline: specs/baselines/openapi.yaml
```

`threat_model` and `baseline` may be left out until a feature touches the entry. An entry is in scope when one of its `paths` overlaps one entry of the contract's `scope`, by G1.2's rule (`taskcontract/g1.py:625`).

**A threat model**, `specs/threats/{boundary}.yaml`. Each of the six STRIDE kinds stands once, with its abuse cases or with the reason it has none:

```yaml
version: 1
boundary: payment-webhook
threats:
  - kind: tampering
    abuse_cases:
      - {id: AC1, case: a caller changes the amount of a payment, check: apply-discount/SC2.1}
  - kind: repudiation
    none: the gateway keeps a signed log of each call
  # spoofing, information disclosure, denial of service and elevation of privilege follow
```

`check` names `{contract}/{check}`, a check of any contract under `specs/`. It resolves when that contract stands and one of its units names the check.

**The commands.**

```
$ python -m taskcontract g2-record review {id} --by "{name}" --seat {seat} --checked 1,2,3,4,5,7 --unchecked 6="Constraints"
G2.3: item 6 Structural rules have teeth is unchecked in Constraints
recorded: .sdlc/g2/apply-discount.yaml

$ python -m taskcontract g2-check apply-discount
apply-discount: DA301 G2.3: item 6 Structural rules have teeth is unchecked in Constraints
apply-discount: G2.1 done, G2.2 done, G2.3 failed, G2.4 done, G2.5 to do
```

`g2-record review` takes the options, the refusals and the exit codes of `g1-record review`, and with every item checked it prints `G2.3: the review checks all 7 items`. `g2-check` exits 0 when G2.1 to G2.4 read `done`, with `g2-green: {id}` as its first line; 1 when they do not; and 2 with `{id}: G2 is not active`, or on a call it cannot use. G2.5 shows and never counts, since a unit's red run comes after its first task. `--json` gives G1's envelope.

| Condition | `done` | `failed` | `to do` |
| :-- | :-- | :-- | :-- |
| G2.1 | no hard core in scope | never | a hard core in scope, or `specs/components.yaml` absent |
| G2.2 | each public contract in scope has its baseline in `HEAD`, or none is in scope | `DA201` message 9, `DA202` message 11 | never |
| G2.3 | the last review at the current revisions checks all 7 items | `DA301` message 6 | no review at the current revisions |
| G2.4 | each trust boundary in scope has a threat model whose abuse cases resolve, or none is in scope | `DA401` message 7, `DA402` message 8, `DA403` message 10 | never |
| G2.5 | each unit has a red record whose hash holds, or a red record and the unit is done | `DA504` message 15 | a unit has neither |

`DA501` to `DA503` are messages 3 to 5, which only the red run prints.

**The refusals** of `taskcontract progress start` and `done`, in order: the config's own line, G1's line, message 12 for the first of G2.1 to G2.4 that is not done, then for the `green` task messages 1 and 2. Exit 2, nothing written:

```
le1-launcher cannot start: G2.3 has not passed for loop-edges
le1-launcher cannot start green: it has no red record; prove its tests red first
le1-launcher cannot start green: tests/test_loop_edges_launcher.py changed after its red record; prove its tests red again
```

**The tree**, under an active G2:

```
  apply-discount/G2 Design / Architecture [failed]
    apply-discount/G2/G2.1 Design-level model checking [done]
    apply-discount/G2/G2.2 Breaking-change baseline lock [failed]
      - G2.2: public contract orders-api has no committed baseline
    apply-discount/G2/G2.3 ADR review [done] by engineer at r5, design r4
    apply-discount/G2/G2.4 Threat-model existence [done]
    apply-discount/G2/G2.5 Spec-suite red run [to do]
  apply-discount/G3 Implementation [to do] inactive
```

A file that cannot be read counts as absent, and the tree adds one line for it in G1's form: `unreadable g2.exempt: .sdlc/config.yaml ({reason})`, `g2.exempt names no feature: {entry}`, `unreadable boundary declaration: specs/boundaries.yaml ({reason})`, `unreadable threat model: {path} ({reason})`, `unreadable record: .sdlc/g2/{id}.yaml ({reason})`.

**The venue**, `/sdlc g2 {id}`, in the shape of `/sdlc g1`: check the contract and that G2 is active; show `g2-check`'s lines, and the form of `specs/boundaries.yaml` under message 10 or 11; ask the 7 items one at a time, in the page's words, with the design's decision records and the five significance triggers beside them; ask for the name, the seat and the word to sign; record the review; read `g2-check`. Once G2 is active, every end of the flow shows its lines and closes on message 13 or message 14. `/sdlc g1` ends a passed gate on the first line where G2 is active, and on the second, as today, where it is not:

```
G1 has passed for {id}. Next step: /sdlc g2 {id}.
G1 has passed for {id}. Next step: the first unit's approve-tests.
```

**`/sdlc execute`.** E2 runs `g2-check` and holds whether G2 is active; where it is not, each step runs as today. Where it is: E3 and E4 tell QA and the QA verifier that a declared behavior pin is no defect; E5 writes the test list, runs the recorded red run and copies the draft with `cp`, so its bytes stay; E8 adds `.sdlc/g2/{contract}.yaml` to the commit.

**The 15th message**, new in this design: `G2.5: {unit} names no check; name each check it delivers in its acceptance_sketch`. The red run prints it and exits 1; G2.5 reads `failed` with it from intake on.

No endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| G2 active for a feature | `active_gates` and `g2.exempt` in `.sdlc/config.yaml`, and the contract's `provenance.origin` | The exempt list and an origin of `g8-escape` or `g9-maintenance` win over `active_gates`; a config that cannot be read refuses, as for G1 |
| A unit's checks (SC2.1) | the `SC{n}.{m}` ids in the unit's `acceptance_sketch` in `specs/{contract}/contract.yaml` | The contract wins over the requirements document and over the test list |
| The tests that ran and their results (SC1.1, SC1.3) | the junit file of `prove.py`'s own run, else the command's exit code | The run wins over the test list: a listed test that did not run covers no check |
| A behavior pin and its mutation (SC2.2, SC2.3) | the test list's `pin` | The run wins: a declared behavior pin that fails on an assertion is recorded as red |
| A check that a manual receipt proves (SC2.1) | the test list's `receipts` | A test and a receipt for one check both stand |
| The test file's hash (SC1.2) | sha256 of the file at its path, CRLF read as LF | The file on disk wins over the record: a different hash, or no file, gives message 2 |
| A unit's red record | the unit's last `G2.5` record in `.sdlc/g2/{contract}.yaml` | The last record wins |
| The revisions of a design review (SC3.1, SC3.3) | the `Ready:` rows of the two documents, as G1.3 reads them (`taskcontract/g1.py:857`) | The documents win: a review of other revisions counts as absent |
| G2.3's 7 items | `taskcontract/data/g2-items.yaml` | G2's page wins; a test holds the two equal |
| The trust boundaries and public contracts (SC4.1 to SC4.3) | `specs/boundaries.yaml` | A file that cannot be read counts as absent |
| The scope they are held against | `scope` in `specs/{contract}/contract.yaml` | The contract wins over the design's Scope |
| A threat model (SC4.1) | the file that the entry's `threat_model` names | The file wins: absent, or refused by its schema, reads as no threat model |
| An abuse case's check (SC4.1) | the contract it names, under `specs/` | The contract wins: a check that no unit of it names is no check |
| A committed baseline (SC4.2) | `HEAD`, by `git cat-file -e HEAD:{path}` | `HEAD` wins over the working tree |
| A hard core in scope (G2.1) | `specs/components.yaml`, as G1.2 reads it | As G1.2 |
| A unit done (G2.5) | the tree's own reading of the unit | As the tree reads it today |

### Constraints

- G1's lines, exit codes and record files do not change, and G1's refusal prints first.
- With G2 absent from `active_gates`, no command, flow or tree line changes (SC5.3).
- `prove.py` writes one file outside its scratch folder, the record, and only with `--record` and a red run that holds.
- No agent writes a red record or an item's answer: the script that ran the tests writes the first, and a person's word gives the second.
- A refused call writes nothing; every check comes before the first write.
- A record file only grows and is written whole, UTF-8 with LF, as G1's is.
- `g2-check`, `progress` and the tree run no test and no tool but `git`.
- A new JSON schema lints clean under Spectral, since `g1.schemas` names `taskcontract/schemas/*.json`.
- The standard library, PyYAML and jsonschema only; every shell call one command; no window opens from a spawn.
- No new authorization (non-goal 1).

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `gd1-red-record` | SC1.3, SC2.1, SC2.2+SC2.3 | A unit gets a red record only when its red run holds. Each check of the unit has a test or a manual receipt. Each behavior pin has a mutation that its test reports. | All four automated in `tests/test_g2_red_record.py`, through `prove.py` on a small git repository that the test makes, with real pytest runs and one command that is not pytest | none |
| `gd2-green-holds` | SC1.1, SC1.2 | The `green` task of a unit starts only with a current red record. The unit ships with that red record. | SC1.2 automated in `tests/test_g2_green.py`, through `progress start` and `done`; SC1.1 automated there on the record's keys and on E5 and E8 of the flow, and a manual receipt: the first unit that the team builds under an active G2 shows the record in its commit | The blocking defect for a test of today's code (`workflows/qa-verifier.js:134`), kept for an undeclared test alone; E5's read and write of the draft, replaced by `cp`; no test pins either sentence (read 2026-12-24) |
| `gd3-design-review` | SC3.1, SC3.2+SC3.3 | A design review records one answer for each of the 7 items of G2.3. The gate reads only the last design review of the current documents. | SC3.2 and SC3.3 automated in `tests/test_g2_review.py`, through `g2-record review` and `g2-check`; SC3.1 automated there on the record and on the flow's text, and a manual receipt: a live `/sdlc g2` review with a person | none |
| `gd4-declarations` | SC4.1, SC4.2, SC4.3 | The repository declares each trust boundary and each public contract, or declares none. The gate names each trust boundary with no threat model and each public contract with no baseline. | All three automated in `tests/test_g2_declarations.py`, through `g2-check` on a git repository that the test makes | none |
| `gd5-tree-refusal` | SC5.2, SC5.3 | No task of a feature starts before G2.1 to G2.4 are done. The tree shows the five conditions of G2. | Both automated in `tests/test_g2_tree.py`; the unchanged cases stay pinned by `tests/test_g1_tree.py` | The tree's readings that know G1 alone (`taskcontract/tree.py:709`, `:802`, `:1301`), made to read each active gate; `tests/test_g1_tree.py:616-623` pins an active G2 with no reading, retired |
| `gd6-venue-release` | SC5.1 | One command takes a feature through G2. The kit 0.28.0 release ships the gate, and this repository runs it. | SC5.1 automated in `tests/test_g2_release.py`, on the two flows' text and on `g2-check`'s exit codes; the release unit: kit 0.28.0 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py` | `skills/sdlc/flows/g1.md:64`, kept for a feature with no active G2; the pins of an inactive G2 in this repository (`tests/test_g1_release.py:182`, `:624`, `:708`, `:770`), retired |

### Order

`gd1-red-record`, `gd2-green-holds`, `gd3-design-review`, `gd4-declarations`, `gd5-tree-refusal`, then `gd6-venue-release`. This is the ruled order (F1 to F4 with F10, then F5, then F6 and F7) with one change: F9, the venue, is split. Its exempt list and `g2-check` come with `gd1` and `gd2`, which need them; its refusal, its tree lines and its command come last, since each reads all of G2.1 to G2.4. G2 goes active in this repository in `gd6` alone, so no unit of this feature waits on a gate half built.

## Risks and cost

`[Engineer seat · authored]`

- The gate's own build does not run under it: this feature is on the exempt list. The next feature, G3, is the first to pass it, and the two manual receipts come from there.
- A green task now fails on a changed test file. The QA verifier's red run comes after the draft is final, and `cp` keeps its bytes; a hand edit after it needs a new red run, which is the point.
- `prove.py` runs the file once more for each behavior pin. A file of 10 pins at 30 seconds a run adds 5 minutes, and the whole call must end within the 10 minutes that a foreground call gets. A unit near that cap is split.
- A weak mutation: QA writes the pin's mutation, and QA could pick a trivial one. The QA verifier reads each `pin` at approve-tests, and Two-Key's own mutations stay.
- A sketch that mentions another unit's check makes this unit owe it a test. Message 3 names the check, and the fix is the contract's text.
- A public contract left out of `specs/boundaries.yaml` passes G2.2: a person catches it at item 5 of the review. A stale baseline passes too, since G4.5 compares and G2.2 only looks.
- A check named by an abuse case may belong to a closed contract whose test was since removed; G2 does not run it.
- `.sdlc/progress/` is not committed, so a fresh clone knows no unit as done: there G2.5 can read `to do` for a unit whose test file a later unit changed. No task is refused by it.
- `progress done {contract}/{unit}` closes a unit by hand with no red record: G2.5 refuses `green` alone, as signed.
- A test command that is not pytest gets one result for the file and no behavior pins. This holds for the .NET profile until the kit reads its results.
- Cost: six team units at about 634K agent tokens each, as `run-restart/rs4-abandoned` (`docs/session-metrics.md:68`): about 3.8M in all. G1, the nearest feature in kind, took ten units.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | the engineer seat, on Claude's recommendation ("Yes, go with all of your recommendations", 2026-12-24, issue #350) | SC4.1's "check of the contract" reads as a check of any contract under `specs/`, named `{contract}/{check}`: a threat model outlives one feature, and a second feature at the same trust boundary would else prove every old abuse case again. A unit whose sketch names no check gets a 15th message |
| 2. More than one solution | yes | the engineer seat, on Claude's recommendation (2026-12-24, issue #350) | `prove.py` writes the red record, over a `taskcontract` command that an agent feeds with results. Behavior pins are proven alone, each by its own mutation, over "the whole file passes first". One record file for a feature, over one for each condition. One declaration file, over two keys in `.sdlc/config.yaml` |
| 3. A solution unconventional to the codebase | yes | the engineer seat, on Claude's recommendation (2026-12-24, issue #350) | `prove.py` writes a file in the repository for the first time, with `--record` alone, during a task whose agent is else read-only there |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | yes | the engineer seat, on Claude's recommendation (2026-12-24, issue #350) | Two new JSON schemas, one new committed record file, three options on `prove.py` and two new `taskcontract` commands. The contract schema stays at 1.5.0, and no existing file's shape changes |

## Decisions and open questions

`[Engineer seat · authored]`

1. The record file: `.sdlc/g2/{contract}.yaml`, committed, a `records` list that only grows, for red records and design reviews.
2. `prove.py` writes the red record through `taskcontract/g2.py`. The options are `--list FILE`, `--unit {contract}/{unit}` and the flag `--record`. The drafted choice was `--record {contract}/{unit}` alone; the split lets QA see a missing test in its own run, one round earlier.
3. A behavior pin has one mutation in the test list. Its own test must fail in that run, and a run that breaks before the tests start catches nothing.
4. The declarations: `specs/boundaries.yaml`, with `trust_boundaries` and `public_contracts`; an empty list says none.
5. The homes: `specs/threats/{boundary}.yaml` for threat models and `specs/baselines/` for baselines (ADR 0010). A baseline is a file or a folder, and it is committed when it stands in `HEAD`.
6. The design review: `g2-record review`, G1.3's writer with the 7 items; `/sdlc g2 {id}` asks a person each one.
7. G2.1 reads `done` with no hard core in scope and `to do` with one, with no message of its own (F8 is struck).
8. The refusals stand in `progress.py` after G1's: message 12, then messages 1 and 2 for `green`.
9. The hash reads CRLF as LF, so a checkout on Windows makes no record stale.
10. The release: kit 0.28.0, from `gd6-venue-release`, after 0.27.1. `g2.exempt` names the 19 features on `g1.exempt`, the ten with a record under `.sdlc/g1/`, and this one.
11. The kit's own declaration, which the engineer seat's signature rules. One public contract, `file-schemas` (`taskcontract/schemas/`), with a copy of the folder as its baseline. One trust boundary, `declared-commands`: the kit starts commands that a repository's files name, in `taskcontract/declaration.py`, `taskcontract/g1.py`, `taskcontract/pane.py`, and `prove.py`, `receipts.py` and `loop.py` under `workflows/tools/`. It gets no threat model now, so the first feature that touches one of those files writes it.
12. The ratified text: `docs/gates/G2-design-architecture.md` takes the six changes that the requirements list, in `gd6`, with ADR 0045 as the reason; ADR 0045 also amends ADR 0011 on check ids.
13. G2.5 shows in `g2-check` and never counts for its exit code.

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/g2-design-architecture.md`: the requirements, signed at r3 (r4)
- `NOTES_g2-design-choices_2026-12-24.md` and `NOTES_g2-feature-list_2026-12-24.md`
- `docs/backlog.md` Next 51, and Next actions 43 and 47
- Issues #346 and #347 (the feature list), #348 (the requirements) and #350 (this design)
- `docs/gates/G2-design-architecture.md`: the five conditions, the 7 items and the five triggers
- ADR 0007 (hard cores), ADR 0010 (protected paths), ADR 0011 (check ids) and ADR 0038 (G1's records and refusals)
- `workflows/tools/prove.py` `prove_red` (`:226`), `mutate` (`:247`), `run_all` (`:310`); `workflows/qa.js:28-60`; `workflows/qa-verifier.js:120-149`
- `taskcontract/g1.py` `last_record` (`:462`), `_overlap` (`:625`), `derived_from` (`:857`), `record_review` (`:1400`), `_existing` (`:1549`), `_write` (`:1569`); `taskcontract/progress.py:245-255`; `taskcontract/tree.py:709`, `:802`, `:1301`
- `skills/sdlc/flows/g1.md`, `skills/sdlc/flows/execute.md`

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- O5 to S12 were drafted by Claude on the engineer seat's "Yes, go with all of your recommendations" (session 267, 2026-12-24, issue #350), from the ten choices and two questions of `NOTES_g2-design-choices_2026-12-24.md`; every drafted part is shown at the signature.
- Not read for this design: `workflows/dev-verifier.js` and the whole of `taskcontract/tree.py`. `gd5`'s size rests on its docstring and its function list.
- The draft check first read 11 findings (CL006 11) in the done-means lines, then 0: the lines were rewritten in dictionary words.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/g2-design-architecture/contract.yaml`)
