| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-18 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-18 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 42 findings (CL006 35, CL008 7); ready checks 1 to 8: 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r3: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-18 | intake | r5: Ready: contract `resume-session` validates ready-green, derived from r3; the PO seat (Johnathan Hyden) signed the request half at r3 (r4) |

# resume-session - The kit ships /resume-session, which turns the loop on

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `resume-session`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As a kit user who runs a session loop, I want the kit to ship the `/resume-session` its launcher types, and that skill to turn the loop on when it is off, so that in every kit repo the loop is on after each resume and a restarted session goes on with Next, with no skill of my own to write or patch.

## Description

`[PO seat · authored]`

The kit's plugin ships a `resume-session` skill, and the launcher's restart reaches it. It does what the user-global `/resume-session` does today: it finds the project's state (`/cairn status` on a Cairn 2.0 spine, else `STATE.md`, else `handoff_report.md`, else a one-line cold start), checks git against it, adopts a persona the project's CLAUDE.md declares, and reports a ready state. In a herdr pane in a kit repo it then turns the session loop on when it is off (`loop.py on`, which also starts the launcher), or starts the launcher when the loop is on and none is alive (`herdr_start.py`). The argument `no-loop` keeps the loop off. With the loop on, the report asks nothing and the same turn starts the first Next; with Next `(none)`, the session runs the loop's wrap instead. Outside a herdr pane or a kit repo it only resumes. The kit's pages then name this skill, and no step asks a user to write or patch one.

## Background

`[PO seat · authored]`

The launcher restarts a session by typing `/clear` and `/resume-session` (`herdr/herdr_loop.py:140-144`), but the kit ships no such skill: each user writes their own, and the herdr README asks them to add the launcher's start step to it by hand (`herdr/README.md:96-101`). The loop's go-on rule lives only in the user-global copy (backlog advisory 26), so a kit user without it gets a loop that restarts a session and then waits. In session 237 (2026-12-18) the user asked that `/resume-session` turn the loop on when it is off, and that the skill "should become part of" Cairn or the kit "for other people to be able to use". Session 237 gave the user-global copy that step (3a); session 238's resume was its first live use.

### Existing behavior touched

- The launcher's restart types `/clear`, then `/resume-session`, each followed by Enter. (`herdr/herdr_loop.py:140-144`)
- The herdr README's Start feature asks each user to add the launcher's start step to their own `/resume-session`, which the kit never writes. (`herdr/README.md:96-101`)
- The loop's SessionStart line names the stop rule and the wrap, not going on with Next; that rule lives only in the user-global `/resume-session`. (`skills/sdlc/flows/loop.md:14`; backlog advisory 26)
- `loop.py on` removes `off.json`, writes `loop.json` and runs `loop: start:`; `/sdlc loop off` writes `off.json`, and the launcher's start skips while it stands. (`skills/sdlc/flows/loop.md` L1 and L2; `herdr/README.md:109-112`)
- After `/sdlc loop off`, `/resume-session` starts no launcher and shows `herdr-loop: the loop was turned off by /sdlc loop off; no launcher started`; outside a herdr pane it shows `herdr-loop: not in a herdr pane; no launcher started`. (`docs/usage/session-loop.md:47-55`)

## Success criteria

`[PO seat · authored]`

- SC1: In a kit repo with no `/resume-session` of the user's own, a session the launcher restarts runs the kit's skill, reports its ready state and starts the first Next in the same turn.
- SC2: In a herdr pane in a kit repo with the loop off, `/resume-session` turns the loop on and starts its launcher, unless the argument `no-loop` keeps it off.
- SC3: With the loop on, `/resume-session` starts a launcher only when none is alive.
- SC4: Outside a herdr pane or a kit repo, `/resume-session` resumes the project as today and touches no loop file.
- SC5: Installing the kit's plugin is the only step a user takes to get the skill, and no kit page asks a user to write or patch a `/resume-session` of their own.

## Non-goals

`[PO seat · authored]`

- No new authorizations are added.
- No loop step in Cairn: Cairn's skills gain no dependency on the kit.
- No end-of-session skills in the kit: `/handoff-session`, `/commit-session` and `/end-session` stay the user's own, and the loop's wrap (L5) stays the kit's wrap.
- No loop turned on outside a herdr pane, where no launcher can restart the session.

## Prerequisites

`[PO seat · authored]`

