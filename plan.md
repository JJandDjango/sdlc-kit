# Session 185 plan: session-loop-sidebar through G1

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** session-loop-sidebar: each loop's position, strike count, waiting state and stop reason show in herdr's sidebar.
**Unit:** none yet. G1 passes before `sb1-sidebar-tokens`, the first unit, starts.

## 1. The deliverable

`.sdlc/g1/session-loop-sidebar.yaml`, the G1 review signed by the user, and `python -m taskcontract g1-check session-loop-sidebar` at exit 0.

## 2. Where this sits

Backlog Next 36, its first half. The contract is ready-green (PR #190, merged into PR #187's branch). The three units' build follows, then kit 0.24.0.

## 3. The steps

1. Read the contract and the two declarations, record G1.1 and G1.2 (done: ready-green, no boundary schema and no hard core in scope).
2. Ask the user the 11 items of G1.3, one at a time, each with a draft reading.
3. Record the review on the user's name, seat and word to sign; run `g1-check`.
4. Commit the record, push, open the PR into PR #187's branch.

## 4. Where Claude stops for the user

Step 2, one stop for each item, and step 3's signature. The build's opt-in comes after G1 passes.

## 5. Where Claude goes on alone, and by what rule

Step 4, after the signature: no approval stands before the PR review (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

The 11 answers, and the name and seat that sign them.

## 7. What could go wrong, already ruled

- No reply in 55 minutes: the loop's self-wrap. G1.1 and G1.2 write nothing for this feature, so the next run starts at item 1.
- An item left unchecked: the review is recorded with it, G1 does not pass, and the section it names is fixed first.

## 8. This session's cost, with its basis

No agent tokens: the review runs in the main session.

## 9. Not in this session

- The build of the three units and the release.

## 10. Words

- **G1.1, G1.2, G1.3**: G1's schema lint, its hard-core model check, and its 11-item review by a person.
- **sketch entry**: one line of a contract unit's `acceptance_sketch`.
- **seat**: the person who answers for a document; here the user holds both.
