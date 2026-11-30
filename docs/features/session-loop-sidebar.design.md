| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-11-24 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-11-30 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 9 findings (CL006 7, CL008 2); Scope against the release unit's paths: covered; ready checks 11 to 15: 6 OPEN |
| 2026-11-30 | Johnathan Hyden | r3: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-11-30 | Johnathan Hyden | r4: The solution half finished: 12 sections written, 0 OPEN |
| 2026-11-30 | Johnathan Hyden | r5: Signed: solution half. The engineer seat signs r4 |
| 2026-11-30 | Johnathan Hyden | r6: Units: sb1's six sketch entries split, at most three in each unit: `sb1-sidebar-tokens` keeps SC1.1+SC1.2, SC1.3 and SC4.1, the new `sb2-sidebar-stops` takes SC3.1 to SC3.3, and `sb2-sidebar-waiting` becomes `sb3-sidebar-waiting`. Order, Risks and cost and decision 6 follow |
| 2026-11-30 | Johnathan Hyden | r7: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-11-30 | Johnathan Hyden | r8: The solution half finished: 12 sections written, 0 OPEN |
| 2026-11-30 | Johnathan Hyden | r9: Signed: solution half. The engineer seat signs r8 |
| 2026-11-30 | intake | r10: Ready: contract `session-loop-sidebar` validates ready-green, derived from r8, against requirements r3; the engineer seat (Johnathan Hyden) signed the solution half at r8 (r9) |

# session-loop-sidebar - Each loop's state shows in herdr's sidebar

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/session-loop-sidebar.md` · contract: `session-loop-sidebar`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `herdr/herdr_loop.py`: reports the loop's tokens on the pane, and the session-exited reason on its space, clears them at start and the pane's at loop off; at start sets an old `self-wrap` or `pick` sentinel aside.
- `herdr/README.md`: the two sidebar rows the user adds to the herdr config (the kit never writes it).
- `tests/test_herdr_loop_sidebar.py` (new): the sidebar checks, beside the launcher's two test files.
- `docs/usage/session-loop.md`, `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.24.0.

### Out of scope

- `workflows/tools/loop.py`, `hooks/`, `skills/sdlc/flows/loop.md`: the kit's core, unchanged (ADR 0043; the PO seat's refusal, a place we will not touch). So loop off clears the entry through the launcher, and a stop reason clears only when a launcher starts (SC3.3).
- `herdr/herdr_seat.py`: unchanged (SC1.3).
- The user's herdr config: never written; `herdr/README.md` names the rows.
- The launcher's stops: the issue, the toast, the `loop.json` removal and the exit codes, unchanged (SC3.1).

### Interfaces

The loop's state shows in herdr's existing agents panel, as extra rows on the loop pane's own entry; no new panel. One reason, `stopped: session exited`, shows on the space's row too, because a pane whose Claude exited has no entry (measured, Notes). The launcher reports three tokens on the pane it watches, source `sdlc-loop`, one row each; a row whose token is absent takes no line.

```
running              waiting              stopped
◌ sdlc_development   ◌ sdlc_development   ◌ sdlc_development
  claude               claude               claude
  plan step 3, task 2  plan step 3, task 2  stopped: two strikes
  strikes 1            strikes 1
                       waiting 34m left

past the due time    session exited: no agents entry,   loop off
                     the space's row instead
◌ sdlc_development   · sdlc_development                 ◌ sdlc_development
  claude               main                               claude
  plan step 3, task 2  stopped: session exited
  strikes 1
  waiting 0m left
```

