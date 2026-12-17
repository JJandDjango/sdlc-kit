| Revision Date | Revised By | Changes Made |
| :-: | :-: | :-- |
| 2026-12-14 | Johnathan Hyden | r1: Created through /sdlc:product-specification-interview. The design, in progress, against requirements r3. Engineer seat: Johnathan Hyden |
| 2026-12-14 | Johnathan Hyden | r2: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-14 | Johnathan Hyden | r3: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-14 | Johnathan Hyden | r4: Signed: solution half. The engineer seat signs r3 |
| 2026-12-14 | intake | r5: Parked: OPEN: Ready check 4: the standing line "No new authorizations are added." does not hold: the self-pin needs a credential that opens and merges its PR (Decision 4); the first line bounds it. |
| 2026-12-16 | Johnathan Hyden | r6: Confirmed against requirements r7 |
| 2026-12-16 | Johnathan Hyden | r7: Signed: solution half. The engineer seat signs r6 |
| 2026-12-16 | Johnathan Hyden | r8: Units: `sp1-read-pins` joins SC4.2 and SC4.3 with `+`, so its four checks fit a contract unit's three sketch entries |
| 2026-12-16 | Johnathan Hyden | r9: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-16 | Johnathan Hyden | r10: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-16 | Johnathan Hyden | r11: Signed: solution half. The engineer seat signs r10 |
| 2026-12-16 | intake | r12: Ready: contract `self-pin` validates ready-green, derived from r10, against requirements r7; the engineer seat (Johnathan Hyden) signed the solution half at r10 (r11) |
| 2026-12-16 | Johnathan Hyden | r13: Confirmed against requirements r12 |
| 2026-12-16 | Johnathan Hyden | r14: G1.3 items 7 and 8: the App's token also closes an older self-pin PR and deletes its branch; a last workflow step files SC3.2's issue when the run fails, for a tag of the release form alone; Scope, Interfaces, Sources, Constraints, Units, Risks and cost, Decisions and Links out |
| 2026-12-16 | Johnathan Hyden | r15: Measured: the checks before signing, on the solution half: 0 findings; Scope against the release unit's paths: covered; ready checks 11 to 15: 0 OPEN |
| 2026-12-16 | Johnathan Hyden | r16: The solution half finished: 12 sections written, 0 OPEN |
| 2026-12-16 | Johnathan Hyden | r17: Signed: solution half. The engineer seat signs r16 |
| 2026-12-16 | intake | r18: Ready: contract `self-pin` validates ready-green, derived from r16, against requirements r12; the engineer seat (Johnathan Hyden) signed the solution half at r16 (r17) |

# self-pin - The self-pin PR opens and merges with no click

`sdlc_development_kit` · seat: engineer Johnathan Hyden · requirements: `docs/features/self-pin.md` · contract: `self-pin`, draft · PR: none · merge SHA: none

## Proposed solution

`[Engineer seat · authored]`

### Scope

- `.github/workflows/self-pin.yml` (new): the workflow. It runs on every tag push, takes the App's token, runs the script, and files SC3.2's issue when the run fails.
- `.github/scripts/self_pin.py` (new): the script. It reads the tag and the pins, moves the pins on a new branch, opens the self-pin PR, turns on auto-merge, watches `test` and `contracts`, and files the issues. Its module docstring holds the App's one-time setup.
- `tests/test_self_pin.py` (new): the automated checks, through a fake `run` for git and gh.
- `.github/workflows/sdlc.yml`: its pin line, moved by each self-pin PR under `Contract: self-pin`. The build leaves the file as it is; the path stands here so the self-pin commit's trailer covers it (`docs/usage/restricted-environments.md` is under `docs/`, a free path).
- `CONTRIBUTING.md`: the release line (`:10`) and the user's holds (`:20`): the self-pin PR opens and merges itself after the user's tag.
- `CHANGELOG.md`, `pyproject.toml`, `skills/sdlc/init.py`: kit 0.25.1, from `sp3-watch-checks`.

