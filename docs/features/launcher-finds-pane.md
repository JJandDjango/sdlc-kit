| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-02 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-02 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 48 findings (CL006 42, CL008 6); ready checks 1 to 8: 0 OPEN |
| 2026-12-02 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-02 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |

# launcher-finds-pane - The launcher finds the Claude pane it watches

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `launcher-finds-pane`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As the developer running session loops, I want the launcher to find the Claude pane it watches, so that the loop goes on after each wrap without my typing a pane id.

## Description

`[PO seat · authored]`

Started with no argument, the launcher watches the one pane where Claude runs in the repo it was started in, found through herdr; with none or more than one, it names what it found and exits. A pane id given by hand still works, but the launcher refuses its own pane. When Claude leaves the watched pane and opens in another pane of the same repo, the launcher follows it there instead of stopping the loop.

## Background

`[PO seat · authored]`

Today the user starts the launcher with the Claude pane's id typed by hand: `python {kit}\herdr\herdr_loop.py w9:p1` (`herdr/README.md:26`). In session 190 Claude had moved from `w9:p1` to `w9:pW`; the launcher, started in `w9:p1` with that id, watched its own pane, left the sentinel waiting and printed no line. The user, 2026-12-01: "I don't want to have to keep doing that." Since 0.23.0 a loop runs most sessions, and each launcher start by hand is a chance to give the wrong pane; the user put this ahead of sb3 on 2026-12-01.

### Existing behavior touched

- With other than exactly one argument, the launcher prints `usage: herdr_loop.py <pane>` and exits 2. (`herdr/herdr_loop.py:184`)
- At start it reads the named pane's folder, finds the loop's files under that folder's git directory, and prints `herdr-loop: watching pane {pane} ({cwd})`, or the no-loop line and exits 2. (`herdr/herdr_loop.py:191-208`)
- It restarts only once the pane reads idle or done, herdr's two ready states. (`herdr/herdr_loop.py:95-112`)
- It types only into the pane its argument names. (`herdr/README.md:50`)
- Nothing checks that the named pane is not the launcher's own. (session 190)
- When Claude has left the watched pane and no sentinel is there, the launcher stops the loop: one `needs-ruling` issue, a toast, `loop.json` removed, exit 1. (`herdr/herdr_loop.py:348-351`, `herdr/README.md:41`)
- The launcher reports the loop's state (position, strikes, stop reason) on the watched pane's sidebar entry: session-loop-sidebar, sb1 and sb2 on this branch. (`herdr/herdr_loop.py:246`)

## Success criteria

`[PO seat · authored]`

- SC1: Started with no argument in a pane of a repo whose loop is on, the launcher watches the repo's one Claude pane and names it in its first line, within 10 seconds of its start.
- SC2: Started with no argument where the repo has no Claude pane, or more than one, the launcher names what it found, types nothing and exits 2, within 10 seconds of its start.
- SC3: Given its own pane's id, the launcher refuses it, types nothing and exits 2, within 10 seconds of its start.
- SC4: When Claude leaves the watched pane and, within 5 minutes, runs in one other pane of the same repo, the launcher watches that pane and the loop goes on without a stop.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No automatic start: the user still starts the launcher once, in a pane of its own; `/sdlc loop on` starts nothing.
- No choice between Claude panes: with two or more in the repo, the launcher never guesses; the user names one.

## Prerequisites

`[PO seat · authored]`

- herdr sets `HERDR_PANE_ID` in each of its panes (`herdr/README.md:99`): exists.
- `herdr pane list` gives each pane's folder (`cwd`) and, for a pane where Claude runs, `agent: claude` (measured 2026-12-02 on this machine): exists.
- session-loop-sidebar's sb1 and sb2, on this branch (`8e6329e`): exists.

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

Regression checks for Existing behavior touched, in its order: SC1.2; SC1.1 and SC2.3; SC1.1; SC4.1; SC3.1; SC4.2; SC4.3.

### Error messages, verbatim

- SC1.2: `usage: herdr_loop.py [<pane>]`
- SC2.1: `herdr-loop: no Claude pane in {repo}; start Claude there or name its pane`
- SC2.2: `herdr-loop: {n} Claude panes in {repo}: {panes}; name one`
- SC3.1: `herdr-loop: pane {pane} is this launcher's own; name the Claude pane, or give no argument`

`{repo}` is the repo's top folder; `{panes}` lists the pane ids, separated by commas.

## Decisions and open questions

`[PO seat · authored]`

1. Decided (the user, 2026-12-01): this goes ahead of Next 37's sb3.
2. Decided: the work branches from `session-189-sb2-sidebar-stops`, whose launcher it changes.
3. Decided (ADR 0043): herdr code lives in the kit's opt-in `herdr/` folder; the kit's core runs no herdr command.
4. Decided (the PO seat, on Claude's recommendation, 2026-12-02): after Claude leaves the watched pane, the launcher waits up to 5 minutes for it in another pane of the repo before it stops the loop; today the stop comes at once.

## Notes

`[PO seat · authored]`

- One launcher start lasts while Claude stays open in its pane, since it types `/clear` there; it must run in another pane.
- Until this ships, before a wrap says the loop goes on, Claude compares its own `HERDR_PANE_ID` with the pane in the running launcher's command line (the user's ruling, session 190).
- From SC1 on (Q8 to Q15), the PO seat took Claude's recommendation on each answer: "Go with all of your recommendations" (2026-12-02).

## Appendix

### Gherkin

`[PO seat · derived from r3]`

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
```

### Terms

`[PO seat · authored]`

- **pane id**: herdr's name for a pane, such as `w9:p1`; each pane's processes see their own as `HERDR_PANE_ID`.
- **Claude pane**: a herdr pane where Claude Code runs; the repo's Claude pane is one whose folder is in the same git repository as the launcher's own folder.
- **follow**: the launcher moving its watch to the pane where Claude opened, after Claude left the watched pane.
