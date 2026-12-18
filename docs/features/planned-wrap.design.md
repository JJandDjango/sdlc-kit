| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-18 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-18 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-18 | intake | r5: Ready: contract `planned-wrap` validates ready-green, derived from r3, against requirements r3; the engineer seat (Johnathan Hyden) signed the solution half at r3 (r4) |

# planned-wrap - A wrap mid-unit restarts unasked

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/planned-wrap.md` · contract: `planned-wrap`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `workflows/tools/task.py`: a new `wrap` command writes the planned wrap's mark, `wrapped.json`, into a unit's run folder; `restart` reads a marked run with no stop record as `wrapped`; `restart --go` removes the mark with the stop record and the task file; the module docstring says all of it.
- `skills/sdlc/flows/restart.md`: R1 takes a `wrapped` run: it shows the run's progress, then the restarted line, and goes on to R4, R5 and R6 with no question.
- `skills/sdlc/flows/execute.md`: E2 loads restart.md when the state is `wrapped` too.
- `skills/sdlc/flows/loop.md`: L5 runs `task.py wrap` for the session's own unit run in flight, after the push and before `loop.py wrap`.
- `docs/usage/the-team.md`: a wrapped run, beside the abandoned run (rs4, `:351-360`).
- `docs/usage/session-loop.md`: the wrap marks the session's own run in flight.
- `docs/features/run-restart.md`: one amendment line under SC5 (`:48`) and one under the non-goal at `:56`, each pointing to this feature (requirements Decision 1).
- `tests/test_planned_wrap.py` (new): every check, through `task.py` in a scratch git repository and the flow files' lines.
- `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.26.0, from `pw3-loop-wrap`.

### Out of scope

- The launcher, `herdr/herdr_loop.py`: it restarts the session as today and reads no unit run. From the requirements, confirmed.
- `workflows/tools/loop.py`: unchanged. It runs no other tool and reads no run folder; L5 runs `task.py wrap` itself, and the sentinel's fields stay as they are.
- L6, the self-wrap: unchanged, so a self-wrap marks nothing (SC4.1).
- `task.py`'s `start`, `end`, `fail`, `stop` and `keep`: unchanged; `end --run` removes the mark with the run folder, as it removes the folder today.
- The context hook and the session's choice of a stopping point (requirements non-goal 4).
- The vocabulary: intake drafts `planned wrap`, `wrapped run` and the amended `restart`; the build writes no term.

### Interfaces

The mark, written whole by `task.py wrap` into `{git folder}/sdlc-run/{contract}/{unit}/wrapped.json`, untracked:

```json
{"at": "2026-12-18T01:20:00"}
```

The new command and its lines:

```
python workflows/tools/task.py wrap --unit {contract}/{unit} [--root DIR]

Run marked for a planned wrap: planned-wrap unit pw2-restart-flow, task green.   (exit 0; the mark written)
Nothing marked: unit planned-wrap/pw2-restart-flow has no run.json.                (stderr, exit 1; nothing written)
Nothing marked: no git repository at E:\scratch.                                   (stderr, exit 1; nothing written)
```

The task the marked line names is the one `restart` would read: the task file's when it names this unit, else `run.json`'s `task`. A usage error exits 2, as every `task.py` command does. A second `wrap` on a marked run writes the mark again.

`task.py restart`'s JSON line gains a fourth state, with the keys an abandoned run carries:

```json
{"state":"wrapped","task":"green","operator":"developer","round":2,"kind":null,"text":null,"kept":{"draft":{"test_file":"tests/test_x.py","interface":"..."},"commit":"1a2b3c4"},"progress":[]}
```

Edges: a run with a stop record reads `stopped`, mark or no mark (requirements Decision 3); a mark that does not parse reads as absent, so the run reads `abandoned` and asks; a run on another branch refuses with SC4.3's line, as today. `restart --go` on a `wrapped` or a marked `stopped` run removes `wrapped.json` too, so the mark is used once.

The session's lines at a restart after a planned wrap (restart.md R1), progress first, one a line, then the restarted line, then the task's own start line:

```
Progress record disagrees: approve-tests reads doing, but the run is at green.
Execution restarted after a planned wrap: planned-wrap unit pw2-restart-flow, task green, round 2.
Task green: Developer, round 2
```

