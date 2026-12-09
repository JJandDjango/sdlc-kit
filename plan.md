# Session 208 plan: build lf2-find-pane

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop: a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** launcher-finds-pane: the launcher finds the Claude pane it watches, follows Claude to another pane, and starts from `/resume-session` or `/sdlc loop on`.
**Unit:** `lf2-find-pane`, the second of four: with no argument, the launcher watches the repo's one Claude pane; with none or many, it names them and exits 2.

## 1. The deliverable

One commit with the trailer `Contract: launcher-finds-pane`, Two-Key PASS from the Dev verifier and the QA verifier, and a draft PR stacked on #234 (lf1).

## 2. Where this sits

Backlog Next 43, its second of four units. lf1 is built on `session-207-lf1-pane-arguments` (`a5ad346`, draft PR #234); this branch starts there. lf3 and lf4 are later sessions; lf4 carries kit 0.25.0.

## 3. The steps

1. Check the contract (ready-green), the execution row and the stop record.
2. Run `/sdlc execute launcher-finds-pane lf2-find-pane` to its approved test list: QA's draft in `tests/test_herdr_loop_pane.py`, then the QA verifier's approval.
3. Show the test list to the user, with the two rulings below.
4. The red proof, the Developer's code in `herdr/herdr_loop.py`, the receipts, the commit, Two-Key.
5. Open the draft PR, read its CI, record the session's metrics row, take `plan.md` out in the last commit.

## 4. Where Claude stops for the user

Step 3, the test list. Then a third FAIL in one channel, or a change to a signed sentence. Claude answers a member's question from the design and lists it as a reading.

## 5. Where Claude goes on alone, and by what rule

Steps 1, 2, 4 and 5: the signed documents are the gate (`CONTRIBUTING.md`, Delegation). Step 3 is the one approval.

## 6. Rulings needed

Both from backlog Next actions 32, at the test list:

- Decision 6 gets a pin: a failed `herdr pane list` with no argument prints `herdr-loop: cannot list herdr's panes (herdr exit {N})` to stderr and exits 2.
- A failed `git rev-parse`, recommended: from the launcher's own folder, it reads as no loop (`no session loop is on in {folder}`, exit 2), as a failed call with a pane id does today (`herdr/herdr_loop.py:208-211`); for a Claude pane's folder, that pane is not the repo's and the search leaves it out.

## 7. What could go wrong, already ruled

- The retirement: the usage exit for no argument goes; no test pins it. lf1's test that zero arguments give the usage exit (if one) is amended, not kept.
- Constraint 4: one `herdr pane list`, and one `git rev-parse` for each Claude pane.
- `HERDR_PANE_ID`'s pane is left out of the search; unset, no pane is left out (SC3.2).
- A worktree has its own git folder, so its panes are another repo's.
- Each Developer run takes about 10 minutes (the whole suite): receipts run in the background, under the 600 s Bash cap.
- Past 40% of the context at a natural boundary: the run stops and goes on in a new session by a handoff in the RECEIPT folder.

## 8. This session's cost, with its basis

About 300K to 450K agent tokens: above lf1's 285K (`docs/session-metrics.md`), as lf2 holds five checks, a fake pane list and a search function.

## 9. Not in this session

- lf3 and lf4, the release 0.25.0, its tag and every merge (the user's).
- PR #226 (planned-wrap, Next 41 and 42).

## 10. Words

- **launcher**: `herdr/herdr_loop.py`, run in its own herdr pane; it watches Claude's pane and types the next session's commands.
- **pane id**: herdr's name for one pane, such as `w9:pW`; `HERDR_PANE_ID` is the variable herdr sets to the pane a program runs in.
- **Claude pane**: an entry of `herdr pane list` with `agent` `claude`; it is the repo's when its folder's git folder is the launcher's.
- **Two-Key**: no code is done until a verifier that did not write it re-runs the tests and grades it PASS.
- **pin**: one behavior a test list must fix.