### Out of scope

- Consumer repos (the engine, deadlock-mod) and their pins: from the requirements, confirmed.
- `CHANGELOG.md`'s history lines and the receipts, whose lines name older tags: from the requirements, confirmed. The release unit adds 0.25.1's entry alone.
- `.github/workflows/ci.yml` and `.github/workflows/sdlc.yml`: triggers and jobs unchanged; the App's PR starts both as any PR does.
- main's ruleset 19781346 and the repo's Actions settings: read, never written.
- The consumer scaffold: `/sdlc init` writes no self-pin workflow (non-goal 4); `skills/sdlc/init.py` changes its version alone.
- `docs/backlog.md`: the self-pin PR never touches it.
- `taskcontract/scope_check.py` and `/cairn status`: unchanged; they read the trailer and the `needs-ruling` label as today.

### Interfaces

The workflow, `.github/workflows/self-pin.yml`:

```yaml
name: self-pin
on:
  push:
    tags: ["**"]          # every tag, so SC4.1's line shows for any tag
permissions:              # the run's GITHUB_TOKEN: reads and issues
  contents: read
  pull-requests: read
  checks: read
  issues: write
concurrency:
  group: self-pin
  cancel-in-progress: false
jobs:
  self-pin:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - id: app
        uses: actions/create-github-app-token@v2
        with:
          app-id: ${{ vars.SELF_PIN_APP_ID }}
          private-key: ${{ secrets.SELF_PIN_APP_KEY }}
      - uses: actions/checkout@v4
        with:
          ref: main
          fetch-depth: 0
          token: ${{ steps.app.outputs.token }}
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: python .github/scripts/self_pin.py "$GITHUB_REF_NAME"
        env:
          GH_TOKEN: ${{ github.token }}
          SELF_PIN_TOKEN: ${{ steps.app.outputs.token }}
          SELF_PIN_BOT: ${{ steps.app.outputs.app-slug }}[bot]
      - if: ${{ failure() || cancelled() }}   # SC3.2: the run failed; no checkout, so a failed token step still files it
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          TAG: ${{ github.ref_name }}
          RUN: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
        run: |
          [[ "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 0
          gh issue create --label needs-ruling --title "Self-pin $TAG: the run failed" --body "The self-pin run for $TAG failed before its PR merged. Run: $RUN."
```

The script's lines in the run's log, in the order a run can reach them:

```
Self-pin: v0.25.1-rc1 is not a release tag; no PR opened.                       (SC4.1, exit 0)
Self-pin v0.25.1: docs/usage/restricted-environments.md holds no pin; no PR opened. (SC3.3, issue filed, exit 0)
Self-pin: every pin already reads v0.25.1; no PR opened.                        (SC4.3, exit 0)
Self-pin: v0.24.3 is not newer than the pinned v0.25.0; no PR opened.           (SC4.2, exit 0)
Self-pin: PR #250 opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on.
Self-pin: PR #250 is open for v0.25.1; watching it again.                       (a rerun for the same tag)
Self-pin: PR #249 closed; superseded by #250.                                   (an older self-pin PR)
Self-pin v0.25.1: contracts failed on PR #250                                   (SC3.1, issue filed, exit 0)
Self-pin: test and contracts passed on PR #250.
Self-pin: PR #250 merged.                                                       (exit 0)
Self-pin: PR #250 passed its checks but did not merge in 5 minutes.             (exit 1; SC3.2's issue)
Self-pin: git push failed (exit 128): {the last line of its stderr}             (any git or gh failure, exit 1; SC3.2's issue)
```

Edges: both checks failed reads `test and contracts failed`; a check with no result after 25 minutes reads as failed. The script prints SC4.1's line before it uses either token; the workflow's token step still runs first (see Risks and cost). A run that fails, at the token step, a git or gh call or the merge wait, reaches the last step, which files SC3.2's issue for a tag of the form `v{major}.{minor}.{patch}` and does nothing for any other tag (SC4.1).

