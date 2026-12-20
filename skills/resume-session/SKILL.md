---
name: resume-session
description: Resume a project at session start - read its state from the first doc present, check git against it, and report the ready state. In a herdr pane of a kit repo it also turns the session loop on and starts the launcher.
argument-hint: "[no-loop]"
---

# `/sdlc:resume-session` - resume a project

<purpose>
Bootstrap the project at the current working directory for a new session:
read its prior state, check git against it, adopt the working persona when
the project declares one, and report the ready state. In a herdr pane of a
kit repo the skill also runs one loop step, which turns the session loop on
and starts a launcher when none is live. It works in any project: the loop
step is the only part that needs the kit.
</purpose>

<variables>
| Variable | Description | Default |
|---|---|---|
| `$1` | The word `no-loop` keeps the session loop off for this resume | none: the loop step turns the loop on |
| {plugin} | The kit folder: two folders above the folder holding this `SKILL.md` | none |
</variables>

<instructions>
1. Check the gates. Run `git rev-parse --show-toplevel` to find the repo root. The loop step needs both gates: `HERDR_PANE_ID` set in the environment (outside a herdr pane no launcher can restart the session; read it with `printenv HERDR_PANE_ID` in Bash, where exit 1 means unset, or `$env:HERDR_PANE_ID` in PowerShell), and `.sdlc/config.yaml` at the repo root (the repo uses the kit). Without both gates (`HERDR_PANE_ID` set, `.sdlc/config.yaml` at the repo root), run neither `loop.py` nor `herdr_start.py`, show no loop line and write no file under `sdlc-loop/`. In a repo with no `.sdlc/config.yaml`, only resume: show no loop line and write no loop file.

2. Run the loop step, only behind both gates. {plugin} is the kit folder, two folders above the folder holding this `SKILL.md`; the skill's own folder wins over any other path. From the repo root run `python {plugin}/herdr/herdr_start.py --resume`. When the first argument is the exact word `no-loop`, add the flag `--no-loop` and run `python {plugin}/herdr/herdr_start.py --resume --no-loop` instead, so the loop stays off. A loop that is already on stays on: `no-loop` turns nothing off, and `/sdlc loop off` does. Show each line the step prints as it comes. It exits 0 on every path and prints nothing when the loop is on and a launcher is live. Run no herdr command yourself and import nothing from the kit's herdr folder.

3. Find the state. The first doc present wins:
   - A Cairn 2.0 spine: `ARCHITECTURE.md` at the repo root or in `.docs-local/`. It wins even when a leftover `STATE.md` sits beside it.
   - Else `STATE.md`, a Cairn 1.x spine.
   - Else `handoff_report.md`, the pre-Cairn handoff.
   - Else none: write a one-line cold-start note (no prior state to resume), then go on with whatever else the user asked for in the same turn.

4. Read the state.
   - On a 2.0 spine, call the `cairn` skill with the argument `status` and run `/cairn status`. It prints Last done, Next and Waiting on you, and writes nothing. A listed `cairn` skill whose `status` call fails reads as no skill.
     - With no skill, write `No /cairn skill here: the ready state reads git alone.` and take the state from git alone.
   - On `STATE.md` or `handoff_report.md`, read that doc: it is the source of the prior state. Orient beyond it only as the pending task needs, and read no large files in bulk.

5. Check git. Run `git log -3 --oneline` and `git status --short` as two separate shell calls, never chained or piped. Compare the latest commit and the working tree with what the state says was shipped and left uncommitted, and flag each difference.

6. Adopt a persona if the project's `CLAUDE.md` declares one, for example an Orchestrator with a directives block: confirm with the persona's own line, such as `Operating as **Orchestrator**.` Otherwise go on without one.

7. Report the ready state, no longer than the state needs. Write the report as a message before any work, also when the loop is on: no tool call of Next's work comes before it. Head it `**Resume**` with a short status, then Last done, Next and Waiting on you, each `(none)` when empty. Add what step 5 flagged, then `Ready.`

8. The loop is on when `loop.json` stands in `{git folder}/sdlc-loop/`, read after the loop step. Get the git folder with `git rev-parse --absolute-git-dir`.

9. `loop.json` wins over the SessionStart line, which was read before the loop step could turn the loop on.

10. When the loop is on and Next is not `(none)`, the report holds no question, and the same turn starts the first Next. Write the whole report of step 7 first, then make the first tool call of that work.

11. When the loop is on and Next is `(none)`, the session starts no work: it runs the wrap (L5) in `{plugin}/skills/sdlc/flows/loop.md`, which files the pick issue.
</instructions>

<constraints>
- Every shell command is one segment: no pipe, chain or redirect.
- Do no work beyond the bootstrap: wait for the user after the report, except where step 10 or 11 says otherwise.
- Do not invoke `handoff-session`, `commit-session` or `end-session`: they end a session.
- The skill never writes `loop.json` or `off.json`: only `loop.py` does, through the loop step.
</constraints>

<output>
The loop step's lines first, as printed, then the persona line when there is one, then the `**Resume**` report.
</output>
