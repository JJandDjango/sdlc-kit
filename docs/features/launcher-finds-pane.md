| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-02 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-02 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 48 findings (CL006 42, CL008 6); ready checks 1 to 8: 0 OPEN |
| 2026-12-02 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-02 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-04 | Johnathan Hyden | r5: Reopened for the launcher's start from `/resume-session`: Statement, Description, Background and Existing behavior touched extended; SC5 with checks SC5.1 to SC5.3, two messages and three scenarios; non-goal "No automatic start" replaced by "No first start" and "No new automatic offs"; a prerequisite, decision 5, two notes and the term space added; line references moved to sb3's launcher |
| 2026-12-04 | Johnathan Hyden | r6: Measured: the checks before signing, on the request half: 66 findings (CL006 57, CL008 9); ready checks 1 to 8: 0 OPEN |
| 2026-12-04 | Johnathan Hyden | r7: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-04 | Johnathan Hyden | r8: Signed: request half. The PO seat signs r7 |
| 2026-12-07 | intake | r9: Ready: contract `launcher-finds-pane` validates ready-green, derived from r7; the PO seat (Johnathan Hyden) signed the request half at r7 (r8) |
| 2026-12-07 | Johnathan Hyden | r10: Reopened for the launcher's start from `/sdlc loop on`: Description and Background extended; an Existing behavior touched entry; SC5 widened, with checks SC5.4 and SC5.5 and two scenarios; decision 6 and a note added |
| 2026-12-07 | Johnathan Hyden | r11: Measured: the checks before signing, on the request half: 72 findings (CL006 57, CL008 11, CL014 4); ready checks 1 to 8: 1 OPEN |

# launcher-finds-pane - The launcher finds the Claude pane it watches

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `launcher-finds-pane`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As the developer running session loops, I want the launcher to find the Claude pane it watches, so that the loop goes on after each wrap without my typing a pane id or starting the launcher.

## Description

`[PO seat · authored]`

Started with no argument, the launcher watches the one pane where Claude runs in the repo it was started in, found through herdr; with none or more than one, it names what it found and exits. A pane id given by hand still works, but the launcher refuses its own pane. When Claude leaves the watched pane and opens in another pane of the same repo, the launcher follows it there instead of stopping the loop. When the user runs `/resume-session` in a herdr pane and no launcher runs for the repo, the loop is turned on, unless `/sdlc loop off` turned it off, and a launcher starts in a new tab of that herdr space, without taking focus, and watches that pane; the user's `/sdlc loop on` in a herdr pane starts one the same way.

## Background

`[PO seat · authored]`

Today the user starts the launcher with the Claude pane's id typed by hand: `python {kit}\herdr\herdr_loop.py w9:p1` (`herdr/README.md:26`). In session 190 Claude had moved from `w9:p1` to `w9:pW`; the launcher, started in `w9:p1` with that id, watched its own pane, left the sentinel waiting and printed no line. The user, 2026-12-01: "I don't want to have to keep doing that." Since 0.23.0 a loop runs most sessions, and each launcher start by hand is a chance to give the wrong pane; the user put this ahead of sb3 on 2026-12-01.

The launcher's start is also by hand. Every stop except a `continue` deletes `loop.json` (`workflows/tools/loop.py:204-205`, `herdr/README.md:41-46`) and ends the launcher, so the user restarts in four steps: `/sdlc loop on`, the launcher in a pane of its own, `/clear`, `/resume-session`. Session 198 self-wrapped at the design's signature, and session 199 ran by hand. The user, 2026-12-04: "I would expect that calling /resume-session would check whether the loop is running. If it's not simply opening a new tab in this herdr space will automatically open a powershell window, and from there the loop can be launched."

The first start is by hand as well: `/sdlc loop on` writes `loop.json` and starts nothing. In session 204 the launcher had exited at a `self-wrap` stop on 2026-12-03; Claude turned the loop on, opened a tab with `herdr tab create --no-focus` and typed the launcher's command there. The user, 2026-12-07: "if you open a new tab for the python launcher as part of the /sdlc loop on command that should survive /clears".

### Existing behavior touched

