| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-20 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-20 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-20 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-20 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-20 | intake | r5: Ready: contract `loop-edges` validates ready-green, derived from r3, against requirements r3; the engineer seat (Johnathan Hyden) signed the solution half at r3 (r4) |
| 2026-12-22 | Johnathan Hyden | r6: Amended by hand in kit session 259, against requirements r3, on the user's yes on issue #341, after `le2-start` failed its third round on the lock's local time: `at` in `start.lock` carries its UTC offset, and an `at` more than 60 seconds in the future counts as abandoned (Interfaces, Sources, Risks and cost, Decisions 3 and 8). It replaces the rulings on issues #338 to #340. Three rulings that stand are written in: `tests/test_herdr_start_resume.py` (#333, Scope), the second check for a live launcher (#334, Interfaces, Decision 9) and the accepted stale-lock window (#337, Risks and cost). No check, no `done_means` and no out-of-scope path changes; typed by Claude on the user's word |
| 2026-12-22 | Johnathan Hyden | r7: Measured: the checks before signing, on the solution half's amendment: 5 findings (CL014 5), each a copied term ratified since r2 and none in the amended text; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |

# loop-edges - The launcher holds at its five edges

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/loop-edges.md` · contract: `loop-edges`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `herdr/herdr_loop.py`: `run_command` sends a sidebar report's output to a temporary file, not a pipe, so the 5-second kill ends the call at once (SC1.1); the watch loop reads a stuck sentinel as no sentinel for that poll and goes on to the loop-off and stop checks (SC2.1, SC2.2); the launcher removes `start.lock` at its watching line (SC4.2); the module docstring says all of it.
- `herdr/herdr_start.py`: the start takes `start.lock` before it types (SC4.1 to SC4.3), reuses only the tab `tab.json` names, and writes `tab.json` after it types (SC3.1, SC3.2); the module docstring says all of it.
- `herdr/README.md`: the own tab and the start lock, beside the start's tab line (`:149`).
- `docs/usage/session-loop.md`: the own tab, at the start's line (`:36`).
- `specs/launcher-finds-pane/contract.yaml`: the intent's tab sentence (`:19`), to the ruled text (SC3.3).
- `tests/test_loop_edges_launcher.py` (new): SC1.1, SC2.1 and SC2.2.
- `tests/test_loop_edges_start.py` (new): SC3.1, SC3.2 and SC4.1 to SC4.3.
- `tests/test_loop_edges_pins.py` (new): SC1.2, SC1.3, SC2.3, SC3.3 and SC5.1 to SC5.3.
- `tests/test_herdr_start.py`: the three tests that pin the reuse of any free `sdlc-loop` tab (`:440`, `:447`, `:457`), retired in `le2-start`.
- `tests/test_herdr_start.py` and `tests/test_herdr_start_resume.py`: the four tests that start twice with no launcher remove `start.lock` between the two starts, as the launcher does (issue #333).
- `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.27.1, from `le3-pins`.

### Out of scope

- herdr itself: its CLI and its process listing on Windows. From the requirements, confirmed.
- `workflows/tools/loop.py` and `skills/sdlc/flows/loop.md`: unchanged; SC5.1 and SC5.2 pin them as they are (requirements non-goal 2).
- `launcher.json`: its keys, its writer and its removal at every exit stay as today; the start still reads a live launcher from it alone.
- The kit's team (`workflows/qa.js`, `workflows/qa-verifier.js`, `workflows/tools/prove.py`): its red proof takes no test that passes before the build; the gap goes on the backlog, not into this build.
- The vocabulary: intake drafts the requirements' six terms; the build writes no term.

### Interfaces

Two new files in `{git folder}/sdlc-loop/`, untracked, each written whole:

```json
tab.json     {"tab": "w9:t3", "pane": "w9:p7"}
start.lock   {"pid": 4120, "at": "2026-12-20T19:30:00-05:00"}
```

`tab.json` names the own tab and its one pane. The start writes it after `herdr pane run` exits 0, for a new tab and a reused one, and only the start reads it. It outlives every launcher. A `tab.json` that does not parse reads as absent.

`start.lock` is the start lock. The start creates it with `os.open(path, O_CREAT | O_EXCL | O_WRONLY)` once `launcher_alive` reads no launcher, before it turns the loop on or types anything. `at` is the local time to the second with its UTC offset, so it names one moment, also in the hour that repeats when clocks go back. A start that cannot create the lock reads its age: the time now less its `at`, else less the file's modified time.

