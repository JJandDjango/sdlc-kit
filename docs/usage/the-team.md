### The execution team: `/sdlc execute` 🟢

> 🟢 **Shipped** (kit 0.21.0, contract `specs/execution-team/`, units e1 to e6;
> design [execution-team.design.md](../features/execution-team.design.md);
> [ADR 0040](../../decisions/0040-the-team-ships-in-the-plugins-workflows-folder-and-runs-at-its-rows-settings.md)).
> A kit before 0.21.0 has no team: no `test:` or `wall:` declaration, no
> wall and no `/sdlc execute`. Kit 0.21.0 had two gaps in [the wall](#the-wall-):
> the hook refused a declared command that names a walled folder, and it
> walled the Orchestrator's calls as the running member's. Kit 0.21.1 fixes
> both: the hook passes a Bash call equal to a declared `test.command` or
> `test.build`, word for word, and any call with no `agent_id` (the
> session's own, the Orchestrator's).

The execution node runs each task of a unit through one agent, at the
agent model and effort of the execution row in `.sdlc/workflow.md`
([Nodes](node.md)). QA writes each functional test; the Developer writes
the code and each unit test; the QA verifier and the Dev verifier each
hold the verdict on one channel. A hook holds the wall between the two
sides, and every task runs the test command the repository declares.

#### The declaration 🟢

🟢 A repository declares its test command and its wall in
`.sdlc/config.yaml`, each command an argument list. A consumer whose
suite is a batch file declares (the comments say what each entry is
for; the hook that holds the wall is in [The wall](#the-wall-)
below):

```yaml
test:
  command: [test.bat]            # the whole suite: green and two-key
  file: ["{file}"]               # one test file, its path from the repo root: prove-red
  build: [build.bat]             # optional; runs before `file`
wall:
  functional: [tests/run_*.bat]  # QA's tests: the Developer never reads them
  unit: [tests/*.cpp]            # the Developer's tests: QA never reads them
  code: [src/]                   # QA reads only these files' interface
  interface: [src/*.h]           # the interface QA reads whole
```

🟢 The kit declares its own: its pytest commands and
`functional: [tests/]`. `/sdlc init` writes neither block; a consumer
writes its own. A `command` that is not a non-empty list of non-empty
strings counts as none; `file` and `build` read as empty when absent.

#### Starting a task: `task.py start` 🟢

🟢 `workflows/tools/task.py start` opens one task step (`/sdlc execute`
calls it for each task, below): it writes the task
file, `sdlc-task.json` in the repository's git folder (never
committed), and prints the task's line:

```
$ python workflows/tools/task.py start --unit execution-team/e1-declaration --task green --operator developer
Task green: Developer, round 1
```

🟢 `--task` is one of the seven task ids; `--operator` is one of `qa`,
`qa-verifier`, `developer`, `dev-verifier`, `receipts` and
`orchestrator`, printed as QA, QA verifier, Developer, Dev verifier,
receipts and Orchestrator; `--root` names the repository (default `.`).
Any other value is a usage error, exit 2. The task file sits in the
folder `git rev-parse --absolute-git-dir` names: `.git/` in a clone, the
worktree's own folder in a linked worktree. A task's round is its channel's
round: one more than the failed rounds in the rounds file (below) of
write-tests, for approve-tests and prove-red, or of green, for
approve-commit, commit and two-key; the task's own count, when higher.
It is 1 when the file holds none.

🟢 Each refusal goes to stderr, exits 1 and writes nothing, checked in
this order:

- No `test.command`: `Task {task} did not start: the repository declares no test command.`
- No git repository: `Task {task} did not start: no git repository at {root}.`
- A running task: `Task {task} did not start: task {running} is running.`
- `taskcontract progress start` refuses: its own line prints as it gave
  it, such as `{unit} cannot start: G1 has not passed for {feature}`.

#### The scripts run the declared command 🟢

🟢 `prove.py` and `receipts.py` ship under `workflows/tools/` and run the
declared command for prove-red, green and two-key; pytest runs only where
it is declared. Run from the repository root:

```
$ python workflows/tools/prove.py --scratch DIR --test tests/run_command_line.bat
{"ok":true,"scratch":"<DIR>","red":{"summary":"test: FAILED","red_ok":true,"log":"logs/red.log"}}
```

🟢 `prove.py` exports REV (`--at`, default HEAD) into `DIR/export/`
afresh each run, copies the draft from `DIR/draft/PATH` when one sits
there (else the committed file at PATH runs), and runs `test.build`,
then `test.file` with `{file}` as PATH, or `test.command` when no `file`
is declared. Without `--mutations` it proves red: a pytest command's
tests each fail on an assertion, any other command exits 1. With
`--mutations FILE` it proves the mutations instead: the unmutated export
must pass, then each mutation must make the run fail (`caught_by` lists
test ids for pytest, PATH otherwise). It has no prototype. Exit 0 holds,
1 a check failed, 2 usage, 254 the test command never started.

🟢 `receipts.py` keeps its options and JSON. An `argv[0]` naming a file
in the repository (`test.bat`) runs that file ahead of a program on
PATH, and a command other than pytest reports its last line
(`test: ok`).

#### The wall 🟢

🟢 While a task runs, a PreToolUse hook in the plugin refuses each tool
call that crosses the wall, a Bash call naming a walled path among them:

```
Task green: Developer reads no functional test: tests/run_command_line.bat
Task write-tests: QA reads no unit test: tests/test_command_line.cpp
Task write-tests: QA reads no implementation body: src/command_line.cpp
```

🟢 The Developer stands behind `functional`; QA stands behind `unit` and
`code`, with the files `interface` lists open to it. The two verifiers,
`receipts` and the Orchestrator stand behind no list of their own. The
hook holds only a call whose event carries an `agent_id` (a workflow
member's); a call with no `agent_id`, or a null one, is the session's
own, the Orchestrator's, and passes. `agent_id` is the hook's one sign of
a member: a Claude Code that stopped sending it would let every call
through. The hook checks the path a Read, Edit, Write or NotebookEdit
names, a Grep's `path` and `glob`, a Glob's `path` and `pattern`, and
each word of a Bash command.
A folder entry ends in `/`; any other entry is a glob. A call that
reads a walled file without naming it, such as a Grep over the whole
repository, can still pass, and so can a Bash path glued to a shell
operator (`cat tests/run_a.bat;`) under a glob entry, or a Git Bash
path on Windows (`/e/repo/tests/run_a.bat`).

🟢 The hook passes a Bash call whose words equal the declared
`test.command` or `test.build`, element for element (quotes and extra
spaces do not matter), though it names a walled folder (`pytest tests`
beside `functional: [tests/]`). Any other call is checked as above: one
more or fewer word, a different case, an operator glued to a word or a
chain is held, and so is `test.file`. The hook cuts each `--opt=value`
word of the call to its value before it compares, so a declared word of
that form never matches: declare such an option as two words where the
tool takes them (`--rootdir`, `tests`). The kit declares
`python -P -m pytest tests -q -n auto`.

🟢 `python -m taskcontract interface {file}` prints each public
function's and class's signature with its docstring's first line, and
no body, for QA (in C++, QA reads the `.h` files); QA may run it on a
code file. A file that is not Python, a missing file and one that does
not parse each exit 2 with one line. Between tasks no task file stands,
and the hook refuses nothing.

#### Running a unit: `/sdlc execute {contract} {unit}` 🟢

🟢 Run in the session `python -m taskcontract node execution` starts. The
team ships in the plugin's `workflows/` folder and runs from the plugin
root: nothing is copied into a consumer. The flow starts each member by
its plugin name, `sdlc:qa` and so on (under `--plugin-dir`, the plugin
folder's name), and passes it the row's model and effort; a member given
neither starts no agent.

🟢 A FAIL returns its task to its channel for another round (below). An
error, a question or a third failed round shows its output and stops the
run, with no PR.

🟢 A contract whose id starts a walled path (contract `greet` beside
`wall.code: [greet/]`) runs: the Orchestrator's `task.py end`, `fail`
and `stop` carry no `agent_id`, so the wall passes them. The flow still
removes the task file before each, as kit 0.21.0 needed: a safety step,
so no task file outlives its task.

🟢 A run with one failed round:

```
Execution: execution-team unit u1, sonnet at high, test command: test.bat
Task write-tests: QA, round 1: done
Task approve-tests: QA verifier, round 1: PASS
Task prove-red: QA verifier, round 1: PASS
Task green: Developer, round 1: done
Task approve-commit: receipts, round 1: exit 0
Task commit: Orchestrator: 3f2a1bc
Task two-key: Dev verifier, round 1: FAIL (2 sketches failed)
Task green: Developer, round 2: done
Task approve-commit: receipts, round 2: exit 0
Task commit: Orchestrator: 9c04e7d
Task two-key: Dev verifier, round 2: PASS
Task two-key: QA verifier, round 2: PASS (mutations: 4 of 4 caught)
Draft PR: #12 https://github.com/{owner}/{repo}/pull/12
```

🟢 Two refusals stop a run before any task and open no PR:
`Execution did not start: no unit {unit} in specs/{contract}/contract.yaml.`
and `Execution did not start: specs/{contract}/contract.yaml is not ready-green.`

#### Rounds, stops and the draft PR 🟢

🟢 A FAIL returns the task to its channel with its reasons, and the next
round starts from them: a QA-channel FAIL (approve-tests, prove-red or
the QA verifier's two-key) to the next write-tests round, a
Developer-channel FAIL (the Dev verifier, or receipts' non-zero exit) to
the next green round. The reasons reach only that channel's member, in
its `reasons` arg, and reset to none once the check that failed passes.

🟢 `task.py fail --unit {contract}/{unit} --task {write-tests|green}
[--operator {operator}] [--reason TEXT]` counts one failed round of the
task in the unit's `rounds.json` (in its run folder, below) and removes
the task file. A first or second failure prints nothing and exits 0. The
third keeps `rounds.json`, writes a `fail` stop record naming the
operator (null without `--operator`), exits 1 and prints, one line a
round, each reason on one line (`no reason given` when none):

```
Task green failed 3 rounds. The run stops here; the failures follow.
  Round 1: 2 sketches failed: SC5.1 (src/command_line.cpp:41), SC5.2 (src/command_line.cpp:58)
  Round 2: 1 sketch failed: SC5.2 (src/command_line.cpp:58)
  Round 3: no reason given
```

🟢 `task.py stop --unit {contract}/{unit} --task {task} --operator
{operator} --kind question|error|refusal --question TEXT` removes the task
file, keeps `rounds.json`, writes the stop record and exits 1. A question
or an error prints
`Task {task} stopped on a question from {Operator}: {question}`; a
refusal prints nothing. With no git repository it prints the same and
writes no record; it never writes a progress record.

🟢 `task.py end --unit {contract}/{unit} --task {task} [--by SEAT]` runs
`taskcontract progress done` for the task (an approval takes its holder in
`--by`) and removes the task file; it prints nothing. When `progress done`
refuses, its line goes to stderr, the task file stays and `end` exits 1.
`task.py end --run --unit {contract}/{unit}` removes the task file and the
unit's run folder, after the draft PR. A task's failed rounds survive its
`end`. Each command refuses a `--unit` that is not two plain halves
(neither empty, `.` or `..`, and no slash or backslash inside one) as a
usage error, exit 2.

🟢 A green run closes the unit with `taskcontract progress done
{contract}/{unit}`, so the tree reads it done.

🟢 A run whose last task passes pushes the unit's branch with
`git push -u origin {branch}`, then opens a draft PR on it with
`gh pr create --draft`. When either exits non-zero the run shows its
output and ends with no Draft PR line. It never marks the PR ready and never merges it:
the user does.

#### A batch-file repository 🟢

🟢 In a fixture repository whose test command is a batch file, one unit
runs from write-tests to two-key and ends green. The kit keeps one at
`tests/fixtures/batch-repo/`: `test.command: [test.bat]`, `test.file:
[test.bat, "{file}"]` and the wall `functional: [tests/]`, `code: [src/]`.
In a copy of it, the team ran every task in round 1:

```
Execution: greet unit greeting, sonnet at high, test command: test.bat
Task write-tests: QA, round 1: done
Task approve-tests: QA verifier, round 1: PASS
Task prove-red: QA verifier, round 1: PASS
Task green: Developer, round 1: done
Task approve-commit: receipts, round 1: exit 0
Task commit: Orchestrator: e79311c
Task two-key: Dev verifier, round 1: PASS
Task two-key: QA verifier, round 1: PASS (mutations: 8 of 8 caught)
```

🟢 On Windows the team's Bash is Git Bash, whose PATH puts GNU `find`
and `sort` before Windows' own. A batch suite that calls them puts
System32 first itself, as the fixture's `test.bat` does; without it,
`find /c` walks the whole C: drive and the run hangs:

```bat
set "PATH=%SystemRoot%\System32;%PATH%"
```

#### Restarting a stopped run 🟢

> 🟢 **Shipped** in kit 0.22.0 (contract `specs/run-restart/`, units rs1 to
> rs5; design [run-restart.design.md](../features/run-restart.design.md)).

🟢 Each stop writes a stop record, `stop.json`, in the unit's run folder,
`{git folder}/sdlc-run/{contract}/{unit}/`, which is never committed: a
member's question or error, a task start `task.py start` refuses, and a
task's third failed round. The record names the unit, the task, the
operator, the kind (`question`, `error`, `refusal` or `fail`), the round,
the failed rounds of each channel, the question, error or refusal as
`text` or each round's FAIL reasons as `reasons`, and the time. The run
then ends with no PR and no task file. (rs1)

```json
{"unit": "c/u", "task": "green", "operator": "developer", "kind": "question",
 "round": 2, "failed": {"write-tests": 0, "green": 1},
 "text": "Which header declares parse_args?", "at": "2026-11-02T14:05:11Z"}
```

🟢 `task.py stop --unit {contract}/{unit} --task {task} --operator
{operator} --kind question|error|refusal --question TEXT` writes the record.
A question or an error prints the stop line shown under
[Rounds, stops and the draft PR](#rounds-stops-and-the-draft-pr-); a
refusal prints none, since `start`'s own line already says why. A task's
third `task.py fail` writes a `fail` record and prints its usual lines.
When `task.py start` refuses a task, the flow shows the refusal line, runs
`task.py stop --kind refusal` with that line, and stops with no PR. (rs1)

🟢 The rounds file moves into the run folder as `rounds.json`, one a unit,
so two stopped units never overwrite each other's counts. A stop keeps it;
`task.py end --run --unit {contract}/{unit}` removes the task file and the
unit's folder after the draft PR. An `sdlc-rounds.json` that a kit 0.21 run
left in the git folder is no longer read or removed: delete it by hand.
(rs1)

🟢 `/sdlc execute {contract} {unit} --answer TEXT` in a fresh session, on
the run's branch, starts at the stopped task. It reads the run folder,
the progress records and the branch, never a transcript. An interactive
session shows the stop and takes the reply in chat; a headless session
ends its turn there, and the user launches again with `--answer`:

```
Execution stopped: {contract} unit {unit}, task {task}, round {n} of 3: {question or reasons}. Your answer?
```

The stopped task's member takes the answer with the question or the
reasons, and no earlier task runs again. On another branch nothing
starts: `Execution did not restart: the run stopped on branch {branch};
this session is on {current}.` A unit with no run folder starts at
write-tests, round 1, as today. (rs2)

🟢 What a restart reads stands in the run folder beside the stop record.
A unit's first `task.py start` writes `run.json`: the unit, the branch,
HEAD as the base commit, the task in hand and the values kept. A later
start sets only the task, and a stop writes one when none stands. Each
passed task saves what it hands on with `task.py keep --unit
{contract}/{unit} --key draft|draft-file|receipts|commit --value TEXT`
(or `--file PATH`), and the task file also names its `unit`. `task.py
restart --unit {contract}/{unit}` prints one JSON line, its `state` one
of `none`, `stopped`, `abandoned` or `wrapped`, with the task, operator, round,
kind, text and kept values, and `progress`: one line for each task before
the task in hand whose progress record is missing or not done, run.json
winning. R1 and R2 show each line before their question. It changes
nothing. With `--go --scratch DIR` it removes the stop record and a
leftover task file of the unit, and writes the kept draft test file
under `DIR/draft/`; another unit's
task file stays (rs4). The flow's steps are in
`skills/sdlc/flows/restart.md`. (rs2)

🟢 After a third FAIL the session also asks whether the answer is enough
to give the task three fresh rounds (`--enough` when headless). On yes,
`task.py restart --go --fresh` clears the failed rounds of the task's
channel, and the task restarts at round 1: QA or the Developer takes the
answer with the reasons. On no, nothing starts, the stop record stays,
and the session shows `Execution did not restart: {contract} unit
{unit} stays stopped at {task}. The design may need revisiting.` (rs3)

🟢 A run folder with no stop record is an abandoned run, a session that
ended mid-task. `/sdlc execute` shows `Execution was abandoned: {contract}
unit {unit}, task {task}, round {n}. Restart at {task}?` and starts
nothing before the user's word (`--answer yes` when headless). On yes,
`task.py restart --go` removes the leftover task file and the run starts
at that task; no earlier task runs again, and no member takes an answer.
Any other reply starts nothing and shows `Execution did not restart:
{contract} unit {unit} stays abandoned at {task}.` Nothing marks a run
live, so a run still going in another session reads as abandoned: answer
no there. (rs4)

🟢 A run the loop's own wrap left is a wrapped run. At its wrap the
session runs `task.py wrap --unit {contract}/{unit}`, which writes
`wrapped.json` in the unit's run folder. The next `/sdlc execute
{contract} {unit}` shows `Execution restarted after a planned wrap:
{contract} unit {unit}, task {task}, round {n}.` and starts that task
with no question. A run with a stop record still waits for the answer,
and a run left with no wrap still shows `Restart at {task}?`. `task.py
restart --go` removes the mark; a bare `restart` only reads it. (pw3)

🟢 A restart's first turn holds at most 50K tokens of context, near a
first start's, and the fourth restart of one unit holds no more than the
first. Measured by hand: four restarts of one unit each read 40,074 tokens
at the first request, a first launch's size, the fourth equal to the first,
against 281K for session 129's eighth `--resume`. The receipt is
`RECEIPT_run-restart-rs5_2026-11-02/sc4_restarts.md`, untracked by the
repository's convention. (rs5)
