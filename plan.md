# Session 211 plan: build lf4-resume-start

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop: a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the Claude pane it watches, follows Claude to another pane, and starts from `/resume-session` or `/sdlc loop on`.
**Unit:** `lf4-resume-start`, the last of four and the release (kit 0.25.0): `/resume-session` and `/sdlc loop on` start a launcher in a new unfocused tab when none runs; `/sdlc loop off` marks the loop off so `/resume-session` starts none.

## 1. The deliverable

One commit with the trailer `Contract: launcher-finds-pane`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR stacked on #236 (lf3).

## 2. Where this sits

Backlog Next 43, its fourth of four units. lf1 is draft PR #234, lf2 #235, lf3 #236 (`61384bf`, live receipt PASS); this branch starts at lf3's head. The release tag and every merge are the user's.

## 3. The steps

1. Check the contract (ready-green), the execution row and the stop record.
2. Run `/sdlc execute launcher-finds-pane lf4-resume-start` to its approved test list: QA's draft in `tests/test_herdr_start.py`, `tests/test_loop_off_mark.py` and `tests/test_loop_start.py` (all new), then the QA verifier's approval.
3. Show the test list to the user, with the rulings below.
4. The red proof; the Developer's code in `herdr/herdr_start.py` (new), `herdr/herdr_loop.py` (`launcher.json`), `workflows/tools/loop.py` (`off.json`, `loop: start:`, `--no-start`), `skills/sdlc/flows/loop.md` and `.sdlc/config.yaml`; the release pages; the receipts, the commit, Two-Key.
5. Open the draft PR, record the session's metrics row, take `plan.md` out in the last commit.
6. The live receipt: add the start's step to `/resume-session` on this machine, then a live `/resume-session` after a self-wrap and a live `/sdlc loop on`, each with the started line and a screenshot of the new tab without focus (a later sitting if the context is past its target).

## 4. Where Claude stops for the user

Step 3, the test list (the tripwire returns it to the user: `CONTRIBUTING.md`, Delegation). Step 6, for its screenshots. Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 1, 2, 4 and 5: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

At the test list (backlog Next actions 32, lf4's half):

- Decision 12 gets a pin: a failed herdr call during the start prints `herdr-loop: cannot start the launcher (herdr exit {N})` and exits 0, with no tab left half made.
- Item 6, the tab left after each launcher exit: recommended, the start opens a new tab as signed ("opens one tab"), and tab reuse goes on the backlog as one line. Reuse changes a signed sentence.
- Not in lf4's checks, recommended parked: the launcher pane's `git` `fatal:` line for a Claude pane outside any repo (cosmetic, session 210).

## 7. What could go wrong, already ruled

- The start's checks run in order, each before any write: `HERDR_PANE_ID`, `sdlc-loop/` in the git folder, no `off.json`, no live launcher (constraint 8).
- A live launcher is `launcher.json`'s pane whose foreground `argv` holds `herdr_loop.py`; a stale file reads as none (decision 10).
- The start runs `loop.py on --no-start` only when `loop.json` is absent, so neither calls the other twice (decision 14).
- `loop.py on` names no herdr; it runs the config's `loop: start:` through the shell, 30 seconds at most, no window, exit 0 either way (constraints 10, 11).
- `herdr pane run` right after `herdr tab create` is not measured: the Developer measures it first and waits on `herdr pane wait-output` if the command lands early.
- The suite takes about 10 to 13 minutes: receipts run in the background, under the 600 s Bash cap.
- Past 20% of the context at a natural boundary: the run stops and goes on in a new session by a handoff in the RECEIPT folder.

## 8. This session's cost, with its basis

About 500K to 650K agent tokens: lf3 took about 500K and lf2 436K (`docs/session-metrics.md`); the design puts lf4 at the top of the 380K to 540K range, and it carries three new test files and the release pages. The live receipt is about 15 minutes of the user's time (the design's Risks and cost).

## 9. Not in this session

- The tag `v0.25.0`, the self-pin PR and every merge (the user's).
- PR #226 (planned-wrap, Next 41 and 42).

## 10. Words

- **launcher**: `herdr/herdr_loop.py`, run in its own herdr pane; it watches Claude's pane and types the next session's commands.
- **start**: `herdr/herdr_start.py`, which opens a tab and runs the launcher there when none runs.
- **off mark**: `off.json` in the loop folder: `loop.py off` writes it, `loop.py on` removes it; no automatic stop writes it.
- **live launcher**: `launcher.json` names a pane whose foreground process runs `herdr_loop.py`.
- **sentinel**: `sentinel.json` in the loop folder, a wrap's word to the launcher (`continue`, `self-wrap` or `pick`).
- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
