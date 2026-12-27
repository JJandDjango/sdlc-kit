# Changelog - sdlc-kit

The migration-notes venue (contract: `distribution-reconciliation`).
Two house rules, enforced in review:

- **No schema `version:` bump merges without its delta note here.**
- **Tag on bump:** every kit version bump is tagged `v{X.Y.Z}` at the
  merge that ships it, and the scaffolded install ref pins to that
  tag. Consumers upgrade by bumping the ref in their committed
  workflow - pull, not push - with this file in hand.

## 0.28.0 - 2026-12-27 (tag `v0.28.0`)

- **G2 locks the design and proves each unit red before its code**
  (`g2-design-architecture`, ADR 0045, units `gd1-red-record`,
  `gd2-green-holds`, `gd3-design-review`, `gd4-declarations`,
  `gd5-tree-refusal` and `gd6-venue-release`). `prove.py --list --unit
  --record` writes a unit's red record to `.sdlc/g2/`, and `progress`
  refuses a `green` task without a current one. A test that passes before
  the code stands only as a behavior pin that a mutation makes fail.
  `/sdlc g2 {id}` asks a person G2.3's 7 items and records the review.
  `specs/boundaries.yaml` declares the trust boundaries and the public
  contracts, and G2 reads their threat models and baselines. `g2-check`
  reads the verdict, the tree shows G2, and `progress` refuses a task's
  start and done while the design has not passed. `/sdlc g1` names
  `/sdlc g2 {id}` as the next step where G2 is active. The kit turns G2 on
  for itself. Kit `0.27.1` -> `0.28.0`; the contract schema stays at
  `1.5.0`.
  Delta note: a repository born from `/sdlc init` keeps its gates. In every
  repository, QA's red run in `/sdlc execute` now exports the commit that the
  session began on, given as `at`, where it exported `HEAD`. To turn G2 on,
  list `G2` under `active_gates` in `.sdlc/config.yaml`, name each feature
  that already started under `g2.exempt`, have a person write
  `specs/boundaries.yaml` and `specs/components.yaml`, and pin the install
  ref to the tag. A repository with its own `scope_check.free_paths` adds
  `.sdlc/` there, since the red record is committed.

## 0.27.1 - 2026-12-23 (tag `v0.27.1`)

- **The session loop's launcher holds at its five edges** (`loop-edges`,
  units `le1-launcher`, `le2-start` and `le3-pins`). A sidebar report
  returns within 6 seconds, on Windows too, while a process it started
  keeps its output open. A sentinel that cannot be moved no longer hides
  `/sdlc loop off`, a session with no change for 60 minutes or a session
  that exits with no wrap. The start types the launcher's command only
  into the repo's own `sdlc-loop` tab, recorded in `tab.json`, or a new
  tab, and never into another `sdlc-loop` tab. Two starts at once start
  one launcher: each takes `start.lock` first, and a lock 60 seconds old
  stops no start. Tests now pin how a failed `gh` call in the loop's stop
  ends, and a failed `git rev-parse --absolute-git-dir` in the start and in
  a launcher given no pane; those lines did not change. Kit `0.27.0` ->
  `0.27.1`; the contract schema stays at `1.5.0`.
  Delta note: no consumer change. The first start after the upgrade opens
  a new `sdlc-loop` tab, since no `tab.json` stands yet; close the old one
  by hand.

## 0.27.0 - 2026-12-20 (tag `v0.27.0`)

- **A run the loop's own wrap left restarts with no question**
  (`planned-wrap`, units `pw1-mark`, `pw2-restart-flow` and
  `pw3-loop-wrap`). `task.py wrap` writes `wrapped.json` in the unit's
  run folder, and `task.py restart` reads a run with that mark and no
  stop record as `wrapped`. `/sdlc execute` then shows
  `Execution restarted after a planned wrap` and starts the task with
  no question; a run left with no wrap still asks `Restart at
  {task}?`. The loop's wrap (L5) runs `task.py wrap` after the push,
  when its session runs `/sdlc execute` and the run has not ended. Kit
  `0.26.1` -> `0.27.0`; the contract schema stays at `1.5.0`.
  Delta note: no consumer change.

## 0.26.1 - 2026-12-20 (tag `v0.26.1`)

- **The self-pin PR opens and merges with no click** (`self-pin`, units
  `sp1-read-pins`, `sp2-open-pr` and `sp3-watch-checks`). The new
  `.github/workflows/self-pin.yml` runs on each tag push, as a GitHub App
  the user makes once, and calls `.github/scripts/self_pin.py`. For a
  release tag later than the pins it moves each pin on a new branch,
  opens the self-pin PR, turns on auto-merge for that PR alone and closes
  an older self-pin PR. It then watches `test` and `contracts` for 25
  minutes: when both pass it waits up to 5 minutes for the merge; when
  one does not, the PR stays open and a `needs-ruling` issue names it
  (SC3.1). A run that stops on an error before the PR merges files a
  `needs-ruling` issue from the workflow's last step (SC3.2). Kit
  `0.26.0` -> `0.26.1`; the contract schema stays at `1.5.0`.
  Delta note: no consumer change. The kit's own repo needs the App
  (`SELF_PIN_APP_ID`, `SELF_PIN_APP_KEY`) before the first tag push runs
  green.

## 0.26.0 - 2026-12-20 (tag `v0.26.0`)

- **The kit ships `/sdlc:resume-session`** (`resume-session`, units
  `ks1-resume-mode`, `ks2-kit-skill` and `ks3-restart-goes-on`). The skill
  reads the project's state, checks git, reports the ready state and, in a
  herdr pane of a kit repo, runs `herdr_start.py --resume`, which turns the
  loop on and starts a launcher. With the loop on and Next set, the same
  turn starts the first Next; with Next `(none)` it runs the wrap. The
  launcher now types `/sdlc:resume-session`, which a skill of the user's own
  named `resume-session` cannot shadow. Kit `0.25.0` -> `0.26.0`; the
  contract schema stays at `1.5.0`.
  Delta note: the launcher's second typed line changes from `/resume-session`
  to `/sdlc:resume-session`; its printed lines and exit codes do not change.
  A step the user added to their own `/resume-session` is no longer needed.
- **The launcher reuses its tab.** `herdr_start.py` runs the launcher in the
  repo's open `sdlc-loop` tab and opens one only when it finds none free (one
  pane, no agent in it, at the repo's folder). Before, each launcher that
  ended left its tab and the next start opened another.

## 0.25.0 - 2026-12-10 (tag `v0.25.0`)

- **The launcher finds its pane and starts itself** (`launcher-finds-pane`,
  units `lf1-pane-arguments`, `lf2-find-pane`, `lf3-follow` and
  `lf4-resume-start`). `herdr/herdr_loop.py` takes no pane id and reads the
  one Claude pane of its repo, refuses its own pane, and follows Claude to
  one other pane within 5 minutes. The new `herdr/herdr_start.py` starts a
  launcher in a new tab of the session's space, with the focus left where
  it was; a step the user adds to `/resume-session` calls it, and so does
  `/sdlc loop on` through `loop: start:` in `.sdlc/config.yaml`. `loop.py
  on` takes `--no-start`; `loop.py off` writes `off.json` and `on` removes
  it, so after `/sdlc loop off` `/resume-session` starts no launcher. Kit
  `0.24.0` -> `0.25.0`; the contract schema stays at `1.5.0`.
  Delta note: `loop.py on` now prints the lines of the start command after
  its own, when `.sdlc/config.yaml` names one; with no `loop: start:` it
  acts as before. The launcher keeps `launcher.json` in the loop folder
  while it runs.

