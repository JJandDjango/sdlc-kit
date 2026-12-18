| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-03 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-03 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 46 findings (CL006 36, CL008 10); ready checks 1 to 8: 0 OPEN |
| 2026-12-03 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-03 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-18 | intake | r5: Ready: contract `planned-wrap` validates ready-green, derived from r3; the PO seat (Johnathan Hyden) signed the request half at r3 (r4) |

# planned-wrap - A wrap mid-unit restarts unasked

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `planned-wrap`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As the user running a session loop, I want a unit run that a session leaves by its own wrap to restart at its task in the next session without asking, so that work continues until I need to give input.

## Description

`[PO seat · authored]`

When a session in a loop wraps partway through a unit's run, by the loop's own wrap (L5), the run is marked as left on purpose. The next session's `/sdlc execute` for that unit restarts at the task that was running, with no `Restart at {task}?`, and shows one line saying where it restarted. Every other run keeps today's behavior. A run that stopped on a question, an error or a third failed round waits for the user's answer. A run whose session ended without a wrap asks `Restart at {task}?`. So does a run left by a self-wrap, because a self-wrap means a question went unanswered. Only the loop's wrap counts: a wrap the user starts by hand outside a loop goes through the user's own skills, which the kit cannot mark, and the user is there to give the word.

## Background

`[PO seat · authored]`

Today a session that wraps partway through a unit leaves its run `abandoned`, and the next session must ask `Restart at {task}?`. Session 189 worked around it: its backlog Next named the start, so session 190 went on at E5 without the question (`d6a3a5f`). That is the user's word given in advance, written into the backlog by hand.

### Existing behavior touched

- R1 reads a run with no stop record as `abandoned` and asks `Restart at {task}?` before any task starts. (`skills/sdlc/flows/restart.md:20-28`)
- The loop's wrap commits, pushes and writes the sentinel; it leaves no mark on the unit's run. (`skills/sdlc/flows/loop.md`, L5)
- The usage page states the same as R1. (`docs/usage/the-team.md:351-356`)

## Success criteria

`[PO seat · authored]`

- SC1: A run its session left by the loop's wrap restarts in the next session at the task that was running, with no question to the user, and no task it finished before the wrap runs again.
- SC2: The restarted session shows one line naming the unit, the task and the round it restarted at, before the task starts.
- SC3: A run that stopped on a question, an error or a third failed round still waits for the user's answer, as today.
- SC4: A run whose session ended without the loop's wrap still asks `Restart at {task}?`, and no run restarts unasked unless the loop's wrap marked it.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No restart without the user's answer for a run that stopped on a question, an error or a third failed round, nor for a run whose session ended without the loop's wrap.
- No planned wrap outside a loop: a wrap the user starts by hand marks nothing.
- No change to when a session wraps: the context hook and the session's own choice of a stopping point stay as today.

## Prerequisites

`[PO seat · authored]`

- run-restart's restart of a stopped or abandoned run (`task.py restart`, `flows/restart.md`, kit 0.22.0): exists.
- The session loop's wrap (`loop.py wrap`, `flows/loop.md` L5, kit 0.23.0): exists.

## Acceptance criteria

`[PO seat · authored]`

### Checks

- SC1.1: verify that after the loop's wrap with a unit run in flight at a task, the next session's `/sdlc execute {contract} {unit}` starts that task with no `Restart at {task}?` and no other question to the user.
- SC1.2: verify that on that restart no task the run finished before the wrap runs again, and the values the earlier tasks kept (the draft, the interface note, the base commit) stand as kept.
- SC1.3: verify that the loop's wrap with no unit run in flight marks nothing, and still commits, pushes and writes the sentinel last, as today.
- SC2.1: verify that the restarted session shows `Execution restarted after a planned wrap: {contract} unit {unit}, task {task}, round {n}.` before the task starts, naming the run's unit, task and round at the wrap.
- SC2.2: verify that the run's progress entries show before that line, one a line, as for an abandoned run today.
- SC3.1: verify that a run with a stop record of kind question or error, left by the loop's wrap, shows `Execution stopped: {contract} unit {unit}, task {task}, round {n} of 3: {text}. Your answer?` and starts nothing before the answer.
- SC3.2: verify that a run stopped by a third failed round, left by the loop's wrap, asks for the answer and then `Is that answer enough to give {task} three fresh rounds?`, as today.
- SC4.1: verify that a run whose session ended mid-task without the loop's wrap (killed, closed by hand, or a self-wrap) shows `Execution was abandoned: {contract} unit {unit}, task {task}, round {n}. Restart at {task}?` and starts nothing before the user's word.
- SC4.2: verify that the wrap's mark is used once: a run restarted after a planned wrap whose session then ends mid-task without the loop's wrap asks `Restart at {task}?` at the next restart.
- SC4.3: verify that a run marked by the loop's wrap on one branch, met by a session on another, shows `Execution did not restart: the run stopped on branch {branch}; this session is on {current}.` and starts nothing.

Regression checks for Existing behavior touched, in its order: SC4.1; SC1.3; SC4.1.

### Error messages, verbatim