- the session loop's on, off and wrap (`loop.py`, `flows/loop.md` L1, L2 and L5, kit 0.23.0): exists.
- the launcher's start (`herdr/herdr_start.py`, launcher-finds-pane lf4, kit 0.25.0): exists.
- the kit's plugin, whose skills a user gets by installing it (`.claude-plugin/marketplace.json`): exists.

## Acceptance criteria

`[PO seat · authored]`

### Checks

- SC1.1: verify that in a kit repo with no user-global or project `resume-session` skill, the launcher's restart runs the kit's skill, which prints a ready-state report holding Last done, Next and Waiting on you.
- SC1.2: verify that with the loop on and Next not `(none)`, the ready-state report holds no question and the same turn starts the first Next.
- SC1.3: verify that with the loop on and Next `(none)`, the session starts no work and runs the loop's wrap, which files the pick issue.
- SC2.1: verify that with `HERDR_PANE_ID` set, `.sdlc/config.yaml` at the repo root and no `loop.json`, `/resume-session` runs `loop.py on`, shows `session loop on; a launcher may now restart this repo's sessions` and the launcher's start line, and `loop.json` exists after.
- SC2.2: verify that after `/sdlc loop off`, a `/resume-session` turns the loop on again, `off.json` is gone and a launcher starts.
- SC2.3: verify that `/resume-session no-loop` with the loop off shows `The session loop stays off (no-loop).`, writes no `loop.json`, leaves `off.json` as it was and starts no launcher.
- SC3.1: verify that with `loop.json` present and no launcher alive, `/resume-session` runs `herdr_start.py` and shows `herdr-loop: launcher started in tab {tab}, watching pane {pane}`.
- SC3.2: verify that with `loop.json` present and a launcher alive, `/resume-session` starts no second launcher and shows no launcher line.
- SC4.1: verify that with `HERDR_PANE_ID` unset, `/resume-session` in a kit repo runs neither `loop.py` nor `herdr_start.py`, shows no loop line and writes no file under `{git folder}/sdlc-loop/`.
- SC4.2: verify that in a repo with no `.sdlc/config.yaml`, `/resume-session` reports the ready state from the spine it finds (`/cairn status`, `STATE.md`, `handoff_report.md`, or the one-line cold start) and writes no loop file.
- SC4.3: verify that on a Cairn 2.0 spine with no Cairn skill installed, `/resume-session` shows `No /cairn skill here: the ready state reads git alone.` and reports the last three commits and the working tree.
- SC5.1: verify that the herdr README and the usage pages name the kit's `/resume-session` and hold no step asking a user to add to their own `/resume-session`.
- SC5.2: verify that on a machine with no `resume-session` skill of its own, installing the kit's plugin makes `/resume-session` available with no file copied by hand.

Regression checks for Existing behavior touched, in its order: SC1.1; SC5.1; SC1.2; SC2.2; SC2.2 and SC4.1.

### Error messages, verbatim

- SC2.1: `session loop on; a launcher may now restart this repo's sessions`
- SC2.3: `The session loop stays off (no-loop).`
- SC3.1: `herdr-loop: launcher started in tab {tab}, watching pane {pane}`
- SC4.3: `No /cairn skill here: the ready state reads git alone.`

SC2.3's and SC4.3's lines are new; the other two stand today (`workflows/tools/loop.py`, `herdr/herdr_start.py:205`).

## Decisions and open questions

`[PO seat · authored]`

