| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-03 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-03 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-04 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-04 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-05 | Johnathan Hyden | r5: Reopened against requirements r7 for SC5, the start from `/resume-session`: Scope, Out of scope, Interfaces, Sources, Constraints, Units (`lf4-resume-start`, the release unit now), Order, Risks and cost, Consult cases 2 and 4, Decisions 7 to 12, Links out and Notes |
| 2026-12-05 | Johnathan Hyden | r6: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-07 | Johnathan Hyden | r7: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-07 | Johnathan Hyden | r8: Signed: solution half. The engineer seat signs r7 |
| 2026-12-07 | intake | r9: Ready: contract `launcher-finds-pane` validates ready-green, derived from r7, against requirements r7; the engineer seat (Johnathan Hyden) signed the solution half at r7 (r8) |

# launcher-finds-pane - The launcher finds the Claude pane it watches

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/launcher-finds-pane.md` · contract: `launcher-finds-pane`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `herdr/herdr_loop.py`: `main` takes no argument or one; it refuses the launcher's own pane; with no argument it finds the repo's one Claude pane through `herdr pane list`; when Claude leaves the watched pane it waits up to 5 minutes for the repo's one Claude pane and follows it there, moving the sidebar tokens; the module docstring says all of it.
- `herdr/README.md`: the start line with no pane id, the refusals, the follow, and "types only into the pane it watches".
- `tests/test_herdr_loop_pane.py` (new): the checks of `lf1-pane-arguments` and `lf2-find-pane`.
- `tests/test_herdr_loop_follow.py` (new): the checks of `lf3-follow`.
- `tests/test_herdr_loop_stops.py`, `tests/test_herdr_loop_sidebar.py`: the session-exited tests, amended for the 5-minute wait (`lf3-follow`'s retirements).
- `herdr/herdr_start.py` (new): the start `/resume-session` calls: SC5's checks in order, then `loop.py on`, a new tab in the session's space, the launcher run there on the session's pane, and the started line.
- `herdr/herdr_loop.py`, again for `lf4-resume-start`: it writes `launcher.json` (its own pane, its pid, the watched pane) when it prints the watching line, and removes it at each exit.
- `workflows/tools/loop.py`: `off` writes `off.json`, and `on` removes it. No herdr call (ADR 0043).
- `tests/test_herdr_start.py` (new): the checks of `lf4-resume-start`. `tests/test_loop_off_mark.py` (new): the off mark.
- `herdr/README.md`, again: the start, and the step the user adds to `/resume-session`.
- `docs/usage/session-loop.md`, `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.25.0, from `lf4-resume-start`.

### Out of scope

- `hooks/`, `skills/sdlc/flows/loop.md`: the kit's core, unchanged. In the core only `loop.py`'s `off` and `on` change, with no herdr call (ADR 0043).
- The user's `/resume-session` skill (`~/.claude/skills/resume-session/SKILL.md`): outside the repo; `herdr/README.md` gives the step the user adds, as it gives the sidebar rows.
- The five automatic offs (`pick`, `self-wrap`, two strikes, a hang, session exited): none writes `off.json` (requirements non-goal 4).
- `herdr/herdr_seat.py`: unchanged.
- The user's herdr config: never written; the sidebar rows of 0.24.0 stand as they are.
- The other two stops (two strikes, no change for 60 minutes), and the issue, the toast, the `loop.json` removal and the exit codes of every stop: unchanged. The session-exited stop moves by up to 5 minutes and is otherwise unchanged (SC4.2).
- `docs/components.md`: its launcher entry names the file, not the argument, and `tests/test_loop_rules.py:538` pins it.

### Interfaces

The launcher's lines, in its own pane. A refusal types nothing, reports nothing to the sidebar and exits 2.