The self-pin PR: head `self-pin/v0.25.1`, base `main`, one commit, merge method merge commit.

```
Title:  Self-pin: the kit's own workflow and usage page take the v0.25.1 tag
Body:   The v0.25.1 tag points at 1a2b3c4d5e6f. This PR moves each pin from v0.25.0 to v0.25.1:
        - .github/workflows/sdlc.yml
        - docs/usage/restricted-environments.md
        Opened by the self-pin workflow: https://github.com/JJandDjango/sdlc-kit/actions/runs/{id}. Auto-merge is on; test and contracts gate it.
Commit: author {app-slug}[bot]; message the title, the body's first line, then
        Contract: self-pin
        Theory: a release tag is the user's word for its self-pin, so the kit's own CI and usage page take the tag every consumer pins to.
```

An older self-pin PR, closed with the App's token and its branch deleted, carries one comment:

```
Superseded by #250 (v0.25.1).
```

The issues, labelled `needs-ruling`, filed with the run's `GITHUB_TOKEN`, the first two by the script and the third by the workflow's last step:

```
Title: Self-pin v0.25.1: contracts failed on PR #250
Body:  PR #250 stays open and unmerged. Run: {run url}.

Title: Self-pin v0.25.1: docs/usage/restricted-environments.md holds no pin; no PR opened.
Body:  No line in the file installs the kit from its git URL at a tag. Run: {run url}.

Title: Self-pin v0.25.1: the run failed
Body:  The self-pin run for v0.25.1 failed before its PR merged. Run: {run url}.
```

The user's one-time setup, in the script's docstring and named by `CONTRIBUTING.md`: a GitHub App with no webhook, installed on `JJandDjango/sdlc-kit` alone, with Contents, Workflows and Pull requests read and write and Metadata read; its id in the repo variable `SELF_PIN_APP_ID`, its private key in the repo secret `SELF_PIN_APP_KEY`.

No endpoint table.

### Sources

| Fact | Read from | When two disagree |
| :-- | :-- | :-- |
| The pushed tag | `GITHUB_REF_NAME`, the script's one argument | One source |
| A release tag | the name against `v{major}.{minor}.{patch}`; `git cat-file -t` reads `tag` (annotated); `git merge-base --is-ancestor {tag} origin/main` (on main) | All three must hold; any one failing reads as not a release tag (SC4.1) |
| The commit the tag points at | `git rev-list -n 1 {tag}` | One source |
| The pinned files | the script's list: `.github/workflows/sdlc.yml`, `docs/usage/restricted-environments.md` (the Terms' pinned file) | One source; a pinned file is added by a change to the list |
| A pin and the tag it reads | each line of a pinned file on `origin/main` that holds `git+https://github.com/{GITHUB_REPOSITORY}.git@v{major}.{minor}.{patch}` | Pins that read different tags: the newest is the pinned tag for SC4.2's line, and every pin older than the pushed tag moves |
| Newer | the three numbers compared in order | One source |
| An open self-pin PR | `gh pr list --state open --json number,headRefName`, head `self-pin/v{major}.{minor}.{patch}` | The same tag: watched again, never a second PR; an older tag: closed |
| A check's result | `gh pr checks {n} --required --json name,bucket`, every 30 seconds | gh lists a rerun's newest result, which wins; no result after 25 minutes reads as failed |
| The PR merged | `gh pr view {n} --json state` | One source |
| Auto-merge turned on (SC2.3) | in the tests, the PR number of each `gh pr merge --auto` call; live, `gh pr list --json number,autoMergeRequest` | One source each |
| main's ruleset (SC2.3) | `gh api repos/JJandDjango/sdlc-kit/rulesets/19781346`, read by the receipt; the workflow never reads or writes it | One source |
| An issue waits on the user (SC3.1 to SC3.3) | the `needs-ruling` label on an open issue, read by `/cairn status` | One source |
| The run failed (SC3.2) | the workflow's last step, `if: failure() || cancelled()`, with the tag tested against `v{major}.{minor}.{patch}` | One source; a run the script ends with exit 0 (SC3.1, SC3.3, SC4.1 to SC4.3, merged) files no SC3.2 issue |
| The credentials | the App's token from `actions/create-github-app-token`; the run's `GITHUB_TOKEN` | Branch and PR writes use the App's token; issues and reads use `GITHUB_TOKEN` |