| The lock's age | The start |
| :-- | :-- |
| under 60 seconds, down to 60 seconds in the future | the lock is young: it prints nothing and exits 0 |
| 60 seconds or more | the lock is stale: it removes it and creates its own |
| more than 60 seconds in the future | the lock counts as abandoned: it removes it and creates its own |

An `at` with no UTC offset does not parse, so the file's modified time gives the age. With the lock held, the start checks for a live launcher again, before every later call; with one alive it removes its own lock and exits 0, with nothing typed and no line (issue #334). The start removes its lock on each cannot-start path. On success it leaves the lock, and the launcher removes it at its watching line, when it writes `launcher.json`.

The start's tab rule, after it holds the lock:

```
tab.json names tab T and pane P, and herdr's lists show T labelled `sdlc-loop`,
holding one pane, P, with no agent, at the repo's folder   -> type into P
else                                                        -> herdr tab create ... --no-focus, type into its root pane
then write tab.json for the tab typed into, and print:
herdr-loop: launcher started in tab {tab}, watching pane {pane}
```

A sidebar report in `run_command`: the argv holds `report-metadata`, stdout goes to a temporary file, and the limit is 5 seconds. Inside the limit the call returns its own exit code and the file's text. Past it the child is killed and the call returns `124, ""`; the wait reads no pipe, so a process the child started that holds the file ends nothing late. Every other command runs through a pipe, as today.

The watch loop at a stuck sentinel, in place of today's `sleep(POLL); continue`:

```
a `continue` sentinel that os.replace cannot move, or an old `self-wrap` or `pick` one that cannot be set aside
  -> read no sentinel this poll; go on to the loop-off check, the Claude-gone check and the 60-minute check
  -> the next poll tries the move again
```

No printed line changes and no new line is printed. No endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| The own tab | `tab.json`, written by the start | herdr's tab and pane lists win: a named tab that is gone, relabelled, split, with an agent or at another folder reads as no free tab, and the start opens a new one |
| A launcher alive | `launcher.json`: its `pid` a running python, or its `pane` running `herdr_loop.py` | As today (`herdr/herdr_start.py:144-169`) |
| A start in progress | `start.lock`, its `at` | A lock 60 seconds old or more is stale, and one more than 60 seconds in the future is abandoned; an `at` that does not parse, or has no UTC offset, reads by the file's modified time |
| A report's exit and output | the child's exit code and the temporary file | Past 5 seconds the call reads `124` and no output, whatever the file holds |
| A stuck sentinel | `os.replace` failing on `sentinel.json` | The poll reads no sentinel; `loop.json` and the pane are read at the same poll |
| Loop off | `loop.json` absent | As today; a stuck sentinel holds no launcher past it |
| The 60-minute and the session-exited stops (SC2.2) | the transcript's last write and herdr's `agent` field for the pane, as today | As today (`herdr/herdr_loop.py:536-561`); a stuck sentinel counts as no sentinel |
| A failed `gh` or `git` call (SC5) | the call's exit code | As today: a non-zero exit reads as failed, whatever its output |

### Constraints