```
start with no argument, in a pane of the repo
PS> python E:\sdlc_development_kit\herdr\herdr_loop.py
herdr-loop: watching pane w9:pW (E:\sdlc_development_kit)

start with a pane id, as today
PS> python E:\sdlc_development_kit\herdr\herdr_loop.py w9:pW
herdr-loop: watching pane w9:pW (E:\sdlc_development_kit)

refusals, exit 2
usage: herdr_loop.py [<pane>]                                                  two or more arguments; stderr
herdr-loop: pane w9:p1 is this launcher's own; name the Claude pane, or give no argument
herdr-loop: no Claude pane in E:\sdlc_development_kit; start Claude there or name its pane
herdr-loop: 2 Claude panes in E:\sdlc_development_kit: w9:pW, w9:p4; name one
herdr-loop: no session loop is on in pane w3:p7; run /sdlc loop on there      with a pane id, as today
herdr-loop: no session loop is on in E:\sdlc_development_kit; run /sdlc loop on there
                                                                               no argument: the launcher's own folder
herdr-loop: cannot list herdr's panes (herdr exit 1)                          no argument; stderr

the follow, while the loop goes on
herdr-loop: Claude moved from pane w9:p1 to pane w9:pW; watching w9:pW

no single Claude pane 5 minutes after Claude left: the stop of today, exit 1
herdr-loop: session-loop stopped: the session in pane w9:p1 exited without a wrap; last position plan step 3, task 2
```

- The start's checks run in this order: two or more arguments; a pane id equal to `HERDR_PANE_ID` (set and not empty); then, with a pane id, today's path (`herdr pane get`, its `cwd`, the loop folder, the no-loop line naming the pane); with no argument, the loop folder of the launcher's own folder (the no-loop line naming that folder), then `herdr pane list`.
- With no argument, a Claude pane is an entry of `herdr pane list` with `agent` `claude`, not the launcher's own pane, whose `cwd` has the same git folder as the loop's. `{repo}` is `git rev-parse --show-toplevel` from the launcher's own folder, printed as a native path. `{panes}` lists the pane ids in the list's order, separated by `, `.
- The follow: at the first poll that reads Claude gone from the watched pane (`claude_gone`, as today), the launcher notes the time and searches each poll for the repo's Claude panes, counting the old pane only while its foreground runs `claude`. One pane other than the old one: the moved line; one report clears the old pane's three tokens; the launcher then watches the new pane and reports the position, the strikes and the status there. The old pane again: the launcher watches it on, with no line. None or more than one after 5 minutes: the stop of today, on the old pane and its space, `stopped: session exited`.
- While it follows, a `self-wrap` or `pick` sentinel and loop off end the launcher as today; a `continue` sentinel stays in place until the follow ends; the hang check is not read.
- The sidebar after a follow: the new pane's entry shows `$sdlc_position`, `$sdlc_strikes` and `$sdlc_status` within 10 seconds; the old pane's entry shows none of them.

```
after a follow (SC4.3)
old pane w9:p1                      new pane w9:pW
no agents entry while Claude is     ◌ sdlc_development
gone; Claude started there later      claude
shows no loop rows:                   plan step 3, task 2
◌ sdlc_development                    strikes 0
  claude
```

The start's lines, in the Claude pane, inside `/resume-session`'s report. The start exits 0 on every path, so `/resume-session` never fails on it.

```
/resume-session in pane w9:pW; the loop off by a self-wrap; no launcher alive
herdr-loop: launcher started in tab w9:t4, watching pane w9:pW
    a new tab "sdlc-loop" in space w9, without focus; in its PowerShell:
    PS> python E:\sdlc_development_kit\herdr\herdr_loop.py w9:pW
    herdr-loop: watching pane w9:pW (E:\sdlc_development_kit)

after /sdlc loop off
herdr-loop: the loop was turned off by /sdlc loop off; no launcher started

HERDR_PANE_ID unset
herdr-loop: not in a herdr pane; no launcher started

a herdr call fails during the start
herdr-loop: cannot start the launcher (herdr exit 1)

a launcher alive for the repo, or no sdlc-loop/ folder in the repo: no line
```

