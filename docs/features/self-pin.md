| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-14 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The request half, in progress. PO seat: Johnathan Hyden |
| 2026-12-14 | Johnathan Hyden | r2: Measured: the checks before signing, on the request half: 44 findings (CL006 40, CL008 4); ready checks 1 to 8: 1 OPEN |
| 2026-12-14 | Johnathan Hyden | r3: The request half finished: 11 sections written, 1 OPEN |
| 2026-12-14 | Johnathan Hyden | r4: Signed: request half. The PO seat signs r3 |
| 2026-12-14 | intake | r5: Parked: OPEN: Ready check 4: the standing line "No new authorizations are added." does not hold: the self-pin needs a credential that opens and merges its PR (Decision 4); the first line bounds it. |
| 2026-12-15 | Johnathan Hyden | r6: Measured: the checks before signing, on the request half: 44 findings (CL006 40, CL008 4); ready checks 1 to 8: 0 OPEN |
| 2026-12-15 | Johnathan Hyden | r7: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-15 | Johnathan Hyden | r8: Signed: request half. The PO seat signs r7 |
| 2026-12-16 | intake | r9: Ready: contract `self-pin` validates ready-green, derived from r7; the PO seat (Johnathan Hyden) signed the request half at r7 (r8) |
| 2026-12-16 | Johnathan Hyden | r10: G1.3 items 7 and 8: the first non-goal also names closing an older self-pin PR, deleting its branch and filing the `needs-ruling` issues; SC3.1 and SC3.2 join as SC3.1, and SC3.2 is now a run that fails before its PR merges, with its message and scenario, so SC3 keeps three checks; the Description says so |
| 2026-12-16 | Johnathan Hyden | r11: Measured: the checks before signing, on the request half: 56 findings (CL006 49, CL008 7); ready checks 1 to 8: 0 OPEN |
| 2026-12-16 | Johnathan Hyden | r12: The request half finished: 11 sections written, 0 OPEN |
| 2026-12-16 | Johnathan Hyden | r13: Signed: request half. The PO seat signs r12 |
| 2026-12-16 | intake | r14: Ready: contract `self-pin` validates ready-green, derived from r12; the PO seat (Johnathan Hyden) signed the request half at r12 (r13) |

# self-pin - The self-pin PR opens and merges with no click

`sdlc_development_kit` · seat: PO Johnathan Hyden · contract: `self-pin`, draft · PR: none · merge SHA: none

## Statement

`[PO seat · authored]`

As the kit's maintainer, I want the self-pin PR to open and merge with no click from me after I push a release tag, so that the kit's own workflow and usage page read the new tag on main while `test` and `contracts` still gate every merge.

## Description

`[PO seat · authored]`

When the user pushes a release tag, a workflow in the kit's own repo moves each pin from the pinned tag to the new tag on a new branch, opens the self-pin PR into main and turns on auto-merge for it. `test` and `contracts` run on that PR as on any PR, and main's ruleset merges it when both pass, with no click. A check that fails leaves the PR open and unmerged, and an open `needs-ruling` issue names it, so the next session's `/cairn status` shows it under Waiting on you. A pinned file with no pin in it opens no PR and files the same kind of issue, and so does a run that fails before its PR merges. A tag that is not a release tag, a tag not newer than the pinned tag, or a tag every pin already reads opens nothing, and the run says why in one line. The self-pin PR changes the pin lines alone: the release PR closes its own backlog Next. Today Claude opens the self-pin PR by hand and the user merges it by a click (PR #243).

## Background

`[PO seat · authored]`

