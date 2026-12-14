# Session 215 plan: the design text after ruling K, to the engineer seat's signature

**Deliverable:** on draft PR #237, the design reopened for ruling K (the live-launcher check reads `launcher.json`'s `pid` first), its checks run, the README line fixed, and the signature asked.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: a launcher in its own herdr tab restarts Claude sessions in this repo.
- **Feature:** launcher-finds-pane (`docs/features/launcher-finds-pane.design.md`): the launcher finds the Claude pane it watches, and `/resume-session` or `/sdlc loop on` starts it.
- **Unit:** `lf4-resume-start`, the release unit (kit 0.25.0), done at Two-Key PASS in session 214.

## 1. The deliverable
lf4's code follows ruling K (`669d9f5`); the signed design and `herdr/README.md:113` still name only the pane's foreground check. This session brings both in line and asks the engineer seat to sign.

## 2. Where this sits
Design signed at r12 (r13), intake ready at r14. Ruling K came from lf4's live receipt part 1 (session 212) and was ruled 2026-12-14 (session 213).

## 3. Steps
1. Reopen the design by the interview skill's `complete` route: text row r15 names the sections, Sources ("A launcher is alive"), Risks and cost (the reused pid), Consult case 2, Decision 10 and Notes; the state file's answers to match; `phase: solution`, `next: E1`.
2. `herdr/README.md:113`: the alive check names the `pid` first, then the pane's foreground.
3. E1 to E5: the lang check, Scope, ready checks 11 to 15, stale blocks, the `Measured:` row.
4. E6: the signature question, an L3 stop (issue, timer, push notification).
5. On the seat's yes: E7, W1 and W2; then intake again if the contract reads the design's revision.
6. Wrap: backlog Next 43, `plan.md` out in the last commit.

## 4. Where Claude stops for the user
The signature (E6). Nothing else, unless a check finds an OPEN.

## 5. Where Claude goes on alone
The reopened text is drafted from ruling K's own words in #237's body; the user's ruling is the source (`CONTRIBUTING.md`, Delegation).

## 6. Rulings
Taken (the user, 2026-12-14): a launcher is alive when `launcher.json`'s `pid` is a running python process, checked by ctypes on Windows; the pane's foreground check stays.

## 7. What could go wrong, already ruled
A reused pid that runs python reads alive: the image check bounds it to python processes, as ruled. The risk line that says a pid cannot fool the check is now false and is rewritten.

## 8. Cost
Document work only: no agent run. Intake again, if needed, as in session 206.

## 9. Not in this session
The release (kit 0.25.0): merging #234 to #237 is the user's click. Reusing a stopped launcher's tab (reading C). `gh pr create` opening a second PR on a stacked branch (backlog).

## 10. Words
- **Launcher:** `herdr/herdr_loop.py`, running in its own tab, typing `/resume-session` into the session pane after a wrap.
- **Start:** `herdr/herdr_start.py`, which opens the launcher's tab once.
- **Ruling K:** the user's 2026-12-14 ruling on SC5.2, the start's check for a live launcher.
- **Engineer seat:** the person who signs the design document's solution half; here the user.