- SC2.1: `Execution restarted after a planned wrap: {contract} unit {unit}, task {task}, round {n}.`
- SC3.1: `Execution stopped: {contract} unit {unit}, task {task}, round {n} of 3: {text}. Your answer?`
- SC3.2: `Is that answer enough to give {task} three fresh rounds?`
- SC4.1: `Execution was abandoned: {contract} unit {unit}, task {task}, round {n}. Restart at {task}?`
- SC4.3: `Execution did not restart: the run stopped on branch {branch}; this session is on {current}.`

SC2.1's line is new; the other four stand today in run-restart (`docs/features/run-restart.md`, Error messages).

## Decisions and open questions

`[PO seat · authored]`

1. Decided (the PO seat, at the opening): run-restart's signed SC5 ("on the user's word") and its non-goal "A restart without the user's answer" (`docs/features/run-restart.md:48` and `:56`) get an amendment line that points here. SC5 keeps a run whose session ended without the loop's wrap; this document takes a wrapped run. A signed document the kit no longer follows is the outcome refused. The design names the unit that writes the line.
2. Decided (the PO seat, at Q2): only the loop's wrap marks a run; a wrap the user starts by hand outside a loop marks nothing.
3. Decided (the PO seat, at Q8, on Claude's recommendation): a stop record wins over the wrap's mark: a stopped run left by the loop's wrap waits for the answer as today.

## Notes

`[PO seat · authored]`

- Material (confirmed at the opening): the user's 2026-12-01 message in session 188 ("work is able to continue up until I need to give input"), and the user's "Yes to all of these" to that session's item 2 ("the fix is a document change: a planned wrap restarts without asking"); backlog Next 38; `docs/features/run-restart.md` SC5, SC5.1 and its non-goals; `skills/sdlc/flows/restart.md` R1; `docs/usage/the-team.md:351-356`; session 189's commit `d6a3a5f`.
- The ratified term `abandoned-run` ("killed, crashed or out of context") stands unchanged: a wrapped run is a new kind beside it, and `restart` is amended to name it.
- Out of scope, for the design: the launcher, `herdr/herdr_loop.py`, restarts the session as today and reads no unit run.
- From SC1 on (Q8 to Q15), the PO seat took Claude's recommendation on each answer: "Go with all of your recommendations" (2026-12-03).

## Appendix

### Gherkin

`[PO seat · derived from r3]`

```gherkin
Scenario: SC1.1 A wrapped run restarts with no question
  Given a session in a loop that wraps with a unit run in flight at a task
  When the next session runs /sdlc execute for that unit
  Then it starts that task with no "Restart at {task}?" and no other question to the user

Scenario: SC1.2 A wrapped run redoes no finished task
  Given a wrapped run whose earlier tasks kept the draft, the interface note and the base commit
  When the next session restarts it
  Then no task the run finished before the wrap runs again
  And the kept values stand as kept

Scenario: SC1.3 A wrap with no run in flight marks nothing
  Given a session in a loop with no unit run in flight
  When it wraps
  Then no run is marked
  And the wrap commits, pushes and writes the sentinel last, as today

Scenario: SC2.1 The restart names where it restarted
  Given a wrapped run at a task and round
  When the next session restarts it
  Then before the task starts the session shows "Execution restarted after a planned wrap: {contract} unit {unit}, task {task}, round {n}." naming that unit, task and round

Scenario: SC2.2 The progress shows before the line
  Given a wrapped run with finished tasks
  When the next session restarts it
  Then each progress entry shows on its own line before the restarted line, as for an abandoned run today

Scenario: SC3.1 A stopped run still waits for the answer
  Given a run with a stop record of kind question or error, left by the loop's wrap
  When the next session runs /sdlc execute for that unit
  Then it shows "Execution stopped: {contract} unit {unit}, task {task}, round {n} of 3: {text}. Your answer?"
  And it starts nothing before the answer

Scenario: SC3.2 A third failed round still asks if the answer is enough
  Given a run stopped by a third failed round, left by the loop's wrap
  When the user gives an answer
  Then the session asks "Is that answer enough to give {task} three fresh rounds?", as today

Scenario: SC4.1 A run left without the loop's wrap still asks
  Given a run whose session ended mid-task without the loop's wrap: killed, closed by hand, or a self-wrap
  When a fresh session runs /sdlc execute for that unit
  Then it shows "Execution was abandoned: {contract} unit {unit}, task {task}, round {n}. Restart at {task}?"
  And it starts nothing before the user's word

Scenario: SC4.2 The wrap's mark is used once
  Given a wrapped run that restarted, whose session then ended mid-task without the loop's wrap
  When a fresh session runs /sdlc execute for that unit
  Then it asks "Restart at {task}?"

Scenario: SC4.3 A wrapped run on another branch does not restart
  Given a run marked by the loop's wrap on one branch
  When a session on another branch runs /sdlc execute for that unit
  Then it shows "Execution did not restart: the run stopped on branch {branch}; this session is on {current}."
  And it starts nothing
```

### Terms

`[PO seat · authored]`

- **planned wrap**: the loop's own wrap of a session that has a team run in flight, which marks the run so the next session restarts it without asking.
- **wrapped run**: a team run whose session left it mid-task by a planned wrap, with no stop written.
- **restart** (amends `restart`): an `/sdlc execute` in a fresh session that starts a stopped, abandoned or wrapped run again at the task where it ended.
