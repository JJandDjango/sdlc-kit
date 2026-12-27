# Session 285 plan: G3's requirements

**Deliverable:** G3's requirements document, signed, as `docs/features/g3-implementation.md`; on `session-285-g3-requirements`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the requirements interview, after the feature list and before the design.

## 1. The deliverable
One requirements document from `/sdlc:product-specification-interview`, signed in the user's name under the delegation, and its state file.

## 2. Where this sits
The feature list is ruled: `NOTES_g3-feature-list_2026-12-27.md`, issue #374. F1 to F8 are kept. The gate's page is `docs/gates/G3-implementation.md`. G2's requirements, `docs/features/g2-design-architecture.md`, are the model for the form.

## 3. Steps
1. Check that PR #375 (the feature list) is merged. When it is not, merge it on green checks, then merge `main` into this branch.
2. Read the feature list whole. Read the gate's page only where the list names it.
3. Run the interview for the feature `g3-implementation`, the requirements half. Take the recommended answer to each question, from the list.
4. Carry the four changes in ratified text into the document's Decisions: the tests left out of the strict type check, QA running the formatter, the suppression audit at G3 too, the declaration ahead of the stack profile.
5. Sign, commit, move backlog Next 51 to the design, and wrap.

## 4. Where Claude stops for the user
A real concern alone, such as a change to ratified text with no clear winner. At a stop: `loop.py stop`, its timer, `loop.py off`, then the question. On the reply: `loop.py reply`, `loop.py on`. When the timer fires first, the session wraps itself and the loop stays off.

## 5. Where Claude goes on alone
The interview's answers, the signature, the commits, the push, the PR and its merge on green checks, and the wrap.

## 6. What could go wrong
- The word "clean" can mean two things: no finding, or no change in git. Pick one term for each and ratify it at intake.
- F7 changes 133 of 136 Python files. It goes in while no other branch is in flight, and before the first red record is committed: a red record holds a hash of its test file.
- mypy is not installed on this machine. The document names a strict type checker; the design picks it and adds it to the `test` extra.
- F5's rule on edited rule files must let F7 itself add them once.

## 7. Cost
G2's requirements took one session (265) with no team run.

## 8. Not in this session
The design, intake, G1, any code, and the struck features (backlog, Next actions 49).

## 9. Words
- **Inner loop:** edit, format, analyze, compile, unit-test, before a commit.
- **Declaration:** the block of `.sdlc/config.yaml` that names a repository's commands.
- **Suppression:** a comment in the code that turns one rule off, such as `# noqa`.
- **Condition:** one numbered check of a gate, such as G3.1.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`), older than session 284. Trim it in the next release's page unit.
- G3 owes G2 a live review with a person (SC3.1). That is the user's, after the design.