### Constraints

- Standard library only. git and gh run by argument lists, never a shell, through one `run` seam, with `sleep` and `clock` seams for the watch, so the tests need no network.
- Every refusal (SC4.1 to SC4.3) comes before any write: no branch, PR or issue. SC3.3 files its issue and writes nothing else.
- The App's token pushes the branch, opens the PR, turns on auto-merge, and closes an older self-pin PR and deletes its branch, and does nothing else (the first non-goal). The run's `GITHUB_TOKEN` (contents, pull requests and checks read; issues write) reads and files the issues, SC3.2's from the workflow's last step with no checkout.
- Auto-merge turns on only for the PR number the run opened, or found open for its own tag (SC2.3).
- The commit changes the pin lines alone: each pin's tag is replaced in place, and no other byte moves (SC1.2).
- The self-pin commit carries `Contract: self-pin`, and self-pin's contract scope names `.github/workflows/sdlc.yml`, so the PR's scope check reads no SC002.
- One run at a time (the `self-pin` concurrency group, no cancel). The job ends within 40 minutes: the watch takes up to 25, the merge wait up to 5.
- The merge method is a merge commit, the kit's release shape.
- The ruleset and the repo's settings are read, never written.

### Units

| Unit | Checks | Done means | Tests by check id and kind | Retirements |
| :-- | :-- | :-- | :-- | :-- |
| `sp1-read-pins` | SC4.1, SC4.2+SC4.3, SC3.3 | The workflow reads the pin in each pinned file. For a tag that is not a release tag, the workflow shows its line and opens nothing. The workflow also opens nothing when the tag is not later than the pin, or each pin reads it. When a pinned file has no pin, the workflow opens a needs-ruling issue. | SC4.1 to SC4.3 and SC3.3 automated in `tests/test_self_pin.py` through a fake `run` | none: new files |
| `sp2-open-pr` | SC1.1+SC1.2, SC1.3, SC2.3 | The workflow changes each pin to the new tag on a new branch and opens the self-pin PR into main. The workflow sets that PR, and no other PR, to merge when its checks pass. The workflow closes a self-pin PR of a tag before the new tag. | SC1.1 to SC1.3 and SC2.3 automated in the same file: the diff, the title, the body, and the PR number of each gh call | none: new code |
| `sp3-watch-checks` | SC2.1+SC2.2, SC3.1, SC3.2 | On each tag push, the workflow runs as the App. When test or contracts does not pass on the self-pin PR within a 25-minute window, the PR stays open. Then a needs-ruling issue names the PR. When the run stops on an error before the PR merges, the workflow opens a needs-ruling issue that names the run. | SC3.1 automated on a fake clock (pass, fail, no result); SC3.2 automated: the script's exit 1 on a git or gh failure and on a merge that does not come, and the workflow's last step read and run with a fake gh (its condition, the tag test, the title, the token); the workflow file read by the same tests (every tag, the permissions, the concurrency, the timeout); SC2.1 and SC2.2 a manual receipt: the self-pin run of kit 0.25.1's tag, with its log, the PR's checks, the merge with no click, and the ruleset read again by `gh api`; the release unit: kit 0.25.1 in `CHANGELOG.md`, `pyproject.toml` and `skills/sdlc/init.py` | the hand step of the release recipe, "then a self-pin through its own PR" (`CONTRIBUTING.md:10`); no test pins it |

### Order

`sp1-read-pins`, `sp2-open-pr`, then `sp3-watch-checks`. Every run passes sp1's read and refusals first; sp2 opens the PR from sp1's read; sp3 watches the PR sp2 opens, adds the workflow file and carries the release, whose tag is the live receipt.