1. Decided (the user, session 237, 2026-12-18): `/resume-session` turns the session loop on when it is off.
2. Decided (Claude, session 237, on the user's "Cairn or the kit"): the kit is the home, not Cairn. The kit's launcher types `/resume-session` and its pages ask each user to patch their own copy, so a kit user without the skill gets a loop that fails at its first restart (advisory 26). Cairn serves projects with no kit; a loop step there would make it depend on the kit.
3. Decided (the PO seat, at O5, on Claude's recommendation): the kit's skill does the whole resume, in any project, so a kit user needs no skill of their own; its loop steps run only in a herdr pane in a kit repo.
4. Decided (the PO seat, at Q2, on Claude's recommendation): the argument `no-loop` keeps the loop off. It replaces the user-global copy's "arguments that say to keep the loop off", which no test can decide.
5. Decided (the PO seat, at Q8, on Claude's recommendation): with no Cairn skill installed, the ready state reads git alone and says so in one line, so a kit user without Cairn still resumes.
6. For the design: whether the launcher's bare `/resume-session` reaches the plugin's skill, named `sdlc:resume-session`, beside a user-global copy of the same name. The design measures it and names what the launcher types; SC1.1 holds either way.

## Notes

`[PO seat · authored]`

- Material (confirmed at the opening): the user's words in session 237 (2026-12-18), quoted in Background; backlog Next 45 and advisory 26; the user-global `/resume-session`, steps 1 to 5 with step 3a; `herdr/herdr_loop.py:140-144`; `herdr/README.md:96-112`; `docs/usage/session-loop.md:33-57`; `skills/sdlc/flows/loop.md` L1, L2, L5 and line 14.
- Advisory 26 asked for a check that a restarted session goes on with Next: SC1.2 is that check. Its other half, the go-on rule in the kit's SessionStart line, stays on the backlog.
- Out of scope, for the design: the user's own skills folder (`~/.claude/skills/`), and Cairn's repo and skills.
- From O2 on (O2 to Q15), the PO seat took Claude's recommendation on each answer: "Go with your recommendations" (2026-12-18, session 238).

## Appendix

### Gherkin

`[PO seat · derived from r3]`

```gherkin
Scenario: SC1.1 The launcher's restart runs the kit's skill
  Given a kit repo with no user-global or project resume-session skill
  When the launcher's restart types /resume-session
  Then the kit's skill prints a ready-state report holding Last done, Next and Waiting on you

Scenario: SC1.2 A loop session goes on with Next
  Given the loop is on and Next is not (none)
  When /resume-session reports the ready state
  Then the report holds no question
  And the same turn starts the first Next

Scenario: SC1.3 An empty Next wraps
  Given the loop is on and Next is (none)
  When /resume-session reports the ready state
  Then the session starts no work
  And it runs the loop's wrap, which files the pick issue

Scenario: SC2.1 A loop that is off turns on
  Given HERDR_PANE_ID is set, .sdlc/config.yaml stands at the repo root and no loop.json exists
  When the user runs /resume-session
  Then it runs loop.py on and shows "session loop on; a launcher may now restart this repo's sessions" and the launcher's start line
  And loop.json exists

Scenario: SC2.2 A loop turned off turns on again
  Given the user ran /sdlc loop off
  When the user runs /resume-session
  Then the loop is on
  And off.json is gone and a launcher starts

Scenario: SC2.3 no-loop keeps the loop off
  Given the loop is off
  When the user runs /resume-session no-loop
  Then it shows "The session loop stays off (no-loop)."
  And it writes no loop.json, leaves off.json as it was and starts no launcher

Scenario: SC3.1 A loop with no launcher gets one
  Given loop.json exists and no launcher is alive
  When the user runs /resume-session
  Then it runs herdr_start.py and shows "herdr-loop: launcher started in tab {tab}, watching pane {pane}"

Scenario: SC3.2 A live launcher gets no second one
  Given loop.json exists and a launcher is alive
  When the user runs /resume-session
  Then no second launcher starts
  And no launcher line shows

Scenario: SC4.1 Outside a herdr pane nothing loops
  Given a kit repo and HERDR_PANE_ID unset
  When the user runs /resume-session
  Then neither loop.py nor herdr_start.py runs and no loop line shows
  And no file is written under the git folder's sdlc-loop/

Scenario: SC4.2 A repo without the kit only resumes
  Given a repo with no .sdlc/config.yaml
  When the user runs /resume-session
  Then it reports the ready state from the spine it finds: /cairn status, STATE.md, handoff_report.md or the one-line cold start
  And it writes no loop file

Scenario: SC4.3 No Cairn skill reads git alone
  Given a Cairn 2.0 spine and no Cairn skill installed
  When the user runs /resume-session
  Then it shows "No /cairn skill here: the ready state reads git alone."
  And it reports the last three commits and the working tree

Scenario: SC5.1 The pages name the kit's skill
  Given the kit's herdr README and usage pages
  When a reader looks for the launcher's start step
  Then the pages name the kit's /resume-session
  And no page asks a user to add a step to their own /resume-session

Scenario: SC5.2 The plugin install is the only step
  Given a machine with no resume-session skill of its own
  When the user installs the kit's plugin
  Then /resume-session is available with no file copied by hand
```

### Terms

`[PO seat · authored]`

- **kit repo**: a repo with `.sdlc/config.yaml` at its root, which `/sdlc` laid down.
- **ready state**: the report `/resume-session` prints at a session's start: what was last done, what is next and what waits on the user.
