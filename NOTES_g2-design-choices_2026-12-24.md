# G2 design choices, drafted for the design run

Status: drafted by Claude 2026-12-24 (session 266), ruled by no one. It is the
material for step O5 of the design run, whose state file stands at O4
(`docs/features/g2-design-architecture.design.state.yaml`).
Source: the signed requirements (`docs/features/g2-design-architecture.md`,
r4 signs r3) and the code read in session 266.

## Choices, recommendation first

1. **One record file.** `.sdlc/g2/{id}.yaml`, committed, a `records` list that
   only grows, as `.sdlc/g1/{id}.yaml` is. It holds each unit's red record
   (G2.5) and each design review (G2.3).
2. **`prove.py` writes the red record.** A new `--list FILE` gives it the test
   list and a new `--record {id}/{unit}` appends the record through
   `taskcontract/g2.py`. The script that ran the tests writes their result, so
   no agent carries a verdict by hand. A call with neither option stays as it
   is today (existing behavior 1). `python -m taskcontract` cannot start
   `prove.py` in a consumer: the package holds `taskcontract` alone
   (`pyproject.toml:23`), and `prove.py` imports the package beside it
   (`workflows/tools/prove.py:55-58`).
3. **Behavior pins are proven alone.** The test list gives each behavior pin
   one mutation, `{file, old, new}`. In one red run the pins must pass and
   every other test must fail on an assertion. Then each mutation runs, and
   its own pin must fail; the red tests are not read. This replaces "the whole
   file passes first" (`prove.py:343`) for a run with a test list. The catch
   must be read from every case: `caught_by` stops at 8 ids (`:62`, `:272`).
4. **One declaration file.** `specs/boundaries.yaml` with two lists,
   `trust_boundaries` (`id`, `paths`, `threat_model`) and `public_contracts`
   (`id`, `paths`, `baseline`). An empty list says none; an absent key gives
   message 10 or 11. In scope means that its `paths` overlap the contract's
   `scope`, by G1.2's overlap rule (`taskcontract/g1.py:625`).
5. **Homes.** Threat models at `specs/threats/{boundary}.yaml`, baselines under
   `specs/baselines/` (ADR 0010). A baseline is committed when it stands in
   `HEAD`.
6. **The design review is G1.3's writer again.** `g2-record review {id}` with
   `--by`, `--seat`, `--checked` and `--unchecked`; the 7 items stand in
   `taskcontract/data/g2-items.yaml`. `/sdlc g2 {id}` is a new flow,
   `skills/sdlc/flows/g2.md`, in the shape of `g1.md`.
7. **G2.1** reads `done` with no hard core in scope and `to do` with one, from
   `specs/components.yaml`; no message, since the model check (F8) is struck.
8. **The refusals** stand in `taskcontract/progress.py` after G1's
   (`:245-255`): message 12 for any task, then messages 1 and 2 for `green`.
9. **The hash** reads CRLF as LF, so a checkout on Windows does not make a
   record stale.
10. **Release:** kit 0.28.0. The kit's own config lists `G2` in the last unit,
    with `g2.exempt` naming each feature already started, this one included.

## Questions the seat must rule

- SC4.1 wants an abuse case to name a check "of the contract". A threat model
  outlives one feature, so a second feature at the same trust boundary would
  have to prove every older abuse case again. Recommended: an abuse case names
  `{contract}/{check}`, a check of any contract under `specs/`. This reads the
  signed text more loosely, so it is Consult case 1.
- A unit's checks are the `SC` ids in its `acceptance_sketch`, which stand in
  the text and can break over a line (`specs/loop-edges/contract.yaml:97-98`).
  A unit whose sketch names no id has no check to cover. Recommended: the red
  run refuses it, which needs one more message than the 14 signed.

## What the build touches, read so far

- `workflows/qa.js:28-60`: the draft's `tests[].proves` is free text. It has no
  field for a behavior pin, its mutation or a manual receipt.
- `workflows/qa.js` (the prompt) and `workflows/qa-verifier.js:134`: each
  calls a test that passes today a defect.
- `skills/sdlc/flows/execute.md` E5: the prove-red call, where `--record`
  joins; E8: the commit, which must add `.sdlc/g2/{id}.yaml` (SC1.1).
- `skills/sdlc/flows/g1.md:64`: the next step a passed G1 names.
- `taskcontract/tree.py:709` (`_g1_verdicts`), `:802` (`g1_problems`) and
  `:1301` (`_verdict_items`): each knows G1 alone.
- `taskcontract/data/gates.yaml:35-43`: G2's conditions own no rule codes.
- `taskcontract/g1.py`: `last_record`, `_existing`, `_write`, `derived_from`,
  `_unchecked` and `_answers` are what G2 can share; the first three are tied
  to G1's folder or its error text.

Not read yet: `workflows/tools/task.py`, `workflows/developer.js`,
`workflows/dev-verifier.js`, the tests that pin G1's tree lines, and
`docs/usage/g1.md`.
