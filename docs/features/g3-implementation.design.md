| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-27 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-27 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 3 findings (CL003 3); Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-27 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-27 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-27 | intake | r5: Ready: contract `g3-implementation` validates ready-green, derived from r3, against requirements r3; the engineer seat (Johnathan Hyden) signed the solution half at r3 (r4) |

# g3-implementation - Each unit's code formatted, analyzed and strictly compiled before it is done

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/g3-implementation.md` · contract: `g3-implementation`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `taskcontract/g3.py` (new): the G3 declaration's reader, `g3-check`, the clean record, the refusal of `green`, and the readers of G3.1 to G3.3.
- `taskcontract/data/g3-profiles.yaml` (new): the .NET profile's three conditions, in the declaration's shape. The package ships it; `profile.json` stands outside the package.
- `taskcontract/__main__.py`: `g3-check` and its options.
- `taskcontract/progress.py`: messages 6 and 7 on a done of `green`, after every refusal of today.
- `taskcontract/suppression_audit.py`: the constructs of Python and C++, and the reader that G3.2 shares.
- `taskcontract/tree.py` and `taskcontract/data/gates.yaml`: an active G3 read as an active G2 is, and the `IL` codes of its conditions.
- `workflows/tools/prove.py`: message 8, before a red run that reads a test list.
- `workflows/developer.js` and `workflows/qa.js`: the commands of G3 in the two briefs.
- `skills/sdlc/flows/execute.md`: E2, E3, E5, E6 and E8.
- `agents/sdlc-developer.md`: the G3 declaration ahead of the stack's profile.
- `ruff.toml`, `mypy.ini` and `.git-blame-ignore-revs` (all new), and `.gitignore` for the two tools' caches.
- `.sdlc/config.yaml`: the `g3` block, and `G3` under `active_gates`.
- `specs/boundaries.yaml`: `taskcontract/g3.py` in the paths of `declared-commands`, and its `threat_model`.
- `specs/threats/declared-commands.yaml` (new): the threat model, written before the first unit starts.
- `.github/scripts/`, `herdr/`, `hooks/`, `skills/sdlc/`, `taskcontract/`, `tests/` and `workflows/tools/`: every Python file, for its layout, the analyzer's errors and, outside `tests/`, its annotations.
- `tests/test_g3_check.py`, `tests/test_g3_format.py`, `tests/test_g3_green.py`, `tests/test_g3_team.py`, `tests/test_g3_suppressions.py`, `tests/test_g3_own_code.py` and `tests/test_g3_release.py` (all new).
- `tests/test_tree_conditions.py` and `tests/test_g2_release.py`: the lines that pin a G3 with no reading.
- `docs/usage/g3.md` (new), `docs/gates.md`, `docs/gates/G3-implementation.md`, `SDLC.md`, `README.md` and `decisions/0046-g3-runs-what-the-repository-declares.md` (new).
- `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py`: kit 0.29.0, from `gi7-tree-release`. `pyproject.toml` takes the tools in its `test` extra earlier, from `gi2-format` and `gi6-own-code`.

### Out of scope

- The engine repository: it takes G3 when it pins a kit release that carries it. From the requirements, confirmed.
- The deadlock-mod repository: it has G0 alone. From the requirements, confirmed.
- `.github/workflows/`: no job runs `g3-check`. That is G4.1's.
- `skills/sdlc/templates/`: `profile.json` keeps `commands.g3`, and a new consumer starts with no G3 and turns it on by hand, as with G1 and G2.
- The five JavaScript files under `workflows/`: this repository declares no tool for them, and `docs/usage/g3.md` says so.
- `taskcontract/schemas/`: the declaration is checked in Python, as `g2.exempt` is, so no public contract changes.
- `workflows/qa-verifier.js` and `workflows/dev-verifier.js`: neither grade changes.

### Interfaces

**The G3 declaration.** The `g3` block of `.sdlc/config.yaml`, as this repository will hold it:

```yaml
g3:
  exempt: [controlled-language, distribution-reconciliation]  # and the rest of g2.exempt, and g3-implementation
  code: [.github/scripts/*.py, herdr/*.py, hooks/*.py, skills/sdlc/*.py,
         taskcontract/*.py, tests/*.py, workflows/tools/*.py]
  G3.1:
    verify: [python, -P, -m, ruff, format, --check, --config, ruff.toml, .]
    fix: [python, -P, -m, ruff, format, --config, ruff.toml, "{file}"]
    version: [python, -P, -m, ruff, --version]
    pin: {tool: ruff, version: "0.15.17", files: [ruff.toml]}
  G3.2:
    verify: [python, -P, -m, ruff, check, --config, ruff.toml, .]
    fix: [python, -P, -m, ruff, check, --fix, --config, ruff.toml, "{file}"]
    version: [python, -P, -m, ruff, --version]
    pin: {tool: ruff, version: "0.15.17", files: [ruff.toml]}
  G3.3:
    verify: [python, -P, -m, mypy, --config-file, mypy.ini]
    version: [python, -P, -m, mypy, --version]
    pin: {tool: mypy, version: "2.5.0", files: [mypy.ini]}
    left_out:
      - {path: tests/, reason: "10,884 annotations on test functions would catch little"}
```

- Each command is an argv list, started with no shell from the repository's root, as `test.command` is.
- `code` names the files that count as code: `*` matches any text, `/` included. A page, a record or an untracked receipt matches no entry.
- A condition declared none reads `G3.3: {none: "the reason"}`.
- With no `g3.G3.n` entry, a condition takes the entry of the stack's profile in `taskcontract/data/g3-profiles.yaml`. The .NET profile gives G3.1 `dotnet format whitespace --verify-no-changes`, and G3.2 and G3.3 the one `dotnet build`. It names its pin's files and no version, and a pin with no version is compared with nothing.
- A block that cannot be used is a config that cannot be read, as for G2: `g3 is no mapping`, `g3.exempt is no list of text`, `g3.code is no list of text`, `g3.G3.1 is no mapping`, `g3.G3.1.verify is no command`, `g3.G3.1.fix names no {file}`, `g3.G3.1 names no pin`.

**`g3-check`.** Three forms, each from the repository's root:

```
python -m taskcontract g3-check                                      the whole tree
python -m taskcontract g3-check --unit CONTRACT/UNIT [--record]      the whole tree, then the unit's change
python -m taskcontract g3-check --unit CONTRACT/UNIT --fix           the fix commands, on the unit's own files
python -m taskcontract g3-check --unit CONTRACT/UNIT --list          the commands as JSON; starts nothing
```

The first form needs no active G3. The others refuse a feature for which G3 is not active, with `{contract}: G3 is not active` on stderr and exit 2. A run that passes, and one that fails:

```
g3-green: g3-implementation/gi3-green-holds
G3.1 done, G3.2 done, G3.3 done
```

```
G3.2: python -P -m ruff check --config ruff.toml . failed
G3.2: taskcontract/g3.py:88 adds the suppression # noqa; fix the code instead
F401 [*] `os` imported but unused
 --> taskcontract/g3.py:12:8
G3.1 done, G3.2 failed, G3.3 done
```

- The messages come first, in the order of the conditions, then each failed command's own output, once, as the tool wrote it. A command that serves two conditions runs once and gives message 1 for each.
- A condition declared none prints `G3.3: declared none: {reason}` and reads done.
- The version is read before the command runs: the first dotted number that the `version` command prints. At another version the condition fails with message 2 and its command does not run. When no number is printed, `{found}` reads `unknown`.
- A command that cannot start fails its condition with message 1, and the system's reason stands in the output's place.
- Exit 0 when all three read done, 1 when one is failed or to do, 2 when the call is refused.
- `--list` prints `{"conditions": [{"id": "G3.1", "verify": "...", "fix": "..."}]}`, `fix` null where none is declared.
- `--fix` runs each fix command once for each file of the unit's change that `code` matches and that `wall.functional` does not. G3.2's run first and G3.1's last, since a code fix can change the layout. It prints `fixed: {file}` for each file that changed, or `nothing to fix`, and exits 0. A fix command's exit code is not read: what it leaves is the next run's to show. One that cannot start gives message 1 and exit 1.
- `--record` adds a last line, `recorded: .sdlc/g3/{contract}.yaml`, after a clean run and a failed one alike.

**The unit's change.** The unit's base is the `head` of its last `start` of `write-tests` in `.sdlc/progress/`, else of its first record, else `HEAD`. The change is each file that differs between the base and the working tree, and each new file that git does not ignore. A commit made before the unit starts is therefore outside the unit.

**The clean record.** `g3-check --unit --record` appends one record of each run to `.sdlc/g3/{contract}.yaml`, a committed `records` list that only grows, written as G1's and G2's are:

```yaml
records:
  - condition: G3
    at: "2026-12-28T10:00:00Z"
    head: 952ceba
    unit: gi3-green-holds
    result: clean              # or failed
    base: 952ceba
    statuses: {G3.1: done, G3.2: done, G3.3: done}
    messages: []               # each message of a failed run, as printed
    commands:
      - {command: python -P -m ruff format --check --config ruff.toml ., conditions: [G3.1], tool: ruff, version: 0.15.17}
    files: {taskcontract/g3.py: 9f2c41, taskcontract/old.py: null}   # the unit's change, by whole SHA-256; null when deleted
```

A clean record is the unit's last record when its `result` is `clean`. It is current while the unit's change, read again from the record's base, holds the same files at the same hashes.

**The refusal.** `progress done {contract}/{unit}/green` prints message 6 with no clean record, and message 7 when it is not current, naming the first such file by path. Both come after every refusal of today, on stderr with exit 2. A start of `green` is not held.

**Suppressions.** One reader, `suppressions(path, text)`, gives each construct and its line:

| Language | Files | Constructs |
| :-- | :-- | :-- |
| Python | `.py` | in a comment: `# noqa`, `# type: ignore`, `# ruff:`, `# flake8: noqa`, `# mypy:`, `# pyright:`, `# pylint: disable`, `# fmt: off`, `# fmt: skip`; in code: `@no_type_check` |
| C++ | `.c`, `.cc`, `.cpp`, `.cxx`, `.h`, `.hh`, `.hpp`, `.hxx`, `.inl` | in a comment: `NOLINT` with its `NEXTLINE`, `BEGIN` and `END` forms, `clang-format off`; in code: `#pragma warning(disable`, `#pragma GCC diagnostic ignored`, `#pragma clang diagnostic ignored` |
| .NET | `.cs` | the audit's list of today |

Python's comments come from `tokenize`, and C++'s and .NET's from a scanner that skips strings, so a construct inside a string counts nowhere in G3.2. For each file of the unit's change the reader runs on the base's text and on the text now. A construct, with its rule codes, that the file holds more often than at the base is new, unless the same line of code left another file of the change. Message 9 names each new one.

**The suppression audit.** `suppression-audit` keeps its output and its exit codes. An added line of a Python or C++ file is a finding, `G410-V1 {file}:{line}: # noqa - route: ...`, when the reader names that line in the file at the audit's head.

**The red run.** With `--list` and an active G3, `prove.py` runs G3.1's fix command on a copy of the placed draft before the red run. When the copy changes, it prints message 8 on stderr, writes no record and ends as a red run that does not hold. With no fix command for G3.1 it runs as today.

**`/sdlc execute`.**

- E2 runs `g3-check --list` and holds its JSON as {g3}, `null` on exit 2. With {g3} it runs `g3-check`; on exit 1 it shows the output, then `Execution did not start: G3 fails on the tree before the unit.`, and stops.
- E3 and E6 pass {g3} to QA and to the Developer. QA's brief names G3.1's and G3.2's commands for its test file. The Developer's brief names each verify and fix command, `g3-check --unit --fix` and `g3-check --unit`. With `null` both briefs read as today.
- E5 runs `g3-check` once the test file is placed. A failure there can only come from that file, so it goes to `write-tests` with the output as its reasons.
- E6 runs `g3-check --unit --record` when the Developer returns, then records the done of `green`. A refused done is a FAIL on `green`, whose reasons are the refusal's line and the first 40 lines of the output.
- E8 also adds `.sdlc/g3/{contract}.yaml`.

**The tree.** An active G3 prints as an active G2 does, with its three conditions:

```
  next-feature/G3 Implementation [failed]
    next-feature/G3/G3.1 Formatter [done]
    next-feature/G3/G3.2 Analyzer battery [failed]
      G3.2: taskcontract/g3.py:88 adds the suppression # noqa; fix the code instead
    next-feature/G3/G3.3 Strict compile [done]
```

The marks, the indents and the place of a message are G2's of today. The tree starts no declared command. It reads messages 3, 4 and 5 and a none's reason from the declaration, and the rest from the units' last records. A condition is `failed` when the last record of a unit that is not done says so, `done` when each unit has a clean record and is done or has a current one, and `to do` else.

**The codes.** `IL101` to `IL105` for messages 1 to 5 under G3.1, `IL201` to `IL205` under G3.2 with `IL206` for message 9 and `IL207` for message 10, and `IL301` to `IL305` under G3.3. Message 8 is the red run's alone, and messages 6 and 7 are refusals: none has a code.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| Whether G3 is active for a feature | `active_gates` and `g3.exempt` in `.sdlc/config.yaml`, and the contract's `provenance.origin` | The exempt list wins over `active_gates`. An origin of `g8-escape` or `g9-maintenance` does not turn G3 off, unlike G1 and G2 |
| What a condition runs | `g3.G3.n` in `.sdlc/config.yaml` | The declaration wins over the stack's profile, one whole condition at a time |
| The profile's commands | `taskcontract/data/g3-profiles.yaml` | A test holds it equal to `commands.g3` of the stack's `profile.json` |
| A tool's right version | the pin's `version` in the declaration | The declaration wins over the version that `pyproject.toml` installs: a difference gives message 2 |
| A tool's version in use | the first dotted number that the `version` command prints | The tool wins over what the environment says is installed |
| Whether the code passes | the verify command's exit code | The exit code wins over the output, which the kit never reads |
| Which files are code | `g3.code` | A file that no entry matches is no code. A test holds each tracked Python file to `g3.code` and to the pin's `include` |
| The commit a unit started from | the `head` of the unit's last `start` of `write-tests` in `.sdlc/progress/` | Progress wins over the red record's `base`; a clean record keeps the base that it was judged against |
| The unit's change | git: the base against the working tree, and the new files that git does not ignore | The working tree wins over the index and over `HEAD` |
| Whether a clean record is current | whole SHA-256 of each file, CRLF read as LF, as for G2 | The file on disk wins over the record: a difference gives message 7 |
| A unit's clean record | the unit's last record in `.sdlc/g3/{contract}.yaml` | The last record wins, so a failed run after a clean one voids it |
| Whether a unit is done | the tree's own reading of the unit | As the tree reads it today; a done unit is not held to its files |
| A suppression | the text of the file, read by `suppressions` | The text wins over the difference between two commits, which cannot show whether a line stands in a string |
| Whether a test file has the formatter's layout | G3.1's fix command, run on a copy of the draft | The copy wins: a changed copy, CRLF read as LF, gives message 8 |
| A pin or the G3 declaration at the base | `git show {base}:{file}`, the `g3` block compared as data | The base wins: any other value in the working tree gives message 10. An edit elsewhere in `.sdlc/config.yaml` gives none |

### Constraints

- With G3 not active for a feature, `progress`, the tree, `prove.py`, both briefs and `/sdlc execute` read and print as today.
- `g3-check` changes no file but its record, and only `--fix` starts a command that can change code.
- The kit never reads a tool's output for a verdict: it reads the exit code and one version number.
- Every command starts from an argv list with no shell. Each Python command of this repository holds `-P`, so a file at the root cannot stand in for a tool, and names its pin, so a second pin in a subfolder is not read (tried 2026-12-27).
- The tree and `progress` start no program but git, so a print of the tree stays as fast as today. `g3-check` on this repository ends within 15 seconds on the kit machine with no cache (mypy 6.3 s, ruff 0.2 s, measured 2026-12-27).
- Pins stand in `ruff.toml` and `mypy.ini`, never in `pyproject.toml`, which each release edits.
- `mypy.ini` holds `strict = True`, `python_version = 3.10` and `platform = linux`, so Windows and CI give one result: with no platform named the two differ by three errors.
- `ruff.toml` holds `required-version`, `target-version`, an `include` of the seven folders, and the rules `E4`, `E7`, `E9`, `F`, `B`, `PLE` and `RUF100`.
- The format commit changes layout alone, and its pull request merges by a merge commit, so the sha in `.git-blame-ignore-revs` stands.
- No new runtime dependency: the package needs `jsonschema` and `PyYAML` alone, and the tools stand in the `test` extra.

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `gi1-declaration` | SC1.1, SC1.2, SC1.3 | A repository declares its commands for G3.1, G3.2 and G3.3. One command shows which of the three conditions the code passes. | All three automated in `tests/test_g3_check.py`, through `g3-check` on a small repository that the test makes, with short Python programs as its tools | none |
| `gi2-format` | SC5.2 | Each Python file of the repository has the layout of the formatter and passes the analyzer. The history of a line shows the change before the new layout. | SC5.2 automated in `tests/test_g3_format.py`, through `git blame` on a repository that the test makes and on the form of this repository's `.git-blame-ignore-revs`; a manual receipt: `git blame` on one line of `taskcontract/tree.py` whose layout alone changed | The seven `# noqa: E402` in `workflows/tools/prove.py` and `workflows/tools/task.py`, which the analyzer reports as needless (`RUF100`); no test pins them |
| `gi3-green-holds` | SC2.1, SC2.2, SC2.3 | The `green` task of a unit is done only with a current clean record. A later change to the code of a done unit does not open it again. | All three automated in `tests/test_g3_green.py`, through `progress done` and `g3-check --unit --record` | none |
| `gi4-team` | SC3.1, SC3.2, SC3.3 | The Developer and QA each read the commands of G3. Each one makes its own files pass, and no fix command changes a file of the other. | SC3.2 and SC3.3 automated in `tests/test_g3_team.py`, through `prove.py` and `g3-check --fix`; SC3.1 automated there on the two briefs and on the flow's text, and a manual receipt: the first unit that the team builds under an active G3 | The binding order in `agents/sdlc-developer.md:25-36`, kept for a repository with no G3 declaration; `tests/test_operator_defs.py` reads that file and stays green |
| `gi5-suppressions` | SC4.1, SC4.2, SC4.3 | A unit that adds a suppression does not pass G3.2. A unit that changes a pin or the `g3` block does not pass G3.2. The suppression audit reads Python, C++ and .NET. | All three automated in `tests/test_g3_suppressions.py`, through `g3-check --unit` and `suppression-audit`; .NET's cases stay pinned by `tests/test_suppression_audit.py` | none |
| `gi6-own-code` | SC5.1 | The repository declares its three conditions and passes them. The strict compile reads the code outside `tests/` with no error. | SC5.1 automated in `tests/test_g3_own_code.py`, through `g3-check` on this repository, with `g3.code`, the pin's `include` and git's list of Python files held equal and `-P` in each Python command; the whole suite proves that the annotations change no behavior | none |
| `gi7-tree-release` | SC5.3 | The tree shows the three conditions of G3. The kit 0.29.0 release ships the gate, and the repository runs it. | SC5.3 automated in `tests/test_g3_release.py`, through the tree; the release unit: kit 0.29.0 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py` | The pins of a G3 that has no reading and is not active here: `tests/test_tree_conditions.py:568-573` and `tests/test_g2_release.py:558`, retired |

### Order

`gi1-declaration`, `gi2-format`, `gi3-green-holds`, `gi4-team`, `gi5-suppressions`, `gi6-own-code`, then `gi7-tree-release`. This is the ruled order. `gi2` comes second, while no other branch is in flight and before the first red record is committed, since a new layout changes the hash that a red record holds. It is two commits: the pin, the fixes and the layout, then `.git-blame-ignore-revs`, which needs the first one's sha. For that reason no red record of `gi1` may be open when `gi2` runs: `gi1` is done and merged first. `gi6` comes after `gi5`, so that the annotations are judged against the final code of G3, and G3 goes active in `gi7` alone.

## Risks and cost

`[Engineer seat · authored]`

- The gate's own build does not run under it: this feature is on the exempt list, as G2 was on its own. The next feature is the first to pass G3.
- G2.4 refuses each task of this feature until `declared-commands` has a threat model, so no unit can write it. It is written after intake and before `/sdlc g2`, from Decisions 14.
- `gi6` is the largest unit: 644 errors in 31 files, of which 175 are calls that go when their function is annotated. `taskcontract/` holds 281 of the other 469. The Developer takes `taskcontract/` first and the other folders in a second round; past 400K agent tokens the unit splits there, at its test list.
- About 110 of those errors are more than a missing annotation, and 37 are arguments whose type does not fit. A fix there can change behavior. The whole suite runs after each folder, and a real defect gets its own line in the commit.
- `gi2` changes 134 of 137 Python files. Its proof is that `python -m ruff format` changes nothing on a second run and that the suite is green; no person reads that difference. The analyzer's errors, 89 at the chosen rules, are fixed in a commit of their own before it, which a person can read.
- `mypy` is not in the kit machine's Python. `gi6` installs it there with the `test` extra; the trials ran in a virtual environment.
- A suppression traded for another of the same construct in one file passes, since the count stays. The audit on the pull request names the added line.
- `g3.code` can leave a folder out by omission. In this repository a test holds it to git's list; in a consumer a person reads it in the declaration's review.
- A unit that takes `G3` out of `active_gates` turns the gate off, and message 10 never runs. `.sdlc/` is outside the Developer's files, and the lock is G4.6's.
- A merge of `main` in the middle of a unit makes the merged files part of its change. A new `start` of `write-tests` moves the base.
- `progress done {contract}/{unit}` closes a unit by hand with no clean record, as it does with no red record.
- The JavaScript files pass with no formatter and no analyzer, and the tree does not show it.
- Cost: seven team units at about 634K agent tokens each (`docs/session-metrics.md:68`), 4.4M in all, with `gi6` above that mean.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | the engineer seat, on Claude's recommendation, under the delegation of the gates run (2026-12-25, renewed 2026-12-27, issue #372) | An analyzer error in QA's test file, which SC3 gives to QA and no check names, is caught by `g3-check` right after the file is placed (E5). "In a commit outside a unit" (SC4.2) reads as a commit before the unit's last start of `write-tests`. A failed run is recorded too, since SC5.3 shows its messages; only a clean one is a clean record |
| 2. More than one solution | yes | the engineer seat, on Claude's recommendation, under the delegation of the gates run (2026-12-25, renewed 2026-12-27, issue #372) | mypy over pyright: 644 errors against 3,206, and no Node on the machine. The unit's change by hash over a hash of the whole tree, which could not name the file of message 7. A count for each file over a comparison of added lines, which reads an edited line as a new suppression. The named folders in the pin over `.gitignore`, which a unit may edit |
| 3. A solution unconventional to the codebase | yes | the engineer seat, on Claude's recommendation, under the delegation of the gates run (2026-12-25, renewed 2026-12-27, issue #372) | The first strict types, formatter and analyzer of this repository, and one commit that changes 134 files. `g3-check --fix` is the first `taskcontract` command that starts a program which rewrites code |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | yes | the engineer seat, on Claude's recommendation, under the delegation of the gates run (2026-12-25, renewed 2026-12-27, issue #372) | No schema and no declared public contract changes. New: the `g3` block of `.sdlc/config.yaml`, the committed file `.sdlc/g3/{contract}.yaml` and the command `g3-check`. `suppression-audit` and `prove.py` keep their options and exit codes, and no existing file changes its shape |

## Decisions and open questions

`[Engineer seat · authored]`

1. The declaration stands in the `g3` block of `.sdlc/config.yaml`, and the clean record in `.sdlc/g3/{contract}.yaml`. (Closes the first open question.)
2. `g3-check --unit --record` writes the record, and the Orchestrator runs it, never the Developer: whoever is graded does not write the proof.
3. The files that `g3.code` matches count as code. A page, a record and a data file void no clean run.
4. The strict type checker is mypy 2.5.0 at `strict`. pyright's further errors are for the most part unknown types of values read from YAML.
5. The pins stand in `ruff.toml` and `mypy.ini`, and the versions in the declaration.
6. A moved suppression is told from a new one by the count of each construct in each file, base against now, and by the same line of code leaving another file.
7. A fix command holds `{file}`, as `test.file` does, and `g3-check --fix` puts each file of the unit in its place. One that names no `{file}` is a config that cannot be read, since it would rewrite the whole tree.
8. Untracked files stay out because the pins and `g3.code` name the seven folders. A run over `.` with no pin also reads 97 untracked Python files (tried 2026-12-27).
9. The analyzer's rules are ruff's defaults with `B`, `PLE` and `RUF100`: 89 errors today. All rules together give 34,207, of which 10,002 are the tests' own `assert`.
10. The profile's conditions ship in the package as `g3-profiles.yaml`, since a consumer that installs the kit by pip has no `profile.json`.
11. G3 holds a contract of origin `g8-escape` or `g9-maintenance`, as the requirements rule, so its reading of who is exempt is its own and not G2's.
12. `g3.exempt` names each feature of `g2.exempt`, and this one.
13. The ratified text: `docs/gates/G3-implementation.md` takes the five changes that the requirements list, in `gi7`, with ADR 0046 as the reason.
14. The threat model of `declared-commands`, for `specs/threats/declared-commands.yaml`. Spoofing: `planted-tool`, a file at the root runs in a tool's place (SC5.1). Tampering: `edited-pin`, a unit loosens its own rules (SC4.2), and `new-suppression`, a unit turns a rule off in the code (SC4.1). Repudiation: `unproven-run`, a unit claims a clean run that never ran (SC2.1). Information disclosure: `tests-in-output`, a tool prints lines of the functional tests to the Developer (SC3.2). Denial of service: none, since a command that hangs holds one local session, which ends it after ten minutes. Elevation of privilege: `shell-text`, a file name or an argument that holds shell text runs as a command (SC1.1). Each check is of this contract.
15. The model covers the commands of G3 and the argv lists of G1 and `test:`. `tree.notify` and `loop.start` start through a shell (`taskcontract/pane.py:347`, `workflows/tools/loop.py:184`): only a commit to `.sdlc/config.yaml` can change them, and their lock is G4.6's.

## Traceability

### Links out

`[Engineer seat · authored]`

- Requirements: `docs/features/g3-implementation.md` (r3, signed at r4).
- The feature list: `NOTES_g3-feature-list_2026-12-27.md` (issue #374).
- The gate's page: `docs/gates/G3-implementation.md`.
- The pattern: `docs/features/g2-design-architecture.design.md` and `decisions/0045-g2-proves-a-unit-red-and-holds-its-design.md`.
- Decisions in force: ADR 0008 (shapes and bindings), ADR 0009 (house analyzers), ADR 0010 (the write surface), ADR 0021 (commands of a profile).
- The backlog: `docs/backlog.md`, Next 51 and Next actions 49.
- The delegation: issues #372 and #374.

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- Claude drafted O4 to S12 and signs in the user's name, under the delegation of the gates run (the user, 2026-12-25, renewed 2026-12-27; issues #372 and #374).
- The figures are from trials of 2026-12-27 in a virtual environment outside the repository, with ruff 0.15.17, mypy 2.5.0 and pyright 1.1.414. The repository was only read.
- The vocabulary: intake drafts the requirements' nine terms, and the build writes none. The draft check's three CL003 lines are of formatter, analyzer and suppression: they leave the dictionary when intake ratifies them, as the requirements say.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/g3-implementation/contract.yaml`)