- `$sdlc_position`: the `continue` sentinel's position text, verbatim (`plan step 3, task 2`).
- `$sdlc_strikes`: `strikes 0` or `strikes 1`, reported with the position at each `continue` sentinel.
- `$sdlc_status`: `waiting {N}m left` while `waiting.json` exists, N the whole minutes before its `due`, reported again when N changes; or one of the five stop reasons (`stopped: two strikes`, `stopped: session exited`, `stopped: no change 60m`, `stopped: self-wrap`, `stopped: Next empty`). A stop clears `$sdlc_position` and `$sdlc_strikes`, and its reason outlives the launcher.
- `$sdlc_loop`, a token on the pane's space (`herdr workspace report-metadata`, the space's id from `herdr pane get`): `stopped: session exited`, reported at that one stop beside the pane's own token.
- The launcher clears all three tokens and the space's `$sdlc_loop` when it starts (SC3.3). It clears the three when `loop.json` is gone, also while it waits for the pane to go idle; it then exits 0 without restarting the pane (SC4).
- At start, a `self-wrap` or `pick` sentinel beside `loop.json` is an old one, since `loop.py wrap` removes `loop.json` before it writes either. The launcher moves it to `sentinel.seen.json` and goes on (SC3.3); in 0.23.0 it reads it and exits 0.
- `herdr/README.md` names what to add to the herdr config: under `[ui.sidebar.agents.rows_by_agent]`: `claude = [["state_icon", "machine", "workspace", "tab"], ["agent"], ["$sdlc_position"], ["$sdlc_strikes"], ["$sdlc_status"]]`; under `[ui.sidebar.spaces]`, `rows = [["state_icon", "workspace"], ["branch", "git_status"], ["$sdlc_loop"]]`; and `sidebar_width = 30` under `[ui]`, so the 23-character reason fits (a row holds 26 characters there, 22 at the default 26).
- A failed report prints one line to the launcher's pane, `herdr-loop: sidebar not updated (herdr exit {N})`, once per run of failures. A report that has not ended after 5 seconds counts as failed, `(herdr exit 124)`, so the loop waits at most 5 seconds on a report. A failed report is tried again at the next poll. A stop's report is tried once, after the issue, the toast and the `loop.json` removal. Loop off's clear is tried once too, then the launcher exits 0.
- The call is `herdr pane report-metadata <pane> --source sdlc-loop --token NAME=VALUE ...`, the pane id before `--source`; one call takes several `--token` or `--clear-token`.

No endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| The loop is on | `loop.json` | A `self-wrap` or `pick` sentinel wins over a missing `loop.json`, and its reason shows. Otherwise gone wins over every row below and clears all three tokens. With `loop.json` gone and no sentinel, the launcher polls once more (2 s) before it reads loop off, since the wrap removes `loop.json` before it writes the sentinel |
| Position | The `continue` sentinel's `position`, held by the launcher | One source |
| Strikes | The launcher's memory, counted across sentinels | One source |
| Waiting, minutes left | `waiting.json` exists; its `due` against the launcher's local clock, whole minutes rounded down, never below 0 | `loop.json` gone wins (SC4.2); a `waiting.json` not yet whole keeps the last value for one poll |
| Stop reason | The launcher's own stop path, or the sentinel's `kind`; a sentinel set aside at start is never read as a reason | One source |
| What the sidebar shows | The pane's herdr tokens, and the space's for `$sdlc_loop` | The launcher's memory wins; a failed report is tried again at the next 2-second poll |
| The tree pane's flag (SC1.3) | The seat hook's `report-agent`, source `sdlc:tree` (`herdr/herdr_seat.py`) | One source: the launcher reports no agent and names only its own pane and that pane's space |

### Constraints

