# Session 237 plan: resume-session's requirements, to the PO seat's signature

**Deliverable:** `docs/features/resume-session.md`, written by `/sdlc:product-specification-interview resume-session` and signed by the PO seat; on `session-237-resume-session-requirements`, off `main`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** a new Next 45, ahead of Next 41 and 42, which wait on the user.

## 1. The deliverable
The requirements document for the kit's own `/resume-session`, signed by the PO seat, so the design run can start next.

## 2. Where this sits
Next 41 (the 0.25.1 release) waits on the user: still no `SELF_PIN_APP_ID` or `SELF_PIN_APP_KEY` secret (issue #271). Next 42 (planned-wrap's build) waits on Next 41's merge. The user asked this session (2026-12-18) that `/resume-session` turn the loop on when it is off, and that the skill move into Cairn or the kit.

## 3. Steps
1. Done before the plan: `loop.py on` (the launcher started); the user-global `/resume-session` step 3a now turns the loop on when it is off, in a herdr pane in a kit repo.
2. O1 to O6: id, origin, title, seat, materials; the document as r1.
3. Q1 to Q15, then Terms and the Gherkin.
4. P1 to P7: the checks, then the PO seat's signature.
5. Backlog: Next 45 (resume-session's design run) before Next 41; advisory 26 points to it.
6. Wrap: session-metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Each interview question is an L3 stop, opened by Claude's drafted answer. On "go with your recommendations", Claude drafts to the signature and shows the unseen parts there.

## 5. Where Claude goes on alone
The state file, the document's sections from confirmed answers, the commits, the push, the draft PR.

## 6. Rulings
The kit is the home, not Cairn: the kit's launcher types `/resume-session` (`herdr/herdr_loop.py:144`) and its herdr README asks each user to patch their own copy, so a kit user without the skill has a loop that fails at its first restart (backlog advisory 26). Cairn serves projects with no kit; the loop step would make it depend on the kit.

## 7. What could go wrong, already ruled
A plugin skill's name is `sdlc:resume-session`; whether the launcher's bare `/resume-session` reaches it beside a user-global copy is the design run's question, measured there.

## 8. Cost
One session, no agents.

## 9. Not in this session
The design run, intake, the build, the user-global copy's retirement, Next 41 and 42.

## 10. Words
- **Session loop:** a session wraps itself and a launcher in another herdr pane restarts it with `/clear` and `/resume-session`.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
- **PO seat:** the person who answers and signs the request half.
