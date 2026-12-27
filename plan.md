# Session 286 plan: G3's design

**Deliverable:** G3's design document, signed, as `docs/features/g3-implementation.design.md`; on `session-286-g3-design`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the design interview, after the signed requirements and before intake.

## 1. The deliverable
One design document from `/sdlc:product-specification-interview g3-implementation design`, signed in the user's name under the delegation, and its state file.

## 2. Where this sits
The requirements are signed at r3: `docs/features/g3-implementation.md` (PR #376). G2's design, `docs/features/g2-design-architecture.design.md`, is the model for the form.

## 3. Steps
1. Check that PR #376 is merged. When it is not, merge it on green checks, then merge `main` into this branch.
2. Read the requirements whole, and G2's design by section, never whole.
3. Settle the six open questions of the requirements (section 6 below) by a short trial each, before the units are drawn.
4. Run the design interview. Take the recommended answer to each question.
5. Draw the units in the list's order: F1 and F2, then F7, then F3 and F4, then F5, then F6 with the annotations, then F8 with the release.
6. Write the threat model of `declared-commands`, or name the unit that does: the scope holds files of that trust boundary (`specs/boundaries.yaml`).
7. Sign, commit, move backlog Next 51 to intake, and wrap.

## 4. Where Claude stops for the user
A real concern alone, such as a change to ratified text with no clear winner. At a stop: `loop.py stop`, its timer, then the question. On the reply: `loop.py reply`.

## 5. Where Claude goes on alone
The interview's answers, the signature, the commits, the push, the PR and its merge on green checks, and the wrap.

## 6. What could go wrong
- About 100 Python files that git does not track stand in the receipt folders and `.claude/`. A whole-tree tool reads them unless its pin or its command leaves them out.
- Each release edits `pyproject.toml`. A pin inside it makes each release unit fail SC4.2, so the pins want files of their own.
- A construct inside a string is no suppression: this feature's own tests will hold `# noqa` in strings.
- mypy is not installed on this machine. Try the candidates in a virtual environment in the scratchpad, never in the base Python.
- The format commit's sha goes in `.git-blame-ignore-revs`: a squash merge would change it, so that PR merges by a merge commit.

## 7. Cost
Session 285 wrote the requirements in one session with no team run, and passed 200K tokens: most of it was reading. Read by section.

## 8. Not in this session
Intake, G1, the live `/sdlc g2` review, any code, and the struck features (backlog, Next actions 49).

## 9. Words
- **Verify command:** a declared command that reads the code, changes no file and exits 0 when the code passes.
- **Pin:** a tool's version and settings, committed in the repository.
- **Clean run:** one run of `g3-check` for a unit in which all three conditions pass.
- **Suppression:** a comment or attribute that turns a rule off at one place, such as `# noqa`.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). Trim it in the next release's page unit.
- G3 owes G2 a live review with a person (SC3.1). That is the user's, after the design and intake.
