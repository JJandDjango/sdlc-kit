| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-18 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-18 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-18 | Johnathan Hyden | r5: Units cut to three, each of at most three sketch entries, as the contract's schema holds: `ks1-resume-mode` joins SC2.1+SC2.2; `ks2-kit-skill` keeps SC4.1, SC4.2+SC4.3 and SC5.2; the new `ks3-restart-goes-on` takes SC1.1, SC1.2+SC1.3 and SC5.1, with the release. Scope, Order, Risks and cost, and Decisions 9 follow |
| 2026-12-18 | Johnathan Hyden | r6: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r7: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-18 | Johnathan Hyden | r8: Signed: solution half. The engineer seat signs r7 |
| 2026-12-18 | intake | r9: Ready: contract `resume-session` validates ready-green, derived from r7, against requirements r3; the engineer seat (Johnathan Hyden) signed the solution half at r7 (r8) |

# resume-session - The kit ships /resume-session, which turns the loop on

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/resume-session.md` · contract: `resume-session`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `skills/resume-session/SKILL.md` (new): the kit's `/resume-session`, which the plugin names `sdlc:resume-session`. It does the whole resume of the user-global copy: the state from `/cairn status` on a Cairn 2.0 spine, else `STATE.md`, else `handoff_report.md`, else a one-line cold start; git checked against it; a persona the project's CLAUDE.md declares; the ready state. With no Cairn skill it reads git alone. In a herdr pane in a kit repo it runs one loop step, `herdr_start.py --resume`, with `--no-loop` for the argument `no-loop`. With the loop on, the report asks nothing and the same turn starts the first Next, or runs the loop's wrap (L5) when Next is `(none)`.
- `herdr/herdr_start.py`: the options `--resume` and `--no-loop`, and the module docstring.
- `herdr/herdr_loop.py`: `restart` types `/sdlc:resume-session`; the module docstring (line 14) and `restart`'s docstring say so.
- `tests/test_herdr_start.py`: the checks of `ks1-resume-mode`.
- `tests/test_resume_session_skill.py` (new): the skill's text, for `ks2-kit-skill`; the go-on rule, the launcher's typed command and the pages, for `ks3-restart-goes-on`.
- `tests/test_herdr_loop.py`, `tests/test_herdr_loop_follow.py`, `tests/test_herdr_loop_pane.py`, `tests/test_herdr_loop_sidebar.py`, `tests/test_herdr_loop_stops.py`: the typed `/resume-session` amended to `/sdlc:resume-session` (`ks3-restart-goes-on`'s retirements).
- `herdr/README.md`: the Start feature (item 6) names the kit's `/sdlc:resume-session`, and the step a user adds to their own skill goes.
- `docs/usage/session-loop.md`: "The launcher starts itself" names the kit's skill, and the lines drawn there.
- `docs/components.md`: the session-loop row names `skills/resume-session/SKILL.md` and the typed `/sdlc:resume-session`.
- `decisions/0044-the-kits-resume-session-starts-the-herdr-launcher.md` (new): ADR 0043's core line gives way for the skill's one loop step.
- `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.26.0, from `ks3-restart-goes-on`.

### Out of scope

- The user's own skills folder (`~/.claude/skills/`): the kit never writes, moves or deletes the user-global `/resume-session`; its retirement is the user's (requirements, Notes).
- Cairn's repo and skills: unchanged; the kit's skill calls `/cairn status` when it is there (non-goal 2).
- `/handoff-session`, `/commit-session` and `/end-session`: the user's own; the loop's wrap stays L5 (non-goal 3).
- `hooks/`: unchanged. The go-on rule in the SessionStart line, advisory 26's other half, stays on the backlog.
- `workflows/tools/loop.py` and `skills/sdlc/flows/loop.md`: unchanged; the build uses `loop.py on --no-start` and L5 as they stand.
- `herdr_start.py` with no option: every check and line as today, for `loop: start:` and `/sdlc loop on`.
- `herdr/herdr_seat.py` and `.sdlc/config.yaml`: unchanged; no new config key.

### Interfaces

The skill, as the session shows it. `{plugin}` is the kit's folder, two folders above the folder holding the skill's `SKILL.md`.

```
> /sdlc:resume-session          (a herdr pane in a kit repo, the loop off)
session loop on; a launcher may now restart this repo's sessions
herdr-loop: launcher started in tab w9:t4, watching pane w9:pW
Operating as **Orchestrator**.          (only when the project's CLAUDE.md declares one)
**Resume** (...)
Last done ... Next ... Waiting on you ...
(no question: the same turn starts the first Next; with Next (none), the L5 wrap)

> /sdlc:resume-session          (after /sdlc loop off)
session loop on; a launcher may now restart this repo's sessions
herdr-loop: launcher started in tab w9:t4, watching pane w9:pW

> /sdlc:resume-session no-loop  (the loop off)
The session loop stays off (no-loop).
**Resume** (...) ... Ready.

> /sdlc:resume-session          (the loop on, a launcher alive)
**Resume** (...)                (no loop line)

> /sdlc:resume-session          (HERDR_PANE_ID unset, or no .sdlc/config.yaml)
**Resume** (...) ... Ready.     (no loop line; no loop file written)

> /sdlc:resume-session          (a Cairn 2.0 spine, no Cairn skill)
No /cairn skill here: the ready state reads git alone.
(the last three commits and the working tree)
```