## 0.24.0 - 2026-12-02 (tag `v0.24.0`)

- **Each loop's state shows in herdr's sidebar** (`session-loop-sidebar`,
  units `sb1-sidebar-tokens`, `sb2-sidebar-stops` and
  `sb3-sidebar-waiting`). The launcher (`herdr/herdr_loop.py`, opt-in)
  reports four tokens, source `sdlc-loop`: `sdlc_position`, the position of
  the last wrap; `sdlc_strikes`, `strikes {N}`; `sdlc_status`, `waiting {N}m
  left` while a human-needed stop waits, or one of the five stop reasons
  (`stopped: two strikes`, `stopped: session exited`, `stopped: no change
  60m`, `stopped: self-wrap`, `stopped: Next empty`); and the space's
  `sdlc_loop`, set at `stopped: session exited` only. `/sdlc loop off`
  clears the pane's tokens. The rows to add to the herdr config are in
  `herdr/README.md`; the kit never writes that config. Kit `0.23.0` ->
  `0.24.0`; the contract schema stays at `1.5.0`.
  Delta note: the launcher now sets aside an old `self-wrap` or `pick`
  sentinel at its start, as `sentinel.seen.json`; in 0.23.0 it had to be
  deleted by hand before a new launcher.

## 0.23.0 - 2026-11-23 (tag `v0.23.0`)

- **Sessions restart themselves until you are needed** (`session-loop`,
  units `l1-loop-files`, `l2-loop-launcher`, `l3-loop-stops` and
  `l4-loop-rules`). `/sdlc loop on` turns the loop on; a launcher in a pane
  of your own (`herdr/herdr_loop.py`, opt-in) types `/clear` and
  `/resume-session` after each wrap. A session in a loop files its
  `needs-ruling` issue at a stop that needs you and sets a 55-minute timer; a
  reply in the session goes on, and with none the session wraps itself and
  the loop stays stopped. The new flow is `skills/sdlc/flows/loop.md`, the
  new hooks are `hooks/loop_on.py` and `hooks/loop_ask.py`. While the loop
  is on, `loop_ask.py` refuses an `AskUserQuestion` dialog and points the
  session at the stop rule, which asks in a plain message. Kit `0.22.2` ->
  `0.23.0`; the contract schema stays at `1.5.0`.
  Delta note: `hooks/hooks.json` gains a `SessionStart` entry and a
  `PreToolUse` entry (matcher `AskUserQuestion`); a session in a repo with
  no loop reads and loses nothing from either.
  Delta note: the `needs-ruling` label is yours to create once per repo,
  with `gh label create needs-ruling`; without it `/sdlc loop on` still turns
  the loop on, but a stop refuses and is an ordinary stop.

## 0.22.2 - 2026-11-16 (tag `v0.22.2`)

- **G1's reads and words close their edges** (`g1-requirements-spec`,
  units `s8-honest-reads`, `s9-one-line-refusals` and
  `s10-words-and-folds`). The readings read what the files hold, the
  refusals print one line each, and one reader takes a `Ready:` row for
  both `g1-check` and the tree. `g1.md` R5 now says that `checked` covers
  an item that does not apply to the feature. Kit `0.22.1` -> `0.22.2`;
  the contract schema stays at `1.5.0`.
  Delta note: a G1.2 record of the two-file form counts as absent, so
  G1.2 reads `to do` until `g1-record model` runs again.
  Delta note: a `g1.schemas` pattern that matches no file, or no
  `g1.schemas` key, now reads `to do` for G1.1 where it read `done`; the
  note stands on G1.1 until a pattern matches a file.

## 0.22.1 - 2026-11-12 (tag `v0.22.1`)

- **G1 starts from a plain request** (`g1-requirements-spec`, unit
  `s7-plain-request`). Where G1 is active for a feature, `new` refuses to
  scaffold while `docs/features/{id}.md` is no file, and writes nothing.
  G1.3 reads `failed` with the new rule RS302 until that document stands and a
  review of it passes. `intake.md` I3 reports any other failure of `new` and
  returns to the conversation; `g1.md` R5 asks no item when the document is
  missing. Kit `0.22.0` -> `0.22.1`; the contract schema stays at `1.5.0`.
  Delta note: a contract with no feature document now reads `G1.3 failed`
  where it read `to do`; write the document or add the id to `g1.exempt`.

## 0.22.0 - 2026-11-02 (tag `v0.22.0`)

- **Each stop writes a stop record** (`run-restart`, unit `rs1`). `stop.json`
  stands in the unit's run folder, `{git folder}/sdlc-run/{contract}/{unit}/`,
  and `rounds.json` moves there. Delta note: an `sdlc-rounds.json` that a
  0.21 run left in the git folder is no longer read; delete it by hand.
- **A stopped run restarts in a fresh session** (`run-restart`, unit `rs2`).
  `/sdlc execute {contract} {unit} --answer TEXT` starts at the stopped task,
  with no earlier task run again. `task.py restart` shows the state and
  `task.py keep` saves what a task hands on, in `run.json`. The steps are in
  `skills/sdlc/flows/restart.md`.
- **A third FAIL can restart the task** (`run-restart`, unit `rs3`). After an
  answer ruled enough (`--enough` when headless), `restart --go --fresh` gives
  the task three fresh rounds.
- **An abandoned run restarts on the user's word** (`run-restart`, unit `rs4`).
  A run folder with no stop record restarts at the task in hand.
- **A restart shows each progress record that disagrees** (`run-restart`, unit
  `rs5`). `task.py restart` lists a task before the one in hand whose record
  is missing or not done, run.json winning. Measured: four restarts of one
  unit each read 40,074 tokens at the first request, the fourth equal to the
  first, against 281K for session 129's eighth `--resume`. Kit `0.21.1` ->
  `0.22.0`; the contract schema stays at `1.5.0`. Delta note: pull this
  release, then delete any `sdlc-rounds.json` a 0.21 run left.

## 0.21.1 - 2026-10-28 (tag `v0.21.1`)

- **The wall passes the session's own calls and the declared test command**
  (`execution-team`, unit `e3-wall`). `hooks/wall.py` holds only a call whose
  event carries an `agent_id`, a workflow member's, so the Orchestrator's own
  calls pass while a member's task runs. A Bash call whose words equal the
  declared `test.command` or `test.build` passes, though it names a walled
  folder. Delta note: a consumer may declare its command with its tests
  folder; the kit's own does again.
- **The flow's rounds, stops and end** (`execution-team`, units `e5-rounds`
  and `e4-team`). The flow passes a FAIL's reasons and a question to `task.py`
  in single quotes, so a backtick or `$` in them no longer runs. Prove-red
  after a QA-channel FAIL at two-key runs at the unit's base commit
  (`prove.py --at`). A question from the QA verifier at two-key names the QA
  verifier. A FAIL's reasons join as the design's stop sample draws them. A
  green run closes its unit (`taskcontract progress done {contract}/{unit}`),
  so the tree reads it done. The Dev verifier reads a feature document's
  "Error messages, verbatim" and "Constraints" sections where it has them.
  Kit `0.21.0` -> `0.21.1`; the contract schema stays at `1.5.0`. Delta note:
  pull this release before a repository's first team run.

## 0.21.0 - 2026-10-28 (tag `v0.21.0`)