- The start's checks run in this order, each before any write: `HERDR_PANE_ID` set and not empty; the repo's git folder (from the working folder) holds `sdlc-loop/`; no `off.json` there; no live launcher. Then `python {kit}/workflows/tools/loop.py on`, `herdr pane get {pane}` for its `workspace_id`, `herdr tab create --workspace {space} --cwd {repo} --label sdlc-loop --no-focus`, and `herdr pane run {new pane} "python {kit}\herdr\herdr_loop.py {pane}"`.
- The start names the session's own pane to the launcher, so two Claude panes in the repo never stop it: the launcher takes `lf1`'s path, not `lf2`'s search, and the follow of `lf3` holds from there.
- `/resume-session`'s step, as `herdr/README.md` gives it: "In a herdr pane, run `python {kit}\herdr\herdr_start.py` from the repo root and show its line."

No endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| The loop is on | `loop.json` in the loop folder, as today | One source; at start the check comes before any search (SC2.3) |
| A sentinel | `sentinel.json` in the loop folder, as today | During a follow, a `continue` sentinel stays in place until the follow ends; `self-wrap`, `pick` and a missing `loop.json` win as today |
| The pane is ready to restart | `agent_status` `idle` or `done` from `herdr pane get`, as today | One source, read on the pane the launcher watches at that poll |
| The repo | With a pane id, that pane's `cwd` from `herdr pane get`; with none, the launcher's own folder; either through `git rev-parse --absolute-git-dir`, the git folder that holds `sdlc-loop/` | One source at each start; the launcher never reads both |
| A Claude pane | An entry of `herdr pane list` with `agent` `claude` | During a follow, the old pane counts only while `herdr pane process-info` shows `claude` in its foreground: the process wins over the list's `agent` key |
| A pane is the repo's | `git -C {cwd} rev-parse --absolute-git-dir` equal to the loop's git folder, both compared after `os.path.normcase` and `os.path.normpath` | One source; a worktree has a git folder of its own, so its panes are another repo's |
| The launcher's own pane | `HERDR_PANE_ID` in the launcher's environment | Unset or empty: no refusal, and no pane left out of the search (SC3.2) |
| Claude left the watched pane | `claude_gone`, as today | A sentinel at the same poll is handled first, as today (`tests/test_herdr_loop_stops.py:440`) |
| The 5 minutes | The launcher's clock, from the first poll that reads Claude gone | One source |
| `{repo}` in a line | `git rev-parse --show-toplevel` from the launcher's own folder | One source |
| What the sidebar shows after a follow | The launcher's memory: position, strikes and status, reported again on the new pane | The memory wins, as today; the old pane's clear is tried once |
| A loop has run in the repo | The repo's git folder holds `sdlc-loop/` | One source |
| The loop was turned off on purpose | `off.json` in the loop folder: `loop.py off` writes it, `loop.py on` removes it | One source; no automatic stop writes it |
| A launcher is alive for the repo | `launcher.json` in the loop folder names the launcher's pane; that pane's `herdr pane process-info` shows a process whose `argv` holds `herdr_loop.py` | The process wins: a `launcher.json` that a killed launcher or a closed pane left reads as none |
| The session's pane and space | `HERDR_PANE_ID`, then that pane's `workspace_id` from `herdr pane get` | One source; with no `--workspace`, herdr opens the tab in another space (measured 2026-12-05) |
| The new tab and its pane | `result.tab.tab_id` and `result.root_pane.pane_id` of `herdr tab create`'s JSON (measured 2026-12-05) | One source |

### Constraints

