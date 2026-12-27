# 46. G3 runs what the repository declares

Status: proposed
Date: 2026-12-27

## Context

G3's page holds three conditions: a formatter (G3.1), a set of analyzers
(G3.2) and a strict compile (G3.3). The page ratified them on 2026-07-24,
and the kit checks none. Its binding is .NET alone. None of the three
repositories read for the feature is .NET: this one and deadlock-mod are
Python, and the engine is C++ and already runs all three in its own scripts.

The code of a unit is read by no gate before its `green` task is done. The
agent that writes the code also holds the files that set the rules, so a
pass proves nothing unless the rules stay as they were.

The request is the pair `docs/features/g3-implementation.md` and
`docs/features/g3-implementation.design.md`.

Bound by: two layers for each condition, a shape and its commands (0008); a
house convention reaches the analyzers only from a ratified registry
(0009); a green that the writer of the code reports is hearsay (0021); a gate
refuses a task, and its records are committed (0038, 0045).

Alternatives rejected:

- A profile that the kit ships for each language: a consumer's tools are its
  own choice. A Python overlay waits for a new Python repository.
- pyright as this repository's strict type checker: 3,206 errors against
  mypy's 644, most of them unknown types of values read from YAML, and it
  needs Node.
- One hash of the whole tree as a unit's proof: it cannot name the file that
  changed.
- A comparison of added lines for new suppressions: it reads an edited line
  as a new one.
- A shrinking baseline of old errors: a repository turns G3 on when its code
  passes.

## Decision

- **A repository declares.** The `g3` block of `.sdlc/config.yaml` names, for
  each condition, the verify command, the fix command where one exists, the
  pin and the paths left out, or it declares none with a reason. Each command
  is an argv list and starts with no shell.
- **One command says whether the code passes.** `g3-check` reads each verify
  command's exit code and one version number, and never the rest of a tool's
  output.
- **A unit's `green` waits on a current clean record.** The Orchestrator
  writes it to `.sdlc/g3/{contract}.yaml` by `g3-check --unit --record`, and
  the Developer never does. It holds the hash of each file that the unit
  changed. A done unit stays done.
- **A unit turns no rule off.** G3.2 fails for a unit that adds a
  suppression, and for one that changes a pin or the `g3` block.
- **G3 is active by feature**, as G1 and G2 are: `active_gates` lists `G3`,
  and `g3.exempt` does not name the feature. A contract of origin
  `g8-escape` or `g9-maintenance` has G3, though it has no G1 and no G2.

This amends 0008: a condition with no tool may be declared none with a
reason, and then reads done, with the reason beside it. 0008 kept such a
condition out of force.

This amends 0021: the repository's `g3` block stands ahead of the profile's
`commands.g3`, which stays the default for .NET. QA runs the formatter on its
own test file, so the Developer is not G3's only operator.

0009 stands. The registry is where a house rule comes from, and a declared
command is how it runs.

## Consequences

- What holds each part, by unit: the declaration and its messages,
  `tests/test_g3_check.py`; the refusal of `green`,
  `tests/test_g3_green.py`; the two briefs and the fix commands,
  `tests/test_g3_team.py`; suppressions and pins,
  `tests/test_g3_suppressions.py`; this repository's own three conditions,
  `tests/test_g3_own_code.py`; the tree, `tests/test_g3_release.py`.
- `declared-commands` is the trust boundary that G3 crosses. Its threat model
  is `specs/threats/declared-commands.yaml`, and each abuse case names a
  check of the contract.
- Each rule of structure has a test. In `tests/test_g3_own_code.py`:
  `g3.code`, the pin's `include` and git's list of Python files are equal, and
  each Python command holds `-P`. A third test holds
  `taskcontract/data/g3-profiles.yaml` equal to the profile's `commands.g3`.
- The order of the calls (a red record, a clean record, then a done of
  `green`) is held when `progress` runs, by its refusals. It has no typestate:
  the steps are separate runs of a program, so no compiler sees two of them.
- Harder: a condition has one verify command, so a repository with two
  analyzers names a script that runs both. A consumer's person must read
  `g3.code`, since a folder left out by mistake passes unseen.
- Not locked: the agent that writes the code can still write a pin or a
  record by hand. That lock is G4.6's, and G4.1 runs the same commands on the
  merged result.
- `gi7-tree-release` ships the gate as kit 0.29.0, writes these changes into
  G3's page, and sets this record to accepted.