- **A repository declares its test command and its wall** (`execution-team`,
  unit `e1-declaration`). `.sdlc/config.yaml` gains `test:` (`command`, `file`
  and `build`, each an argument list) and `wall:` (`functional`, `unit`, `code`
  and `interface`); the kit declares its own. `workflows/tools/task.py start`
  opens one task and writes the task file `sdlc-task.json` in the git folder;
  with no `test.command` it prints `Task {task} did not start: the repository
  declares no test command.` Delta note: `/sdlc init` writes neither block; a
  consumer writes its own.
- **The scripts run the declared command** (`execution-team`, unit
  `e2-scripts`). `prove.py` and `receipts.py` move to `workflows/tools/`.
  `prove.py` runs the declared `test.file` (or `test.command`) from an export
  of the repository; `receipts.py` runs each argument list of its receipts
  file from the repository root. Pytest only where it is declared, with no
  prototype. Delta note: a consumer's suite need not be
  pytest.
- **The wall** (`execution-team`, unit `e3-wall`). While a task runs, a
  PreToolUse hook in the plugin (`hooks/wall.py`) refuses each tool call that
  crosses the wall: the Developer reads no functional test, and QA reads no unit
  test and no implementation body. `python -m taskcontract interface {file}`
  prints a Python file's signatures without their bodies, for QA. Delta note: the
  hook also refuses a declared `test.command` that names a walled folder, so
  declare the command without the folder (lifted in 0.21.1, whose hook passes
  the declared command).
- **The team ships in the plugin** (`execution-team`, ADR 0040, unit
  `e4-team`). The four members (QA, the QA verifier, the Developer and the Dev
  verifier) are workflows in the plugin's `workflows/` folder, started by
  `/sdlc execute {contract} {unit}` (`skills/sdlc/flows/execute.md`) as
  `{plugin}:{operator}` at the execution row's model and effort in
  `.sdlc/workflow.md`; the Orchestrator is the session running the flow, and
  `receipts.py` holds approve-commit. The flow runs a unit's seven tasks,
  write-tests to two-key, and shows one line a task. Delta note: nothing is
  copied into a consumer; ADR 0040 amends ADR 0039's "a plugin hook never
  blocks" for the wall.
- **Rounds, stops and the draft PR** (`execution-team`, unit `e5-rounds`). A
  FAIL returns its task to its channel with its reasons, up to three rounds,
  each counted in `sdlc-rounds.json` by `task.py fail`. The run stops with no
  PR when `task.py fail` exits 1 on a task's third failed round, or when a
  member returns an error or a question, recorded by `task.py stop`. A run
  whose last task passes pushes the unit's branch and opens a draft PR with
  `gh pr create --draft`; it never marks the PR ready and never merges it. Delta
  note: with no GitHub remote the run ends after two-key with no Draft PR line.
- **A batch-file repository builds one unit** (`execution-team`, unit
  `e6-batch-run`). In a copy of `tests/fixtures/batch-repo/`, a repository whose
  declared `test.command` is `[test.bat]`, the shipped team ran one unit from
  write-tests to two-key and ended green (a manual receipt). Kit `0.20.0` ->
  `0.21.0`; the contract schema stays at `1.5.0`. Delta note: to run the team,
  pull this release and declare `test:` and `wall:`; on Windows a batch suite
  that calls `find` or `sort` puts System32 first on its own PATH.

## 0.20.0 - 2026-10-18 (tag `v0.20.0`)

- **G1.1 reads the linter's record** (`g1-requirements-spec`, ADR 0038, unit
  `s1-lint`). `python -m taskcontract g1-record lint <id>` runs the linter each
  `g1.schemas` entry names, Spectral or `buf`, on the schemas in the feature's
  scope and writes one record that holds a run for each entry; `g1-check <id>`
  prints each condition's status. G1.1 reads `done` when the record shows each
  schema clean under its pin, and `to do` where the contract's scope cannot be
  read. Delta note: the kit ships no linter; install one and commit its pin.
- **G1.2 reads the model checker's record** (`g1-requirements-spec`, unit
  `s2-model`). `g1-record model <id>` runs each hard core's checker, TLC or P,
  under the model's pinned configuration and writes the record; G1.2 reads `done`
  when each hard core in the feature's scope has a model its checker passes. The
  hard cores are the components `specs/components.yaml` declares, which
  `taskcontract/schemas/component-declaration.schema.json` at version 1.0.0
  validates. Delta note: the kit ships no checker; install TLC or P, and a person
  writes `specs/components.yaml`.
- **A person signs G1.3 at the venue** (`g1-requirements-spec`, unit
  `s3-review`). `/sdlc g1 <id>` runs after intake: it lints, checks the models and
  asks a person each of G1.3's 11 items, one at a time. `g1-record review` writes
  the review only on that person's name, seat and word, and G1.3 reads `done` when
  the review checks all 11 items on the revisions the contract was derived from.
  Delta note: an agent never answers an item.
- **The tree shows G1** (`g1-requirements-spec`, unit `s4-tree`). Where G1 is
  active for a feature the tree shows G1 with each condition's status and each
  diagnostic, and G1.3 with its seat and its revisions; the pane watches
  `.sdlc/g1`. Delta note: a feature the `g1.exempt` list names, and a repository
  with `G1` absent from `active_gates`, print as 0.19.0 prints them.
- **No task starts before G1 passes** (`g1-requirements-spec`, ADR 0038, unit
  `s5-start`). Where G1 is active for a feature, intake's report for a ready
  contract ends on `Next step: G1. Run /sdlc g1 {id}.`, and `progress start` and
  `progress done` refuse while G1 does not read `done`, with exit 2 and one line on
  stderr; `block` and `run` stay open. Delta note: ADR 0038 amends ADR 0031's
  "shown and never enforced" for this refusal.
- **G1 is on at the kit and written down** (`g1-requirements-spec`, unit
  `s6-release`). `.sdlc/config.yaml` lists `G1` and holds the `g1` key: the
  features closed at this release and this one stand on `g1.exempt`, and
  `taskcontract/schemas/*.json` lint under `.spectral.yaml`.
  `specs/components.yaml` declares no component. `USAGE.md` reads green
  throughout. Kit `0.19.0` -> `0.20.0`; the contract schema stays at `1.5.0`.
  Delta note: a repository born from `/sdlc init` keeps G0 alone; to turn G1 on,
  list `G1` under `active_gates`, write the `g1` key and `specs/components.yaml`,
  and pin the install ref to the tag.

## 0.19.0 - 2026-10-07 (tag `v0.19.0`)

- **A requirements run writes the requirements document**
  (`document-split`, ADR 0037, unit `d1-requirements`).
  `/sdlc:product-specification-interview <id>` asks for a PO seat alone
  and writes the request half at `docs/features/<id>.md`, with the Terms
  and the Gherkin, then names the design run as the next command. Delta
  note: that run no longer asks for an engineer seat, and
  `templates/feature-document.md.template` is gone, replaced by
  `requirements-document.md.template` and `design-document.md.template`.
- **A design run writes the design document** (`document-split`, unit
  `d2-design`). `/sdlc:product-specification-interview <id> design`
  reads a signed requirements document, asks for an engineer seat alone
  and writes the solution half at `docs/features/<id>.design.md`, with
  its state file at `docs/features/<id>.design.state.yaml`. Its r1 names
  the requirements revision it stands against, and it asks the four
  consult cases. Delta note: a design run stops on a combined document;
  split it by hand first.
- **Each seat signs in its own document** (`document-split`, unit
  `d3-signing`). The checks before signing run on that seat's document
  and state file, and land as a `Measured:` row there; ready check 15
  reads the four cases. A design run that finds a newer requirements
  revision asks the engineer seat to confirm the design against it.
  Delta note: the design document's ready checks are 11 to 15, where
  0.18.0 read 11 to 14.
