| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-20 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-20 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 70 findings (CL006 60, CL008 10); ready checks 1 to 8: 0 OPEN |
| 2026-12-20 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-20 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-20 | intake | r5: Ready: contract `loop-edges` validates ready-green, derived from r3; the PO seat (Johnathan Hyden) signed the request half at r3 (r4) |

# loop-edges - The launcher holds at its five edges

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `loop-edges`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As a kit user who runs a session loop, I want the launcher and its start to hold at the five edges the reviews found, so that no sidebar report holds the launcher past its limit, a sentinel it cannot move hides no loop off and no stop, the start types the launcher's command once and only into its own tab, and a failed `gh` or `git` call ends as a test pins it.

## Description

`[PO seat · authored]`

Five edges of the session loop's launcher (`herdr/herdr_loop.py`), its start (`herdr/herdr_start.py`) and the loop's stop (`loop.py stop`) close as one small contract. Each was found by a review, and none has been seen on a real run. A sidebar report gets a bound that holds on Windows too, where a child of herdr that keeps the output pipe open stretches today's 5-second kill. A sentinel the launcher cannot move no longer blinds it: between tries it still reads loop off, the 60-minute no-change stop and the session-exited stop. The start reuses only the `sdlc-loop` tab its own launcher ran in, never a user's shell in a tab of that label, and it takes an atomic lock before it types, so two starts at once start one launcher. Two failure paths the designs left with no check, a failed `gh` call in the stop and a failed `git rev-parse` in the launcher and its start, keep the lines they print today, now pinned by tests. The launcher-finds-pane contract's sentence on the tab changes to the user's ruled text.

## Background

`[PO seat · authored]`

Session 252 (2026-12-20) triaged the loop's open items, and the user picked this one as Next 49 (`docs/backlog.md`). Its items come from reviews: 29 from sb1's Two-Key advisories (session 188); 30 from session 190's reading of 0.23.0 and sb2's set-aside; 39 from the tab reuse's Dev verifier advisories (session 247, `c38dff8`); 24 and 32 from the G1.3 gaps of session-loop (session 168) and launcher-finds-pane (session 203), which left a failed `gh` call and a failed `git rev-parse` with no check. On issue #321 the user ruled that 24 and 32 are pinned as the code behaves today, and that 39's contract sentence reads "from its space's one `sdlc-loop` tab, reused when free, else a new tab": the start reuses only the tab `launcher.json` names as its own, and it takes an atomic lock before it types. None of the five has been seen on a real run; each is a path no test covers.

### Existing behavior touched

1. A sidebar report (`herdr pane report-metadata`) runs under a 5-second limit: past it the call is killed and reads exit 124, the launcher prints `herdr-loop: sidebar not updated (herdr exit 124)`, and the token is sent again at the next poll. On Windows the kill waits for the output pipe, so a child of herdr that holds the pipe stretches the call past 5 seconds. Source: `herdr/herdr_loop.py:75-90`, `:49-50`, `:374`; backlog Next 29. Regression check: SC1.3.
2. While `os.replace` cannot move a `continue` sentinel, the launcher sleeps one poll (2 seconds) and tries again, and reads no loop off, no session exit and no 60-minute no-change stop until the move succeeds. At start, the set-aside of an old `self-wrap` or `pick` sentinel does the same. Source: `herdr/herdr_loop.py:441-450`, `:490-506`, `POLL` at `:65`; backlog Next 30. Regression check: SC2.3.
3. The start reads a tab as free by its label `sdlc-loop`, its one pane, no agent in it and the pane's folder being the repo's, and types the launcher's command into the first such tab; with none it opens a new tab. Source: `herdr/herdr_start.py:178-207`, `:271-281`. Regression check: SC3.1.
4. The start reads a launcher as alive only from `launcher.json` (its `pid` a running python, or its `pane` running `herdr_loop.py`). The launcher writes `launcher.json` (`pane`, `pid`, `watching`) at its watching line and removes it at every exit. Source: `herdr/herdr_start.py:144-169`, `:257-258`; `herdr/herdr_loop.py:277-285`, `:331-341`. Regression check: SC4.1.
5. The launcher-finds-pane contract says the start runs the launcher "from a new tab of its space". Source: `specs/launcher-finds-pane/contract.yaml:19`. Regression check: SC3.3.
6. `loop.py stop`: a failed `gh label list` reads as the label missing and prints `session-loop: the needs-ruling label is missing; run: gh label create needs-ruling` on stderr; a failed `gh issue create` prints `session-loop: could not file the needs-ruling issue`. Either exits 1, files no issue and writes no `waiting.json`, and the stop rule L3 then stops as an ordinary stop with no timer. Source: `workflows/tools/loop.py:84-86`, `:116-132`, `:233-243`; `skills/sdlc/flows/loop.md` L3. Regression checks: SC5.1, SC5.2.
7. A failed `git rev-parse --absolute-git-dir`: the launcher prints `herdr-loop: no session loop is on in {folder}; run /sdlc loop on there` with no pane named, or `herdr-loop: no session loop is on in pane {pane}; run /sdlc loop on there` with one, and exits 2; the start prints nothing and exits 0. A failed `--show-toplevel` names the working folder in place of the repo, and a failed `git -C {cwd} rev-parse` in the pane search reads that pane as another repo's. Source: `herdr/herdr_loop.py:226-233`, `:246-248`, `:300-319`; `herdr/herdr_start.py:231-238`, `:268-270`. Regression check: SC5.3.

