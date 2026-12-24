# Session 262 plan: loop-edges' le3-pins

**Deliverable:** unit `le3-pins` built by the session and proven by `prove.py --mutations`, with PR #331 ready for review; on `session-253-loop-edges`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** the session loop's launcher and its start.
- **Feature:** loop-edges: the launcher holds at five edges that no test covered.
- **Step:** backlog Next 49, the last of three units; le1 and le2 are built, both verifiers PASS.

## 1. The deliverable
`tests/test_loop_edges_pins.py` pins the seven checks that pass before the build (SC1.2, SC1.3, SC2.3, SC3.3, SC5.1 to SC5.3). `specs/launcher-finds-pane/contract.yaml` takes the ruled tab sentence. Kit 0.27.1 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py`.

## 2. Where this sits
The design is `docs/features/loop-edges.design.md` (r6), the contract `specs/loop-edges/contract.yaml`. The session builds this unit, not `/sdlc execute` (Consult case 3): the team's red proof takes no test that passes before the build.

## 3. Steps
1. Write the pins, run them. SC3.3 and the release test are red before steps 2 and 3; the others pass.
2. Amend the launcher contract's sentence (SC3.3).
3. Kit 0.27.1: the changelog entry and the two version numbers.
4. Commit, then `prove.py --mutations`: at least 6 mutations, each caught.
5. The full suite, the contract validator, the push; PR #331's body and its ready mark.
6. Wrap: backlog Next 49 moves on, the metrics row, `plan.md` out in the last commit, `loop.py wrap`.

## 4. Where Claude stops for the user
Only where a pin shows that the code does not do what the signed check says.

## 5. Where Claude goes on alone
The tests, the ruled sentence, the version, the commits, the push and the wrap. The merge, the tag and any later release step are the user's.

## 6. What could go wrong, already ruled
The suite runs past the 600 s foreground cap, so it runs in the background. The mutation proof runs on an export of the commit, so the commit comes first.

## 7. Cost
About 150K tokens in the session, by the design's estimate; no team run.

## 8. Not in this session
The merge of PR #331, the tag `v0.27.1` and its self-pin PR; the items Next 49 lists as left for later.

## 9. Words
- **Unit:** one slice of a contract, built and graded on its own.
- **Pin:** a test of what the code does today, so a later change cannot alter it unseen.
- **Mutation:** a deliberate break of one line; a pin that does not fail on it proves nothing.
- **Stuck sentinel:** the loop's wrap file when the launcher cannot move it.