- **The tree shows a pair as one feature** (`document-split`, unit
  `d4-tree`). A feature's line gains a second mark, the design
  document's newest text revision, and the solution half reads its
  signature from the design document. For a pair through intake the
  drift mark reads each table against its own `Ready:` row. Delta note:
  none; a feature with no design document prints as 0.18.0 prints it.
- **Intake reads a pair** (`document-split`, unit `d5-intake`).
  `/sdlc intake docs/features/<id>.md` takes the requirements document's
  path and finds the design document beside it. A refusal parks the pair
  with one `Parked:` row in each table. With nothing standing, intake
  stops on a missing signature or a stale design, and on ready writes
  one contract and one `Ready:` row in each table. The engineer seat's
  checks before signing report a stale design with the message intake
  prints. Delta note: intake stops with `No design document for {id}.
  Run the design interview first.` where no design document stands.
- **The release is written down** (`document-split`, unit `d6-release`).
  Intake stops, with nothing written, on a combined document: one
  message for a document with no `Ready:` row, one for a document
  through intake, whose contract stands. `USAGE.md` reads green
  throughout. Kit `0.18.0` -> `0.19.0`; the contract schema stays at
  `1.5.0`. Delta note: a combined document with no `Ready:` row is split
  by hand into a pair before intake; pin the install ref to the tag.

## 0.18.0 - 2026-10-02 (tag `v0.18.0`)

- **The interview writes the ratified format** (`feature-document`, ADR
  0029 as ADRs 0033 to 0036 amend it, unit `f1-format`).
  `/sdlc:product-specification-interview` writes the feature document at
  `docs/features/<id>.md` from r1, with its state file beside it at
  `docs/features/<id>.state.yaml` (`spec-interview-state/2`): the revision
  table, the title line, the status line, then the sections in ADR 0029's
  order, each under its tag. The tree shows the document as a feature
  before intake from its first revision. Delta note: a state file at the
  old `REQUEST_<slug>_*.state.yaml` path is never read; a run for that id
  starts fresh.
- **One flow per half, and a Gherkin step** (`feature-document`, unit
  `f2-sections`). The interview asks the request half and then the
  solution half, one question at a time, and writes each section as its
  step closes. Once the checks stand it derives one scenario per check,
  and the PO seat accepts, changes or drops each; a check whose scenario
  cannot be derived from it, or is dropped, is a thin check, marked OPEN.
  Delta note: `flows/sections.md` is gone,
  replaced by `flows/request.md` and `flows/solution.md`.
- **The checks before signing, and the signatures** (`feature-document`,
  ADRs 0033 and 0034, unit `f3-signing`). Before a seat signs its half,
  the interview runs `python -m taskcontract lang-check --draft <state
  file>`, which reads the state file and writes nothing, and reads that
  half's ready checks: 1 to 8 for the request half, 11 to 14 for the
  solution half. `CL014` reports a new term that matches a ratified one.
  Each run lands as a `Measured:` row, each gap is marked OPEN, and the
  seat's word to sign stands: its signature is a `Signed:` row. Delta
  note: `lang-check` without `--draft` prints what 0.17.0 prints;
  `flows/readiness.md` and its five rules are gone.
- **Intake holds the definition of done** (`feature-document`, ADR 0036,
  unit `f4-intake`). On a feature document, intake refuses ready while an
  OPEN mark stands, a ready check has a gap, a check stands in no unit or
  in two, or a unit delivers no check. A refusal writes one `Parked:` row
  that names every thing that stands, and no contract. On ready, intake
  copies each unit's `done_means` word for word, and its `Ready:` row
  names both seats and the revision each signed. Delta note: intake no
  longer reads an Implementation section, and the tree no longer counts a
  `Parked:` row as a text change.
- **The release is written down** (`feature-document`, unit
  `f5-release`). `USAGE.md`'s interview section reads green throughout.
  Kit `0.17.0` -> `0.18.0`; the contract schema stays at `1.5.0`. Delta
  note: none beyond the notes above; pin the install ref to the tag.

## 0.17.0 - 2026-09-30 (tag `v0.17.0`)

- **Gates roll up their features** (`tree-first-level`, ADR 0035, unit
  `t1-gate-rollup`). A gate item at the first level reads the roll-up of
  the features' verdicts at its gate, and each of its conditions reads
  that condition across the same verdicts. An `inactive` verdict never
  counts, and a closed feature's verdicts count as they read. A gate item
  or condition that is not `done` names each feature holding it back,
  `<feature> holds <id> at <status>`. A finding counts in no roll-up.
  Delta note: none; a gate item that read `to do` now reads what its
  features read.
- **A feature document shows before intake** (`tree-first-level`, unit
  `t2-before-intake`). Each `.md` file directly under `docs/features/`
  with no `specs/<id>/contract.yaml` shows at the first level from its
  first revision, named by its title line's words after the first ` - `,
  else `(no title)`. Its G0 verdict reads `to do` and counts in the
  roll-up of `gates/G0`. Once intake writes the contract, the feature
  stays one item and takes its name from the contract's `title`. Delta
  note: while a document waits for intake, it holds `gates/G0` at `to do`
  or `doing`.
- **Revisions and halves** (`tree-first-level`, ADR 0034, unit
  `t3-halves`). A feature before intake marks its document's revision,
  `no contract: document rN` or `no revision table`, and shows two halves,
  `<id>/request` and `<id>/solution`. A half reads `done`, `by <signer> at
  rN`, when a row in ADR 0034's form signs it (`rN: Signed: request half`
  or `rN: Signed: solution half`), else `to do`. The feature reads `to
  do` until a half is signed, then `doing`, and never `done`. The drift
  mark leaves out `Signed:` rows. Delta note: a signature typed in words
  reads unsigned; add a `Signed:` row that restates it.
- **The release is written down** (`tree-first-level`, unit
  `t4-release`). `USAGE.md` section 9, "Following the work", reads green
  throughout. Kit `0.16.0` -> `0.17.0`; the contract schema stays at
  `1.5.0`. Delta note: none beyond the notes above; pin the install ref to
  the tag.

## 0.16.0 - 2026-09-26 (tag `v0.16.0`)

- **Each item shows its plain name, and a contract its `title`**
  (`project-tree`, ADR 0032, unit `o2-titles`). Each item line opens on
  its id and its plain name: a gate's, a condition's or a task's name from
  the kit's lists, a unit's `done_means`, a check's sketch line, a
  finding's `statement`, a contract's `title` or `(no title)`. Only a
  contract keeps a summary, its `intent`, and `taskcontract tree <id>`
  prints `summary:` for a contract alone. Schema `1.4.0` -> `1.5.0`: an
  optional top-level `title`, one line that holds more than blanks; a blank
  title or one with a line break fails the draft profile with `TC002`.
  Intake copies it from the feature document's title line. Delta note:
  additive; a contract without `title` validates as before and reads `(no
  title)` until one line names it.
- **Gates open into their conditions** (`project-tree`, unit
  `o1-conditions`). `taskcontract/data/gates.yaml` lists every gate's
  conditions, 57 in all; each of G0's three reads the validator rules it
  owns, and one that is not done lists its diagnostics. Each contract shows
  its active gates, then the next gate marked `inactive`, which never counts
  toward its status. A finding whose `gate:` names a condition stands under
  that condition. Delta note: none; no gate checks anything new.
