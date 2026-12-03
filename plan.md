# Session 197 plan: the requirements document for a planned wrap inside a unit

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.24.0) and run-restart (kit 0.22.0): a launcher restarts the session after each wrap, and `/sdlc execute` restarts a stopped or abandoned unit run.
**Feature:** a planned wrap inside a unit: a run that a session leaves by its own wrap restarts at its task without asking.
**Unit:** none yet: this session writes the feature's requirements document; the design and the units come later.

## 1. The deliverable

`docs/features/{id}.md` (proposed id `planned-wrap`), with the request half signed by the PO seat, in a commit on this branch and a draft PR on main.

## 2. Where this sits

Backlog Next 38, queued by the user on 2026-12-01 for right after 0.24.0, which shipped today (PR #225 merged). Today `skills/sdlc/flows/restart.md` R1 reads a run its session left by a wrap as `abandoned` and asks `Restart at {task}?`, so a loop stops at each wrap inside a unit. run-restart's signed SC5 ("on the user's word") and its non-goal "A restart without the user's answer" (`docs/features/run-restart.md:48` and `:56`) require that question, so this feature changes a signed document and starts with the user's interview. A run that stopped on a question, an error or a third failed round still waits for the user, and so does a run whose session died.

## 3. The steps

1. Branch, this plan, the two backlog lines (Next 41, Next actions 31), commit. Done.
2. The interview by `/sdlc:product-specification-interview`: the opening (id, origin, title, seat, materials), then the request half one question at a time, each with a drafted answer citing its source.
3. The checks before signing, the PO seat's signature, the output step.
4. Commit, push, draft PR on main, take `plan.md` out in the last commit, wrap.

## 4. Where Claude stops for the user

Every interview question and the signature. The loop is off, so a stop is an ordinary question: no issue, no timer.

## 5. Where Claude goes on alone, and by what rule

Writing each answered section into the document, the checks, the commits, the push and the draft PR: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

Each interview answer, how the new document stands to run-restart's SC5 and non-goal, and the request half's signature.

## 7. What could go wrong, already ruled

- Claude drafts a section from its own reading: each drafted answer cites the user's words or the material it came from.
- "Go with your recommendations": Claude drafts through to the signature, notes the delegation in the document's Notes, and shows every unseen part at the signature question; it never signs for the seat.
- Past 20% of the context at a natural stop: wrap with the state file naming the step to resume at.

## 8. This session's cost, with its basis

No agent tokens: the interview runs in the main session, as session 191's did for launcher-finds-pane.

## 9. Not in this session

- The design document, intake, G1 and the build.
- Next 40 (launcher-finds-pane's design) and Next 41 (the self-pin with no click).

## 10. Words

- **unit**: one buildable slice of a feature's contract; `/sdlc execute` runs it as tasks (write tests, prove red, make green, grade).
- **run**: one `/sdlc execute` of a unit; its state is on disk so a fresh session can restart it.
- **wrap**: a session's close: commit, push, then the sentinel the launcher reads.
- **abandoned**: a run whose task file stands with no stop record, as when its session ended mid-task.
- **stopped**: a run that ended on a question, an error or a third failed round, with a stop record holding why.
- **PO seat**: the person who answers and signs the request half of the document.
