# Session 284 plan: G3's feature list

**Deliverable:** G3's feature list, ruled, as `NOTES_g3-feature-list_{date}.md`; on `session-284-g3-feature-list`, cut from `main` at the release of kit 0.28.0.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** none yet: this list decides what the feature holds.
- **Step:** backlog Next 51, the first step of the third of the remaining gates.

## 1. The deliverable
One table: each candidate feature, the condition it serves, and a ruling (keep or struck), in the form of `NOTES_g2-feature-list_2026-12-24.md`.

## 2. Where this sits
G2 is released as kit 0.28.0 (PR #370, tag `v0.28.0` at `0197f7d`). G3's page is `docs/gates/G3-implementation.md`: G3.1 formatter (line 95), G3.2 analyzer battery (135), G3.3 strict compile (195), open items (318). All three are only specified.

## 3. Steps
1. Read G3's page by section, and what stands today: the contracts `dotnet-profile-g3` and `dotnet-profile-g4`, the stack profile's inner-loop commands, and `test:` in `.sdlc/config.yaml`.
2. Write what stands today, then the candidates, each with one line on why. The page is written for .NET; this repository is Python. The list says what each condition means for a stack that is not .NET, and what a stack with no tool for a condition reads.
3. Rule each candidate by Claude's recommendation, under the delegation. Record the rulings on an issue, and in the notes file.
4. Commit, move backlog Next 51 to the interview, and wrap. The interview (`/sdlc:product-specification-interview`) is the next session's.

## 4. Where Claude stops for the user
A real concern alone, such as a change to ratified text with no clear winner. At a stop: `loop.py stop`, its timer, `loop.py off`, then the question. On the reply: `loop.py reply`, `loop.py on`. When the timer fires first, the session wraps itself and the loop stays off.

## 5. Where Claude goes on alone
The reading, the list, its rulings, the commits, the push and the wrap.

## 6. What could go wrong
- G2 is active here for every new feature. G3's feature passes `/sdlc g2` before its first task, and is the first to do so.
- G3.2 couples to the conventions-enforcer work in `E:/claude-orchestrator`. Name the link; build nothing there.
- The list grows. A candidate that no condition needs goes to the backlog.

## 7. Cost
Session 264 ruled G2's list in one session, with no team run.

## 8. Not in this session
The interview, the design, any code, and G2's open points in Next 51.

## 9. Words
- **Inner loop:** edit, format, analyze, compile, unit-test, before a commit.
- **Condition:** one numbered check of a gate, such as G3.1.
- **Exempt list:** the features in `.sdlc/config.yaml` that a gate does not hold, since they started before it.

## 10. What stands open
Nothing blocks. The helper scripts of G2's last unit stand in `C:/Users/hyden/AppData/Local/Temp/claude/s/295003319555/scratchpad`: `suite5.py` (the whole suite in four parts at once), `prove_both.py` (mutations over two test files at once), `make_qa.py`, `make_dev.py` and `make_verify.py` (each member's run, baked), `next_task.py` and `gd5/loop_wrap.py`. They name `gd6-venue-release`: change the unit, the branch and the test file before use.