- **A feature reads stale against its document** (`project-tree`, unit
  `o3-stale`). The tree opens `docs/features/<id>.md` for its revision
  table only and marks the feature `stale: document rN, contract from rM`,
  `no feature document` or `no "Ready:" row`. Intake writes its `Ready:`
  row as `rN: Ready: ... derived from rM`. Delta note: none; a repo with no
  feature documents reads `no feature document` on each contract.
- **Blocked and waiting items name why** (`project-tree`, unit
  `o4-statuses`). A blocked task names its `--reason`, and the approval
  that holds the current task names its unit's `confirmed_by` seats,
  `seat: <seats>`. A closed contract reads `done` whatever its verdicts
  read. Delta note: none.
- **`taskcontract tree --follow` is an interactive outline**
  (`project-tree`, units `o5-pane-outline` and `o6-pane-keys`). With the
  new `pane` extra (Textual `>=8.2,<9`), the pane shows the whole tree,
  each feature open down to its units, moved through with the arrow keys,
  clicks and the wheel, and a cursor line holds the item's reference and
  whole plain name. A closed item shows its group, `(<n> items:
  <counts>)`. A render keeps the cursor and every open item; the waiting
  line, the notify command and Ctrl-C's exit 0 carry over, and the lines
  0.15.0 wrote to stderr show inside the pane. The where-am-I line and the
  fold lines retire; `tree: pane: parts:` and `fold:` keep working. Delta
  note: `--follow` needs the extra, and without it prints the install line
  and exits 2. Install it at the tag: `pip install "sdlc-taskcontract[pane]
  @ git+https://github.com/JJandDjango/sdlc-kit.git@v0.16.0"`.
- **The release is written down** (`project-tree`, unit `o7-release`).
  `USAGE.md` section 9, "Following the work", reads green throughout. Kit
  `0.15.0` -> `0.16.0`; the contract schema goes to `1.5.0`. Delta note:
  none beyond the notes above; pin the install ref to the tag.

## 0.15.0 - 2026-09-23 (tag `v0.15.0`)

- **`taskcontract tree` prints the work as one tree** (`tree-view`,
  ADR 0031, units `t1-tree-shape`, `t2-summaries-and-links` and
  `t3-status-and-cursor`). The tree is derived from the repo's files at
  every run and never stored: the gates first, each with the findings
  that name it, then each contract with its verdict at every active gate,
  its units, each unit's seven tasks and its checks. Every item but a
  finding reads one of six statuses (`to do`, `doing`, `done`, `failed`,
  `blocked`, `waiting on a seat`), and a finding shows its kind. Each item
  carries its source's own text as its summary, its links from
  `depends_on` and a finding's `gate:`, and a contract's feature doc as a
  file reference; the tree reads no document and writes no file. A `G0`
  verdict reads the validator and names the command and the commit it
  read. Delta note: none; the command is new, and no gate reads what it
  prints.
- **`taskcontract progress` records task steps and check runs**
  (`tree-view`, units `t4-check-runs` and `t5-task-writers`). `progress
  run <check> [--expect red|green] -- <command>` runs a check's command
  and records red or green beside what it expected, with the command, the
  commit and a `dirty` mark. `progress start`, `done` and `block` record a
  task step: an approval's `done` names its seat with `--by`, a `block`
  its reason with `--reason`, and `done` on a unit or a contract closes
  every task and check under it. The records live in
  `.sdlc/progress/<contract>.yaml`, local files that no gate, check, audit
  or hook reads, in a folder that ignores itself. Delta note: none; a repo
  that never runs the command has no folder, and every task reads `to do`.
- **`taskcontract tree <id>` prints one item for an agent** (`tree-view`,
  unit `t6-query-face`). One block of at most seven lines: the item's
  line cut after its evidence, then its summary, its links, its feature
  doc, its file reference at the line the item starts, and the kit page
  that defines a gate or a task. An id that names two items prints both;
  an unknown id exits 2. A unit whose `depends_on` repeats an entry now
  links it once, and a line break inside a field reads as one space, on
  every face. Delta note: none.
- **`taskcontract tree --follow` keeps a pane on the current task**
  (`tree-view`, units `t7-pane-face` and `t8-approval-notify`;
  `pane-view`, units `p1-where-line` to `p4-fold-names`). The pane shows
  the path to the current task under a where-am-I line, with each item
  under another by the last segment of its id, folds the other items at
  each level into one line of counts, and redraws within two seconds of a
  change to a source file, a vocabulary change taking longer on a repo
  with many contracts. At an approval its first line reads `waiting
  on a seat: <approval> for <unit>`, and the optional `tree: notify:`
  command runs once per arrival with the item's id in `SDLC_NODE`. Two
  optional keys, `tree: pane: parts:` and `tree: pane: fold:`, choose
  what the lines hold. Delta note: none; every key is optional, and the
  config template carries none of them.
- **The release is written down** (`tree-view`, unit `t9-release`).
  `USAGE.md` section 9, "Following the work", reads green: the tree and
  its ids, the six statuses and their evidence, the three modes, the
  seven tasks, the progress commands and every refusal they print, the
  notify command, and the pane's lines. Kit `0.14.0` -> `0.15.0`; the
  contract schema stays at `1.4.0`. Delta note: none beyond the notes
  above; pin the install ref to the tag.

## 0.14.0 - 2026-09-21 (tag `v0.14.0`)

- **`entities:` is required at the ready profile** (`g0-declaration`,
  ADR 0030, unit `d1-schema-entities`). Schema `1.3.0` -> `1.4.0`: the
  field moves into `ready_delta`, and the base drops `minItems: 1` so
  `entities: []` validates. The empty list is a declaration, not an
  omission: it states that the contract operates on no glossary term. A
  contract that carries no `entities:` at all reports the new `TC017`,
  which names the field and the empty-list option. The draft profile is
  unchanged: a parked draft still passes it, and the `new` skeleton still
  reports only the `TC007` its TODO intent trips. Delta note:
  every contract a consumer holds at ready gains one field. The fix is
  an edit, not a re-intake - add `entities:` with the glossary terms the
  contract operates on, or `entities: []` when it operates on none - and
  `USAGE.md` carries the adoption path. A consumer on an unpinned
  install turns red at upgrade; pin the install ref to the tag.
- **A ratified `intake-seat` roster is required at the ready profile**
  (`g0-declaration`, ADR 0030, unit `d2-roster-required`). The
  confirmation join used to return early when the term was absent or
  still draft, so G0.3 checked no unit at all in a repo without a
  roster. It now reports the new `TC018` once per contract at `$`, in
  two wordings: the term does not exist, or the term is not ratified.
  Both name `specs/vocabulary/intake-seat.yaml`, the file to author and
  ratify. With the roster ratified, TC016 behaves exactly as before.
  Ready profile only, and only for a contract inside a `specs` tree, so
  the draft profile and loose files are unchanged. Delta note: a repo
  that never authored a roster turns red on every contract at once, and
  one remedy clears them all - `/sdlc vocab add intake-seat` drafts the
  term, and ratifying it is the single human action. Ratifying the
  roster also arms TC016, so units that never recorded an answer report
  it; that is the adoption path in `USAGE.md`, and the session
  write-guard unlocks the contract for exactly those edits while it
  fails ready.
