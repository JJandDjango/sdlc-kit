# Session 287 plan: G3's intake

**Deliverable:** the contract of G3, ready-green, as `specs/g3-implementation/contract.yaml`, with the threat model that its gate G2 asks for; on `session-287-g3-intake`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: intake, after the signed requirements and design, before G1 and G2.

## 1. The deliverable
One contract from `/sdlc intake docs/features/g3-implementation.md`, its nine glossary terms ratified, and `specs/threats/declared-commands.yaml`.

## 2. Where this sits
Requirements r3: `docs/features/g3-implementation.md` (PR #376). Design r3: `docs/features/g3-implementation.design.md` (PR #377): seven units, 15 checks, ten messages.

## 3. Steps
1. Check that PR #377 is merged. When it is not, merge it on green checks, then merge `main` into this branch.
2. Run `/sdlc intake docs/features/g3-implementation.md`. Take the recommended answer to each question.
3. Ratify the nine terms. Formatter, analyzer and suppression leave the dictionary (CL003).
4. Write the threat model from the design's Decisions 14, one entry for each of the six kinds. Name it in `specs/boundaries.yaml`, and add `taskcontract/g3.py` to the paths of `declared-commands`.
5. Run `vocab-check`, `lang-check`, `validate --profile ready` and `g2-check g3-implementation`. G2.4 must read done.
6. Commit, open the PR, merge it on green checks, move backlog Next 51 to `/sdlc g1`, and wrap.

## 4. Where Claude stops for the user
A real concern alone, such as a change to ratified text with no clear winner. At a stop: `loop.py stop`, its timer, then the question. On the reply: `loop.py reply`.

## 5. Where Claude goes on alone
Intake's answers, the terms, the threat model, the commits, the push, the PR and its merge on green checks, and the wrap.

## 6. What could go wrong
- An abuse case resolves only when a unit's sketch names its check, so the threat model comes after the contract.
- A sketch that names another unit's check makes the unit owe it a test (G2.5).
- The design's `gi2-format` is two commits, and no red record of `gi1` may be open then. The contract's order must keep that.
- `tests/test_g2_release.py:182` reads the kit's own boundary declaration: run it after step 4.

## 7. Cost
Session 286 wrote the design in one session with no team run, and passed 200K tokens. Read the two documents by section.

## 8. Not in this session
G1, the live `/sdlc g2` review, any code, and the struck features (backlog, Next actions 49).

## 9. Words
- **Threat model:** the threats to one trust boundary under the six STRIDE kinds, each with its abuse cases.
- **Trust boundary:** a place where one part takes data or control from a part it does not trust. Here: the kit starts commands that a repository's files name.
- **Ready-green:** the contract passes the validator's `ready` profile.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). `gi7-tree-release` trims it.
- G3 owes G2 a live review with a person (SC3.1). That is the user's, after G1.