## Success criteria

`[PO seat · authored]`

- SC1: A sidebar report returns within 6 seconds of its start, on Windows too, even while a process it started keeps its output open.
- SC2: While the launcher cannot move a sentinel, it still reads loop off, the 60-minute no-change stop and the session-exited stop at each poll.
- SC3: The start types the launcher's command only into the repo's own tab when it is free, else into a tab it opens, and never into another tab labelled `sdlc-loop`.
- SC4: Two starts at the same moment in one repo start one launcher, and no start types into a pane where a launcher is starting.
- SC5: A failed `gh` call in the loop's stop and a failed `git rev-parse` in the launcher or its start end as the code ends them today, each pinned by a test.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No new line for a failed `gh` or `git` call: SC5 pins the lines the code prints today, as the user ruled on issue #321, even where a signed-out `gh` reads as a missing label.
- No retry of a failed `gh` or `git` call.
- No change to a stop, a wrap or a restart on the paths where nothing fails.
- No cleanup of `sdlc-loop` tabs: the start never closes or relabels a tab, its own or the user's.

## Prerequisites

`[PO seat · authored]`

- The launcher and its start (`herdr/herdr_loop.py`, `herdr/herdr_start.py`; launcher-finds-pane, kit 0.25.0; the tab reuse, `c38dff8`, session 247): exists.
- The loop's stop and its rule L3 (`workflows/tools/loop.py stop`, `skills/sdlc/flows/loop.md`, kit 0.23.0): exists.
- The user's rulings on issue #321 (session 252): exists.
- A Windows machine with herdr, for SC1.1's receipt (the kit machine): exists.

## Acceptance criteria

`[PO seat · authored]`

### Checks

SC1: A sidebar report returns within 6 seconds of its start.
- SC1.1: verify that on Windows a sidebar report whose child process keeps the output pipe open for 30 seconds returns exit 124 within 6 seconds of its start.
- SC1.2: verify that after a report that ran past its limit, the launcher prints `herdr-loop: sidebar not updated (herdr exit 124)` once and sends that token again at the next poll.
- SC1.3: verify that a sidebar report that ends inside 5 seconds returns its own exit code and output, as today.

SC2: A stuck sentinel blinds the launcher to nothing.
- SC2.1: verify that with a `continue` sentinel the launcher cannot move, or an old `self-wrap` or `pick` one it cannot set aside at start, removing `loop.json` makes the launcher print `herdr-loop: the session loop is off` and exit 0 within 2 polls (4 seconds).
- SC2.2: verify that while a `continue` sentinel cannot be moved, a session that shows no change for 60 minutes ends in the no-change stop, and Claude gone from the pane for 5 minutes with no other Claude pane ends in the session-exited stop, each with the line it prints with no sentinel.
- SC2.3: verify that a `continue` sentinel that moves on the first try lands in `sentinel.seen.json` and the session restarts as today.