1. ADR 0043: herdr calls stay in `herdr/`; the kit's core imports nothing from herdr.
2. Display only: a report delays the loop by at most 5 seconds, and never changes a restart, a stop or an exit code.
3. Standard library only, through the launcher's existing `run`, `sleep` and `clock` seams, so tests inject them and never call a real herdr. The 5-second limit sits inside `run_command`, so the `run` seam keeps its signature: a keyword argument would break the fake at `tests/test_herdr_loop.py:119`.
4. A token is reported only when its value changes or its last report failed, so a waiting stop costs at most one call a minute while reports succeed.
5. No `--ttl-ms` on any token: a stop reason must outlive the launcher.
6. Each text the launcher writes (strikes, waiting, the five reasons) fits 26 characters, the width `sidebar_width = 30` leaves; the position is the sentinel's own text, and the sidebar cuts it when longer.

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `sb1-sidebar-tokens` | SC1.1+SC1.2, SC1.3, SC4.1 | The launcher reports `$sdlc_position` and `$sdlc_strikes`, and removes the loop's tokens at loop off. | All automated, through a fake `run` and clock in `tests/test_herdr_loop_sidebar.py`; SC1.3 pins that every report names only the launcher's own pane or that pane's space, source sdlc-loop, and that no `report-agent` is sent | none |
| `sb2-sidebar-stops` | SC3.1, SC3.2, SC3.3 | The launcher reports each stop in `$sdlc_status`, and removes the loop's tokens at start. | All automated, in the same file; SC3.1 adds the space's `$sdlc_loop` at the session-exited stop; SC3.2 adds the poll after `loop.json` goes; SC3.3 adds an old `self-wrap` or `pick` sentinel set aside at start | none |
| `sb3-sidebar-waiting` | SC2.1, SC2.2, SC4.2 | The launcher reports the time before `due` in `$sdlc_status` while `waiting.json` exists, and removes it at the reply. | SC2.1, SC2.2 and SC4.2 automated; a manual receipt: a live herdr run with the README rows, one screenshot each of running, waiting, stopped, and session exited on the space's row. The release unit: `herdr/README.md`, `docs/usage/session-loop.md`, `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py` | none |

### Order

`sb1-sidebar-tokens`, `sb2-sidebar-stops`, then `sb3-sidebar-waiting`. sb1 lays down the token reporter, its change-only rule and loop off's clear; sb2 adds the stops and the clear at start; sb3 reuses all of it for the waiting token, and its manual receipt needs sb1's running and sb2's stopped states.

## Risks and cost

`[Engineer seat · authored]`

- A killed launcher (Ctrl-C, its pane closed) leaves its last tokens showing, since none expires (constraint 5). The next launcher start clears them (SC3.3), and `herdr/README.md` says so.
- The rows never added: the tokens are reported but nothing shows, silently. The README and the usage page carry the rows; sb3's manual receipt proves them on a live sidebar.
- Two loops in one space share its one `$sdlc_loop` row: the last reason wins, and either launcher's start clears it.
- A herdr update renames `rows_by_agent` or the `$token` form: the README names 0.9.5 as the version measured, and the manual receipt catches it at release.
- Loop off while the launcher waits for the pane to go idle now exits without the one restart it gave before: a small change in the launcher's behavior, in line with loop off's intent, pinned by an SC4.1 test.
- `waiting.json`'s `due` has no time zone: `loop.py` and the launcher share a machine and its clock; a daylight-saving shift during a 55-minute wait is accepted.
- Cost: three units by `/sdlc execute`, about 300K to 360K agent tokens each, from the launcher units `l3-loop-stops` (315K, sessions 172 and 173) and l4's stop-entry fix (357K, session 178) in `docs/session-metrics.md`: about 1M in all, plus a 15-minute live sitting for sb3's screenshots.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | herdr 0.9.5, measured 2026-11-24 and 2026-11-30, and the engineer seat, who also holds the PO seat | A token row shows on a Claude pane's entry; the design uses `rows_by_agent` for Claude panes (the requirements' open note). A pane whose Claude exited has no entry, so SC3.1's `stopped: session exited` shows on the space's row too |
| 2. More than one solution | yes | The engineer seat: the three tokens at S3, the alternatives first shown at case 2 | Three tokens, one row each, on herdr's existing agents panel, over one combined token, the pane's `--title` or `--display-agent` text, or a herdr plugin pane |
| 3. A solution unconventional to the codebase | no | | |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | no | | |

## Decisions and open questions

`[Engineer seat · authored]`