## Risks and cost

`[Engineer seat · authored]`

- main's ruleset sets `require_extra_approval_for_unattributed_changes: true` (read 2026-12-14), and GitHub's docs did not name it (searched 2026-12-14). If an App's commit counts as unattributed, the PR waits for an approval: the merge wait's line, a red run and SC3.2's issue show it, and the requirements reopen for that case.
- The App's private key is a long-lived secret. Its holder can push branches and open PRs; main's ruleset still gates every merge. The user rotates it in the App's settings.
- The App's Workflows permission lets its token change any workflow file on a branch it pushes; main's ruleset gates main.
- With no App, every tag push fails red at the token step, before SC4.1's line; a tag of the release form files SC3.2's issue, and the user moves the pins by hand as today.
- A hand edit to a pin line between the tag push and the merge makes the PR conflict: auto-merge waits, and the merge wait's line and SC3.2's issue show it.
- A job that reaches its 40 minutes is cancelled, and GitHub may end it before the last step runs: the watch and the merge wait end by 30 minutes, so only a git or gh call that hangs gets there, and then the red run is the only sign.
- SC2.1 and SC2.2 hold only on GitHub. Their receipt is the first live run, at kit 0.25.1's tag, after the PR merges; Two-Key grades sp3 on the automated tests, and the live receipt follows the merge.
- `actions/create-github-app-token` is GitHub's own action, pinned to its major tag.
- Cost: three units at about 380K to 540K agent tokens each (`docs/session-metrics.md`), about 1.4M in all; the user's one-time App setup, about 10 minutes; one tag push. A self-pin run lasts about 5 minutes: `ci` took 3m01s to 3m28s and `sdlc` 20 to 30 seconds on a PR (measured 2026-12-14).

## Consult cases

`[Engineer seat · authored]`