A bare `/resume-session` reaches the kit's skill when the user has no `resume-session` skill of their own; a user-global copy wins the bare name (Notes, measured). The launcher types `/sdlc:resume-session`, which always reaches the kit's skill.

The loop step, run from the repo root:

```
python {plugin}/herdr/herdr_start.py --resume [--no-loop]
```

| Case | Lines it prints, in order | Writes |
| :-- | :-- | :-- |
| `HERDR_PANE_ID` unset, or no `.sdlc/config.yaml` at the repo root | none | nothing |
| `--no-loop`, no `loop.json` | `The session loop stays off (no-loop).` | nothing |
| no `loop.json` (no loop folder, or `off.json` from `/sdlc loop off`) | `loop.py on`'s line, then the start's line | `loop.py on --no-start` writes `loop.json` and removes `off.json` |
| `loop.json`, no launcher alive (with or without `--no-loop`) | `herdr-loop: launcher started in tab {tab}, watching pane {pane}` | the launcher's tab, as today |
| `loop.json`, a launcher alive | none | nothing |
| a failed `loop.py on` or herdr call | `herdr-loop: cannot start the launcher (herdr exit {N})` | as today |

It exits 0 on every path. With no option, `herdr_start.py` acts as today. There is no endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| The loop is on | `loop.json` in `{git folder}/sdlc-loop/`, the git folder from `git rev-parse --absolute-git-dir`, read after the loop step | The file wins over the SessionStart line, which was read before the loop step could turn the loop on |
| The session runs in a herdr pane | `HERDR_PANE_ID` in the environment | One source |
| The repo is a kit repo | `.sdlc/config.yaml` at `git rev-parse --show-toplevel` | One source |
| A launcher is alive | `launcher.json`'s `pid`, a running python process, or its pane's foreground `argv` (`herdr_start.py`, as today) | Either one reads alive |
| The kit's folder `{plugin}` | Two folders above the folder holding the skill's `SKILL.md` | The skill's own folder wins over the SessionStart line, since it is the copy that runs |
| Last done, Next and Waiting on you | `/cairn status` on a Cairn 2.0 spine; else `STATE.md`; else `handoff_report.md`; with no Cairn skill, `git log -3 --oneline` and `git status --short` | The spine order wins: a 2.0 spine over a leftover `STATE.md` |
| A Cairn skill is there | The session's list of skills holds `cairn`, and its `status` call returns | A listed skill whose call fails reads as no skill |
| The argument `no-loop` | The skill's first argument, the exact word `no-loop` | One source |
| Which copy a slash command reaches | Claude Code's name resolution, measured (Notes) | The namespaced name `/sdlc:resume-session` always reaches the plugin's skill |

### Constraints