- **`/sdlc audit` still reads a parked draft as parked** (`g0-declaration`,
  ADR 0030, unit `d7-audit-parked-rule`). The audit called a contract
  parked only when its ready failures were exactly `TC003`. Once the two
  declarations became required, a parked draft that had not yet declared
  returned `TC003` with `TC017` or `TC018` and read `CONTRACT-INVALID` at
  exit 1 - which would have made this release break the promise it
  states, that the draft profile is unchanged and a parked contract may
  carry neither input. A contract is now parked when `TC003` stands and
  every other failure is a declaration it has yet to make, and the parked
  line names them: `legal draft parked on <blockers>; still to declare:
  TC017, TC018`. A parked contract owing nothing keeps today's line. Any
  other failure beside `TC003`, such as a missing `non_goals`, still
  reads `CONTRACT-INVALID`. Delta note: a consumer's *parked* contracts
  raise no new red from the upgrade itself, and the parked line tells
  them what each one owes before they unpark it. That holds until the
  consumer ratifies `intake-seat` to clear `TC018`: the ratification
  arms `TC016`, and a parked contract whose units carry no
  `confirmed_by` then reads `TC003` with `TC016`, which the audit does
  not park, so it reads `CONTRACT-INVALID` until its units carry
  answers. The parked contract fails ready, so the session hook leaves
  it open to that edit. Their ready contracts do turn red on `TC017`
  and `TC018` until they declare, as the two notes above say.
- **The `new` skeleton names `entities:` and sets no value**
  (`g0-declaration`, ADR 0030, unit `d3-scaffold-comment`).
  `taskcontract new` writes one comment line naming the field and leaves
  it unset: a default `entities: []` would declare, on the author's
  behalf, that the contract operates on no glossary term. At the draft
  profile the skeleton still reports only `TC007`, its TODO-intent
  tripwire; at ready it also reports `TC017` until the author declares.
  Delta note: none; a contract already scaffolded keeps its file.
- **Intake checks the roster first and always declares `entities:`**
  (`g0-declaration`, ADR 0030, unit `d4-intake-flow`). `/sdlc intake`
  reads `vocab-list` before it scaffolds anything; with no ratified
  `intake-seat` it stops with one line naming
  `specs/vocabulary/intake-seat.yaml` and `/sdlc vocab add intake-seat`,
  so it never authors a contract that `TC018` would block. Every contract
  it writes carries `entities:`. When the request matches no ratified
  term it proposes `entities: []` and writes it only on the PO seat's
  confirmed answer, including when the fix loop drops the last ref.
  Delta note: none; the flow arrives with the install.
- **Init seeds the seat roster in a greenfield repo and names it in a
  brownfield one** (`g0-declaration`, ADR 0030, unit
  `d5-init-seeds-roster`). Greenfield `/sdlc init` asks who holds the
  seats and writes `specs/vocabulary/intake-seat.yaml` ratified, with the
  seats as its values, beside the other seed terms. A brownfield run
  whose roster is absent or still draft ends its report with a note: no
  contract reaches ready until `intake-seat` is ratified, and
  `/sdlc vocab add intake-seat` drafts it. Delta note: none; a repo
  already initialized re-runs nothing.
- **The adoption path is pinned and written down** (`g0-declaration`,
  ADR 0030, unit `d6-adoption-and-release`). Two hook tests hold the
  session hook's dynamic exemption to what adoption needs, one per
  declaration: a contract the new doors fail (`TC017`; or `TC018`, then
  `TC016` once the roster is ratified) is open to the edit that repairs
  it, and it locks again once it passes. `USAGE.md` marks this release
  green: the adoption path, the roster step in both init modes, the
  `ApplyDiscount` example declaring its terms, and `TC017` and `TC018`
  rows in troubleshooting. The skill's `SKILL.md` states the required
  declaration and follows the intake and init flows. Kit `0.13.0` ->
  `0.14.0`. Delta note: none beyond the notes above; pin the install ref
  to the tag.

## 0.13.0 - 2026-09-18 (tag `v0.13.0`)

- **The session hook: the spec channel closed to sessions**
  (`playbook-guardrails`, ADR 0027 gap 1). `/sdlc init` renders
  `.sdlc/hooks/protect_specs.py` (kit-owned) and wires it in
  `.claude/settings.json` (merge target, printed when present) as a
  PreToolUse hook for Edit, Write, MultiEdit, and NotebookEdit. Under
  `specs/` it denies with the rationale: a contract that validates ready
  (a change re-intakes), a term with `status: ratified` (a class-S edit
  in review), every other file there (the spec channel); drafts pass;
  with no kit importable every write under `specs/` is denied. Outside
  `specs/` a write beyond the bound contract's scope (the branch name
  when `specs/<branch>/` exists, else `SDLC_CONTRACT`) warns and never
  denies; denial there is wave B. Org profile:
  `skills/sdlc/templates/reference/managed-settings.json` (never
  rendered; its command runs the hook only where the scaffold exists).
  Delta note: a scaffolded repo gains two surfaces; `/sdlc update`
  reports the hook absent until applied and prints the settings snippet
  to merge by hand.
- **`taskcontract scope-check` - G4.12, the diff stays within its
  contract's scope** (gap 2). Commits name their contract with a
  `Contract: <id>` trailer in the final paragraph; over `base..head`
  every changed path outside `specs/` must sit in the named contract's
  `scope` or in `scope_check.free_paths` (`.sdlc/config.yaml`; default:
  the docs spine, the plan, the changelog, the readme, the inbox,
  `.sdlc/`). SC001 outside scope, SC002 no trailer on a bound path,
  SC003 unknown id; exit 1 on findings, 2 without a base; `--json`. The
  scaffolded workflow runs it on pull requests (checkout at full depth).
  Registry 56 -> 57 (G4 roster 11 -> 12), constraint registry 7 -> 8,
  one CONVENTIONS line. Delta note: after the kit-owned workflow is
  applied, every pull request's commits need a trailer or free paths;
  commits before the upgrade are outside any checked range.
- **`.sdlc/REVIEW.md`** (gap 6a): rendered by init as a consumer
  surface, it names the advisory review pass - what it reads, what it
  asks, what it does not do, where escapes go. Advisory: it blocks
  nothing; escapes become agent evals in wave B.
- **Intake asks the engineer's three questions in the playbook's words**
  (session-30 amendment 2): I4 asks which files change (`scope`), in
  what order (`depends_on`), which tests prove it (`acceptance_sketch`),
  and reads them first from a feature document's Implementation section;
  I5 shows them beside their source for keep-or-change.
- **`/sdlc:product-specification-interview` - the feature document has a
  writer.** A second skill in the plugin (ADR 0028) interviews for the
  consumer's feature document, the raw request `/sdlc intake` consumes
  (ADR 0026): the template's sections one question at a time, state
  saved after every section to a file beside the document (a later run
  resumes at the exact step), an advisory readiness check that marks
  gaps OPEN and never blocks, then the document in the template's shape
  at a path the user confirms (no overwrite; a Google Docs form on
  request). It writes only the document and its state file, never
  touches `specs/`, and ends by naming `/sdlc intake <path>`. Five
  PromptLang files (`SKILL.md` dispatch; flows opening, sections,
  readiness, output) plus the document template;
  `tests/test_skill_interview.py` holds the shape. Re-cut from the
  user's global skill; domain modules deferred. Plugin-delivered: no
  scaffold surface changes, nothing for `/sdlc update` to report.

## 0.12.0 - 2026-08-26 (tag `v0.12.0`)

- **Schema `version: 1.2.0` -> `1.3.0` - additive.** `$defs.unit` gains an
  optional `confirmed_by`: a unique, non-empty list of seat values - the
  seats whose answer for the unit was taken at intake (ADR 0025). Nothing
  required changes; every 1.2.0 contract validates unchanged.