- With other than exactly one argument, the launcher prints `usage: herdr_loop.py <pane>` and exits 2. (`herdr/herdr_loop.py:189-191`)
- At start it reads the named pane's folder, finds the loop's files under that folder's git directory, and prints `herdr-loop: watching pane {pane} ({cwd})`, or the no-loop line and exits 2. (`herdr/herdr_loop.py:196-214`)
- It restarts only once the pane reads idle or done, herdr's two ready states. (`herdr/herdr_loop.py:100-117`)
- It types only into the pane its argument names. (`herdr/README.md:73`)
- Nothing checks that the named pane is not the launcher's own. (session 190)
- When Claude has left the watched pane and no sentinel is there, the launcher stops the loop: one `needs-ruling` issue, a toast, `loop.json` removed, exit 1. (`herdr/herdr_loop.py:376-379`, `herdr/README.md:41`)
- The launcher reports the loop's state (position, strikes, stop reason) on the watched pane's sidebar entry: session-loop-sidebar, sb1 and sb2 on this branch. (`herdr/herdr_loop.py:246`)
- `/sdlc loop off`, a `pick` or `self-wrap` wrap and the launcher's stops all delete the same `loop.json`, and leave no mark of which one did. (`workflows/tools/loop.py:131-132`, `:204-205`; `herdr/README.md:45`)
- `/resume-session` reads the project's state and starts no launcher; in a loop, the launcher types it after `/clear`. (`~/.claude/skills/resume-session/SKILL.md`; `herdr/README.md:30-34`)
- session-loop's non-goal: no new window or tab per session. (`docs/features/session-loop.md:67`)
- `/sdlc loop on` writes `loop.json`, prints `session loop on; a launcher may now restart this repo's sessions` and starts no launcher. (`workflows/tools/loop.py:125-127`)

## Success criteria

`[PO seat · authored]`

- SC1: Started with no argument in a pane of a repo whose loop is on, the launcher watches the repo's one Claude pane and names it in its first line, within 10 seconds of its start.
- SC2: Started with no argument where the repo has no Claude pane, or more than one, the launcher names what it found, types nothing and exits 2, within 10 seconds of its start.
- SC3: Given its own pane's id, the launcher refuses it, types nothing and exits 2, within 10 seconds of its start.
- SC4: When Claude leaves the watched pane and, within 5 minutes, runs in one other pane of the same repo, the launcher watches that pane and the loop goes on without a stop.
- SC5: When no launcher runs for the repo and the user, in a herdr pane, runs `/sdlc loop on`, or runs `/resume-session` where a loop has run and `/sdlc loop off` did not turn the loop off, the loop is on and a launcher watches that pane within 10 seconds, from a new tab of that pane's space that does not take focus.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No choice between Claude panes: with two or more in the repo, the launcher never guesses; the user names one.
- No first start: in a repo where no loop has run, `/resume-session` turns nothing on; the first `/sdlc loop on` stays the user's.
- No new automatic offs, and none taken away: a `pick`, a `self-wrap`, two strikes, a hang and a session exited still stop the loop.

## Prerequisites

`[PO seat · authored]`

- herdr sets `HERDR_PANE_ID` in each of its panes (`herdr/README.md:122`): exists.
- `herdr pane list` gives each pane's folder (`cwd`) and, for a pane where Claude runs, `agent: claude` (measured 2026-12-02 on this machine): exists.
- session-loop-sidebar's sb1 and sb2, on this branch (`8e6329e`): exists.
- `herdr tab create [--workspace <workspace_id>] [--cwd PATH] [--label TEXT] [--no-focus]` opens a tab in a space (usage read 2026-12-04 on this machine): exists.

## Acceptance criteria

`[PO seat · authored]`

### Checks

