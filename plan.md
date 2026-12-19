# Session 239 plan: resume-session's design, to the engineer seat's signature

**Deliverable:** the design half of `docs/features/resume-session.md`, written by `/sdlc:product-specification-interview resume-session design` and signed by the engineer seat; on `session-239-resume-session-design`, stacked on PR #282's branch.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop: how a session starts.
- **Feature:** resume-session: the kit ships `/resume-session`, and it turns the session loop on when it is off.
- **Step:** Next 45, ahead of Next 41 and 42, which wait on the user.

## 1. The deliverable
The design half of resume-session's feature document, signed by the engineer seat, so intake can start next.

## 2. Where this sits
Session 238 signed the request half at r4 on r3 (PR #282, head `32a763c`, open). This session's `/resume-session` found the loop on and the launcher running. Next 41 (the 0.25.1 release) still waits on the `SELF_PIN_APP_ID` and `SELF_PIN_APP_KEY` secrets (issue #271); Next 42 waits on Next 41's merge.

## 3. Steps
1. Done before the plan: resume; the launcher already watches pane `w9:pW`.
2. Measure Decisions item 6: a headless probe, a plugin skill beside a user-global skill of the same bare name, which one a bare slash command reaches.
3. The design interview, one question at a time, each opened by Claude's drafted answer.
4. The checks, then the engineer seat's signature.
5. Backlog: Next 45 becomes resume-session's intake.
6. Wrap: session-metrics row, `plan.md` out in the last commit, a stacked PR, `loop.py wrap`.

## 4. Where Claude stops for the user
Each interview question is an L3 stop, opened by Claude's drafted answer. On "go with your recommendations", Claude drafts to the signature and shows the unseen parts there.

## 5. Where Claude goes on alone
The probe, the state file, the document's sections from confirmed answers, the commits, the push, the draft PR.

## 6. Rulings
The design goes on its own branch, stacked on PR #282, so the signed request half stays reviewable alone.

## 7. What could go wrong, already ruled
The probe runs headless (`claude -p`); the launcher types into an interactive session. If the two could differ, the design names the gap and the build's test measures the interactive case.

## 8. Cost
One session, no agents; the probe is two or three headless runs on a small model.

## 9. Not in this session
Intake, the build, the user-global copy's retirement, Next 41 and 42.

## 10. Words
- **Session loop:** a session wraps itself and a launcher in another herdr pane restarts it with `/clear` and `/resume-session`.
- **Stop:** a loop question, filed as a `needs-ruling` issue with a timer.
- **Engineer seat:** the person who answers and signs the design half.
- **Probe:** a throwaway skill that prints a marker, so a run shows which copy ran.
