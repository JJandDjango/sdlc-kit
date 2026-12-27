# Session 281 plan: g2-design-architecture's gd6-venue-release

**Deliverable:** unit `gd6-venue-release`, from its test list; on `session-281-gd6-venue-release`, cut from `main` after PR #367.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G2, which reads a design and proves each unit red before its code.
- **Feature:** g2-design-architecture: the design locked and each unit proven red before its code.
- **Step:** backlog Next 51, the last of six units.

## 1. The deliverable
`/sdlc g2 {id}` takes a feature through G2, kit 0.28.0 ships the gate, and this repository runs it (SC5.1). Its tests stand in `tests/test_g2_release.py`.

## 2. Where this sits
The requirements are `docs/features/g2-design-architecture.md` (r4 signs r3), the design `docs/features/g2-design-architecture.design.md` (r4 signs r3; its lines 253, 299 and 301 are this unit), the contract `specs/g2-design-architecture/contract.yaml`. The five units before it are merged.

## 3. Steps
1. Done (session 281): the 20 rulings stand on issue #368. Issue #369 is a closed duplicate: read nothing from it.
2. Done (session 281): `write-tests`. QA's list, `tests/test_g2_release.py`, holds 34 tests, all red on the missing behavior, with no question. The run keeps the draft.
3. `/sdlc execute g2-design-architecture gd6-venue-release` goes on at `approve-tests`: start the baked `approve.js` of section 10. On PASS, `prove-red` with `red.js`. Rulings 13 and 20 are the Orchestrator's: the amendments to standing tests, made when the draft is placed.
4. The rest of the seven tasks, the PR, its merge, then the tag `v0.28.0` at the merge. The App opens and merges the self-pin PR by itself.

## 4. Where Claude stops for the user
A real concern alone. The user renewed the delegation on 2026-12-26, merges included. At a stop: `loop.py stop`, its timer, `loop.py off`, then the question. On the reply: `loop.py reply`, `loop.py on`. When the timer fires first, the session wraps itself and the loop stays off.

## 5. Where Claude goes on alone
Each task of the run, the rulings on open readings, the commits, the push, the PR, its merge, the release and the wrap.

## 6. What could go wrong
- G2 goes active here with this unit. `g2.exempt` must name the features of the design's line 299, this one included, or the next task is refused.
- One call of an agent is capped at 10 minutes. `gd5`'s 48 mutations passed it, and in slices they took 3 hours: ask for about 24, or let Claude run `prove_parallel.py` in the background.
- Start `gh pr checks --watch` only after the checks are registered, or it ends at once with exit 1.

## 7. Cost
`gd5` took 3,141K agent tokens over its seven rounds, `gd4` 977K in one.

## 8. Not in this session
The next gate (G3): its interview comes after this release.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Venue:** the command that takes a feature through a gate.
- **Exempt list:** the features in `.sdlc/config.yaml` that a gate does not hold, since they started before it.

## 10. What stands open
For `gd6`, in `C:/Users/hyden/AppData/Local/Temp/claude/s/986106013716/scratchpad`: `rulings.md` (issue #368's text), `draft.json`, `draft/tests/test_g2_release.py`, `approve.js` and `red.js` (the QA verifier's two tasks, baked for that folder), and `make_qa.py REASONS_JSON` and `take_qa.py RESULT` for a second round of QA.

A workflow outlives a `/clear`. Before a run is called abandoned, look for its agent's transcript under the session folders of `C:/Users/hyden/.claude/projects/E--sdlc-development-kit`: a fresh change means it still works.

Nothing from `gd5` blocks. Its helper scripts stand in `C:/Users/hyden/AppData/Local/Temp/claude/s/371792052538/scratchpad`, written for `gd5`, so change the unit, the branch and the test file in each before use:
- `suite5.py ROUND`: the whole suite in four parts at once, joined in `receipts-joined-ROUND.json`; `keep_file.py receipts FILE` keeps them.
- `next_task.py END START OPERATOR [--commit SHA] [--by VERIFIER]`: closes one task and opens the next.
- `make_verify.py "SHAS" RECEIPTS`: bakes `grade.js` (Dev verifier) and `mutate.js` (QA verifier). No backtick may stand in its texts.
- `check_mutations.py`: checks that a receipt in slices holds every mutation; its journal path is per run.
- `loop_wrap.py STEP TASK`: the loop's wrap, with Next as `/cairn status` prints it.
