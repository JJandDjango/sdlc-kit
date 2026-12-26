# Session 274 plan: g2-design-architecture's gd4-declarations, up to its approved test list

**Deliverable:** the readings of unit `gd4-declarations` ruled, and its test list drafted by QA and approved by the QA verifier; on `session-274-gd4-declarations`. The build goes on in the next session.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the fourth of six units.

## 1. The deliverable
`tests/test_g2_declarations.py`, approved. It pins what `g2-check` reads from `specs/boundaries.yaml`: each trust boundary in scope needs a threat model (G2.4), each public contract in scope a committed baseline (G2.2), or the repository declares none.

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3), the contract `specs/g2-design-architecture/contract.yaml`. This branch is cut from `session-273-gd3-design-review` (PR #361, green, waits for the user's merge).

## 3. Steps
1. `write-tests`: QA drafts `tests/test_g2_declarations.py`. Done: 60 tests, 187 cases, two rounds.
2. `approve-tests`: the QA verifier. Done: FAIL on a fixture helper, then PASS. Session 274 wraps here.
3. `prove-red`: the QA verifier. The draft, its interface note and its 16 rulings stand in the kept run (`task.py restart`); the file runs in 22 s.
4. `green`: the Developer, from QA's interface note alone, with the kept `rulings` added to it, and with one more: a `specs/components.yaml` on which the YAML reader ends on any exception reads G2.1 `to do`, never a traceback. After it, and after each later change to a schema: `python -m taskcontract g1-record lint g2-design-architecture`, or G1 refuses the next task.
5. `approve-commit`: the full suite in two halves, run by `receipts.py`.
6. `commit`, then `two-key`: the Dev verifier and the QA verifier.
7. The push and the PR, on top of PR #361 while that is open.
8. Wrap: backlog Next 51 moves to `gd5-tree-refusal`, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
The merge of PR #361 and of this unit's PR: the tripwire of `docs/session-metrics.md` fired on `gd1`'s escaped defect. Else only on a real concern. The user delegated the rest on 2026-12-25, until all gate items are resolved.

## 5. Where Claude goes on alone
Each task of the run, the rulings on open readings, the commits, the push, the PR and the wrap.

## 6. What could go wrong, already ruled
This feature's own build does not run under G2: it is on the exempt list. The two new schemas match `g1.schemas`, so G1.1 reads `to do` until the lint is recorded again. The Developer cannot run the whole suite in one call: Claude runs it and sends back the failing assertions.

## 7. Cost
About 634K agent tokens by the design's estimate; `gd1` to `gd3` took 1.4M to 1.9M each. So far, for the metrics row: QA 319K (211, 109), QA verifier 259K (approve-tests 131, 128).

## 8. Not in this session
The code of `gd4-declarations`, and `gd5-tree-refusal` and `gd6-venue-release`.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Trust boundary:** a place where data or control passes between two parts, one of which does not trust the other.
- **Threat model:** the threats to one trust boundary under the six STRIDE kinds, each with its abuse cases.
- **Baseline:** the committed copy of a public contract as it stood before the feature's code.

## 10. Deferred
The QA verifier's three advisories on the approved list, for the next time QA opens the file (at the latest a commit of tests alone after `two-key`, as in `gd3`):
- `test_done_means_the_gate_reads_the_kits_own_declaration` keeps only the entries `file-schemas` and `declared-commands` before it writes the fixture, so a later entry breaks nothing.
- A threat model whose `case` text is empty or ends in a line break is refused.
- A `specs/components.yaml` that holds `components: !!bool maybe` reads G2.1 `to do`.