After each release the kit pins its own CI and its usage page to the new tag through a self-pin PR, the last step of the release recipe (`CONTRIBUTING.md:10`). Claude opens it by hand and the user merges it by a click; the diff is two lines (PR #243, kit 0.25.0). In session 197 the user asked: "Are self pin PRs worth my time?" Backlog Next 41 records the answer: a workflow on the tag push. Two facts shape it. A PR that the workflow's own `GITHUB_TOKEN` opens starts no workflow, so `test` and `contracts` would never run and the PR would never merge. And the repo's Actions token is read-only and may not open PRs today (`default_workflow_permissions: read`, `can_approve_pull_request_reviews: false`, read on 2026-12-14).

### Existing behavior touched

- The release recipe ends with a self-pin through its own PR, which Claude opens by hand and the user merges by a click. (`CONTRIBUTING.md:10`; PR #243)
- The kit's own CI installs the kit at the newest release tag. (`.github/workflows/sdlc.yml:20`)
- The usage page's `uv` example installs the kit at the same tag. (`docs/usage/restricted-environments.md:40`)
- The user holds each release and tag and the work PR's merge. (`CONTRIBUTING.md:20`)
- main's `protect-main` ruleset requires a PR and the `test` and `contracts` checks, with no bypass actor, and the repo allows auto-merge. (ruleset 19781346 and the repo's `allow_auto_merge`, read by `gh api` on 2026-12-14)

## Success criteria

`[PO seat · authored]`

- SC1: Within 30 minutes of a release tag push, a self-pin PR into main is open that moves each pin from the pinned tag to the new tag and changes no other line.
- SC2: The self-pin PR merges into main with no click from the user once `test` and `contracts` pass on it, under main's ruleset as it stands.
- SC3: A self-pin that cannot finish merges nothing, and the next session's `/cairn status` lists it under Waiting on you.
- SC4: A tag that is not a release tag, is not newer than the pinned tag, or every pin already reads opens no PR, and the run says why in one line.

## Non-goals

`[PO seat · authored]`

- No authorization beyond what the self-pin needs: push its branch, open the self-pin PR and turn on auto-merge for it, close an older self-pin PR and delete its branch, and file its `needs-ruling` issues.
- No change to main's ruleset and no bypass of it.
- No other release step runs by itself: the release PR's merge, the tag and the CHANGELOG stay as today.
- No self-pin in a consumer repo: `/sdlc init` scaffolds no such workflow, and a consumer moves its own pins.
- No backlog or CHANGELOG line in the self-pin PR: the release PR closes its own Next.

## Prerequisites

`[PO seat · authored]`

- main's `protect-main` ruleset requiring `test` and `contracts`, and auto-merge allowed on the repo (2026-11-30): exists.
- A credential the self-pin workflow may use to open a PR whose `test` and `contracts` run, and to turn on auto-merge for it: a token as a repo secret, or the repo's Actions setting that lets workflows open PRs with the checks started by the workflow. The design picks; the user makes it: missing (owner: the user).

## Acceptance criteria

`[PO seat · authored]`

### Checks

- SC1.1: verify that a push of a release tag newer than the pinned tag opens, within 30 minutes, one PR into main whose diff moves the pin in `.github/workflows/sdlc.yml` and the pin in `docs/usage/restricted-environments.md` from the pinned tag to the new tag.
- SC1.2: verify that the self-pin PR's diff changes no line but the pins, and leaves `CHANGELOG.md` and the backlog as they stand.
- SC1.3: verify that the self-pin PR's title reads `Self-pin: the kit's own workflow and usage page take the {tag} tag` and its body names the tag and the commit the tag points at.
- SC2.1: verify that `test` and `contracts` start on the self-pin PR's head commit with no action from the user.
- SC2.2: verify that the self-pin PR merges into main with no action from the user once both checks pass on its head commit.
- SC2.3: verify that main's ruleset is unchanged, with no bypass actor added, and that the workflow turns on auto-merge for no PR but the self-pin PR it opened.
- SC3.1: verify that a self-pin PR on which `test` or `contracts` fails is not merged and stays open, and that an open issue labelled `needs-ruling`, titled `Self-pin {tag}: {check} failed on PR #{n}`, names the PR, and `/cairn status` lists it under Waiting on you.
- SC3.2: verify that a run for a tag of the form `v{major}.{minor}.{patch}` that fails before its self-pin PR merges, at the credential, at a git or GitHub call, or at a merge that does not come, opens an issue labelled `needs-ruling`, titled `Self-pin {tag}: the run failed`, that links the run, and `/cairn status` lists it under Waiting on you.
- SC3.3: verify that a pinned file that holds no pin opens no PR and opens an issue labelled `needs-ruling`, titled `Self-pin {tag}: {file} holds no pin; no PR opened.`
- SC4.1: verify that a pushed tag not of the form `v{major}.{minor}.{patch}` opens no PR and no issue, and the run shows `Self-pin: {tag} is not a release tag; no PR opened.`
- SC4.2: verify that a release tag not newer than the pinned tag opens no PR and no issue, and the run shows `Self-pin: {tag} is not newer than the pinned {pin}; no PR opened.`
- SC4.3: verify that a release tag every pin already reads opens no PR and no issue, and the run shows `Self-pin: every pin already reads {tag}; no PR opened.`

Regression checks for Existing behavior touched, in its order: SC1.1; SC1.1; SC1.1; SC2.3; SC2.3.

### Error messages, verbatim

- SC1.3: `Self-pin: the kit's own workflow and usage page take the {tag} tag`
- SC3.1: `Self-pin {tag}: {check} failed on PR #{n}`
- SC3.2: `Self-pin {tag}: the run failed`
- SC3.3: `Self-pin {tag}: {file} holds no pin; no PR opened.`
- SC4.1: `Self-pin: {tag} is not a release tag; no PR opened.`
- SC4.2: `Self-pin: {tag} is not newer than the pinned {pin}; no PR opened.`
- SC4.3: `Self-pin: every pin already reads {tag}; no PR opened.`

SC1.3's title is the one the hand-made self-pin PRs carry (PR #243); the other six lines are new.

## Decisions and open questions

`[PO seat · authored]`

1. Decided (the PO seat, at the opening): a new feature, not a bug fix: today's self-pin PR works and only needs the user's click.
2. Decided (on Claude's recommendation): the user's push of a release tag is the user's word for its self-pin PR, so the workflow turns on auto-merge for that PR alone; every other PR's merge stays the user's click (`CONTRIBUTING.md:20`).
3. Decided (on Claude's recommendation): the pins are the install lines in the named pinned files, never a repo-wide search: `CHANGELOG.md:407` names `v0.16.0` as history and stays.
4. Decided (on Claude's recommendation): the standing non-goal "No new authorizations are added" does not hold: the self-pin needs a credential that opens and merges its PR. The first non-goal bounds it to that.

## Notes

`[PO seat · authored]`

- Material (from backlog Next 41): the user's question in session 197, "Are self pin PRs worth my time?"; `CONTRIBUTING.md:10` and `:20`; PR #243 (`cb88c21`); the two pins; the Actions token setting and ruleset 19781346, read by `gh api` on 2026-12-14.
- For the design: a token as a repo secret (a fine-grained token, which expires, or a GitHub App token), or the repo's Actions setting that lets workflows open PRs, with the workflow starting `test` and `contracts` itself (a `GITHUB_TOKEN` may start a `workflow_dispatch` run). Under the second, `contracts` skips its scope check, which runs only on `pull_request`.
- For the design: an open self-pin PR of an older tag when a newer release tag arrives.
- Out of scope, for the design: consumer repos and their pins; `CHANGELOG.md` and the receipts, whose lines name older tags as history.
- `pin` keeps its ratified sense (`specs/vocabulary/pin.yaml`): a tool's version and settings, committed in the repository. The kit's install line at a tag is one. The draft check's CL014 found the collision; the draft term was dropped.
- From the title on (O3 to Q15), the PO seat took Claude's recommendation on each answer: "New feature, go with all of your recommendations" (2026-12-14).
- Session 228's way back to Non-goals and Acceptance criteria (G1.3 items 7 and 8, stop #263) was drafted by Claude on that standing word and shown whole at the signature.

## Appendix

### Gherkin

`[PO seat · derived from r12]`

```gherkin
Scenario: SC1.1 A release tag opens the self-pin PR
  Given the pins read the pinned tag
  When the user pushes a newer release tag
  Then within 30 minutes one PR into main is open
  And its diff moves both pins from the pinned tag to the new tag

Scenario: SC1.2 The self-pin PR touches the pins alone
  Given an open self-pin PR
  When its diff is read
  Then it changes no line but the pins
  And CHANGELOG.md and the backlog stand as they were

Scenario: SC1.3 The self-pin PR names its tag
  Given a self-pin PR opened for a release tag
  When its title and body are read
  Then the title reads "Self-pin: the kit's own workflow and usage page take the {tag} tag"
  And the body names the tag and the commit it points at

Scenario: SC2.1 The checks start by themselves
  Given a self-pin PR just opened
  When no one acts on it
  Then test and contracts start on its head commit

Scenario: SC2.2 The self-pin PR merges by itself
  Given a self-pin PR whose test and contracts pass on its head commit
  When no one acts on it
  Then it merges into main

Scenario: SC2.3 Nothing else merges by itself
  Given the self-pin workflow has run
  When main's ruleset and the open PRs are read
  Then the ruleset is unchanged, with no bypass actor added
  And no PR but the self-pin PR has auto-merge turned on by the workflow

Scenario: SC3.1 A failed check blocks the merge and waits on the user
  Given a self-pin PR on which test or contracts fails
  When the checks finish
  Then the PR is not merged and stays open
  And an open needs-ruling issue titled "Self-pin {tag}: {check} failed on PR #{n}" names the PR
  And the next session's /cairn status lists it under Waiting on you

Scenario: SC3.2 A failed run waits on the user
  Given a self-pin run for a tag of the form v{major}.{minor}.{patch}
  When the run fails before its self-pin PR merges
  Then an open needs-ruling issue titled "Self-pin {tag}: the run failed" links the run
  And the next session's /cairn status lists it under Waiting on you

Scenario: SC3.3 A pinned file with no pin waits on the user
  Given a pinned file that holds no pin
  When the user pushes a release tag
  Then no PR opens
  And a needs-ruling issue titled "Self-pin {tag}: {file} holds no pin; no PR opened." is open

Scenario: SC4.1 A tag that is not a release tag opens nothing
  Given a pushed tag not of the form v{major}.{minor}.{patch}
  When the self-pin workflow runs
  Then no PR and no issue open
  And the run shows "Self-pin: {tag} is not a release tag; no PR opened."

Scenario: SC4.2 An older tag opens nothing
  Given a release tag not newer than the pinned tag
  When the self-pin workflow runs
  Then no PR and no issue open
  And the run shows "Self-pin: {tag} is not newer than the pinned {pin}; no PR opened."

Scenario: SC4.3 A tag already pinned opens nothing
  Given pins that already read the pushed release tag
  When the self-pin workflow runs
  Then no PR and no issue open
  And the run shows "Self-pin: every pin already reads {tag}; no PR opened."
```

### Terms

`[PO seat · authored]`

- **release tag**: an annotated tag of the form `v{major}.{minor}.{patch}` at the merge commit of a release PR.
- **pinned file**: a file of the kit's own repo named as holding a pin of the kit's own version, a line that installs the kit from its git URL at a tag: today `.github/workflows/sdlc.yml` and `docs/usage/restricted-environments.md`.

`pin` keeps its ratified sense (`specs/vocabulary/pin.yaml`): a tool's version and settings, committed in the repository. The kit's install line at a tag is one.
- **self-pin PR**: the PR after a release that moves each pin from the pinned tag to the new release tag.
