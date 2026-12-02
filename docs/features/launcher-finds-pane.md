| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-02 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |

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

(not yet asked)

## Non-goals

`[PO seat · authored]`

(not yet asked)

## Prerequisites

`[PO seat · authored]`

- herdr sets `HERDR_PANE_ID` in each of its panes (`herdr/README.md:99`): exists.

## Acceptance criteria

`[PO seat · authored]`

### Checks

(not yet asked)

### Error messages, verbatim

(not yet asked)

## Decisions and open questions

`[PO seat · authored]`

1. Decided (the user, 2026-12-01): this goes ahead of Next 37's sb3.
2. Decided: the work branches from `session-189-sb2-sidebar-stops`, whose launcher it changes.
3. Decided (ADR 0043): herdr code lives in the kit's opt-in `herdr/` folder; the kit's core runs no herdr command.

## Notes

`[PO seat · authored]`

- One launcher start lasts while Claude stays open in its pane, since it types `/clear` there; it must run in another pane.
- Until this ships, before a wrap says the loop goes on, Claude compares its own `HERDR_PANE_ID` with the pane in the running launcher's command line (the user's ruling, session 190).

## Appendix

### Gherkin

`[PO seat · derived]`

(none: the Gherkin step writes one scenario per check)

### Terms

`[PO seat · authored]`

- **pane id**: herdr's name for a pane, such as `w9:p1`; each pane's processes see their own as `HERDR_PANE_ID`.
