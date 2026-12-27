# G3 feature list, ruled by Claude under the user's delegation

Status: ruled 2026-12-27 (session 284) by Claude's recommendations, under the
delegation of the gates run (the user, 2026-12-25, renewed 2026-12-26 and
2026-12-27; issue #374). Eight features kept, five struck. Backlog Next 51.
Source: `docs/gates/G3-implementation.md`, whose three conditions are only
specified: G3.1 formatter, G3.2 analyzer battery, G3.3 strict compile. The
kept features go into G3's feature document through its own interview.

## What stands today

- No repository's G3 is checked by the kit. The page's binding is .NET, and
  the kit scaffolds it (`skills/sdlc/templates/profiles/dotnet/`), but none of
  the three repositories read for this list (below) is .NET.
- This repository is Python. It declares no formatter, analyzer or type
  checker. Measured today with ruff 0.15.17 at its defaults: 133 of 136
  Python files would change under the formatter, the linter has 18 findings,
  and annotations are missing at 271 places in the code and 10,884 in the
  tests. A 100-column limit still changes almost every file. mypy is not
  installed, so its own findings are not counted.
- The engine (`E:/ImSimProject/engine`, C++) already runs all three:
  clang-format, clang-tidy with house rules, and `/W4 /WX`. They run inside
  its `build.bat` and `test.bat`, so its declared test command covers them.
- `E:/deadlock-mod` is Python, with G0 alone.
- The suppression audit (`taskcontract/suppression_audit.py`, G4.10) knows
  .NET's constructs only. Python's `# noqa` and C++'s `NOLINT` pass it.
- The Developer's brief (`workflows/developer.js`) names the test and build
  commands. It names no formatter and no analyzer.

## The list

| # | Condition | Feature | Ruling |
|---|---|---|---|
| F1 | all | The declaration: for each condition, the check command, the fix command where one exists, the files that hold its rules and the tool's version; or none, with the reason | keep |
| F2 | all | The check: `g3-check` runs each declared command over the whole tree and names each finding by its file | keep |
| F3 | all | A refusal: a unit's `green` task cannot be done while a declared check fails, or while the code is newer than its last clean run | keep |
| F4 | G3.1 | The fix channel: the Developer applies the declared fix commands in its loop, and QA's test file is formatted before its red run | keep |
| F5 | G3.2 | No self-weakening: a unit's change that adds an in-source suppression, or edits a file that holds a check's rules, is named and fails; Python's and C++'s constructs join .NET's in the audit | keep |
| F6 | G3.3 | Strictness with no compiler: a type checker in strict mode counts as the strict compile; paths left out are declared with a reason | keep |
| F7 | all | This repository made clean once: formatted, its findings fixed, its code annotated, the format commit kept out of `git blame` | keep |
| F8 | all | The gate's place in the kit: the tree's three lines, an exempt list, the usage page, each as G2 has it | keep |
| F9 | G3.2 | House conventions compiled into analyzer rules from a ratified registry (ADR 0009) | struck for now, on the backlog |
| F10 | all | A baseline that only shrinks, for a repository that starts with findings | struck for now, on the backlog |
| F11 | all | A `/sdlc g3` flow with a person | struck |
| F12 | all | The same commands in CI, on the merged result | struck here: it is G4.1 |
| F13 | all | A Python overlay in `/sdlc init`, as .NET has one | struck for now, on the backlog |

## Why

- **F1:** the engine shows that one command can serve several conditions, and
  this repository needs three. Only a declaration fits both. A stack with no
  tool for a condition declares none and says why; a missing declaration
  reads `to do`, never `done`.
- **F3:** the page says that a FAIL blocks code that leaves the inner loop.
  In the kit, code leaves it when the unit's `green` task is done.
- **F4:** the red record holds a hash of the test file, so a formatter that
  runs after the red run makes the record stale.
- **F5:** the rules' files are protected by a check of the change. An
  in-source suppression stands in the Developer's own files, where no path
  rule sees it.
- **F7:** G2's red records do not exist yet (`.sdlc/g2/` is absent), and no
  other branch is in flight. A later reformat costs more.
- **F9:** no repository holds a ratified registry. A house rule can still
  enter as one more command in F1's declaration, as the engine's lint does.
  The registry is the conventions-enforcer work in `E:/claude-orchestrator`.
- **F10:** the page pins warnings at zero from the first day. F7 brings this
  repository to zero and the engine is there, so nothing needs a baseline.
- **F11:** the page says that no human appears at G3.
- **F12:** the page gives the authority to G4. Until G4.1 is built, nothing
  runs these checks again on the merged result. It is the first item of G4's
  list.
- **F13:** no new Python repository waits for it. F1 can be written by hand.

## What the list changes in ratified text

- F6 leaves this repository's tests out of the strict type check: 10,884
  annotations on test functions catch little. The page has no such exception.
- F4 lets QA run the formatter on its own test file. The page calls the
  Developer G3's only operator.
- F5 runs the suppression audit at G3 too. The page puts it at G4 alone,
  where its authority stays.
- F1 puts the declaration ahead of the stack profile's `commands.g3`
  (ADR 0021, `agents/sdlc-developer.md`). The profile stays the default for
  .NET.

## What the feature owes G2

It is the first feature that G2 holds. It owes a live `/sdlc g2` review, a
unit's commit with its red record, and the threat model of
`declared-commands` (`specs/boundaries.yaml`), since F1 adds commands that
the kit runs from a repository's config.

## Order

One feature. F1 and F2 first, then F7, so that the checks can pass here, then
F3 and F4, then F5, then F6 with the annotations, and F8 last with the
release.