| Case | Answer | Who was asked | What was decided |
| :-- | :-: | :-- | :-- |
| 1. An ambiguity in the requirements | yes | the engineer seat, on Claude's recommendation ("Me, go with all of your recommendations", 2026-12-14) | A release tag is read in the Terms' whole sense (the form, annotated, on main), and any failure shows SC4.1's line; the newest pin is the pinned tag when pins disagree; a check with no result after 25 minutes reads as failed; both checks failed is one issue naming both |
| 2. More than one solution | yes | the engineer seat, on Claude's recommendation (2026-12-14) | A GitHub App's token, over the Actions setting (`GITHUB_TOKEN` cannot push a change to `.github/workflows/sdlc.yml`, its PR starts no `pull_request` run, and a dispatch skips the scope check) and over a fine-grained token (it expires and acts as the user, so its auto-merge reads as the user's click); the watch inside the run, over a `workflow_run` listener |
| 3. A solution unconventional to the codebase | yes | the engineer seat, on Claude's recommendation (2026-12-14) | The kit's first workflow that writes to the repo, and its first script under `.github/scripts/`, beside the workflow that runs it, since it serves the kit's own repo alone; the tests load it by path, as `tests/test_herdr_start.py` loads `loop.py` |
| 4. A change to a public contract: routes, a gateway definition, events, a schema | no |  |  |

## Decisions and open questions

`[Engineer seat · authored]`

1. The credential: a GitHub App the user makes, installed on this repo alone, with Contents, Workflows and Pull requests read and write and Metadata read; its id in the variable `SELF_PIN_APP_ID`, its key in the secret `SELF_PIN_APP_KEY`. The first non-goal bounds it: push the branch (Workflows, since the branch changes a workflow file), open the PR, turn on auto-merge, close an older self-pin PR and delete its branch.
2. Issues and reads use the run's `GITHUB_TOKEN`, so the App holds only what the first non-goal names.
3. The code: `.github/workflows/self-pin.yml` runs `.github/scripts/self_pin.py`; the tests are `tests/test_self_pin.py`.
4. A release tag: the form, annotated, and on main; else SC4.1's line.
5. Pins that disagree: the newest is the pinned tag; every pin older than the pushed tag moves.
6. The branch `self-pin/{tag}` from main's head; the merge method is a merge commit.
7. A rerun for the same tag finds its open PR and watches it again; never a second PR.
8. An open self-pin PR of an older tag closes, with a comment naming the new PR, and its branch is deleted; an issue it had stays open.
9. The watch reads the checks every 30 seconds for up to 25 minutes; a failed, cancelled or missing check files one issue naming each, and the run exits 0.
10. The merge wait: up to 5 minutes after both checks pass; no merge prints its line and exits 1, and the workflow's last step files SC3.2's issue.
11. The self-pin commit carries `Contract: self-pin`; self-pin's contract scope names `.github/workflows/sdlc.yml`.
12. The release: kit 0.25.1, from `sp3-watch-checks`; its tag's self-pin run is the live receipt of SC1.1, SC2.1 and SC2.2.
13. A run that fails, at the App's token, a git or gh call or the merge wait, files SC3.2's issue from the workflow's last step (`if: failure() || cancelled()`), with the run's `GITHUB_TOKEN` and no checkout, so a failed token step still files it; only a tag of the form `v{major}.{minor}.{patch}` files, so SC4.1's tags file nothing.

## Traceability

### Links out

`[Engineer seat · authored]`

- `docs/features/self-pin.md`: the requirements, signed at r3 (r4), PR #247; last signed at r12 (r13), PR #262
- `docs/backlog.md` Next 41
- PR #243 (`cb88c21`): the last self-pin PR by hand
- `CONTRIBUTING.md:10` and `:20`: the release recipe and the user's holds
- ruleset 19781346: https://github.com/JJandDjango/sdlc-kit/rules/19781346
- `taskcontract/scope_check.py`: SC002 and the free paths
- `specs/session-loop/contract.yaml:35`: `.github/workflows/sdlc.yml` in session-loop's scope
- `.github/workflows/ci.yml`, `.github/workflows/sdlc.yml`
- `actions/create-github-app-token`: https://github.com/actions/create-github-app-token
- GitHub's docs on a workflow that starts another: https://docs.github.com/en/actions/using-workflows/triggering-a-workflow#triggering-a-workflow-from-a-workflow

### Record

`[Intake · derived]`

(none: intake writes the record)

## Notes

`[Engineer seat · authored]`

- Read 2026-12-14 by `gh api`: the Actions settings read `default_workflow_permissions: read` and `can_approve_pull_request_reviews: false`; ruleset 19781346 requires `test` and `contracts` from integration 15368 (GitHub Actions), 0 approvals, no bypass actor, and sets `require_extra_approval_for_unattributed_changes: true`.
- Measured 2026-12-14 by `gh run list`: `ci` 3m01s to 3m28s, `sdlc` 20 to 30 seconds, each on a PR.
- Read: #243's commit (`cb88c21`) names `Contract: launcher-finds-pane` and `Contract: session-loop`. `.github/workflows/sdlc.yml` stands in session-loop's scope, so a commit with no trailer that touches it reads SC002; `docs/` is a free path.
- `GITHUB_TOKEN` carries no Workflows permission, so it cannot push a change to a workflow file. That rules out the Actions setting the requirements' Notes named.
- The draft check first read 17 findings (CL006 14, CL008 3) in the three done-means lines, then 4 (CL010 3, CL006 1); rewritten in dictionary words before the checks before signing.
- From O4 on, the engineer seat took Claude's recommendations: "Me, go with all of your recommendations" (2026-12-14, issue #248). O5 and S1 to S12 drafted by Claude from the requirements, the workflows, the ruleset and the settings, shown at the signature.
- Session 228 (G1.3 items 7 and 8, stop #263): Scope, Interfaces, Sources, Constraints, Units, Risks and cost, Decisions and Links out drafted by Claude on the same standing word, shown whole at the signature.

## Appendix

### Contract

`[Intake · derived]`

(none: intake writes `specs/self-pin/contract.yaml`)