1. ADR 0043: herdr calls stay in `herdr/`; the kit's core is unchanged.
2. Standard library only, through `main`'s `run`, `sleep` and `clock` seams. `HERDR_PANE_ID` comes from `os.environ`, as `HERDR_BIN_PATH` does today, and the launcher's own folder from the process's working folder (`run` with no `cwd`), so tests set both without a new seam.
3. Every refusal comes before the first keystroke and the first sidebar report.
4. A start with no argument costs one `herdr pane list` and one `git rev-parse` for each Claude pane, well inside SC1's 10 seconds. During a follow the git answer is held for each folder, so a 2-second poll costs one list call and one `process-info` call.
5. A follow changes no strike count, and no issue, toast or exit code of a stop; only the moment of the session-exited stop moves, by up to 5 minutes.
6. The launcher types only into the pane it watches: after a follow, the old pane gets no keystroke (SC4.1).
7. Only `loop.py` writes `loop.json` and `off.json`: the start runs `loop.py on`, found from its own file as `herdr/../workflows/tools/loop.py`.
8. The start writes and opens nothing before its last check passes (SC5.2, SC5.3), and exits 0 on every path.
9. Standard library only, through a `run` seam as in the launcher; herdr and `git` by argument lists, never a shell.

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `lf1-pane-arguments` | SC1.2+SC3.2, SC3.1 | The launcher rejects the pane id of its own pane and reads any other pane id as today. With at least two arguments, the launcher exits 2 with the `usage: herdr_loop.py [<pane>]` error. | All automated, through a fake `run` in `tests/test_herdr_loop_pane.py`, with `HERDR_PANE_ID` set or unset by monkeypatch: SC1.2+SC3.2 pin today's watch with a pane id and the usage line for two arguments; SC3.1 pins the refusal before any herdr call | The usage line `usage: herdr_loop.py <pane>` (`herdr/herdr_loop.py:189-191`); no test pins its text |
| `lf2-find-pane` | SC1.1+SC1.3, SC2.1+SC2.2, SC2.3 | With no arguments, the launcher reads the one Claude pane of the repo. With no Claude pane or many, the launcher names them and exits 2. | All automated, in the same file, with a fake `herdr pane list` and `git`: SC1.1+SC1.3 with Claude panes in other repos and one in a subfolder of the repo; SC2.1+SC2.2 with none and with two; SC2.3 with and without an argument | The usage exit for no argument (`herdr/herdr_loop.py:189`); no test pins it |
| `lf3-follow` | SC4.1, SC4.2, SC4.3 | When Claude leaves its pane, the launcher makes a follow to the one Claude pane of the repo within a 5-minute window. With none or many after that window, the launcher stops the loop as today. | SC4.1 to SC4.3 automated in `tests/test_herdr_loop_follow.py` on a fake clock; a manual receipt: a live herdr run where Claude exits in one pane and starts in another, with the launcher's moved line and a screenshot of both panes' sidebar entries | The stop at the first poll that reads Claude gone (`herdr/herdr_loop.py:376-379`), and the tests that pin its moment: the SC4.3 tests of `tests/test_herdr_loop_stops.py` (`:411` to `:480`) and the session-exited cases of `tests/test_herdr_loop_sidebar.py` (`:889`, `:971`, `:1023`, `:1094`, `:1701`), amended to pass 5 minutes on the fake clock |
| `lf4-resume-start` | SC5.1, SC5.2, SC5.3 | When the user runs `/resume-session` with no launcher, the loop is on and a new launcher reads the session pane. With a launcher, after `/sdlc loop off`, or outside a pane, no launcher starts. | SC5.1 to SC5.3 automated in `tests/test_herdr_start.py` through a fake `run`; the off mark automated in `tests/test_loop_off_mark.py`; a manual receipt: a live `/resume-session` after a self-wrap, with the started line and a screenshot of the new tab without focus. The release unit: `herdr/README.md`, `docs/usage/session-loop.md`, `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py` | None: `loop.py off` keeps its line and exit code, and the folder checks of `tests/test_loop_files.py` (`:451`, `:488`, `:522`) read wraps, which write no `off.json`; no `tests/test_herdr_loop*.py` test lists the loop folder, so `launcher.json` breaks none |

### Order