- SC1.1: verify that, started with no argument in a pane of a repo whose loop is on and where Claude runs in one pane, the launcher prints `herdr-loop: watching pane {pane} ({cwd})` naming that pane within 10 seconds, and a `continue` sentinel then restarts the session there once the pane reads idle or done.
- SC1.2: verify that a pane id given by hand is watched as today, and that two or more arguments print `usage: herdr_loop.py [<pane>]` and exit 2.
- SC1.3: verify that with one Claude pane in the repo and Claude panes in other repos, the launcher watches the repo's own.
- SC2.1: verify that with no Claude pane in the repo, the launcher prints `herdr-loop: no Claude pane in {repo}; start Claude there or name its pane`, types nothing and exits 2.
- SC2.2: verify that with two or more Claude panes in the repo, the launcher prints `herdr-loop: {n} Claude panes in {repo}: {panes}; name one`, types nothing and exits 2.
- SC2.3: verify that with no loop on in the repo, the launcher still prints the no-loop line and exits 2, with or without an argument.
- SC3.1: verify that given the pane id in its own `HERDR_PANE_ID`, the launcher prints `herdr-loop: pane {pane} is this launcher's own; name the Claude pane, or give no argument`, types nothing and exits 2.
- SC3.2: verify that with `HERDR_PANE_ID` unset, a pane id given by hand is watched as today.
- SC4.1: verify that when Claude leaves the watched pane with no sentinel and runs in one other pane of the repo within 5 minutes, the launcher prints `herdr-loop: Claude moved from pane {old} to pane {new}; watching {new}`, files no issue, and the next `continue` sentinel restarts the session in the new pane and types nothing into the old one.
- SC4.2: verify that when, 5 minutes after Claude left the watched pane, the repo has no Claude pane or more than one, the launcher stops the loop as today (one `needs-ruling` issue, a toast, `loop.json` removed, exit 1) and the old pane's entry shows `stopped: session exited`.
- SC4.3: verify that within 10 seconds of a follow, the loop's position and strikes show on the new pane's sidebar entry, and the old pane's entry shows none of the loop's state.
- SC5.1: verify that `/resume-session` in a herdr pane of a repo where a loop has run, with no launcher running and the loop off by a `pick`, a `self-wrap` or a launcher stop, writes `loop.json`, opens one tab in that pane's space at the repo's folder without moving the focus, and that within 10 seconds the launcher there prints `herdr-loop: watching pane {pane} ({cwd})` naming that pane and the session shows `herdr-loop: launcher started in tab {tab}, watching pane {pane}`.
- SC5.2: verify that with a launcher running for the repo, `/resume-session` opens no tab and starts no second launcher, and that the `/resume-session` a launcher types after a `continue` restart opens none.
- SC5.3: verify that after `/sdlc loop off`, `/resume-session` leaves `loop.json` absent, opens no tab and shows `herdr-loop: the loop was turned off by /sdlc loop off; no launcher started`, and that outside a herdr pane (`HERDR_PANE_ID` unset) it opens no tab and shows `herdr-loop: not in a herdr pane; no launcher started`.
- SC5.4: verify that `/sdlc loop on` in a herdr pane of the repo with no launcher running, also after `/sdlc loop off` and in a repo where no loop has run, writes `loop.json`, opens one tab in that pane's space at the repo's folder without moving the focus, and that within 10 seconds the launcher there prints `herdr-loop: watching pane {pane} ({cwd})` naming that pane and the session shows `herdr-loop: launcher started in tab {tab}, watching pane {pane}`.
- SC5.5: verify that with a launcher running for the repo, `/sdlc loop on` opens no tab and starts no second launcher, and that outside a herdr pane (`HERDR_PANE_ID` unset) it writes `loop.json`, prints `session loop on; a launcher may now restart this repo's sessions` as today and shows `herdr-loop: not in a herdr pane; no launcher started`.

OPEN: Ready check 3: SC5 holds five checks, more than three.

Regression checks for Existing behavior touched, in its order: SC1.2; SC1.1 and SC2.3; SC1.1; SC4.1; SC3.1; SC4.2; SC4.3; SC5.3; SC5.2; SC5.2; SC5.5.

### Error messages, verbatim

- SC1.2: `usage: herdr_loop.py [<pane>]`
- SC2.1: `herdr-loop: no Claude pane in {repo}; start Claude there or name its pane`
- SC2.2: `herdr-loop: {n} Claude panes in {repo}: {panes}; name one`
- SC3.1: `herdr-loop: pane {pane} is this launcher's own; name the Claude pane, or give no argument`
- SC5.3: `herdr-loop: the loop was turned off by /sdlc loop off; no launcher started`
- SC5.3, SC5.5: `herdr-loop: not in a herdr pane; no launcher started`