A run whose progress agrees shows no progress line. The lines of a stopped run (R2, R3) and of an abandoned run (R1's question) stay as today.

L5, the loop's wrap, gains one rule before `loop.py wrap`:

```
When this session runs `/sdlc execute {contract} {unit}` and the run has not ended,
RUN `python {plugin}/workflows/tools/task.py wrap --unit {contract}/{unit}`, one Bash call,
after the push and before `loop.py wrap`. On exit 1, SHOW its line and go on with the wrap.
```

The amendment lines in `docs/features/run-restart.md`, one under SC5 and one under the non-goal:

```
  Amended by planned-wrap (`docs/features/planned-wrap.md`): a run left by the loop's own wrap restarts without the user's word; SC5 holds for every other abandoned run.
  Amended by planned-wrap (`docs/features/planned-wrap.md`): a run left by the loop's own wrap is the one exception.
```

No endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| A unit run in flight at the wrap | the session's own `/sdlc execute {contract} {unit}`, and that unit's `run.json` | No `run.json`: nothing is marked, whatever the session holds |
| The run was left by a planned wrap | `wrapped.json` in the unit's run folder | A stop record wins (requirements Decision 3); a mark that does not parse reads as absent |
| A stop, its kind and its text (SC3.1, SC3.2) | `stop.json` in the unit's run folder | It wins over the mark: the run reads `stopped` and R2 and R3 ask as today |
| The task at the wrap and at the restart | the task file, `sdlc-task.json`, when it names this unit; else `run.json`'s `task` | The task file wins, as for an abandoned run today (`task.py:508-511`) |
| The round | `rounds.json`, one more than the failed rounds of the task's channel | The task's own round wins when higher, as today |
| The run's branch and the session's | `run.json`'s `branch`; `git branch --show-current` | They must match, else SC4.3's line and nothing starts |
| The progress lines | the progress records, through `disagreements` | The run record wins; the lines only report |
| The kept values (draft, interface note, base commit) | `run.json`'s `kept` and the run folder's `draft/` | One source |
| The loop is on | `loop.json` in `{git folder}/sdlc-loop/`, read by the session at L5 | One source; with no loop, no L5 runs and nothing is marked |

### Constraints

- Only L5 marks a run (requirements Decision 2): L6, a wrap by hand and every other command mark nothing.
- The session names its own unit: the wrap never searches the run folders, so an older run left by a killed session stays abandoned and asks (SC4.1).
- A stop record wins over the mark (requirements Decision 3).
- The mark is used once: every `restart --go` removes it, and `end --run` removes it with the run folder.
- `task.py` writes the mark whole, as it writes `run.json` and `stop.json`, under the git folder, untracked; it writes nothing else.
- `loop.py` is unchanged and the sentinel is still written last (SC1.3).
- No new authorization (requirements non-goal 1): a wrapped run restarts only a unit run that the user's `/sdlc execute` started, in a loop the user turned on, at a task already authorized; no credential and no new tool.
- Every command is one Bash call; the new flow lines and usage lines are in the kit's controlled register.
- No herdr call in the kit's core (ADR 0043).

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `pw1-mark` | SC3.1+SC3.2, SC4.1, SC4.2+SC4.3 | At a planned wrap, the task command writes a record in the run folder of the unit. Its restart reads that run with no stop record as a wrapped run. Each restart then removes that record, and every other run reads as before. | SC3.1, SC3.2, SC4.1, SC4.2 and SC4.3 automated in `tests/test_planned_wrap.py`, through `task.py` in a scratch git repository | none: a new command and a new state; the three states of today stand |
| `pw2-restart-flow` | SC1.2, SC2.1+SC2.2 | A wrapped run starts again at its task with no question. The session first shows one line that names the unit, the task and the round. No task that was done runs again. | SC1.2 automated: `restart --go` on a marked run keeps the kept values and writes the draft, and R6 starts at the task; SC2.1 and SC2.2 automated: R1's lines in `skills/sdlc/flows/restart.md`, verbatim and in order, and E2's state list in `skills/sdlc/flows/execute.md` | E2's line "`stopped` or `abandoned`", replaced by one that names `wrapped` too; no test pins it |
| `pw3-loop-wrap` | SC1.1, SC1.3 | At a planned wrap, the session writes the record for its own unit before the sentinel. The kit 0.26.0 release ships the change. | SC1.1 automated: L5's line in `skills/sdlc/flows/loop.md`, and a wrap then a restart through `task.py` that reads `wrapped` at the task; SC1.1 a manual receipt: the first planned wrap in this repo's loop after the release, whose next session shows the restarted line and asks nothing; SC1.3 automated: L5 runs `task.py wrap` only for a run in flight and before `loop.py wrap`, and `task.py wrap` with no `run.json` writes nothing; the release unit: kit 0.26.0 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py` | L5's line, replaced by one that runs `task.py wrap` before `loop.py wrap`; no test pins it |

### Order

`pw1-mark`, `pw2-restart-flow`, then `pw3-loop-wrap`. The reader comes before the writer: after pw1 the script reads a mark, after pw2 the flows act on it, and only pw3 makes the loop's wrap write one, so no build state leaves a marked run that E2 cannot read. pw3 is the release unit, since it ships what the user sees, and it writes run-restart's amendment lines, since only then does its non-goal stop holding.

## Risks and cost

`[Engineer seat · authored]`

- A session that no longer holds its unit (a compacted context) passes no `--unit`, and the run reads abandoned and asks: the safe way, and SC4.1's own outcome.
- A failed `loop.py wrap` after the mark (no sentinel) leaves a marked run: the next session, started by hand, restarts unasked and shows the restarted line. L5 runs the mark after the push, so only a failed gh call on an empty Next gets there.
- Two Claude sessions in one repo: the wrap marks only its own session's unit; a run going on in the other session stays as today (`docs/usage/the-team.md:358-360`).
- Intake's ready check 4 could read the unasked restart as a new authorization, as it parked self-pin at r5. The design's answer is the Constraints line: no credential and no new tool; the user's loop rule ("The sessions of a loop may run the `/sdlc execute` workflows", 2026-12-01) stands.
- The version: kit 0.25.1 rides the open self-pin stack (#247 to #270). Built off main before it merges, `pyproject.toml` and `CHANGELOG.md` conflict; the build starts after Next 41's merge, or pw3 takes the next version then.
- Cost: three units at about 634K agent tokens each, as `run-restart/rs4-abandoned` (`docs/session-metrics.md:68`), the nearest unit in kind: about 1.9M in all; one manual receipt from the loop's own use.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | the engineer seat, on Claude's recommendation ("Go with your recommendations on all of these", 2026-12-18, issue #274) | "A unit run in flight" at the wrap is the session's own run, named by the session, never any run folder found on disk: an older run left by a killed session stays abandoned and asks (SC4.1) |
| 2. More than one solution | yes | the engineer seat, on Claude's recommendation (2026-12-18) | A mark file of its own in the run folder, written by `task.py wrap` from L5; over a key in `run.json` (a second writer of that file), over `loop.py wrap` searching the run folders (it would mark a killed session's run, and `loop.py` runs no other tool), and over the sentinel naming the unit (the launcher reads and renames it) |
| 3. A solution unconventional to the codebase | no |  |  |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | yes | the engineer seat, on Claude's recommendation (2026-12-18) | `task.py restart`'s JSON line gains the state `wrapped` with the keys of `abandoned`; its readers, execute.md E2 and restart.md R1, change in `pw2-restart-flow`, and nothing writes a mark before `pw3-loop-wrap` |

## Decisions and open questions

`[Engineer seat · authored]`

1. The mark: `wrapped.json`, `{"at": TIME}`, in the unit's run folder, written whole by a new `task.py wrap --unit {contract}/{unit}`.
2. L5 runs `task.py wrap` for the session's own run in flight, after the push and before `loop.py wrap`; on exit 1 it shows the line and the wrap goes on.
3. `task.py restart` reads a run with the mark and no stop record as `wrapped`, with the keys of an abandoned run; a stop record wins; a mark that does not parse reads as absent.
4. `restart --go` removes the mark with the stop record and the task file; with `end --run` removing the folder, the mark is used once.
5. restart.md R1 on `wrapped`: the progress lines, then `Execution restarted after a planned wrap: {contract} unit {unit}, task {task}, round {n}.`, {answer} held as `null`, then R4, R5 and R6, as on yes for an abandoned run.
6. run-restart's amendment lines (requirements Decision 1) are written by `pw3-loop-wrap`, with no revision row in `docs/features/run-restart.md`: each line points here and changes no check, since SC5.1 to SC5.3 still hold (a planned wrap is no session that dies), so a text row would mark run-restart's contract stale (`taskcontract/tree.py:468`) with nothing to derive again.
7. The release: kit 0.26.0, from `pw3-loop-wrap`, after 0.25.1.

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/planned-wrap.md`: the requirements, signed at r3 (r4), merged by #226 at `f33d313`
- `docs/backlog.md` Next 42 and Next 38
- `docs/features/run-restart.md` SC5 (`:48`), SC5.1 to SC5.3 (`:92-94`) and the non-goal at `:56`
- `skills/sdlc/flows/restart.md` R1 to R6; `skills/sdlc/flows/execute.md` E2; `skills/sdlc/flows/loop.md` L5 and L6
- `workflows/tools/task.py` `run_state` (`:473-515`) and `restart` (`:566-589`); `workflows/tools/loop.py` `cmd_wrap` (`:276-305`)
- `docs/usage/the-team.md:351-360`; `docs/usage/session-loop.md` (the wrap)
- Session 189's `d6a3a5f`: the Next line that stood in for the user's word
- ADR 0043: herdr calls stay in `herdr/`

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- Read 2026-12-18: `task.py restart` already refuses a run on another branch with SC4.3's line (`task.py:494-497`), so SC4.3 is a regression check of today's code; SC3.1 and SC3.2 hold through `run_state`'s order, the stop record read first (`:499-507`).
- Read 2026-12-18: no test pins E2's "`stopped` or `abandoned`" or L5's "commit the work, push the branch"; `tests/test_restart.py` and `tests/test_restart_sources.py` pin the restart JSON's `abandoned` and `stopped` lines, which stand.
- The draft check first read 8 findings (CL006 4, CL008 3, CL014 1) in the three done-means lines and the copied terms, then 0: the lines were rewritten in dictionary words, and `restart` was copied with its `amends: restart`.
- From S1 on, the engineer seat took Claude's recommendations: "Go with your recommendations on all of these" (2026-12-18, issue #274). S1 to S12 drafted by Claude from the requirements, `task.py`, `loop.py` and the flows, shown whole at the signature.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/planned-wrap/contract.yaml`)