1. Decided: the loop's state shows in herdr's existing agents panel, on the loop pane's own entry; no new panel (the engineer seat's question at S3). `stopped: session exited` shows on the space's row too (the engineer seat, session 181).
2. Decided: four tokens with no expiry; the launcher clears the pane's three at start and at loop off, and the space's `$sdlc_loop` at start only.
3. Decided: a failed herdr report prints one line once per run of failures, delays the loop by at most 5 seconds and never stops it (the open item of `docs/backlog.md` Next 31).
4. Decided: loop off while the launcher waits for the pane to go idle exits without restarting the pane.
5. Decided: the release is kit 0.24.0.
6. Decided: `sb3-sidebar-waiting` is the release unit.
7. Decided: an old `self-wrap` or `pick` sentinel is set aside at the launcher's start, in `sentinel.seen.json` (the engineer seat, session 181).

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/session-loop-sidebar.md`: the requirements, signed at r3 (PR #186).
- `docs/features/session-loop.design.md`: the launcher's and `waiting.json`'s design.
- `decisions/0043-the-herdr-tools-ship-in-the-kits-opt-in-herdr-folder.md` and `decisions/0031-the-work-is-one-derived-tree.md`: herdr code stays in `herdr/`.
- `herdr/herdr_loop.py`: the launcher this changes.
- `herdr --default-config`, its `[ui.sidebar.agents]` block: the `$token` rows and `rows_by_agent`.
- `docs/backlog.md` Next 31 and Next 33.

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- Measured 2026-11-24 on herdr 0.9.5 (Windows): a `$token` row under `rows_by_agent` `claude` shows on a Claude pane's entry; with no `sidebar_width` set the value was cut at about 21 characters (the sidebar's own width was not read); a token outlives the process that reported it; `--clear-token` removes it; with `--ttl-ms 3000` it was gone at the next read (the time was not measured); a row whose token is absent takes no line. `herdr server reload-config` applies a config change without a restart.
- The existing tests' `reports()` counts only `report-agent` and `release-agent`, and both fakes accept an unknown herdr call (`tests/test_herdr_loop.py:179`, `tests/test_herdr_loop_stops.py:217`). Read, not run: `test_herdr_loop_stops.py` from line 290 on was searched, not read.
- Measured 2026-11-30 on herdr 0.9.5 (Windows), in a named herdr test session with its own config, its sidebar read as text from a second test session: a token survives `/clear` (the pane's session id changed, all three tokens stayed and showed); after `/exit` the pane keeps its tokens and loses its agents-panel entry; a second Claude started in that pane shows the old tokens again.
- Measured 2026-11-30: on a pane at its shell, `report-agent` in any state lapses within 0.5 s and adds no entry; on a pane running a program it holds, and the entry shows the pane's tokens; `report-metadata` with `--agent`, `--display-agent` and `--title` adds no entry.
- Measured 2026-11-30: a token from `herdr workspace report-metadata` shows on the space's row, under `[ui.sidebar.spaces] rows`, while its pane is at its shell, and `--clear-token` removes it.
- Measured 2026-11-30: a token row holds `sidebar_width` less 4 characters: 22 at 26 (the default), 26 at 30, 32 at 36 (the maximum); a longer value is cut with an ellipsis in the last column.
- Measured 2026-11-30: the pane id comes before `--source` (after it, herdr exits 2, `unknown option`); one call takes several `--token` or `--clear-token`; an unknown pane exits 1, `pane_not_found`; one report took 0.04 s.
- Run 2026-11-30 on 0.23.0's code: after a real `loop.py wrap --self`, `loop.py on` left `sentinel.json` in place, and the next launcher printed `herdr-loop: the loop stopped: self-wrap` and exited 0 in 0.2 s with `loop.json` still there; a `pick` sentinel did the same.
- Read 2026-11-30: no test of the two launcher test files starts a launcher with a sentinel already in place, and `tests/test_herdr_loop.py:119`'s fake `run` takes an argument list alone, so a keyword argument at a report call would break it.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/session-loop-sidebar/contract.yaml`)