- **Delta note - what changes, and when.** Nothing, until a repo ratifies
  `specs/vocabulary/intake-seat.yaml` (kind `value-set`, one value per
  human seat). From that flip on, the ready door demands `confirmed_by`
  on every unit and every value must be one of the term's: TC016 names
  the unanswered unit or the unknown seat, with the roster. A draft or
  absent term leaves the check off; `--profile draft` never runs it;
  loose files never enter. Migration is mechanical and additive: stamp
  `confirmed_by: [<seat>]` on each unit in the same commit as the flip
  (this repo stamped 66 units with `user`, diff `N insertions, 0
  deletions`).
- **Intake records the answers.** `/sdlc intake` gains I5 RENDER +
  CONFIRM (the unit graph and every `done_means` shown, a human answer
  per unit, the answering seats when the term is ratified) and I6 WRITE
  (the confirmed contract, `confirmed_by` included); loop and report
  renumber to I7-I9. This lands ADR 0024's render-and-confirm export.
- **Skill flows live in files.** The seven `/sdlc` flows move from
  `SKILL.md` to `skills/sdlc/flows/<flow>.md`, each a PromptLang file of
  its own; `SKILL.md` keeps dispatch, context, constraints, criteria
  (3978 -> 1852 tokens). Plugin-delivered; no scaffold surface changes.
- **G0.3 unit confirmation** joins the gate registry and the G0 deep
  page (roster 2 -> 3; the overview count also picks up G0.2, uncounted
  since 0.3.0: 54 -> 56 total). The constraint registry gains
  `g0-3-unit-confirmation`.
- **USAGE §8 - intake with more than one seat:** the seat term, the field
  each seat holds (policy, never enforced), the answer record, running
  intake with both teams, the brownfield term flow, the `ApplyDiscount`
  worked example. Troubleshooting moves to §9 and gains the TC016 row.
- Suite 213 -> 222.

## 0.11.0 - 2026-08-24 (tag `v0.11.0`)

- **Schema `version: 1.1.0` -> `1.2.0` - breaking.** `$defs.unit` gains a
  required `id` (the contract-id pattern, `^[a-z][a-z0-9-]{2,63}$`) and an
  optional `depends_on`, a unique array of unit ids naming the units a unit
  comes after (ADR 0024). Unit ordering moves out of plan prose and into
  the contract, where the door reads it.
- **Delta note - what breaks.** Every contract authored against 1.1.0 goes
  red on TC001 (`missing required field 'id'`) the moment it validates
  against 1.2.0. Consumers pinned to an earlier tag are untouched until
  they bump the install ref; the break is paid at the bump, not on the
  push. Migration is mechanical and additive: give each unit an `id`,
  deriving it from the existing `unit` text when that text is already a
  slug (this repo migrated 73 units that way, diff `N insertions, 0
  deletions`). Nothing else in the unit shape moved, so `intent`, `scope`,
  `done_means`, and `acceptance_sketch` are untouched by the migration.
- **New diagnostics, both profiles:** TC013 duplicate unit id, TC014
  `depends_on` naming no unit in the contract, TC015 dependency cycle
  (the message names the ring). A cycle is malformed rather than merely
  unready, so `--profile draft` reports it too. Isolated units stay valid -
  there is no connectivity check.
- **New subcommand:** `python -m taskcontract graph <file>` renders one
  contract's unit graph as Mermaid on stdout, byte-identical across runs.
  Edges run dependency to dependent (execution order). The render is
  computed on demand and never committed, so no drift check is needed
  (ADR 0024, following 0017 V5).
- **`new` skeleton** now emits `id: unit-1`, keeping TC007 on the TODO
  intent as the skeleton's only tripwire.
- Amends 0006 E1, which ratified "no per-unit id"; 0011's
  criterion-traceability format is unchanged.

## 0.10.0 - 2026-08-03 (tag `v0.10.0`)

- Work adoption behind a one-way membrane (ADR 0023): USAGE gains
  §7 - kit flows to restricted environments by public tag, findings
  flow home in controlled-dictionary terms, gate IDs, and counts;
  no network calls anywhere in the enforcement path; `uv run` line
  for local checks without managing Python.
- The base scaffold grows two kit-owned surfaces (6 -> 8):
  `.sdlc/findings/TEMPLATE.yaml`, the return-channel finding form
  with its rule printed on the form (no identifiers, no code), and
  `.sdlc/NOTICE.md`, provenance for the rendered scaffold (upstream,
  rendering tag, license, tag-pinned policy link). `kit_version`
  joins the template namespace in both engines (init render, update
  compare). Consumers at older pins see the new surfaces as honest
  `absent` rows in `/sdlc update` after they bump.
- Dotnet day-one posture ruled consumer-side: a fresh render builds
  red on pristine code (SA0001, the IDE0005 doc-file refusal,
  CA1303) - that is the posture decision surfacing, not debt. The
  menu (GenerateDocumentationFile / CS1591 / SA0001 / CA1303) with
  exact lines and the baseline-not-diff venue rule joins
  docs/dotnet-profile.md; templates ship maximal, unchanged.
- Suite 188 -> 190.

## 0.9.0 - 2026-08-02 (tag `v0.9.0`)

- The controlled-language layer ships whole (contract
  `controlled-language`, ADR 0022): bounded interpretation for
  executed prose - form checked, meaning not checked. A set-ratified
  dictionary at `specs/vocabulary/dictionary.yaml` (closed
  general-word class + field registry + exempt ratchet) arms
  `python -m taskcontract lang-check` over the six contract prose
  fields: CLnnn codes, tier-1 rules (unknown/banned word, caps by
  text type, modal policing, pronoun subjects,
  comparative-without-number, verb-first sketches) + integrity
  checks (glossary disjointness, use_instead resolution, base
  shadowing at info). Absence of the dictionary = green.
- `lang-extract` is the report-only calibration harvest (candidates,
  banned hits, per-contract census); the seed is born from the
  repo's own ready-green corpus. `/sdlc lang` + `/sdlc lang extract`
  join the skill; the audit gains `LANG-INVALID` / `LANG-EXEMPT`;
  the scaffolded workflow template gains the backstop step.
  Consumers at older pins are unaffected until they bump - the
  kit's own workflow takes the step with the self-pin PR.
- Base layer (function words + vagueness/evasive-verb bans, no
  content verbs) rides the wheel at
  `taskcontract/data/base_dictionary.yaml` - never copied per repo;
  local glossary shadows base. New wheel data path packaged
  (`data/*.yaml`).
- Vocabulary: `controlled-dictionary` + `controlled-field` enter as
  drafts; the constraint registry gains
  `glossary-dictionary-disjointness` (enforced, entry 6);
  `dictionary` joins the reserved stems beside `constraints`.
- Schemas: `dictionary.schema.json` born `1.0.0` (new file - no
  migration; the artifact is optional and absent = green).
  task-contract, glossary-term, constraint-registry unchanged.

## 0.8.0 - 2026-07-31 (tag `v0.8.0`)

- The operator layer ships its first slice (contract
  `operator-layer`, ADR 0021): plugin `agents/` carries the Two-Key
  pair - `sdlc-developer` (G3 write surface: implementation + unit
  tests only; never reads acceptance-test source) and
  `sdlc-verifier` (zero-trust grader: re-runs every check fresh,
  writes nothing - no Edit/Write in its toolset). `sdlc-spec` and
  `sdlc-qa` are registered, shipping when their venues exist.
- `docs/operators.md` is the layer's deep page and makes two
  contracts normative: the verdict contract (exit 0/1/2, `--json`
  findings arrays, stable codes - existing surfaces grandfathered
  with named deltas) and the loop protocol (single-segment
  invocations, fix what diagnostics name, cap 5, no retry-to-green,
  checks read-only to the looper). Venue map covers all 13 gates;
  G4's agent venue is local preflight - CI stays authoritative and
  agentless.