`{repo}` is the repo's top folder; `{panes}` lists the pane ids, separated by commas. SC5.1's line `herdr-loop: launcher started in tab {tab}, watching pane {pane}` is a report, not an error; `{tab}` is herdr's tab id.

## Decisions and open questions

`[PO seat · authored]`

1. Decided (the user, 2026-12-01): this goes ahead of Next 37's sb3.
2. Decided: the work branches from `session-189-sb2-sidebar-stops`, whose launcher it changes.
3. Decided (ADR 0043): herdr code lives in the kit's opt-in `herdr/` folder; the kit's core runs no herdr command.
4. Decided (the PO seat, on Claude's recommendation, 2026-12-02): after Claude leaves the watched pane, the launcher waits up to 5 minutes for it in another pane of the repo before it stops the loop; today the stop comes at once.
5. Decided (the PO seat, 2026-12-04): `/resume-session` starts the launcher in a new tab of the space when none runs (the PO seat's design), and turns the loop on unless `/sdlc loop off` turned it off (Claude's recommendation). The automatic offs stay as they are: after each, the user's `/resume-session` is the restart.
6. Decided (the user, 2026-12-07): `/sdlc loop on` starts the launcher as `/resume-session` does (SC5), settled before the build so lf4 carries it.

## Notes

`[PO seat · authored]`

- One launcher start lasts while Claude stays open in its pane, since it types `/clear` there; it must run in another pane.
- Until this ships, before a wrap says the loop goes on, Claude compares its own `HERDR_PANE_ID` with the pane in the running launcher's command line (the user's ruling, session 190).
- From SC1 on (Q8 to Q15), the PO seat took Claude's recommendation on each answer: "Go with all of your recommendations" (2026-12-02).
- Reopened 2026-12-04 (session 200): after Q2, the PO seat took Claude's recommendation on Q1, Q4, Q5 and Q8 to Q15: "Go with tour recommendations".
- For the design run: `/resume-session` is the user's own skill, outside the kit, and ADR 0043 keeps herdr commands out of the kit's core, so the design places the start and the call to it. Today every off deletes the same `loop.json`, so `/sdlc loop off` needs a mark of its own for SC5.3.
- Reopened 2026-12-07 (session 204): the PO seat took the drafted changes for `/sdlc loop on` in one answer ("Yes"); Statement, Non-goals, Prerequisites and Terms stand unchanged, since "No first start" still holds. For the design run: `/sdlc loop on` runs `loop.py` in the kit's core, and ADR 0043 keeps herdr commands out of the core, so the design places the call to the start.

## Appendix

### Gherkin

`[PO seat · derived from r7]`