`lf1-pane-arguments`, `lf2-find-pane`, `lf3-follow`, then `lf4-resume-start`. lf1 is the argument check every later start passes, the start's included; lf2 adds the search that lf3's follow runs again at each poll; lf4 carries the release, and its manual receipt needs a loop that a self-wrap stopped.

## Risks and cost

`[Engineer seat · authored]`

- How soon a pane's list entry gains or drops `agent` after Claude starts or exits is not measured. The follow counts the old pane by its process alone, and a new pane that does not yet show `agent` is found at a later poll inside the 5 minutes.
- A second Claude pane in the repo during a follow makes the launcher wait, then stop at 5 minutes (SC4.2); it never guesses (non-goal 2).
- A Claude pane in a worktree of the repo is never found or followed, since its git folder is its own; `herdr/README.md` says so.
- The old pane's clear is tried once: on a failure its tokens show until the next launcher start, as after a killed launcher.
- A session that truly ended now holds the loop 5 minutes longer before its issue (decision 4 of the requirements).
- Path forms differ on Windows: `git` prints `E:/sdlc_development_kit`, herdr `E:\sdlc_development_kit`; the comparison runs `normcase` and `normpath` on both.
- SC5 holds only once the user adds the start's step to `/resume-session`, a skill outside the repo; lf4's receipt runs with the step added on this machine.
- Not measured: whether `herdr pane run` right after `herdr tab create` waits for the new PowerShell's prompt. lf4 measures it first, and waits on `herdr pane wait-output` if the command can land early.
- A pid that Windows gives again to another process cannot fool the live-launcher check, since it reads the pane's `argv` for `herdr_loop.py`, not the pid.
- Cost: four units by `/sdlc execute`, about 380K to 540K agent tokens each, from sb1 (543K, sessions 186 to 188), sb2 (382K, sessions 189 and 190) and sb3 (520K, sessions 192 and 193) in `docs/session-metrics.md`: about 1.9M in all, plus two live sittings of about 15 minutes, for lf3's receipt and lf4's.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | The engineer seat, who also holds the PO seat, on Claude's recommendation (2026-12-03) | "The same git repository" reads as the same git folder, the one that holds `sdlc-loop/`, so a worktree is another repo; with no argument and no loop on, the no-loop line names the launcher's own folder in place of a pane; Claude back in the watched pane within the 5 minutes ends the follow with no line and no stop |
| 2. More than one solution | yes | The engineer seat, on Claude's recommendation (2026-12-03) | Find by the list's `agent` key and a git-folder match, over a match by herdr's space (a space can hold several repos) or by the process tree; the follow runs inside the main poll, over a wait of its own, so sentinels and loop off keep their meaning while it waits. For SC5 (2026-12-05, "Reopen with your draft"): the start in `herdr/herdr_start.py`, called by a step the user adds to `/resume-session`, over a SessionStart hook (the kit's core, which ADR 0043 keeps free of herdr) or a launcher that never exits; a live launcher read from `launcher.json` and the pane's `argv`, over a pid check or a scan of every process |
| 3. A solution unconventional to the codebase | no | | |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | yes | The engineer seat, on Claude's recommendation (2026-12-05) | The loop folder's file set, drawn in `docs/features/session-loop.design.md:68-72`, gains `off.json` (written by `loop.py off`) and `launcher.json` (written by the launcher); both never tracked, as the folder is |

## Decisions and open questions

`[Engineer seat · authored]`

