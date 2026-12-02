# Session 191 plan: the requirements document for a launcher that finds its pane

**Project:** sdlc_development_kit, a spec-first SDLC kit shipped as a Claude Code plugin: gates, task contracts and the agents that build to them.
**Area:** the session loop (kit 0.23.0): a launcher in another herdr pane types `/clear` and `/resume-session` after each wrap.
**Feature:** a launcher that finds its pane: the user no longer types the pane id of the Claude session the launcher watches.
**Unit:** none yet: this session writes the feature's requirements document; the design and the units come later.

## 1. The deliverable

`docs/features/{id}.md` (proposed id `launcher-finds-pane`), with the request half signed by the PO seat, in a commit on this branch and a draft PR stacked on #203.

## 2. Where this sits

Backlog Next 39, put ahead of Next 37's sb3 by the user on 2026-12-01. Today the user starts the launcher with a pane id typed by hand. In session 190 Claude had moved from pane `w9:p1` to `w9:pW`; the launcher, started in `w9:p1` with the old id, watched its own pane and left the sentinel waiting, with no line printed. This branch comes from `session-189-sb2-sidebar-stops`, whose launcher the feature changes.

## 3. The steps

1. Branch, this plan, commit. Done.
2. The interview by `/sdlc:product-specification-interview`: the opening (id, origin, title, seat, materials), then the request half one question at a time (Statement to Gherkin). The backlog entry's three candidates are offered as material, never as answers.
3. The checks before signing (P1 to P7), the PO seat's signature, the output step.
4. Commit, push, draft PR on #203, take `plan.md` out in the last commit, wrap by the loop's rules.

## 4. Where Claude stops for the user

Every interview question and the signature. In this loop each one is a stop: an issue, a 55-minute timer and a notification first.

## 5. Where Claude goes on alone, and by what rule

Writing each answered section into the document, the checks, the commits, the push and the draft PR: the signed documents are the gate (`CONTRIBUTING.md`, Delegation).

## 6. Rulings needed

Each interview answer and the request half's signature.

## 7. What could go wrong, already ruled

- No reply in 55 minutes: the loop's self-wrap; the issue stays open under Waiting on you.
- Claude drafts a section from its own reading of the candidates: a section is drafted only from the user's words, each candidate citing its source.
- Past 20% of the context at a natural stop: wrap with the state file naming the step to resume at.

## 8. This session's cost, with its basis

No agent tokens: the interview runs in the main session. No metrics row measures an interview session; session 179's interview of session-loop-sidebar ran without agents.

## 9. Not in this session

- The design document, intake, G1 and the build.
- Next 37's sb3.

## 10. Words

- **launcher**: `herdr/herdr_loop.py`, run in a second herdr pane; it waits for the session's sentinel and types `/clear` and `/resume-session` into the Claude pane.
- **pane id**: herdr's name for a pane, such as `w9:p1`; each pane's process sees its own as `HERDR_PANE_ID`.
- **sentinel**: the file a wrap writes last, which tells the launcher to restart the session.
- **stop**: a question to the user in a loop; it files a `needs-ruling` issue and sets a 55-minute timer before the self-wrap.
- **PO seat**: the person who answers and signs the request half of the document.