- The dotnet `profile.json` gains `commands:` - `g3` (format verify,
  build) and `g4-preflight` (locked restore, build, full tests,
  suppression audit vs `origin/main`) - data operator defs bind at
  runtime, never rendered scaffold; the CI-side secrets scan stays
  workflow-only. Scaffold output is unchanged for every stack: ref
  bump only, no drift to reconcile.
- Vocabulary: `operator` and `verdict` enter as drafts (sources:
  `docs/operators.md`); ratification stays a review act.
- Agents ride the plugin channel: `claude plugin update` delivers
  them; `/sdlc update` deliberately does not cover `agents/`.
  Schemas: none changed.

## 0.7.0 - 2026-07-30 (tag `v0.7.0`)

- The dotnet workflow grows into the merge gate (contract
  `dotnet-profile-g4`) - G4's mechanical core, four conditions bound:
  the standing echo as G4.1's three clauses, full test execution
  (G4.11: `dotnet test` after the build, zero tests discovered =
  FAIL), secrets scan (G4.9 clause 1: gitleaks diff-mode as one
  docker step, output masked), dependency audit (G4.9 clause 2:
  NuGetAudit over a locked graph), and the four-vector suppression
  audit (G4.10) run from the pinned kit install.
- `Directory.Build.props` (merge-target) gains the locked-graph
  block: `RestorePackagesWithLockFile`, `NuGetAudit` + mode + level,
  NU1901-1904 raised to errors. Brownfield: a repo without committed
  `packages.lock.json` files lands red at CI restore until
  `dotnet restore` writes them and they land.
- Workflow venue per ADR 0020: one file serves both venues -
  `merge_group` added (queue-authoritative) beside `pull_request`
  (advisory preview); diff-scoped steps skip push-main runs. Job
  renamed `inner-loop` -> `merge-gate`: repos using it as a required
  check must update the check name.
- New subcommand: `python -m taskcontract suppression-audit` - G4.10's
  four vectors (in-source suppressions, severity downgrades,
  strictness weakening, exclusion widening; construct lists are
  binding material). Exit 0 clean / 1 findings / 2 environment;
  `--json` for the loop. Pipeline-native checks distribute this way -
  kit modules behind the pin, never copied scripts (ADR 0020).
- Existing dotnet consumers: `/sdlc update` reports workflow drift
  (kit-owned - take it with `--apply`) and props drift (merge-target -
  merge the audit block by hand; `--show` prints the render).
  Non-dotnet consumers: byte-identical payload, ref bump only.
- Existing consumers: bump the install ref in
  `.github/workflows/sdlc.yml` and the schema URL in
  `.vscode/settings.json` when you take this version. Schemas: none
  changed.

## 0.6.0 - 2026-07-30 (tag `v0.6.0`)

- The dotnet overlay carries its first payload (contract
  `dotnet-profile-g3`) - G3's inner loop, four surfaces:
  `Directory.Build.props` (merge-target; the five strict-compile flags
  + `EnforceCodeStyleInBuild` + pinned StyleCop.Analyzers),
  `.editorconfig` (merge-target; layout rules + severity map),
  `.github/workflows/sdlc-dotnet.yml` (kit-owned; format verify +
  strict build beside the G0 backstop), and a pre-commit replacement
  adding the `dotnet format` hook (merge-target, like its base).
- Drift classes per ADR 0019: enforcement configs consumers extend
  are merge-target - written when absent, snippet when present, drift
  reported never applied; kit process artifacts stay kit-owned.
- Existing dotnet consumers: `/sdlc update` reports the three new
  surfaces `absent` and the pre-commit target as merge-target drift.
  Take the workflow with `--apply`; merge the two configs and the
  hook by hand (`--show` prints each render). Non-dotnet consumers:
  byte-identical payload, ref bump only.
- Existing consumers: bump the install ref in
  `.github/workflows/sdlc.yml` and the schema URL in
  `.vscode/settings.json` when you take this version (`/sdlc update`
  reports exactly this drift). Schemas: none changed.

## 0.5.0 - 2026-07-29 (tag `v0.5.0`)

- Tooling profiles (ADR 0018): the recorded `stack:` now selects a
  template overlay at `templates/profiles/{stack}/` (profile.json
  manifest; add or replace-by-target; same no-clobber and merge
  semantics). The dotnet overlay ships as the live container -
  deliberately empty until its G3 slice; `docs/dotnet-profile.md` is
  the profile's status page (binding table, fit notes, gap register).
- `/sdlc update` resolves the consumer's profile from
  `.sdlc/config.yaml` and reports overlay surfaces in their declared
  classes; a consumer scaffolded before a profile slice ships sees
  the new surfaces as `absent` rows with per-file consented apply -
  no forced migration.
- Existing consumers: bump the install ref in
  `.github/workflows/sdlc.yml` and the schema URL in
  `.vscode/settings.json` when you take this version (`/sdlc update`
  reports exactly this drift). Schemas: none changed. The glossary
  gains the ratified `tooling-profile` term.

## 0.4.0 - 2026-07-29 (tag `v0.4.0`)

- Scaffolded install ref pins to the release tag (`@v{version}`)
  instead of floating main; the editor schema URL pins the same way.
  Existing consumers: bump the ref in `.github/workflows/sdlc.yml`
  and the raw URL in `.vscode/settings.json` when you take this
  version - `/sdlc update` reports exactly this drift.
- `/sdlc update` day-2 flow + report-only drift engine (update.py):
  renders the current templates, names each drifted scaffold file,
  applies per-file and only on consent.
- CHANGELOG.md born (this file), backfilled to 0.1.0; docs gain
  docs/distribution.md (the three channels + reconciliation story).
- Schemas: none changed. Migration: none beyond the consumer ref
  bump above.

## 0.3.0 - 2026-07-28 (tag `v0.3.0`)

- Vocabulary layer ships end to end (ADR 0017): glossary door at
  `specs/vocabulary/` with stable VT000-VT009 diagnostics; vocab CLI
  family (`vocab-list` / `vocab-add` / `vocab-check`); constraint
  registry born non-empty (VC000-VC003); audit gains VOCAB-INVALID
  and CONTRACT-WARNED, with `specs/vocabulary/` exempt from the
  orphan sweep.
- **Schema delta - task-contract 1.0.0 → 1.1.0** (the delta-note
  exemplar): optional `entities:` array of vocabulary-term refs.
  Existing contracts stay valid with no edits; the G0.2 coverage
  join activates only on presence (TC010-TC012 errors + W001
  sunset-window warning in `validate --profile ready`). Migration:
  none required; declare `entities:` when a contract's nouns are
  ratified vocabulary.
- Schemas born: glossary-term 1.0.0, constraint-registry 1.0.0.
- Packaging fix: all schemas now ship inside the wheel. Previously
  the wheel carried none - any non-editable consumer install failed
  at its first contract validation.

## 0.2.0 - 2026-07-26

- The /sdlc skill ships: no-clobber init renderer (SDLC.md, `.sdlc/`
  config + clocks + standing-red ledger, protected `specs/` root, CI
  validate job, merge-target snippets), report-only audit engine.
  The kit goes public as `sdlc-kit` (GitHub install, plugin
  marketplace).
- Schemas: none changed.

## 0.1.0 - 2026-07-23

- Kit born: task-contract schema 1.0.0 (draft + ready profiles in
  one file), `taskcontract` validator with stable TC000-TC009
  diagnostics, contract scaffold (`new`), golden fixtures + suite,
  kit CI.
