# Session 181 plan: finish the design document for session-loop-sidebar

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop as the user watches it: the herdr panes and the sidebar beside them.
**Feature:** session-loop-sidebar: herdr's sidebar shows each loop's position, strike count, waiting state and stop reason. Requirements signed at r3 (PR #186, merged).
**Unit:** none. This is the design run: it writes only the design document and its state file, then intake writes the contract.

## 1. The deliverable

`docs/features/session-loop-sidebar.design.md`, signed by the engineer seat with 0 OPEN; its state file beside it; then `/sdlc intake` writes `specs/session-loop-sidebar/contract.yaml`; one PR.

## 2. Where this sits

Session 180 wrote the design to r2 and left it unsigned at E6 with 13 OPEN. Two of the 13 are unmeasured facts about herdr, one is read in the code and not run, and one (the sidebar's width) is inferred. The rest are answers the engineer seat owes, some of which wait on those facts.

## 3. The steps

1. Measure in a named herdr test session with its own config file, never the user's session or config, with a second test session reading the first one's sidebar as text:
   a. whether a token survives `/clear`;
   b. whether a pane whose Claude exited keeps its entry, and what a `report-agent` does there;
   c. the characters `sidebar_width` 26, 30 and 36 leave;
   d. whether a leftover `self-wrap` or `pick` sentinel ends the next launcher at its start, on 0.23.0's code.
2. Write the measured facts into the design's Notes and the state file; push.
3. Design run at E6: back through Sources, Interfaces, Units, cases 3 and 4, one question at a time.
4. The checks; the recheck before signing; the engineer seat signs.
5. `/sdlc intake session-loop-sidebar`: the contract.
6. `plan.md` out; push; a PR; backlog Next 33 marked and the build named as the next Next.

## 4. Where Claude stops for the user

At every interview question (the engineer seat's answers are the document), and at the PR's review.

## 5. Where Claude goes on alone, and by what rule

The measurements, commits, pushes and the PR: no approval stands before the PR review (`CONTRIBUTING.md`, Delegation). The two test sessions are stopped and deleted at the end.

## 6. Rulings needed

None beyond the interview's own questions.

## 7. What could go wrong, already ruled

- An exited pane keeps no entry: `stopped: session exited` (SC3.1) needs another place to show, an interview question on the measured result.
- The interview outlasts the context: wrap at a natural stop past about 20%; the state file resumes at the exact step, and intake moves to the next Next.

## 8. This session's cost, with its basis

No agent tokens: the interview runs in the main session, one question a turn (session 165's design run of session-loop: one session, three live trials). The trial Claude takes one short turn.

## 9. Not in this session

- The build (test lists, developer, Two-Key) and any release.
- The launcher's advisories carried from l2 and l3; the flaky `test_sc4_3_a_source_change_renders_within_two_seconds`.

## 10. Words

- **loop**: on while `loop.json` sits in `{git folder}/sdlc-loop/`; a launcher in another pane restarts the session after each wrap.
- **launcher**: `herdr/herdr_loop.py`, the process that restarts a loop's pane and stops the loop.
- **sentinel**: `sentinel.json` in the loop's folder, written at each wrap; its kind is `continue`, `self-wrap` or `pick`.
- **sidebar entry**: a pane's row in herdr's sidebar, where the loop's state shows beside the pane's name.
- **token**: a `NAME=VALUE` pair a process reports on a pane; a sidebar row shows it where the config names `$NAME`.
- **engineer seat**: the person who owns and signs the design half of a feature document (here, the user).
- **intake**: `/sdlc intake`, which turns a signed feature and design document into a task contract under `specs/`.