- No printed line changes and no new line is printed (requirements non-goal 2).
- No retry of a failed `gh` or `git` call (non-goal 3), and no change on the paths where nothing fails (non-goal 4).
- The start never closes or relabels a tab (non-goal 5).
- The lock is atomic: `O_CREAT | O_EXCL`, never a read and then a write.
- `tab.json` and `start.lock` stand under the git folder, untracked, written whole.
- A report's bound holds on every platform: its wait reads no pipe.
- No popup window and no focus change from a spawn: the start's tab stays `--no-focus`, and the tests' child processes open no window.
- No herdr call outside `herdr/` (ADR 0043); the standard library only; every command one Bash call.
- No new authorization (non-goal 1): the start types the same command into a tab the kit made.

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `le1-launcher` | SC1.1, SC2.1, SC2.2 | A report returns within 6 seconds, on Windows too. When a sentinel stays, the launcher still reads loop off and its two stops. | SC1.1 automated in `tests/test_loop_edges_launcher.py`, through a real child process that starts a process that holds its output for 30 seconds; its red and green runs on the kit machine (Windows) are the receipt; SC2.1 and SC2.2 automated there, through `watch` with a fake `os.replace` that fails and a fake clock | `run_command`'s pipe for a report, replaced by a temporary file; the `sleep(POLL); continue` at a stuck sentinel (`herdr/herdr_loop.py:493-496`, `:504-506`), replaced; no test pins either |
| `le2-start` | SC3.1+SC3.2, SC4.1+SC4.2, SC4.3 | The start runs the launcher only in the tab that its record names, else in a new tab. One start at a time holds the start lock, and after 60 seconds a lock stops no start. | SC3.1, SC3.2 and SC4.1 to SC4.3 automated in `tests/test_loop_edges_start.py`, through `herdr_start.main` with a fake herdr, two free `sdlc-loop` tabs (the other one listed first) and a lock file that the test writes | `idle_tab`'s reuse of the first free `sdlc-loop` tab at the repo's folder, replaced by the record's tab; it is pinned by `tests/test_herdr_start.py:440`, `:447` and `:457`, retired |
| `le3-pins` | SC1.2+SC1.3+SC2.3, SC5.1+SC5.2+SC5.3, SC3.3 | Tests pin each path that this contract does not change. The contract of the launcher states that the start runs the launcher in its one `sdlc-loop` tab again. The kit 0.27.1 release ships the change. | All seven automated in `tests/test_loop_edges_pins.py`; the proof is `prove.py --mutations` (the export passes, each of at least 6 mutations fails it), run by the session; the release unit: kit 0.27.1 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py` | The intent's sentence "from a new tab of its space" (`specs/launcher-finds-pane/contract.yaml:19`), replaced by the ruled text; no test pins it |

### Order

`le1-launcher`, `le2-start`, then `le3-pins`. le1 and le2 touch different functions and share no test file, so either could go first; le1 goes first because its SC1.1 receipt needs the kit machine, which a later unit cannot replace. le3 comes last: its pins read the code that le1 and le2 leave, its mutation proof breaks those lines, and it ships the release.

## Risks and cost

`[Engineer seat · authored]`

- The red proof of SC2.1 and SC2.2 runs today's loop, which spins at a stuck sentinel and never returns: the tests must bound their polls (a fake `sleep` that stops the run after a count), or the red run waits for `prove.py`'s 600-second limit.
- SC1.1 is red only on Windows: on POSIX, `subprocess.run` waits for the process, not the pipe, so the test passes there before the build. The red proof runs on the kit machine; CI on Linux runs the test green.
- Two stale-lock removals at the same moment, 60 seconds after a start that died, can both remove and create: the narrow window types twice at worst, as today. The removal renames the stale lock first, so one start wins the rename. The user accepts this window (issue #337).
- Two starts either side of a large clock change (the machine's clock set by more than 60 seconds, not the hour that repeats) can both launch: the second reads the first one's fresh lock as stale or abandoned. The docs name this cost (issue #341). A clock set back by up to 60 seconds lets a lock stop a start for that much longer.
- A user who works at the own tab's shell after its launcher ended gets the launcher typed there at the next start: the tab is the kit's, labelled `sdlc-loop` by the kit.
- `le3-pins` is built by the session, not the team (Consult case 3): no Developer or QA verifier grades it. Its proof is the mutation run, and the PR review is its gate.
- Cost: two team units at about 634K agent tokens each, as `run-restart/rs4-abandoned` (`docs/session-metrics.md:68`), the nearest units in kind, plus about 150K for le3 in the session: about 1.4M in all; one receipt from the kit machine.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | the engineer seat, on Claude's recommendation ("Go with your recommendations", 2026-12-20, issue #325) | The ruling on #321 names `launcher.json` as the record of the own tab, but the launcher removes it at every exit (requirements Decision 3). The record is a file of its own, `tab.json`, written by the start; `launcher.json` keeps its one meaning, a live launcher, and its tests stand |
| 2. More than one solution | yes | the engineer seat, on Claude's recommendation (2026-12-20) | SC1: a temporary file for a report's output, over a kill of the process tree (a Windows-only `taskkill /T`, and a process that the child did not start can still hold the pipe) and over no output at all (SC1.3 keeps the output). SC4: an `O_EXCL` lock file, over a pid file read and then written (not atomic) |
| 3. A solution unconventional to the codebase | yes | the engineer seat, on Claude's recommendation (2026-12-20) | `le3-pins` is built by the session: its seven checks pass before the build, so the red proof (`prove.py`: every test fails on an assertion) cannot take them, and the QA verifier reads a test of today's code as a defect (`workflows/qa-verifier.js:134`). Their proof is `prove.py --mutations` |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | yes | the engineer seat, on Claude's recommendation (2026-12-20) | The intent of `specs/launcher-finds-pane/contract.yaml` takes the ruled sentence (SC3.3), written by the session in le3, since a contract is closed to its implementers (ADR 0010); two new files stand in the loop folder, `tab.json` and `start.lock`; no printed line changes |

## Decisions and open questions

`[Engineer seat · authored]`

1. The own tab's record: `tab.json`, `{"tab", "pane"}`, in the loop folder, written by the start after `herdr pane run` exits 0, and read only by the start (requirements Decision 3).
2. The start reuses a tab only when herdr's lists show the recorded tab labelled `sdlc-loop`, holding the one recorded pane, with no agent, at the repo's folder; else it opens a new tab and records it.
3. The start lock: `start.lock`, `{"pid", "at"}`, made with `O_CREAT | O_EXCL` before the start turns the loop on or types; removed by the start on a cannot-start path and by the launcher at its watching line; stale at 60 seconds, by `at`, else by the file's modified time; abandoned at more than 60 seconds in the future; a stale or abandoned lock is renamed aside, then the start creates its own.
4. A sidebar report's output goes to a temporary file under the 5-second limit; past it the call returns `124, ""` with no wait on a pipe.
5. A stuck sentinel reads as no sentinel for its poll: the loop-off, Claude-gone and 60-minute checks run, and the next poll tries the move again. An old `self-wrap` or `pick` sentinel that cannot be set aside is never read as a reason.
6. The seven checks that pass before the build are built in `le3-pins` by the session and proven by `prove.py --mutations`; the team's missing path for such a test goes on the backlog.
7. The release: kit 0.27.1, from `le3-pins`, after 0.27.0.
8. The lock's time: `at` carries its UTC offset, over a local time read both ways in the repeated hour, which failed three rounds of `le2-start` (issue #341, session 258; it replaces the rulings on issues #338 to #340). The start reads no local time without an offset.
9. The start checks for a live launcher a second time, under the lock: a launcher can come alive, and remove the earlier lock, between the first check and the lock (issue #334).

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/loop-edges.md`: the requirements, signed at r3 (r4)
- `docs/backlog.md` Next 49, and Next actions 24, 29, 30, 32 and 39
- Issue #321: the user's four rulings (session 252)
- Issues #333, #334, #337 and #341: the user's rulings during `le2-start` (session 258)
- `herdr/herdr_loop.py` `run_command` (`:74-90`), `send` (`:360-371`), the watch loop (`:489-563`); `herdr/herdr_start.py` `launcher_alive` (`:144-169`), `idle_tab` (`:178-207`), `main` (`:216-283`)
- `workflows/tools/loop.py` `cmd_stop` (`:233-250`), `gh_json` and `file_issue` (`:116-132`)
- `specs/launcher-finds-pane/contract.yaml:19`; the tab reuse, `c38dff8` (session 247)
- `workflows/tools/prove.py` and `docs/conventions/prove-py.md` items 3 and 5; `workflows/qa-verifier.js:134`
- ADR 0010 (a contract is closed to its implementers) and ADR 0043 (herdr calls stay in `herdr/`)

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- From O5 on, the engineer seat took Claude's recommendations: "Go with your recommendations" (session 254, 2026-12-20, issue #325). O5 and S1 to S12 drafted by Claude from the requirements, the launcher, its start and `loop.py`, shown whole at the signature.
- Read 2026-12-20: on POSIX, `subprocess.run` after a timeout waits for the process; on Windows it calls `communicate()`, which waits for the pipe's readers. That is why SC1.1 is red only on Windows.
- Read 2026-12-20: SC1.2 holds today through `send`'s `failing` flag and `report`'s `(value, False)` record (`herdr/herdr_loop.py:360-388`); SC5.1 to SC5.3 hold today at `workflows/tools/loop.py:233-243` and `herdr/herdr_loop.py:314-318`, `herdr/herdr_start.py:236-238`.
- The draft check first read 16 findings (CL006 14, CL008 2) in the three done-means lines, then 0: the lines were rewritten in dictionary words and cut to 20 words a sentence.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/loop-edges/contract.yaml`)
