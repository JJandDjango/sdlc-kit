# prove.py - the red proof and the mutation proof, in one command

Signed by the user in session 105 (2026-10-18): all ten items kept, item 10 as
written. Source: the user's standing practice of session 103 (a script runs
the tests and prints only what an agent needs), recorded in
`docs/backlog.md` Next 4. Status: 🔴 not built; 🟡 built, self-tested (18
tests) and run once on a real placed test (session 105), the brief naming it;
🟢 used by a real drafter run.

Since execution-team's `e2-scripts` (session 125, 2026-10-27) the script is
tracked at `workflows/tools/prove.py`, ships in the plugin and runs the test
command the repository declares, with no prototype (design Interfaces 7 and
9, [the team's page](../usage/the-team.md)). Items 1 to 5, 7, 8 and 10 read
as that unit changed them. `e4-team` retired the untracked session copy in
`.claude/workflows/tools/`.

Before the script, the drafter of a unit's test list proved three things by
hand: the list was red against the repo, green against a prototype, and each
pinned behavior was caught by a one-line mutation. Session 103's `s6-release`
drafter spent 299K tokens and 124 tool calls, mostly copying, mutating, running
and restoring. `prove.py` does that plumbing and prints the minimum. Since
`e2-scripts` no prototype runs: QA and the QA verifier prove red, and the QA
verifier proves the mutations.

| # | Feature | Status |
| :-: | :-- | :-: |
| 1 | **Command**: `python workflows/tools/prove.py --scratch DIR --test PATH [--at REV] [--mutations FILE]`, run from the repository root, prints one compact JSON object. It exits 0 only when red holds, or every mutation is caught. | 🟢 |
| 2 | **Setup**: exports REV (default HEAD) afresh into `DIR/export/` each run, and copies the draft from `DIR/draft/PATH` over `export/PATH` when one sits there; else the committed file at PATH runs. The repository is never changed. | 🟢 |
| 3 | **Red run**: runs `test.build` when declared, then `test.file` with `{file}` as PATH, or `test.command` when no `file` is declared, from the export's root. `red_ok`: for a pytest command every test failed on an assertion, none on a fixture, import or collection error; for any other command the run exited 1. With `--list`, a proven behavior pin passes instead, and `red_ok` also needs no G2.5 line. | 🟢 |
| 4 | **Green run**: retired in `e2-scripts` with the prototype (the package copy, the green run, the package probe). | retired |
| 5 | **Mutation loop**: with `--mutations`, a JSON list of `{name, file, old, new}`, `file` relative to the export's root. The unmutated export must pass first. Each mutation is applied, run, and restored byte for byte, even after a crash; `caught_by` lists failing ids for pytest and PATH otherwise, or "not caught". Refuses an `old` that matches zero times or more than once. | 🟢 |
| 6 | **Compact output**: each run prints the summary line, failing ids and first assertion line only. The full log goes to `DIR/logs/<run>.log`, and the JSON names its path. | 🟢 |
| 7 | **Harness hygiene**: sets `PYTHONUTF8` and decodes with `errors="replace"`. Default timeout is 600 s a run, with no popup window and stderr in `DIR/logs/`. Exit codes: 0 all hold, 1 a check failed, 2 usage, 254 the test command never started. | 🟢 |
| 8 | **Self-test**: `tests/test_prove.py` on a toy package, and `tests/test_declared_command.py` on a pytest fixture and a batch-file fixture. | 🟢 |
| 9 | **Team wiring**: QA's and the QA verifier's workflows (`workflows/qa.js`, `workflows/qa-verifier.js`, since `e4-team`) name this one command for the red proof and the mutation proof. The `spec-channel-drafter.js` brief that first named it retired in `e4-team`. | 🟢 |
| 10 | **Home**: `workflows/tools/prove.py`, tracked and shipped in the plugin. | 🟢 |

## The red run of a unit and the red record

Since g2-design-architecture's `gd1-red-record` the script proves one unit's
red run and, with `--record`, writes its record (G2.5,
[design Interfaces](../features/g2-design-architecture.design.md)). With none
of the three options below, each call reads and prints as before.

```
python workflows/tools/prove.py --scratch DIR --test PATH [--at REV]
    [--list FILE --unit {contract}/{unit} [--record]]
```

| Option | What it takes |
| :-- | :-- |
| `--list FILE` | The unit's test list, JSON in UTF-8. |
| `--unit {contract}/{unit}` | The unit of `specs/{contract}/contract.yaml` that the list is of. |
| `--record` | No value. A red run that holds writes the red record. |

`--list` and `--unit` go together, `--record` needs both, and none of the
three goes with `--mutations`. The test list:

```json
{"tests": [
   {"name": "test_sc1_1_report_ends", "checks": ["SC1.1"]},
   {"name": "test_sc1_2_line_unchanged", "checks": ["SC1.2"],
    "pin": {"file": "pkg/mod.py", "old": "print(line)", "new": "print(line + '.')"}}],
 "receipts": [{"check": "SC3.1", "receipt": "a live run on the kit machine"}]}
```

`name` is the test's name without its case part: `test_x`, or `Class::test_x`
in a class named Test*. One entry covers every case, and two entries of one
`name` make a list that cannot be read. `checks` may be empty. A test with a
`pin` is a behavior pin, and `pin` is its one mutation. A receipt with a blank
text covers nothing.

The run, in order:

1. The unit's checks are the `SC{n}.{m}` ids in its `acceptance_sketch`. With
   none, nothing runs.
2. The declared run of item 3 above (`test.file` with PATH, or `test.command`
   when no `file` is declared) runs once. For the run to hold, each behavior
   pin passes and every other test fails on an assertion. A declared pin whose
   cases all fail on an assertion is an ordinary red test.
3. For each pin whose cases all pass, the commit is exported afresh with the
   draft placed, so nothing an earlier run left is there. The mutation is
   applied, the declared run runs again (`logs/pin-1.log`, `logs/pin-2.log`,
   ...) and the mutated file is restored. A mutation is refused, and nothing
   runs for it, when its `file` is no file of the export or is the `--test`
   file (however the path is spelled), when its `old` does not match exactly
   one place, or when what an earlier run left in the export cannot be removed.
   The pin's own test must fail, in at least one of its cases. Another test's
   failure, a fixture error, a run that breaks before the tests start (a syntax
   error, a failed import), a skip and a timeout catch nothing.
4. A check counts when a test that ran names it, or a receipt with a text does.

A pin is never proven, whatever its mutation does, when two tests that ran
share one printed id, such as `test_it` in two `unittest.TestCase` classes.
Unless all of them fail on an assertion, the run prints the last message of the
table below for that name. The same holds for a pin whose cases all pass but
come from more than one class or module, such as `test_it` in one class and
`test_it[a]` at module level: they are not one test's cases.

Each message goes to stderr on its own line, all of them in one run:

| Message | When |
| :-- | :-- |
| `G2.5: {unit} names no check; name each check it delivers in its acceptance_sketch` | The sketch names no check. |
| `G2.5: check {check} of {unit} has no test and no manual receipt` | No test that ran and no receipt with a text names the check. |
| `G2.5: {test} passes before the code and is not declared a behavior pin` | A test with no `pin` passes. |
| `G2.5: no mutation makes the behavior pin {test} fail` | The mutation does not apply, the pin's own test does not fail under it, or the pin's name is not one test's (above). |

stdout stays one JSON object, with the keys `ok`, `scratch`, `red`, `pins`,
`messages` and `record`. `pins` holds `{name, applied, caught, log}` for each
pin run, and `{name, applied: false, caught: false, error}` for each refused
mutation. Exit 0 the red run holds, 1 it does not. These refusals exit 2 with
one line, before the build or a test runs:

- `prove.py: cannot read the test list {file}: {reason}`
- `prove.py: no unit {unit} in specs/{contract}/contract.yaml`
- `prove.py: {contract}: G2 is not active`, only with `--record`. G2 is active
  when `active_gates` lists `G2`, `g2.exempt` does not name the contract and
  its `provenance.origin` is neither `g8-escape` nor `g9-maintenance`.

A test command that is not pytest gives one result for the file: exit 1 is
red, every listed test counts as run, and a behavior pin is never proven. A
list with `"tests": []` names no test, so its run does not hold, even when
receipts cover every check.

**The record file**, `.sdlc/g2/{contract}.yaml`, is the one file the script
writes outside `DIR`, and it is meant to be committed. Its `records` list only
grows. When a run would append to a file that cannot be read as a mapping with
a `records` list, the file is left as it is and the call exits 2.

```yaml
records:
  - condition: G2.5
    at: "2026-12-26T10:12:44Z"
    head: 3f2a1b0
    unit: le1-launcher
    base: 3f2a1b0        # the commit exported
    file: tests/test_x.py
    sha256: 9c1e...      # the file that ran, CRLF read as LF
    tests:
      - {name: test_sc1_1_report_ends, checks: [SC1.1], result: red}
      - {name: test_sc1_2_line_unchanged, checks: [SC1.2], result: behavior pin, mutation: {file: pkg/mod.py, old: print(line), new: print(line + '.')}}
    receipts:
      - {check: SC3.1, receipt: a live run on the kit machine}
```

`tests` holds one entry for each test that ran, and for a parametrized test one
for each case. Under a command that is not pytest it holds one entry, named by
the `--test` path.

## Readings the build chose where the list was silent

- Item 7: the timeout default is 600 s, so an override exists: `--timeout SECONDS`.
- Item 3: red prints only the tests that did not fail on an assertion
  (`passed`, `skipped`, `not_assertion` with each one's exception name), since
  the expected state is every test failing.
- Item 5: each run exports afresh, so a mutation a killed run left cannot
  survive into the next; the journal and `recovered` that guarded the
  prototype across runs retired with it (`e2-scripts`). When the unmutated
  export does not pass, the loop is skipped: every mutation would read as
  caught.
- Item 6: `log` prints relative to the scratch folder, which the JSON names
  once under `scratch`.
- A mutation that makes a run time out reads `caught_by: ["(timeout)"]`.
- Measure: the first drafter run that uses it (the next unit's) is compared
  in `docs/session-metrics.md` with `s6-release`'s 299K tokens and 124 calls.
  Items go 🟢 on that run. This session added no metrics row, since the record
  keeps rows for sessions that ship a unit.

## Why this page is not under `docs/features/`

The tree reads feature documents from `docs/features/`, so a page there would
enter it as a feature. `prove.py` is a workflow tool, not a kit feature.