SC3: The start types only into its own tab or a new one.
- SC3.1: verify that a free tab labelled `sdlc-loop` at the repo's folder that is not the repo's own tab gets no keystroke, and the start opens a new tab and prints `herdr-loop: launcher started in tab {tab}, watching pane {pane}` with the new tab's id.
- SC3.2: verify that the repo's own tab, free after its launcher ended, takes the next start's launcher, and no second `sdlc-loop` tab opens.
- SC3.3: verify that `specs/launcher-finds-pane/contract.yaml` says the start runs the launcher "from its space's one `sdlc-loop` tab, reused when free, else a new tab", and no longer "from a new tab".

SC4: Two starts at once start one launcher.
- SC4.1: verify that two starts run at the same moment in one repo with no launcher alive type the launcher's command once, and the start that does not type prints nothing and exits 0.
- SC4.2: verify that a start that runs after another start typed the launcher's command, and before that launcher wrote `launcher.json`, types nothing and starts no second launcher.
- SC4.3: verify that a start lock left by a start that ended without giving it up blocks no start that comes 60 seconds or more later.

SC5: A failed `gh` or `git` call ends as today, pinned.
- SC5.1: verify that `loop.py stop` with `gh label list` failing prints `session-loop: the needs-ruling label is missing; run: gh label create needs-ruling` on stderr, files no issue, writes no `waiting.json` and exits 1.
- SC5.2: verify that `loop.py stop` with `gh issue create` failing prints `session-loop: could not file the needs-ruling issue` on stderr, writes no `waiting.json` and exits 1.
- SC5.3: verify that with `git rev-parse --absolute-git-dir` failing, the launcher with no pane named prints `herdr-loop: no session loop is on in {folder}; run /sdlc loop on there` and exits 2, and the start prints nothing and exits 0.

### Error messages, verbatim

- SC1.2: `herdr-loop: sidebar not updated (herdr exit 124)`
- SC2.1: `herdr-loop: the session loop is off`
- SC2.2: `session-loop stopped: the session in pane {pane} showed no change for 60 minutes; last position {position}`
- SC2.2: `session-loop stopped: the session in pane {pane} exited without a wrap; last position {position}`
- SC3.1: `herdr-loop: launcher started in tab {tab}, watching pane {pane}`
- SC5.1: `session-loop: the needs-ruling label is missing; run: gh label create needs-ruling`
- SC5.2: `session-loop: could not file the needs-ruling issue`
- SC5.3: `herdr-loop: no session loop is on in {folder}; run /sdlc loop on there`

## Decisions and open questions

`[PO seat · authored]`

- Origin: a feature, not a bug fix (Claude's recommendation on issue #322, taken by the PO seat's delegation): no incident exists, and the five items share no one regression scenario.
- Ruled on issue #321 (session 252): Next actions 24 and 32 are pinned as the code behaves today; 39's contract sentence reads "from its space's one `sdlc-loop` tab, reused when free, else a new tab"; the start reuses only the tab `launcher.json` names as its own, and it takes an atomic lock before it types.
- Open, for the design: the launcher removes `launcher.json` at every exit (`herdr/herdr_loop.py:277-285`), so the record of the repo's own tab must outlive the launcher. The design names where it stands.
- Drafted numbers, the PO seat's to change: 6 seconds for a report (the 5-second limit plus 1 second to end the child and close the pipe); 2 polls (4 seconds) for loop off past a stuck sentinel; 60 seconds before a start lock left behind stops counting.
- A stuck `continue` sentinel counts as no sentinel for the 60-minute no-change stop, so the term `hung` is amended (Terms).

## Notes

`[PO seat · authored]`

- O2 to Q15 were drafted by Claude on the PO seat's "Go with all of your recommendations" (session 253, 2026-12-20); every drafted part is shown at the signature.

## Appendix

### Gherkin

`[PO seat · derived from r3]`