1. ADR 0043 gives way for one step only: the kit's skill reads `HERDR_PANE_ID` and runs `herdr/herdr_start.py`; it imports nothing from `herdr/` and runs no herdr command itself. No other core file names herdr. ADR 0044 records it.
2. Only `loop.py` writes `loop.json` and `off.json`: `--resume` runs `loop.py on --no-start`, as the start does today.
3. The loop step runs only after both gates, `HERDR_PANE_ID` set and `.sdlc/config.yaml` at the repo root; outside either, the skill runs neither `loop.py` nor `herdr_start.py` and writes no loop file (SC4.1, SC4.2).
4. `herdr_start.py` stays standard library only, through its `run` seam, and exits 0 on every path; `--resume` prints at most two lines.
5. With no option, `herdr_start.py` keeps every check and line, so `loop: start:` and `/sdlc loop on` act as before.
6. The launcher changes only the command it types: `/clear`, the gap and the Enter keys stay, so the timing tests hold.
7. Every shell call in the skill is one segment: no pipe, chain or redirect.
8. The skill passes `python -m prompt_lang`, the form receipt of every kit prompt.

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `ks1-resume-mode` | SC2.1+SC2.2, SC2.3, SC3.1+SC3.2 | With `--resume`, the start turns the loop on when it is off, also after `/sdlc loop off`. The start then shows the line of `loop.py on` before its own line. With `--no-loop` and the loop off, the start shows one line and writes no file. | All automated in `tests/test_herdr_start.py`, through the fake `run` and the real `loop.py` on a temporary repo, as its end-to-end tests run: SC2.1+SC2.2 with no loop folder, with a folder but no `loop.json`, and with `off.json`; SC2.3 with `--no-loop`, checking no `loop.json`, `off.json` as it was and no herdr call; SC3.1+SC3.2 with `loop.json` and a dead or a live launcher; and `--resume` outside a pane, which prints nothing | None: with no option every line and check stays, and the tests of `tests/test_herdr_start.py` run as they stand |
| `ks2-kit-skill` | SC4.1, SC4.2+SC4.3, SC5.2 | The kit's plugin ships `/resume-session`, which reads the state of any project. The skill runs the start with `--resume` only when `HERDR_PANE_ID` is set in a kit repo. | Automated in `tests/test_resume_session_skill.py`: the skill's name, both gates before the loop step, the command with `--no-loop`, the four spine routes and the git-alone line word for word (SC4.1, SC4.2+SC4.3). Manual receipts: headless `claude -p` runs with `--plugin-dir` at the build's tree in temporary repos, for SC4.1 (`HERDR_PANE_ID` unset), SC4.2 (no `.sdlc/config.yaml`, on a Cairn spine and on `STATE.md`), SC4.3 (the `cairn` skill denied) and SC5.2 (a bare `/resume-session` with no copy of the user's own). The ADR: `decisions/0044-the-kits-resume-session-starts-the-herdr-launcher.md` | None: the skill and its test file are new, and no test pins a file this unit changes |
| `ks3-restart-goes-on` | SC1.1, SC1.2+SC1.3, SC5.1 | With the loop on, the skill shows no question and starts the first Next, or the wrap when Next is `(none)`. The launcher types `/sdlc:resume-session`, and no kit page has a step to change a skill of the user. | Automated in `tests/test_resume_session_skill.py`: the go-on rule and the L5 wrap word for word (SC1.2+SC1.3); the launcher's typed command (SC1.1); the README and the usage page name `/sdlc:resume-session` and hold no step for a user's own skill (SC5.1). Manual receipt: a live herdr restart for SC1.1 to SC1.3, with the ready state and the first Next or the pick issue. The release unit: `herdr/README.md`, `docs/usage/session-loop.md`, `docs/components.md`, `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py` | The typed `/resume-session` (`herdr/herdr_loop.py:144`) and the tests that pin it, amended to `/sdlc:resume-session`: `tests/test_herdr_loop.py:202`, `:291`, `tests/test_herdr_loop_follow.py:84`, `tests/test_herdr_loop_pane.py:139`, `:468`, `tests/test_herdr_loop_sidebar.py:83`, `tests/test_herdr_loop_stops.py:90`, `:361`; the README's step for a user's own skill (`herdr/README.md:97-101`) and the usage page's "the step you add to `/resume-session`" (`docs/usage/session-loop.md:38`), which no test pins |

### Order

`ks1-resume-mode`, then `ks2-kit-skill`, then `ks3-restart-goes-on`. The skill calls the resume mode, so ks1 comes first; ks3 adds the go-on rule to the skill ks2 ships and makes the launcher type it, so ks3 comes last and carries the release, the pages and the live receipt that needs all three.

## Risks and cost

`[Engineer seat · authored]`

- The kit has no `.claude-plugin/plugin.json`, so a run by `--plugin-dir` may name the plugin by its folder, not `sdlc`, and `/sdlc:resume-session` may not resolve there. The receipts of ks2 and ks3 read the run's list of skills first and use the name it shows; the installed plugin takes `sdlc` from `marketplace.json`, the case users get.
- The probe ran headless; the launcher types into an interactive session. The same resolution is expected, and ks3's live receipt measures it.
- A user who keeps a `resume-session` skill of their own no longer gets it from the launcher; typing the bare name still reaches it. The README says so.
- On this machine two copies stand until the user retires theirs: a typed bare `/resume-session` runs the user-global copy, which keeps its step 3a. The two can drift.
- "No Cairn skill" is read from the session's list of skills by the model, not by a script; only ks2's receipt, with the skill denied, can show the line.
- Every herdr pane of every kit repo now turns the loop on at resume, which the PO seat signed (SC2.1, SC2.2); `no-loop` keeps it off for one resume, and `/sdlc loop off` holds until the next resume.
- This repo runs the pinned plugin copy until the self-pin after the release, so its launcher reaches the new skill only then. The 0.25.1 release (Next 41) waits on the self-pin App's secrets (issue #271); 0.26.0 follows it.
- Cost: three units by `/sdlc execute`, about 380K to 540K agent tokens each, from sb1 (543K), sb2 (382K) and sb3 (520K) in `docs/session-metrics.md`: about 1.1M to 1.6M in all, likely the lower half, since each unit is smaller than in the cut of two. ks3 carries the release and the live receipt. Plus about six headless runs on a small model in ks2 and one live sitting of about 15 minutes in ks3.

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | The engineer seat, on Claude's recommendation (2026-12-18, "Go with your recommendations") | `no-loop` with the loop on changes no loop file and starts a launcher when none is alive, as with no argument: it keeps a loop off, and `/sdlc loop off` turns one off. "No Cairn skill installed" reads as no `cairn` skill in the session's list, or a `status` call that fails |
| 2. More than one solution | yes | The engineer seat, on Claude's recommendation (2026-12-18) | The loop step lives in `herdr_start.py --resume`, which automated tests reach through its `run` seam, over the step in the skill's prose (only live receipts test it) or a new `loop.py` subcommand (the core cannot read the herdr pane, ADR 0043). The launcher types `/sdlc:resume-session` over the bare `/resume-session`, which a user-global copy wins (measured) |
| 3. A solution unconventional to the codebase | yes | The engineer seat, on Claude's recommendation (2026-12-18) | A core file names herdr, against ADR 0043's line: the skill reads `HERDR_PANE_ID` and runs `herdr/herdr_start.py` in its one loop step, since SC4.1 needs the gate in the skill. ADR 0044 records the exception; no other core file names herdr |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | yes | The engineer seat, on Claude's recommendation (2026-12-18) | The launcher types `/sdlc:resume-session` in place of `/resume-session`; `herdr_start.py` gains `--resume` and `--no-loop`, and acts as today with neither; the plugin gains the skill `sdlc:resume-session` |

