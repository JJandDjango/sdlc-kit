| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-27 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-27 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 74 findings (CL003 3, CL006 58, CL008 13); ready checks 1 to 8: 0 OPEN |
| 2026-12-27 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-27 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-27 | intake | r5: Ready: contract `g3-implementation` validates ready-green, derived from r3; the PO seat (Johnathan Hyden) signed the request half at r3 (r4) |

# g3-implementation - Each unit's code formatted, analyzed and strictly compiled before it is done

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `g3-implementation`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As a developer, I want an inner-loop gate, so that the code of each unit is formatted, free of analyzer errors and strictly typed before the unit leaves my machine.

## Description

`[PO seat · authored]`

G3, the inner loop, takes its three conditions into force: a formatter (G3.1), a set of analyzers (G3.2) and a strict compile (G3.3). For each condition a repository declares the command that verifies the code, the command that fixes it where one exists, the pin and the paths left out; or it declares none, with the reason. One command may serve several conditions. `g3-check` runs the verify commands over the whole tree and shows each failure under its condition. A unit's `green` task cannot be done until a clean run covers the code as it stands. The Developer runs the fix commands on its own files, and QA formats its test file before the red run, so no person handles a layout error. A unit that adds a suppression fails, and so does one that edits a pin or the G3 declaration. This repository is formatted, analyzed and typed once, and from then on holds itself to the gate. The tree shows the three conditions, and an exempt list leaves out the features whose work started before the gate.

## Background

`[PO seat · authored]`