```gherkin
Scenario: SC1.1 The launcher finds the repo's one Claude pane
  Given a repo whose loop is on, with Claude running in one pane
  When the launcher starts with no argument in another pane of the repo
  Then within 10 seconds it prints "herdr-loop: watching pane {pane} ({cwd})" naming that pane
  And a continue sentinel restarts the session there once the pane reads idle or done

Scenario: SC1.2 A pane id by hand still works
  Given a repo whose loop is on
  When the launcher starts with a Claude pane's id, or with two or more arguments
  Then with the id it watches that pane as today
  And with two or more arguments it prints "usage: herdr_loop.py [<pane>]" and exits 2

Scenario: SC1.3 Other repos' Claude panes are not counted
  Given one Claude pane in the repo and Claude panes in other repos
  When the launcher starts with no argument
  Then it watches the repo's own Claude pane

Scenario: SC2.1 No Claude pane in the repo
  Given a repo whose loop is on, with no Claude pane
  When the launcher starts with no argument
  Then it prints "herdr-loop: no Claude pane in {repo}; start Claude there or name its pane"
  And it types nothing and exits 2

Scenario: SC2.2 Two or more Claude panes in the repo
  Given a repo whose loop is on, with Claude running in two or more panes
  When the launcher starts with no argument
  Then it prints "herdr-loop: {n} Claude panes in {repo}: {panes}; name one"
  And it types nothing and exits 2

Scenario: SC2.3 No loop on
  Given a repo with no loop on
  When the launcher starts, with or without an argument
  Then it prints the no-loop line and exits 2

Scenario: SC3.1 The launcher refuses its own pane
  Given a launcher whose HERDR_PANE_ID names its own pane
  When it starts with that pane id
  Then it prints "herdr-loop: pane {pane} is this launcher's own; name the Claude pane, or give no argument"
  And it types nothing and exits 2

Scenario: SC3.2 Outside a herdr pane, a pane id by hand works
  Given HERDR_PANE_ID is unset
  When the launcher starts with a Claude pane's id
  Then it watches that pane as today

Scenario: SC4.1 The launcher follows Claude to a new pane
  Given a launcher watching a Claude pane of the repo
  When Claude leaves that pane with no sentinel and runs in one other pane of the repo within 5 minutes
  Then the launcher prints "herdr-loop: Claude moved from pane {old} to pane {new}; watching {new}" and files no issue
  And the next continue sentinel restarts the session in the new pane and types nothing into the old one

Scenario: SC4.2 No single Claude pane after 5 minutes
  Given a launcher whose watched pane Claude has left with no sentinel
  When 5 minutes later the repo has no Claude pane or more than one
  Then the launcher files one needs-ruling issue, shows a toast, removes loop.json and exits 1
  And the old pane's entry shows "stopped: session exited"

Scenario: SC4.3 The sidebar state moves with the follow
  Given a launcher that has just followed Claude to a new pane
  When 10 seconds pass
  Then the new pane's sidebar entry shows the loop's position and strikes
  And the old pane's entry shows none of the loop's state

Scenario: SC5.1 /resume-session starts the launcher
  Given a repo where a loop has run, with no launcher running and the loop off by a pick, a self-wrap or a launcher stop
  When the user runs /resume-session in a herdr pane of the repo
  Then loop.json is written and one tab opens in that pane's space at the repo's folder without moving the focus
  And within 10 seconds the launcher there prints "herdr-loop: watching pane {pane} ({cwd})" naming that pane
  And the session shows "herdr-loop: launcher started in tab {tab}, watching pane {pane}"

Scenario: SC5.2 No second launcher
  Given a launcher running for the repo
  When the user runs /resume-session, or the launcher types it after a continue restart
  Then no tab opens and no second launcher starts

Scenario: SC5.3 Loop off, or outside herdr
  Given a repo whose loop /sdlc loop off turned off, or a session with HERDR_PANE_ID unset
  When /resume-session runs
  Then no tab opens and loop.json stays as it was
  And it shows "herdr-loop: the loop was turned off by /sdlc loop off; no launcher started" or "herdr-loop: not in a herdr pane; no launcher started"

Scenario: SC5.4 /sdlc loop on starts the launcher
  Given a repo with no launcher running, also after /sdlc loop off or where no loop has run
  When the user runs /sdlc loop on in a herdr pane of the repo
  Then loop.json is written and one tab opens in that pane's space at the repo's folder without moving the focus
  And within 10 seconds the launcher there prints "herdr-loop: watching pane {pane} ({cwd})" naming that pane
  And the session shows "herdr-loop: launcher started in tab {tab}, watching pane {pane}"

Scenario: SC5.5 /sdlc loop on with a launcher running, or outside herdr
  Given a launcher running for the repo, or a session with HERDR_PANE_ID unset
  When the user runs /sdlc loop on
  Then no tab opens and no second launcher starts
  And outside herdr loop.json is written, "session loop on; a launcher may now restart this repo's sessions" prints as today, and the session shows "herdr-loop: not in a herdr pane; no launcher started"
```

### Terms

`[PO seat · authored]`

- **pane id**: herdr's name for a pane, such as `w9:p1`; each pane's processes see their own as `HERDR_PANE_ID`.
- **Claude pane**: a herdr pane where Claude Code runs; the repo's Claude pane is one whose folder is in the same git repository as the launcher's own folder.
- **follow**: the launcher moving its watch to the pane where Claude opened, after Claude left the watched pane.
- **space**: herdr's workspace, the group of tabs a pane belongs to; `herdr tab create` opens a tab in one.