## Decisions and open questions

`[Engineer seat · authored]`

1. Decided: the kit's skill is `skills/resume-session/SKILL.md`, which the plugin names `sdlc:resume-session` (requirements decision 6, measured).
2. Decided: the launcher types `/sdlc:resume-session` (case 2).
3. Decided: the loop step is `herdr_start.py --resume`, with `--no-loop` for the argument `no-loop` (case 2).
4. Decided: `--resume` shows `loop.py on`'s line when it turned the loop on, then the start's line.
5. Decided: `no-loop` with the loop on acts as no argument (case 1).
6. Decided: no Cairn skill reads as none listed, or a `status` call that fails (case 1).
7. Decided: ADR 0044 lets the kit's resume-session name herdr in its one loop step; ks2 writes it (case 3).
8. Decided: `--resume` outside a herdr pane or a kit repo prints nothing; the skill's gates come first, and the script's are a guard.
9. Decided: the release is kit 0.26.0, from `ks3-restart-goes-on`, after 0.25.1.

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/resume-session.md`: the requirements, signed at r4 on r3 (session 238, PR #282).
- `~/.claude/skills/resume-session/SKILL.md`: the user-global skill the kit's copy starts from, steps 1 to 5 with step 3a.
- `herdr/herdr_start.py`, `herdr/herdr_loop.py`, `herdr/README.md` and `docs/usage/session-loop.md`: the start, the launcher and the pages this changes.
- `skills/sdlc/flows/loop.md`: L1, L3 and L5, the rules the skill follows.
- `decisions/0043-the-herdr-tools-ship-in-the-kits-opt-in-herdr-folder.md`: the line ADR 0044 gives way.
- `docs/features/launcher-finds-pane.design.md`: the start's design (lf4).
- `docs/backlog.md` Next 45 and advisory 26.

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- Measured 2026-12-18 (session 239): headless `claude -p` on haiku with `--plugin-dir` at a probe plugin `probe239` (with a `plugin.json`) that holds the skill `zz-probe-239`. Plugin alone: `/zz-probe-239` and `/probe239:zz-probe-239` both ran the plugin's skill. With a user-global `zz-probe-239` beside it: `/zz-probe-239` ran the user-global skill, and `/probe239:zz-probe-239` the plugin's. The user-global probe was removed after the runs.
- Read, not run: `herdr_start.py` drops `loop.py on`'s output (`herdr/herdr_start.py:186`), returns with no line when the loop folder is absent (`:172`) and refuses on `off.json` (`:174`); `--resume` changes these three.
- From O5 on, the engineer seat took Claude's recommendation on each answer: "Go with your recommendations" (2026-12-18, session 239). Claude drafted S1 to S12 and shows them at the signature.
- The draft check first read 5 findings (CL006 4, CL008 1), all in the two done-means lines, then 3 (CL006 1, CL010 2) and 1 (CL006 1); Claude rewrote those lines in dictionary words before the run's ready checks, and the run recorded below reads 0.
- Session 240's intake found `ks1-resume-mode` at four sketch entries and `ks2-kit-skill` at six, against the contract schema's three; r5 cuts the units to three on the delegation. Its draft check first read 1 finding (CL006 1, `asks` in ks3's done means); Claude rewrote it as `shows`, and the run recorded at r6 reads 0.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/resume-session/contract.yaml`)