1. Decided: the repo is the git folder that holds `sdlc-loop/`; a worktree is another repo (case 1).
2. Decided: with no argument, the loop check comes before the search, so with no loop on the no-loop line names the launcher's own folder (SC2.3).
3. Decided: Claude back in the watched pane within the 5 minutes ends the follow, with no line and no stop.
4. Decided: during a follow, a `continue` sentinel stays in place until the follow ends; `self-wrap`, `pick` and loop off end the launcher as today.
5. Decided: after a follow, one report clears the old pane's three tokens, tried once.
6. Decided: a failed `herdr pane list` at a start with no argument prints `herdr-loop: cannot list herdr's panes (herdr exit {N})` and exits 2; during a follow it counts as no Claude pane.
7. Decided: the release is kit 0.25.0, from `lf4-resume-start` (from `lf3-follow` until r5).
8. Decided: the start lives in `herdr/herdr_start.py`, and `/resume-session` calls it by a step the user adds (case 2).
9. Decided: `loop.py off` writes `off.json`, `loop.py on` removes it; the start reads it for SC5.3 (case 4).
10. Decided: a launcher is alive when `launcher.json` names a pane whose foreground `argv` holds `herdr_loop.py` (case 2).
11. Decided: the start names the session's pane to the launcher, and opens the tab in that pane's space by `--workspace`.
12. Decided: a failed herdr call during the start prints `herdr-loop: cannot start the launcher (herdr exit {N})` and exits 0.

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/launcher-finds-pane.md`: the requirements, signed at r3 (PR #216), then reopened for SC5 and signed at r7 (session 200).
- `~/.claude/skills/resume-session/SKILL.md`: the user's skill that gains the start's step.
- `docs/features/session-loop.design.md` and `docs/features/session-loop-sidebar.design.md`: the launcher's and the sidebar's designs.
- `decisions/0043-the-herdr-tools-ship-in-the-kits-opt-in-herdr-folder.md`: herdr code stays in `herdr/`.
- `herdr/herdr_loop.py` and `herdr/README.md`: the launcher this changes.
- `docs/backlog.md` Next 39 and Next 40.

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- Measured 2026-12-03 on herdr 0.9.5 (Windows), `herdr pane list`: one JSON object; each entry of `result.panes` holds `pane_id`, `cwd`, `workspace_id`, `agent_status` and, once reported, `tokens`; a pane where Claude runs adds `agent: claude` and `agent_session`; a shell pane has no `agent` key. The list spans every space (11 panes, 5 of them Claude panes in 5 repos), and a pane's `cwd` can be a subfolder of its repo (`E:\ImSimProject\engine`).
- Measured 2026-12-03: the launcher's own pane `w9:p1` is a shell in this repo with no `agent` key, so a search with no argument never counts it; `git` prints `E:/sdlc_development_kit` and `E:/sdlc_development_kit/.git`.
- Read, not run: `main(argv, run, sleep, clock)` (`herdr/herdr_loop.py:187`) takes herdr as a fake in all three launcher test files; `tests/test_herdr_loop.py:215` pins that a start with a pane id runs only `git -C {cwd} rev-parse --absolute-git-dir`, which lf1 keeps.
- From O5 on, the engineer seat took Claude's recommendation on each answer: "Confirmed, go with all of your recommendations" (2026-12-03). Claude drafted S1 to S12 and showed them at the signature.
- The draft check first read 14 findings (CL006 12, CL008 2), all in the three done-means lines; Claude rewrote those lines in dictionary words before the run's ready checks, and the run recorded below reads 0.
- Measured 2026-12-05 on this machine: `herdr tab create --cwd E:/sdlc_development_kit --label sdlc-probe --no-focus` printed `{"result": {"root_pane": {"pane_id": "wN:p2", "tab_id": "wN:t2", ...}, "tab": {"tab_id": "wN:t2", "focused": false, ...}}}`, in space `wN` while the session ran in `w9`; the new pane's foreground was `pwsh.exe` at that folder; `herdr tab close wN:t2` closed it. `herdr pane run <pane_id> <command>` is in `herdr pane`'s usage.
- Reopened 2026-12-05 (session 200) on the engineer seat's word "Reopen with your draft": Claude drafted r5's sections from the draft shown at the design confirm, and shows them at the signature. The draft check first read 4 findings (CL006 3, CL008 1) in lf4's done-means line; Claude rewrote it in dictionary words, and the run recorded below reads 0.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/launcher-finds-pane/contract.yaml`)