```gherkin
Scenario: SC1.1 A report past its limit ends on Windows
  Given Windows, and a sidebar report whose child process keeps the output pipe open for 30 seconds
  When the launcher sends the report
  Then the call returns exit 124 within 6 seconds of its start

Scenario: SC1.2 A report past its limit is sent again
  Given a sidebar report that ran past its limit
  When the next poll comes
  Then the launcher has printed `herdr-loop: sidebar not updated (herdr exit 124)` once, and it sends that token again

Scenario: SC1.3 A quick report is unchanged
  Given a sidebar report that ends inside 5 seconds
  When the launcher sends it
  Then the call returns the report's own exit code and output, as today

Scenario: SC2.1 Loop off past a stuck sentinel
  Given a `continue` sentinel the launcher cannot move, or an old `self-wrap` or `pick` one it cannot set aside at start
  When `loop.json` is removed
  Then within 2 polls (4 seconds) the launcher prints `herdr-loop: the session loop is off` and exits 0

Scenario: SC2.2 The stops past a stuck sentinel
  Given a `continue` sentinel the launcher cannot move
  When the session shows no change for 60 minutes, or Claude is gone from the pane for 5 minutes with no other Claude pane
  Then the launcher ends in the no-change stop or the session-exited stop, each with the line it prints with no sentinel

Scenario: SC2.3 A sentinel that moves restarts as today
  Given a `continue` sentinel the launcher can move
  When the launcher reads it
  Then the sentinel lands in `sentinel.seen.json` and the session restarts as today

Scenario: SC3.1 Another sdlc-loop tab gets no keystroke
  Given a free tab labelled `sdlc-loop` at the repo's folder that is not the repo's own tab, and no launcher alive
  When a start runs
  Then that tab gets no keystroke, and the start opens a new tab and prints `herdr-loop: launcher started in tab {tab}, watching pane {pane}` with the new tab's id

Scenario: SC3.2 The own tab is reused
  Given the repo's own tab, free after its launcher ended
  When the next start runs
  Then the launcher starts in that tab, and no second `sdlc-loop` tab opens

Scenario: SC3.3 The contract names the reused tab
  Given `specs/launcher-finds-pane/contract.yaml`
  When it is read
  Then it says the start runs the launcher "from its space's one `sdlc-loop` tab, reused when free, else a new tab", and no longer "from a new tab"

Scenario: SC4.1 Two starts at once type once
  Given a repo with no launcher alive
  When two starts run at the same moment
  Then the launcher's command is typed once, and the start that does not type prints nothing and exits 0

Scenario: SC4.2 No start types into a starting launcher
  Given a start that typed the launcher's command, and no `launcher.json` written yet
  When a second start runs
  Then it types nothing and starts no second launcher

Scenario: SC4.3 A lock left behind blocks no later start
  Given a start lock left by a start that ended without giving it up
  When a start runs 60 seconds or more later
  Then the lock does not block it, and it starts a launcher

Scenario: SC5.1 A failed gh label list
  Given `gh label list` fails
  When `loop.py stop` runs
  Then it prints `session-loop: the needs-ruling label is missing; run: gh label create needs-ruling` on stderr, files no issue, writes no `waiting.json` and exits 1

Scenario: SC5.2 A failed gh issue create
  Given `gh issue create` fails
  When `loop.py stop` runs
  Then it prints `session-loop: could not file the needs-ruling issue` on stderr, writes no `waiting.json` and exits 1

Scenario: SC5.3 A failed git rev-parse
  Given `git rev-parse --absolute-git-dir` fails
  When the launcher runs with no pane named, and the start runs
  Then the launcher prints `herdr-loop: no session loop is on in {folder}; run /sdlc loop on there` and exits 2, and the start prints nothing and exits 0
```

### Terms

`[PO seat · authored]`

- launcher start: One run of `herdr_start.py`, which starts a launcher for the session's pane when none is alive.
- own tab: The `sdlc-loop` tab a launcher of the repo ran in, as the kit records it; the only tab a start reuses.
- start lock: A claim on a repo that at most one start holds at a time, taken before the start types the launcher's command.
- stuck sentinel: A sentinel the launcher fails to move to `sentinel.seen.json`.
- sidebar report: One `herdr pane report-metadata` call by which the launcher sets or clears its tokens in herdr's sidebar.
- hung (amends `hung`): A session whose pane shows no change for 60 minutes with no sentinel, or with a stuck sentinel; the launcher treats it as crashed.