In session 263 (2026-12-24) the user ranked the gates that are only specified above every other backlog feature, in gate order (`docs/backlog.md`, Next 51). G2 is in force here since kit 0.28.0, so G3 is next, and it is the first feature that G2 holds. G3's page ratified its three conditions on 2026-07-24, and the kit checks none of them. In session 284 Claude ruled the feature list under the user's delegation (`NOTES_g3-feature-list_2026-12-27.md`, issue #374): F1 to F8 kept, F9 to F13 struck. The page's binding is .NET, and none of the three repositories read for the list is .NET. This repository is Python and declares no tool. With ruff 0.15.17 at its defaults, the formatter would change 133 of its 136 Python files and the analyzer reports 18 errors. Annotations are missing at 271 places in the code and at 10,884 in the tests. The engine, in C++, already runs all three inside its build and test scripts. The format commit comes early in this feature, because no other branch is in flight and no red record, which holds its test file's hash, is committed yet.

### Existing behavior touched

1. `progress` refuses a start or a done of a task in a fixed order: a config it cannot read, G1, G2, then for `green` its red record. It asks nothing about the code. Source: `taskcontract/progress.py:256-273`. Regression check: SC2.3.
2. The tree shows G3 as the inactive next gate after an active G2, its three conditions `to do`. The three own no rule codes. Source: `taskcontract/tree.py:84-92`; `taskcontract/data/gates.yaml:47-53`. Regression check: SC5.3.
3. The suppression audit reads the difference between two commits and names .NET's constructs alone. Python's `# noqa` and C++'s `NOLINT` pass it. Source: `taskcontract/suppression_audit.py:48-54`, `:84`, `:251-254`. Regression check: SC4.3.
4. The Developer's brief names the test command and the build, and no formatter or analyzer. It limits the Developer to the unit's files and closes the functional tests to it. Source: `workflows/developer.js:59-60`, `:68-69`. Regression check: SC3.1.
5. A red run reads each test's result and the test list. It never reads the layout of the test file, whose hash the red record holds. Source: `workflows/tools/prove.py:458-509`; `taskcontract/g2.py:265-267`. Regression check: SC3.2.
6. The kit's Developer agent takes G3's commands from the stack's profile. The .NET profile holds two, and a stack with no profile has none. Source: `agents/sdlc-developer.md:25-36`; `skills/sdlc/templates/profiles/dotnet/profile.json:4-7`. Regression check: SC1.1.

## Success criteria

`[PO seat · authored]`

- SC1: A repository declares what it runs for each of G3's three conditions, and one command says whether its code passes.
- SC2: No unit's `green` task is done while G3 fails on the code as it stands.
- SC3: The Developer and QA clear what G3 reports in their own files, with no person.
- SC4: No unit passes G3 because a rule was turned off.
- SC5: This repository passes its own G3, and the tree shows each of the three conditions as the gate reads it.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No house convention compiled into an analyzer rule from a registry (F9, Next actions 49): a house rule enters as one more declared command.
- No baseline of errors that only shrinks (F10, Next actions 49): a repository turns G3 on when its code passes.
- No `/sdlc g3` flow and no person at G3 (F11).
- No run of the same commands on the merged result: that is G4.1's (F12).
- No Python profile in `/sdlc init` (F13, Next actions 49).
- No reading of a tool's output by the kit: `g3-check` prints it as the tool wrote it.
- No install of a tool: each repository installs what it declares.
- No lock on a pin or a clean record against the agent that writes the code: that is G4.6's.
- No G3 for a feature whose first task started before the gate: the exempt list names each one.

## Prerequisites

`[PO seat · authored]`

- G3's page, with its three conditions (`docs/gates/G3-implementation.md`): exists.
- G2 in force here, released as kit 0.28.0: exists.
- G2's records, exempt list and refusal, the pattern for G3's (`taskcontract/g2.py`, ADR 0045): exists.
- The suppression audit (`taskcontract/suppression_audit.py`): exists.
- The execution team's Developer and QA briefs (`workflows/developer.js`, `workflows/qa.js`): exists.
- No other branch in flight when the format commit lands: exists.
- A formatter and an analyzer that this repository declares and installs: missing; owner: this feature.
- A strict type checker for Python: missing; owner: this feature; its design picks one.
- The threat model of the trust boundary `declared-commands` (`specs/boundaries.yaml`): missing; owner: this feature, in its design.
- A person for G2's first live design review (the user): exists.

## Acceptance criteria

`[PO seat · authored]`

### Checks

SC1: A repository declares what it runs for each of G3's three conditions, and one command says whether its code passes.
- SC1.1: verify that `g3-check` runs each condition's verify command over the whole tree, once where two or three conditions share it, and that a condition with no declaration takes the commands of the stack's profile, as .NET does today.
- SC1.2: verify that a condition whose verify command fails reads failed with message 1 and the command's own output, and that a tool at another version than its pin's fails with message 2.
- SC1.3: verify that a condition with no command reads to do with message 3, that one declared none reads done and shows its reason, and that a none or a left-out path with no reason fails with message 4 or 5.

SC2: No unit's `green` task is done while G3 fails on the code as it stands.
- SC2.1: verify that a done of a unit's `green` task is refused with message 6 while the unit has no clean run, and is recorded after one.
- SC2.2: verify that the done is refused with message 7 when code changed after the unit's clean run, and that a later unit's change leaves a done unit done.
- SC2.3: verify that today's refusals of a task come first, word for word, and that `green` ends as today for a feature on the exempt list and in a repository with no active G3.

SC3: The Developer and QA clear what G3 reports in their own files, with no person.
- SC3.1: verify that the Developer's brief names each verify command and fix command, that a refused done of `green` starts a new round with the failed command's output, and that a repository that declares none gets the brief as today.
- SC3.2: verify that a test file the formatter would change leaves no red record and prints message 8, and that a repository with no declared formatter records its red run as today.
- SC3.3: verify that the Developer's fix commands change the unit's own files alone, so that each functional test and the unit's red record stay as they were.

SC4: No unit passes G3 because a rule was turned off.
- SC4.1: verify that a unit whose change adds a suppression, in Python, C++ or .NET, fails G3.2 with message 9, and that a suppression that stood before the unit passes.
- SC4.2: verify that a unit whose change edits a pin or the G3 declaration fails G3.2 with message 10, and that the same edit in a commit outside a unit passes.
- SC4.3: verify that the suppression audit of a pull request names the suppressions of Python and C++ too, and those of .NET as today.

SC5: This repository passes its own G3, and the tree shows each of the three conditions as the gate reads it.
- SC5.1: verify that `g3-check` passes on this repository, with each Python file formatted and analyzed, the code outside `tests/` under a strict type check, and `tests/` left out of that check with its reason.
- SC5.2: verify that `.git-blame-ignore-revs` names the format commit, so that `git blame` shows the older commit of a line whose layout alone changed.
- SC5.3: verify that the tree shows an active G3 with its three conditions and the messages of each that failed, and that a feature on the exempt list, or a repository with no active G3, prints as today.

### Error messages, verbatim

1. `{condition}: {command} failed` (SC1.2)
2. `{condition}: {tool} is at version {found}, and its pin says {version}` (SC1.2)
3. `{condition}: no command is declared; declare one, or declare none with a reason` (SC1.3)
4. `{condition}: none is declared with no reason` (SC1.3)
5. `{condition}: {path} is left out with no reason` (SC1.3)
6. `{unit} cannot finish green: it has no clean run; run g3-check and fix what it shows` (SC2.1)
7. `{unit} cannot finish green: {file} changed after its clean run; run g3-check again` (SC2.2)
8. `G3.1: {file} is not formatted; run the fix command on it before its red run` (SC3.2)
9. `G3.2: {file}:{line} adds the suppression {construct}; fix the code instead` (SC4.1)
10. `G3.2: {unit} changes {file}, which holds a pin or the G3 declaration; change it in a commit outside a unit` (SC4.2)

## Decisions and open questions

`[PO seat · authored]`

- Ruled by Claude under the user's delegation (session 284, issue #374): F1 to F8 are kept, and F9 to F13 are struck. The build order is F1 and F2, then F7, then F3 and F4, then F5, then F6 with the annotations, and F8 last with the release.
- Origin: a feature, not a bug fix (Claude's recommendation, taken under the delegation).
- Ratified text changes, 1 of 5: this repository's tests are left out of the strict type check (F6). The page's G3.3 has no such exception. 10,884 annotations on test functions would catch little.
- Ratified text changes, 2 of 5: QA runs the formatter on its own test file (F4). The page calls the Developer G3's sole operator. A formatter that runs after the red run makes the red record stale.
- Ratified text changes, 3 of 5: the suppression audit runs at G3 too (F5). The page puts it at G4 alone, and its authority stays there.
- Ratified text changes, 4 of 5: the G3 declaration stands ahead of the stack profile's `commands.g3` (F1; ADR 0021, `agents/sdlc-developer.md`). The profile stays the default for .NET.
- Ratified text changes, 5 of 5, found in this interview: a condition declared none reads done (F1). ADR 0008 keeps a condition with no binding out of force. The tree therefore shows the reason beside it.
- Drafted by Claude: a clean run needs all three conditions to pass, so a condition with no command and no none holds `green` too. A gate that stays silent on a missing command would read as a pass.
- Drafted by Claude: a unit's change is judged against the commit the unit started from. The seven `# noqa` lines that stand today pass until a unit adds an eighth.
- Drafted by Claude: a pin or the G3 declaration changes in a commit outside a unit until PL-PIPE.1, the change control of the enforcement layer, is built.
- Drafted by Claude: a clean record is held to the code until its unit is done, as a red record is held to its test file. A later unit may change that code, and the done unit stays done.
- Drafted by Claude: the exempt list names each feature whose first task started before G3 is active, this one included. So this feature can add this repository's pins and its G3 declaration. A contract of origin `g8-escape` or `g9-maintenance` has G3, though it has no G1 and no G2: its code runs the same commands.
- Drafted by Claude: a pin names the tool's version in use, and a newer one arrives as a dependency change (G9.1). The page's "never pinned" is about the breadth of the analysis, which each pin sets to the widest.
- Words: check, finding, pin, linter and checker are ratified in other senses. The list's check command is the verify command here, and the files that hold a tool's rules, with its version, are its pin. Clean stands only in clean run and clean record; for git this document says that a file changed or not.
- For intake: formatter, analyzer and suppression stand in the dictionary as plain words (CL003). They leave it when they are ratified as terms.
- Open, for the design: where the G3 declaration and the clean record stand, which command writes the record, and which files count as code, since a change to a page must not void a clean run.
- Open, for the design: which strict type checker this repository declares. mypy is not installed on this machine, so its errors are not counted yet.
- Open, for the design: where this repository's pins stand. Each release edits `pyproject.toml`, so a pin inside it would make each release unit fail SC4.2.
- Open, for the design: how `g3-check` tells a moved suppression from a new one. A construct inside a string, as this feature's own tests will hold, is no suppression.
- Open, for the design: how a fix command takes one unit's files, for instance by `{file}`, as `test.file` does.
- Open, for the design: how a verify command leaves out files that git does not track. About 100 untracked Python files stand in this folder's receipt folders and `.claude/`.

## Notes

`[PO seat · authored]`

- O2 to Q15 were drafted by Claude, and the request half is signed in the user's name, under the delegation of the gates run (the user, 2026-12-25, renewed 2026-12-27; issues #372 and #374).

## Appendix

### Gherkin

`[PO seat · derived from r3]`

```gherkin
Scenario: SC1.1 Each verify command runs once over the whole tree
  Given one repository whose conditions share a verify command, and one .NET repository with no declaration
  When `g3-check` runs in each
  Then the first runs the shared command once over the whole tree, and the second runs the commands of its profile

Scenario: SC1.2 A failed command shows its own output
  Given one condition whose verify command fails, and one whose tool is at another version than its pin's
  When `g3-check` runs
  Then the first reads failed with message 1 and the command's own output, and the second fails with message 2

Scenario: SC1.3 A missing command never reads done
  Given a condition with no command, one declared none with a reason, one declared none without, and one with a left-out path that has no reason
  When `g3-check` runs
  Then the first reads to do with message 3, the second reads done and shows its reason, the third fails with message 4 and the fourth with message 5

Scenario: SC2.1 Green waits for a clean run
  Given a unit with no clean run
  When a done of its `green` task is recorded, before and after a clean run
  Then the first call is refused with message 6, and the second is recorded

Scenario: SC2.2 A change after the clean run voids it
  Given a unit whose code changed after its clean run, and a done unit whose code a later unit changes
  When a done of the first unit's `green` task is recorded, and the second unit is read
  Then the call is refused with message 7, and the second unit stays done

Scenario: SC2.3 Today's refusals stand
  Given a feature that G1 or G2 refuses, a feature on G3's exempt list, and a repository with no active G3
  When a done of a unit's `green` task is recorded in each
  Then the first is refused by G1's or G2's line, word for word as today, and the other two end as today

Scenario: SC3.1 The Developer gets the commands and their output
  Given one repository with a G3 declaration, and one with none
  When the Developer starts, and in the first repository the done of `green` is refused
  Then the first brief names each verify command and fix command, the refusal starts a new round with the failed command's output, and the second brief reads as today

Scenario: SC3.2 A test file is formatted before its red run
  Given a test file that the declared formatter would change, and a repository with no declared formatter
  When the red run of a unit ends in each
  Then the first leaves no red record and prints message 8, and the second records its red run as today

Scenario: SC3.3 A fix command stays in the unit's files
  Given a unit whose files a fix command would change, beside a functional test it would change too
  When the Developer runs its fix commands
  Then the unit's own files alone change, and each functional test and the unit's red record stay as they were

Scenario: SC4.1 A new suppression fails
  Given a unit whose change adds a suppression in Python, C++ or .NET, and a unit whose files held one before it
  When `g3-check` runs for each unit
  Then the first fails G3.2 with message 9, and the second passes

Scenario: SC4.2 A unit cannot edit its own rules
  Given an edit to a pin or to the G3 declaration, once in a unit's change and once in a commit outside a unit
  When `g3-check` runs after each
  Then the unit fails G3.2 with message 10, and the commit outside a unit passes

Scenario: SC4.3 The audit reads three languages
  Given a pull request that adds a suppression in Python, one in C++ and one in .NET
  When the suppression audit runs
  Then it names all three, the one of .NET as today

Scenario: SC5.1 This repository passes its own G3
  Given this repository, its G3 declaration committed
  When `g3-check` runs
  Then it passes, with each Python file formatted and analyzed, the code outside `tests/` under a strict type check, and `tests/` left out of that check with its reason

Scenario: SC5.2 The format commit stays out of the blame
  Given a line of which the format commit changed the layout alone
  When `git blame` reads its file with `.git-blame-ignore-revs`
  Then it shows the older commit of the line

Scenario: SC5.3 The tree shows G3
  Given one feature with G3 active, one on the exempt list, and a repository with no active G3
  When the tree is printed
  Then the first shows G3 with its three conditions and the messages of each that failed, and the other two print as today
```

### Terms

`[PO seat · authored]`

- G3 declaration: The part of `.sdlc/config.yaml` that gives each condition of G3 its verify command, fix command, pin and left-out paths, or none with a reason.
- verify command: A declared command that reads the code, changes no file and exits 0 when the code passes.
- fix command: A declared command that rewrites a file so that its verify command passes.
- formatter: The tool that decides the layout of the code and can rewrite a file to it.
- analyzer: A tool that reads the code without running it and reports each place that breaks a rule of its pin.
- strict compile: The compiler, or for a language with none a type checker, run at its strictest settings, where each warning is an error.
- suppression: A comment or an attribute in the code that turns a tool's rule off at that place, such as `# noqa`.
- clean run: One run of `g3-check` for a unit in which all three conditions of G3 pass.
- clean record: The committed proof of a unit's clean run: each verify command, its tool's version and the code it ran on.
