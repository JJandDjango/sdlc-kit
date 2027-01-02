# Backlog - sdlc_development_kit

Next actions and open questions, carried from the retired `STATE.md` at the
Cairn 2.0 migration (2026-10-16). Session history stays in git:
`git show 5350d64:STATE.md`. With `git config cairn.plan docs/backlog.md`,
`/cairn status` reads its Next line from the first unfinished step below.

## Next

1. [x] Build session 90's first ruling: one G1.1 record a call that holds a
   run for each `g1.schemas` entry, with the fix of G1.1's escaped defect
   (a contract whose scope cannot be read reads `to do` and `lint` refuses
   it). Built in sessions 101 and 102 on the branch
   `session-101-g1-1-record`, Two-Key PASS in round 1; the PR waits for
   the user's review.
2. [x] Build `s6-release`, the sixth G1 unit and kit 0.20.0. Built in sessions
   103 and 104 on the branch `session-103-g1-s6-release`, Two-Key PASS in
   round 2; merged as PR #124 at `fb411c9`, and the user tagged `v0.20.0` there.
3. [x] After the user merges and tags `v0.20.0`: run USAGE's `uv` line against the
   tag with `python -P`, and open the self-pin PR (`.github/workflows/sdlc.yml:20`
   and `USAGE.md:1011` to `v0.20.0`); the wrap rides that PR. Session 104: the
   install from the tag read 0.20.0 and `ready-green`; the self-pin PR waits for
   the user's review.
4. [x] Build `prove.py`, the drafter's copy, red, green and mutation loop, a
   script that prints only the minimum an agent needs (a standing practice, the
   user, session 103). Built in session 105 on the branch `session-105-prove-py`
   against ten signed items (`docs/conventions/prove-py.md`), with an 18-test
   self-test; it lives in the untracked `.claude/workflows/tools/`; the PR waits
   for the user's review.
5. [x] Build `receipts.py`, Two-Key's receipts, run by the session with no
   agent, printing only the minimum an agent needs. Built in session 106 on the
   branch `session-106-receipts-py` against ten signed items
   (`docs/conventions/receipts-py.md`), with a 24-test self-test; it lives in
   the untracked `.claude/workflows/tools/`, and `two-key-unit-verifier.js`
   takes its JSON as `receiptsResult`; the PR waits for the user's review.
6. [x] Write small-session-flow's two documents. The requirements are signed at
   r5 (session 109, branch `session-109-flow-feature-doc`, PR #130), the design
   at r5 (session 110, branch `session-110-flow-design-doc`, stacked on it).
7. [x] Run `/sdlc intake docs/features/small-session-flow.md`: intake closes the
   design node and derives `specs/small-session-flow/contract.yaml`. Session
   111 on the branch `session-111-flow-intake`: the first read parked the pair
   on ready check 12, the design was signed again at r13 (r14), five terms and
   15 dictionary words were ratified, and the contract validates ready-green;
   the PR waits for the user's review.
8. [x] Use `prove.py` and `receipts.py` on the next unit's build, `w1-session-size`
   (small-session-flow's first unit), then compare the
   drafter with `s6-release`'s 299K tokens and 124 calls and the receipts with
   the agent's 54K-token start. Turn both pages' 🟡 marks 🟢 on that run, then
   delete the receipts agent's path in `two-key-unit-verifier.js` (item 9
   kept it until a real round used the script). Sessions 112 and 113 on the
   branch `session-112-w1-session-size`: the drafter took 129K tokens and 32
   calls; `receipts.py` ran the whole suite once in the background (2017
   passed, 453 s) with no agent, so Two-Key's grader ran alone at 96K and
   passed in round 1. Both pages read 🟢, the agent's path is gone, and the
   PR waits for the user's review.
9. [x] Build `w4-session-notes`, small-session-flow's second unit in build
   order: the close rule in `CONTRIBUTING.md` puts the next deliverable
   first in this list, and the next session's first `/cairn status` names
   it. Session 114 on the branch `session-114-w4-session-notes`: the line
   at `354ae76`, this item's tick as the rule's first close, and both
   receipts in `RECEIPT_small-session-flow-w4_2026-10-22/`; Two-Key PASS
   in round 1, and the PR waits for the user's review.
10. [x] Build `w2-workflow-file`, small-session-flow's third unit in build
    order: `.sdlc/workflow.md` holds one four-node flowchart, with a named
    file on each edge and one settings row per node, and the reader
    refuses a node whose row lacks an agent model or an effort. The
    session's first `/cairn status` is w4's second SC4.2 receipt: save it
    to w4's receipt folder. Session 115 on the branch
    `session-115-w2-workflow-file`, in one session: tests red at
    `292e2ce`, unit at `b2c68df` (the file and `taskcontract/workflow.py`);
    the drafter took 106K tokens, the developer 70K, Two-Key's grader 94K;
    PASS in round 1, and the PR waits for the user's review. The SC4.2
    receipt is `sc4_2-second-status.txt` in w4's folder.
11. [x] Build `w3-node-start`, small-session-flow's fourth and last unit:
    `python -m taskcontract node <id>` starts `claude` at the row's agent
    model and effort, read through w2's `settings()`, and the workflow
    scripts take both as arguments. Session 116 on the branch
    `session-116-w3-node-start`, in one session: tests red at `b4f1436`,
    unit at `95308e7`; the user ruled the missing-file line at the start
    (`Node {id} did not start: no workflow file at .sdlc/workflow.md.`).
    The four workflow scripts (untracked) now take `model` and `effort`,
    and the session passes the execution row's (`sonnet`, `high`); the
    receipts are in `RECEIPT_small-session-flow-w3_2026-10-23/`. Two-Key
    PASS in round 1, and the PR waits for the user's review.
12. [x] Describe `node` in `USAGE.md` and `docs/components.md`: the design's
    Scope names both, and no unit's done means carried them (w3's Two-Key
    advisory). Two gaps go with it to the design's next text row: the
    missing-file line, and `node` ending in a traceback when the path
    `shutil.which` found cannot be run (an `OSError` from `Popen`).
    Session 117 on the branch `session-117-node-usage`: a subsection at
    the end of USAGE section 4 and a "workflow nodes" row, each quoted
    line checked against `node`'s live output; no Two-Key round, since no
    code changed; both gaps stand in Open questions, and the PR waits for
    the user's review.
13. [x] Trim what sessions load (the user, session 117). Cut each
    `MEMORY.md` entry to its one-line hook: the index loads every
    session, about 4.5K tokens. Split `USAGE.md` (2,193 lines, about 27K
    tokens) into a short index plus one page per feature under `docs/`,
    so a reader loads only the feature at hand, as the gate pages do.
    The backlog stays as it is: a session searches it, never reads it
    whole. Session 118 on the branch `session-118-usage-split`:
    `MEMORY.md` went from 17.6K to 9.6K characters, all 66 entries kept;
    `USAGE.md` is a 42-line index of 14 pages under `docs/usage/`, cut
    whole at sections and subsections, and the tests read the index and
    its pages joined (`tests/conftest.py`'s `usage_text`). Left out:
    "§N" references as links, and a page for each task in `tasks.yaml`.
    The PR waits for the user's review.
14. [x] Make the whole suite faster: it runs 2085 tests one at a time in
    about 460 s, most of Two-Key's time and every build's. Measure with
    `--durations=25` first, then try `pytest-xdist` (not installed) in a
    scratch worktree, then adopt it in `receipts.py` if the suite stays
    green (the user's question, session 116). Session 119 on the branch
    `session-119-faster-suite`: serial, 453 s, the slowest test 12.1 s,
    and at `-n auto` 64 s, both under the session's Python 3.13; in a
    scratch worktree on 3.14, three runs at `-n auto` passed all 2085 in
    62 to 69 s and one at `-n 4` (CI's worker count) in 148 s. The setup
    line, standing practice, the receipts example and the three agent
    briefs run `-n auto`; a one-file run stays serial. Left out: CI on
    workers, since `ci.yml` sits in no contract's scope and
    `pyproject.toml` not in `small-session-flow`'s, so `scope-check`
    fails them under it (the user's ruling: a contract home or a scope
    line); speeding up the slowest tests; `prove.py`. The PR waits for
    the user's review.
15. [x] Run CI's suite on workers (Next 14's Left out). The design's r16
    put `.github/workflows/ci.yml` and `pyproject.toml` in Scope, r19
    signed it, and session 120's intake brought both into the contract
    (`bc8f9b2`). CI's test job runs `pytest -q -n auto`, and the `test`
    extra gains `pytest-xdist>=3`. Session 120 on the branch
    `session-119-ci-workers`: CI's pytest step went from 199 s serial
    (main's run at `1c5a102`) to 100 s on 4 workers, and the test job
    from 3m30s to 1m58s; locally 2085 passed in 68.5 s at `-n auto`.
    `test_pane.py`'s exact `test` extra list gained the same pin. The PR
    waits for the user's review.
16. [x] Write execution-team's design document:
    `/sdlc:product-specification-interview execution-team design`, the
    user as engineer seat. The user's priority (session 121): the
    execution team in place for the engine's M0 work first, then G1's
    open edges (Open questions). The requirements document
    (`docs/features/execution-team.md`, "Standard Development Workflow")
    is signed at r3 (r4), 0 OPEN, 49 language findings for intake's
    door. Session 121 on the branch `session-121-execution-team`. For
    the design: how QA gets an existing function's signature without its
    body (C++ headers split them, a Python file does not); where a
    consumer declares its test command; the five workflows and
    `prove.py` and `receipts.py` call pytest today. Session 122 on the
    same branch: `docs/features/execution-team.design.md` signed at r4
    (r5), against requirements r3; 16 language findings (CL006 16) for
    intake's door. Answers: `.sdlc/config.yaml` gains `test:` and
    `wall:`; QA reads `.h` files or `python -m taskcontract interface`;
    a plugin hook holds the wall; QA writes no prototype, and the QA
    verifier's mutations run at two-key. Six units, e1 to e6; e6 ships
    kit 0.21.0. One OPEN: whether a workflow's agent fires the session's
    hooks, which the probe that opens e3 answers.
17. [x] Intake execution-team: `/sdlc intake docs/features/execution-team.md`,
    the pair signed (requirements r3, design r4). Intake ratifies seven
    new terms and the `operator` amendment, and takes the 65 language
    findings (49 and 16) at its door. Then build e1 to e6 in order.
    Session 123 on the same branch: the first run parked the pair
    (requirements r5, design r6) on the design's OPEN mark and four
    outputs with no drawing, and e5's five checks had no `+` pair. A
    one-agent workflow probe answered the OPEN: a session's PreToolUse
    hook refused the agent's piped Bash call
    (`RECEIPT_execution-team-design_2026-10-25/hook_probe.md`). The design
    run drew the outputs, paired e5's checks, added `task.py`'s rounds
    file and its `taskcontract progress` calls (r7, r9), then four Scope
    paths (r13); signed at r15 (r16). Seven terms ratified, `operator`
    amended, 14 dictionary words (`fd8a70f`). Contract ready-green
    (`7b92e64`; Ready rows r6 and r17); G1 passed, the review signed with
    11 items checked. The PR waits for the user's review.
18. [x] Build `e1-declaration`, the first execution-team unit, once PR #142
    merges: a repository declares `test:` and `wall:` in
    `.sdlc/config.yaml`, the kit declares its own, and `task.py start`
    with no `test.command` prints SC2.3's message. Session 124 on the
    branch `session-124-e1-declaration`, in one session: the usage page
    `docs/usage/the-team.md` written red at `59e875d`, tests red at
    `951ab4a`, unit at `2741265` (`taskcontract/declaration.py`,
    `workflows/tools/task.py start`). `test_g1_release.py`'s red-mark
    count, which pinned 0.20.0's state, leaves out the team's page
    (`bfa860e`). Two-Key PASS in round 3: rounds 1 and 2 failed on one
    docstring's dependency claim (fixes `c609110`, `f6fcdc5`). The PR
    waits for the user's review.
19. [x] Build `e2-scripts`, the second execution-team unit, once e1's PR
    merges: `prove.py` and `receipts.py` move to `workflows/tools/` with
    their tests, and run the declared test command through e1's
    `read_test`, pytest only where it is declared, with no prototype.
    Session 125 on the branch `session-125-e2-scripts`, in one session:
    the move at `362de21`, tests red at `82d4484`
    (`tests/test_declared_command.py`), `test_prove.py`'s seven
    retirements and eleven amendments at `a030f55`, unit at `c91634b`,
    docs at `7835e42`. Two-Key PASS in round 1. The PR waits for the
    user's review.
20. [x] Build `e3-wall`, the third execution-team unit: `python -m
    taskcontract interface` prints a Python file's signatures without
    bodies, and a PreToolUse hook in the plugin refuses each tool call
    across the wall while a task runs. Session 126 on the branch
    `session-126-e3-wall`, stacked on e2's branch while PR #144 is open,
    in one session. The probe came first: a plugin's PreToolUse hook
    refuses a workflow agent's call by exit 2
    (`RECEIPT_execution-team-e3_2026-10-27/hook_probe.md`). Tests red at
    `a62fdbb` (`tests/test_wall.py`), unit at `618a356` (`hooks/wall.py`,
    `taskcontract/interface.py`, `read_wall`), docs at `c77ccdb`. Two-Key
    PASS in round 1. The PR waits for the user's review.
21. [x] Build `e4-team`, the fourth execution-team unit: the team ships
    in the plugin's `workflows/` folder, one workflow per member, started
    by `/sdlc execute` (`skills/sdlc/flows/execute.md`) as
    `{plugin}:{operator}` at the execution row's settings. Sessions 127
    and 128 on `session-127-e4-team`, split at the test list. Tests red
    at `7f3bc40`, unit `23ca13f`, docs and ADR 0040 `b6e04c8`. The
    manual receipt (`RECEIPT_execution-team-e4_2026-10-27/team_start.md`)
    ran every task at Haiku in a scratch consumer and found the
    Developer running its walled test file: fixed at `0433749` (tests)
    and `551066b`. Two-Key PASS in round 1. The untracked copies moved
    to the receipt folder's `retired/`.
22. [x] Build `e5-rounds`, the fifth execution-team unit: `task.py end`,
    `fail` and `stop`, the rounds file and the draft PR. Session 129 on
    `session-129-e5-rounds`, the first unit the shipped team built:
    `/kit-e5:sdlc execute` in a headless Sonnet session, the plugin from
    a worktree of main, so the run used e4's one-round flow and the
    session resumed it for each round. Before the run, `60c52b7` (the
    kit's test command names no walled folder, Next actions 13) and
    `a697403` (e4's one-round pins retired). Unit `0e90241`, rounds
    `1505170`, `dfa091a` and `d90e938`. The QA channel took four rounds,
    the fourth on the user's waiver of the cap; green took three. Two-Key
    PASS on `d90e938`. QA's tests ruled Next actions 12.
23. [x] Build `e6-batch-run`, the release unit: one unit from write-tests to
    two-key in a batch-file fixture repository, ending green, on e5's
    flow, and kit 0.21.0. Session 131 on `session-131-e6-batch-run`: the
    fixture `tests/fixtures/batch-repo/` at `2839daf` (`test.command:
    [test.bat]`), its PATH fix `acf7d29`, the release `5f3dad8`. The
    receipt (`RECEIPT_execution-team-e6_2026-10-28/batch_run.md`): run 1
    stopped when GNU `find` walked the C: drive; run 2 ran every task in
    round 1, both verifiers PASS, 8 of 8 mutations caught. Two-Key PASS
    in round 3: round 1 failed on five stale statements, three from the
    release sweep (fixed `ad4b076`), round 2 on `receipts.py`'s
    docstring (`1dfec56`). Merged as PR #148 at `0fa7441`, and tagged
    `v0.21.0` there on the user's word (session 132).
25. [x] After the user merges and tags `v0.21.0`: the self-pin PR, moving
    `.github/workflows/sdlc.yml:20` and
    `docs/usage/restricted-environments.md:40` to `v0.21.0`, as PR #125
    did for 0.20.0. Then tell the engine its pull is ready, with the
    PATH rule of Next actions 15. Session 132 on `session-132-self-pin`:
    the `uv` line, run against the tag with `python -P`, installs
    `sdlc-taskcontract 0.21.0` and reads `specs/execution-team` ready-green;
    the suite passes (2545). The engine's note went to the user that
    session, to carry to the engine's own session.
26. [x] Fix the team's defects in Next actions 13 to 15 (the user,
    session 133), as kit 0.21.1. Session 133 on `session-133-team-fixes`:
    a headless probe showed the session's own call reaches a plugin hook
    with no `agent_id` and a member's with one
    (`RECEIPT_execution-team-fixes_2026-10-28/hook_probe.md`). e3-wall
    `a4d5e44` and `548150f` (Two-Key PASS in round 2), e5-rounds with
    e4-team `b7beb4c` (PASS in round 1), their wording `be14743`, the
    release `255892d`, `b28ecdf`, `ee0fd67` and `99ea0a7` (PASS in round
    2, with the sweep). execution-team's units and contract are closed in
    this machine's `.sdlc/progress/`, which git ignores. Merged as PR
    #150 at `ac0f228`, and tagged `v0.21.1` there on the user's word.
27. [x] After the user merges and tags `v0.21.1`: the self-pin PR, moving
    `.github/workflows/sdlc.yml:20` and
    `docs/usage/restricted-environments.md:40` to `v0.21.1`, as Next 25
    did for 0.21.0. Then tell the engine its pull is ready: the wall now
    passes its declared command and the Orchestrator's own calls.
    Session 134 on `session-134-self-pin`: the `uv` line, run against
    the tag with `python -P`, installs `sdlc-taskcontract 0.21.1` and
    reads `specs/execution-team` ready-green; the suite passes (2594).
    `ARCHITECTURE.md` drops to Cairn's 3072-byte budget (#150's
    `workflows/` row put it at 3100). The engine's note went to the user
    that session, to carry to the engine's own session.
24. [x] Restart a stopped run in a fresh session (the user, session 130).
    `task.py stop` and a third failed round remove the task file and the
    rounds file, so a stopped run keeps no state; session 129 went on by
    `--resume`, and the headless session's starting context grew from 45K
    to 281K tokens over eight runs (31.0M cache reads). The feature: a
    stop writes a stop record (unit, task, round counts, the question or
    the FAIL reasons), and `/sdlc execute` reads it, the progress records
    and the branch, takes the user's ruling and starts at the stopped
    task, near a first launch's 45K. It ships in `/sdlc execute`, not a
    personal skill. Left out: a member that waits on the parent, since a
    headless session kills a waiting workflow after 10 minutes and keeps
    its whole context. Starts as a feature document once e6 ships 0.21.0;
    if e6 stops first, restart it by hand with a fresh launch and a short
    prompt. Session 135: the requirements document
    `docs/features/run-restart.md` is signed by the PO seat at r4 (r5):
    five criteria, 15 checks, 0 OPEN. Abandoned runs (a session that dies
    mid-task) are in; a stopped task's third FAIL restarts with three
    fresh rounds only on an answer the user rules enough. Session 136: the
    design run wrote `docs/features/run-restart.design.md` at r1 against
    requirements r4, S1 to S4 confirmed (scope, out of scope, interfaces,
    sources): one record folder a unit under the git folder, a new
    `task.py restart`, `--answer` and `--enough` on `/sdlc execute`. It
    paused at S5 with its candidate unanswered; the candidate found
    `execute.md` at 11,785 bytes (11,720 characters as the test counts)
    of its 12,000-character ceiling, so the restart's steps go in a new
    `flows/restart.md`. Session 137: the engineer seat signed the design
    at r4 (r5): 12 sections, 0 OPEN, five units `rs1-stop-record`,
    `rs2-restart`, `rs3-fresh-rounds`, `rs4-abandoned`, `rs5-release`
    (kit 0.22.0), built in that order, about 3.0M to 3.5M tokens.
    Session 138: intake found `rs2-restart` holding four checks with no
    `+` join; the design paired `SC2.3+SC5.3` and was signed again at r8
    (r9); the five terms were ratified and the dictionary took 20
    done-means words; `specs/run-restart/contract.yaml` validates
    ready-green, with `Ready:` rows at requirements r6 and design r10, and
    lang-check reads 0 on it. Session 139 (branch
    `session-139-rs1-stop-record`, no PR): G1 passed (`b4683fa`, the user
    signed G1.3); the team built `rs1-stop-record` at `bfda725` (suite
    2692); the Dev verifier failed round 1 on scope alone, since the
    contract lists `tests/test_rounds.py` and `tests/test_team.py` and the
    unit also touches `tests/test_stop_record.py` and
    `tests/test_flow_fixes.py` (scope-check SC001). The run stopped with a
    stop record. Session 140: the user ruled `tests/`; re-intake
    `025fdc4` (design r11 to r13, requirements r7) reopened G1.3, which
    the user signed again on design r11 (`173b47d`); both verifiers
    passed rs1 (the QA verifier caught 4 of 4 mutations); PR #156 merged
    at `7a1e96d`. Session 141 (branch `session-141-rs2-restart`, plan
    `f139b2b`, no PR): QA drafted `tests/test_restart.py` (105 tests),
    approve-tests and prove-red passed, and the Developer made them green
    (with the `--unit` drive-colon fix), uncommitted; 29 older tests
    pin the old behavior. The Developer asked two questions, so the run
    stopped at green with a stop record. Session 142 (same branch):
    green restarted with the handoff's answer (restart.md reads the base
    from `run.json`); the test-retirer retired 1 older test and amended
    28; unit `f2fae79` (suite 2796); both verifiers passed (the QA
    verifier's four mutations ran from the session, past the 600 s Bash
    cap); the SC2.1 receipt passed, a fresh headless session starting at
    green near 54K; PR #157 merged at `8c492dd`. Session 143 (branch
    `session-143-rs3-fresh-rounds`, plan `aa589a5`): every task passed
    round 1 and the unit landed at `4d0ef1e` (suite 2827), but the QA
    verifier caught 3 of 4 mutations: no test stopped at a peer task
    before `--go --fresh`. The QA channel's round 2 added five cases
    (`1893f47`, suite 2832, code unchanged); both verifiers passed; PR
    #158 merged at `cf23f04`. Session 144 (branch
    `session-144-rs4-abandoned`, plan `4d01e8e`): QA's 14 tests passed
    approve-tests and prove-red in round 1; the session's review failed
    green round 1 (R1's abandoned path skipped R5, which holds the kept
    values) and round 2 fixed it; the test-retirer amended one
    assertion; unit `8bafbd8` (suite 2846); the Dev verifier passed and
    the QA verifier caught 10 of 10 mutations; the SC5.1 receipt passed:
    a headless session killed mid-task left an abandoned run, a fresh one
    showed it and started nothing, and `--answer yes` restarted at
    write-tests. PR #159 merged at `e8d33b9`. Session 145 (branch
    `session-145-rs5-release`, plan `bea8678`): rs5 builds the design's
    Sources row the earlier units left out: `task.py restart` reads the
    progress records and its line gains `progress`, one line for each
    earlier task whose record is missing or not done, `run.json` winning.
    Approve-tests failed three rounds on SC4.2's source check, each round
    closing the holes named and the verifier finding narrower ones; the
    run stopped, and the user ruled the answer enough with a bar (fix
    round 3's three defects; any further evasion is advisory unless it
    shows a real transcript read). The fresh round passed; unit `46e30f5`
    (suite 2984). The Dev verifier failed two-key round 1 on order alone
    (the receipt and 0.22.0 not yet in the tree), so green round 2 shipped
    the release at `ad5d1e6`; both verifiers passed round 2 (QA verifier 9
    of 9). The SC4.1 and SC4.3 receipt: four headless restarts of one unit
    each read 40,074 tokens at the first request. 1,667K agent tokens plus
    2.31M receipt cache reads. Merged as PR #160 at `59bf526`, and tagged
    `v0.22.0` there on the user's word.
25. [x] After the user merges and tags `v0.22.0`: the self-pin PR
    (`.github/workflows/sdlc.yml:20`, `docs/usage/restricted-environments.md:40`
    and any other pinned install line) to `v0.22.0`, the 0.21.1 shape (PR #151).
    Session 146 on `session-146-self-pin`: no other pinned install line
    exists; the `uv` line, run against the tag with `python -P`, installs
    `sdlc-taskcontract 0.22.0` and reads `specs/run-restart` ready-green;
    the suite passes (2984).
28. [x] Give the team's agents only the tools they use (the user, session 152:
    highest priority, ahead of Next 26's `s8-honest-reads`). The five
    workflow scripts call `agent()` with no agent type
    (`workflows/developer.js:79`, `qa.js:112`, `qa-verifier.js:153`,
    `dev-verifier.js:127`, `test-retirer.js:92`), so each agent takes the
    session's whole tool set. An agent's start read 53,782 tokens on
    2026-10-17, tool definitions about 24K of it (`Artifact` alone about
    13K). One agent definition allowing Read, Grep, Glob, Edit, Write and
    Bash, passed as the agent type in the five calls, takes about 19K off
    each start. Session 153 on `session-153-agent-tools`: a probe agent
    started at 18,314 tokens as `sdlc:sdlc-verifier` against 49,831 as
    the default; the path amends `execution-team` (design r18, measured
    r19). Session 154: r20 fixes two points of r18 (the verifiers'
    `INCOMPLETE` on a missing type; the model check joins e7's probe,
    Risks 12), measured r21, signed r22; re-intake added
    `e7-agent-type` (Ready r7 and r23) and G1 passed again (G1.3
    re-signed). Session 155: the probe of Risks 9, 10 and 12 held
    (`RECEIPT_execution-team-e7_2026-11-14/probe.md`); QA's round 1
    stopped on three questions, and the user approved its 18-test list
    with both rulings. Session 156: QA's rerun kept the draft unchanged,
    so approve-tests went `--by user`; unit `2721e7e` (suite 3086), with
    Ruling 1's hand amendments in five test files. Two-key stopped once:
    `prove.py`'s export has no `.git`, and the user ruled `listed()`
    amended by hand (`471622f`); both verifiers then passed round 1 (QA
    verifier 11 of 11), ADR 0042. The after-measure waits for the first
    unit built on a kit release carrying e7: this run used the installed
    kit, whose members start untyped.
26. [x] Close G1's open edges before any G2 work (the user, session 146).
    The first edge is closed: G1 was unreachable from a plain request
    (the engine's finding of 2026-11-12, an escape of `s5-start`;
    `NOTES_g1-plain-request-post-mortem_2026-11-12.md`). Unit
    `s7-plain-request` (session 149, kit 0.22.1, commit `5b5899e`) makes
    `new` refuse a feature G1 gates with no feature document, and G1.3
    name the missing document with RS302; merged as PR #162 at
    `268c88e`, tagged `v0.22.1` there, and the self-pin PR (session 150,
    `session-150-self-pin`) moves the kit's own pins to that tag. The
    engine's stuck contract is the engine's to clear. The rest stand under Open questions: the readings of PRs #116 and #119
    that cost something (an exempt feature refused in the tree's second
    build; I9 trusting a config that cannot be trusted), the
    hand-written files that stop the print or a command (sessions 94 and
    95), G1.3's seven unnamed cases, G1.2's (model files no record binds,
    P with no live run, a `tlc.cmd` at the root), G1.1's four, and the
    three smaller ones; with them the `s4-tree` folds left in Next
    actions' opener. Each waits for a text row of
    `docs/features/g1-requirements-spec.design.md`: the engineer seat
    rules each edge (fix it, or leave it and say so), signs the row, and
    a re-intake reopens G1.3 before the build. Session 150 listed 37
    edges on `session-150-g1-edges` (`plan.md`, section 6), and the user
    ruled all as called: 29 fixes in three units (`s8` to `s10`), 7 left,
    1 already left. Session 151 wrote design r16, which takes the kept
    readings ADR 0041 rule 1 owes, measured it (r17), and the user signed
    it (r18): 28 fixes in `s8` to `s10` (kit 0.22.2), 8 left, and 1
    (`tree.py`'s docstrings) found closed by `s4-tree`. Session 152's
    re-intake found `s8` with four checks against the schema's three
    sketch entries; design r19 joins `SC2.1+SC3.1` (the user signed r21),
    and the contract took `s8` to `s10` ready-green (rows r14 and r22).
    The checks before signing hold no check for a unit of more than three
    checks with no `+` pair; r17 missed it. Session 157 built
    `s8-honest-reads` (`e62a4e2`, `e00f346`; A1, A2 with F1, C1, C2, D1,
    D2 in part, D5, D6, F2, H1), on a draft PR; Two-Key ended with one
    mutant the user ruled equivalent. Session 158 built
    `s9-one-line-refusals` (`37b14ea`, `a192f0f`; B1 to B5, D4, H2), on a
    draft PR. Session 159 built `s10-words-and-folds` (`02fc83e`; C3,
    D3, E1 to E5, G1, H3; B6 not taken), merged as PR #167 at `9514ff0`
    and tagged `v0.22.2` there (session 160: the install from the tag
    read 0.22.2 and `ready-green`); the self-pin PR moves the kit's own
    pins to that tag. Session 161 closed B6, the last edge: `tree.build`'s
    docstring says the second build's G1 line and its conditions still
    name each feature that holds them.
29. [x] Write session-loop's requirements document (the user, session
    163): sessions that wrap and restart themselves until the user is
    needed. Session 164 finished the interview: five criteria, 18 checks,
    the PO seat signed r4 (r5) with one OPEN (ready check 3: SC1 holds
    five checks and SC2 four, since Q11's regression step adds checks
    past the cap). SC6, the herdr sidebar, split to Next 31. The O5
    material shape hid every draft-check finding (Next actions 2):
    reshaped to flat keys, the check read 60.
30. [x] Build session-loop's four units, l1 to l4 (kit 0.23.0). Session
    178 closed l4 on branch `session-178-l4-stop-entry`: the user signed
    design r17 (r19), intake r20 added `hooks/loop_ask.py` to the scope,
    G1 signed again on r17; the fix round's unit `934c72e` (27 tests in
    `tests/test_loop_stop_entry.py`, the user's assertion A and reading B,
    five older pins moved), Two-Key PASS in round 1 (QA verifier 9 of 9
    mutants). The stop entry passed live (`manual.md`, issue #183): with
    no nudge, the session ran `loop.py stop` before asking in a plain
    message; the deny hook never had to fire. Merged as PR #184 at
    `adbb07f` and tagged `v0.23.0` there (the install from the tag read
    0.23.0 and `ready-green`); the self-pin PR moves the kit's own pins
    to that tag. Carried:
    `tests/test_pane_renders.py::test_sc4_3_a_source_change_renders_within_two_seconds`
    failed once at 2.19 s under `-n auto` and passed on the rerun.
    Session 177 ran the sitting (`RECEIPT_session-loop-l4_2026-11-23/manual.md`):
    SC2.2, SC3.1 and SC3.3 PASS live; the stop entry FAIL, since both
    loop sessions asked by an AskUserQuestion dialog with no `loop.py
    stop`; the user took the fix into l4 as design r17. Clones
    `.trial/clone` and `.trial/clone-b` stay. Session 176 built l4 on
    branch `session-175-l4-loop-rules`, PR #180 (merged at `c7ad046`):
    unit `4845b4f`, CHANGELOG fix `f176624`, Two-Key PASS in round 2.
    Session 175 stopped at the test list: 51 tests red, QA verifier PASS,
    the user approved with readings A to D. Session 174 folded the
    launcher and the tree hook into the kit's `herdr/` folder (Next 32,
    ADR 0043), so l4 runs `/sdlc execute` with no hand run or shim;
    `E:\herdr-sdlc` keeps the history the shas below name. Session 173
    built `l3-loop-stops` on branch `session-172-l3-loop-stops`:
    `E:\herdr-sdlc` `31918d6` (README `1602d9a`), 109 tests, Two-Key
    PASS in round 1 (Dev verifier PASS, QA verifier 11 of 11 mutants
    caught). Session 172 drafted the 18-test list and stopped at the
    tripwire; the user approved it with readings A (l2's
    `assert_well_formed` takes `process-info --pane P`) and B (a failed
    `gh` or toast at a stop stays unpinned) and the added assertion C
    (the issue is filed from the pane's folder). Carried to l4, from
    l3's Dev verifier: `wait_idle` polls with no exit or hang check, so
    a session that exits or hangs after a `continue` sentinel, before
    the pane reads ready, holds the launcher forever; a half-written
    sentinel at the same poll as an exit stops with the exit message.
    Still carried from l2: `restart()` ignores the herdr calls' exit
    codes; no test pins a failed `pane get` or a missing status during
    the wait; `wait_idle`'s name still says idle.
    Session 171 ran l2's manual receipts live: SC1.1 failed
    first (herdr reads a finished turn nobody has looked at as `done`, and
    the launcher waited for exactly `idle`), was fixed at `E:\herdr-sdlc`
    `27cb671` (Two-Key PASS round 1, 68 tests) and passed on the rerun
    (`/clear` 3.4 s after the sentinel, the new session naming the Next);
    SC1.3 passed (`RECEIPT_session-loop-l2_2026-11-22/manual.md`). The
    trial setup stays for l4's live receipts: clone `.trial/clone` (kit
    progress copied in, `cairn.plan` set), origin `.trial/origin.git`,
    both in the kit folder and listed in `.git/info/exclude`. Session 170 built
    `l2-loop-launcher`: `E:\herdr-sdlc\herdr_loop.py`, commit `c6aee1b`
    on that repo's master (no remote), 26 tests, Two-Key PASS in round
    1. `/sdlc execute` commits only in its own repo, so Claude ran its
    tasks by hand: the members got `repo` `E:/herdr-sdlc`, a prove.py
    shim as their `pluginRoot`, and the repo's new `.sdlc/config.yaml`
    test declaration (`ef3f0d1`); `task.py` kept the progress in the
    kit. The kit's wall hook refuses a wrapped command naming `tests`, so
    the Orchestrator ran the Developer's suite as the receipts. Session 169 built
    `l1-loop-files` (`workflows/tools/loop.py`, 39 tests with the
    timer-minute property, Two-Key PASS in round 1). Session 168 passed
    G1: the user signed
    all 11 items of G1.3 on requirements r9 and design r10
    (`.sdlc/g1/session-loop.yaml`); items 8 and 9 were checked with their
    gaps in Next actions 24. Session 167 took the
    contract to lang-check zero (129 findings to 0): the ten terms of the
    requirements ratified, 12 words the done_means force added to the
    dictionary, the rest of the prose rewritten. Session 166's intake
    parked the pair on four OPEN marks; the requirements merged 18
    checks to 14 (r9), the design cut the units to four, at most three
    sketch entries each (r10), and the contract validates ready-green
    (`specs/session-loop/contract.yaml`). Session 165 ran the
    design run: three live trials closed the requirements' OPEN 9 to 11
    (`CronCreate` woke the idle session; herdr typed `/clear` and a
    skill into a Claude pane; `PushNotification` is the notice), and
    the engineer seat signed r4 (r5) with 0 OPEN and 20 CL006 findings
    answered in Notes. The user reports the `needs-ruling` label created
    (session 168), but `gh label list` on `JJandDjango/sdlc-kit` showed
    none that session; check it before the first live run.
31. [x] Write session-loop-sidebar's requirements document (the user,
    session 164): the herdr sidebar shows each loop's position, strike
    count and waiting state. Split from session-loop's SC6. Session 179
    ran the interview: four criteria (position and strikes after a
    restart, minutes left while a stop waits, the stop reason, loop
    off), ten checks, five stop-reason texts, three terms; the PO seat
    signed r3 (r4) with 0 OPEN and 48 draft-check findings (CL006 42,
    CL008 6). Open for the design run: whether a token row shows on a
    Claude pane's sidebar entry, and what a failed herdr call does.
32. [x] Fold `E:\herdr-sdlc` into the kit as an opt-in `herdr/` folder, after
    l3 and before l4 (the user, session 173). A second repo is a second
    dependency for one workflow: it has no remote (no one else can
    install it, no backup), CI never runs its tests, and `/sdlc execute`
    cannot commit there, so sessions 170 to 172 ran the team by hand
    through a prove.py shim. Keep ADR 0031's real line (the kit's core
    imports nothing from herdr and runs no herdr command) in a new ADR
    that supersedes its "multiplexer plugin outside the kit" clause;
    revise session-loop's design and contract paths; move `herdr_loop.py`,
    `herdr_seat.py`, their tests and README, so 0.23.0 ships one repo.
    Done in session 174: ADR 0043; the copy from `E:\herdr-sdlc`
    `1602d9a` (no history import: the scope check flags commits with no
    `Contract:` trailer); design r13 to r15 and re-intake r16 move the
    contract's scope to `herdr/`; the 109 tests pass in the kit. Left
    open: a test pinning ADR 0043's line, and deleting `E:\herdr-sdlc`
    (the user's call).
33. [x] Write session-loop-sidebar's design document (the user, engineer
    seat): `/sdlc:product-specification-interview session-loop-sidebar
    design` on requirements r3. Session 180 wrote it to r2, unsigned,
    13 OPEN. Session 181 measured herdr 0.9.5: a token survives `/clear`,
    and a pane whose Claude exited keeps no entry, so that stop's reason
    shows on the space's row too. Run on 0.23.0's code: after a
    `self-wrap` or `pick` sentinel, `/sdlc loop on` and a new launcher
    exit at once until `sentinel.json` is deleted; the design fixes it in
    sb1. The engineer seat signed r4 (r5), 0 OPEN, 0 findings.
34. [x] Grade the loop's restart by `plan.md` (branch
    `session-182-loop-goes-on`): the user-global `/resume-session` now
    says to start Next while a loop is on. Session 183 graded restart 1
    PASS: the launcher typed `/clear` and `/resume-session`, and the
    restarted turn began this item's work with no message from the user
    (`RECEIPT_loop-goes-on_2026-11-30/manual.md`). This item names the
    trial, so restart 2, into Next 35, is the grade that counts. Session
    184 graded it PASS: the restarted turn called the intake with no
    message from the user.
35. [x] Take session-loop-sidebar in: `/sdlc intake
    docs/features/session-loop-sidebar.md`. Session 184 found sb1's
    seven checks in six sketch entries, where a unit holds three; the
    design split it in `sb1-sidebar-tokens` and `sb2-sidebar-stops`, the
    release unit became `sb3-sidebar-waiting` (r6, signed at r8), the
    three terms were ratified, and
    `specs/session-loop-sidebar/contract.yaml` validates ready-green and
    lang-green (`Ready:` rows r5 and r10).
36. [x] Pass G1 for session-loop-sidebar: `/sdlc g1
    session-loop-sidebar`. Session 185: G1.1 and G1.2 have nothing in
    scope; the user answered item 1, then took Claude's listed readings
    of items 2 to 11 as their own answers and signed all 11 checked on
    requirements r3 and design r8 (`.sdlc/g1/session-loop-sidebar.yaml`);
    items 8 and 9 were checked with their gaps in Next actions 28.
39. [x] Write the requirements document for a launcher that finds its
    pane (the user, 2026-12-01: "I don't want to have to keep doing
    that"). Session 191: `docs/features/launcher-finds-pane.md`, signed
    at r3 (r4), 4 criteria, 11 checks, 0 OPEN. All three candidates
    joined as one rule; the PO seat took Claude's recommendations from
    Q8 on. Its draft PR #216 targets main since #203 merged.
37. [x] Build `sb1-sidebar-tokens`, `sb2-sidebar-stops` and
    `sb3-sidebar-waiting` by `/sdlc execute session-loop-sidebar {unit}`,
    one unit at a time from sb1, and release 0.24.0. The test lists take
    up Next actions 28. sb1 is done (session 188, `d011690`; the user
    ruled its one surviving mutant equivalent). sb2 is done (session 190,
    `8e6329e`, Two-Key PASS in round 1). sb3 is done (sessions 192 and
    193, `2e57b2c`, draft PR #220 on #203): receipts in the #218 form
    (the Next actions 25 flake deselected, then run alone), Two-Key PASS
    in round 2 after the user ruled one surviving mutant equivalent
    (#219); it carries the 0.24.0 release. The manual receipt on a live
    herdr is done (sessions 194 and 195): `live-waiting.png`,
    `live-running.png` and `live-stopped.png` are in the sb3 RECEIPT
    folder, the stop's issue #224 is closed, and `herdr/README.md`'s
    sidebar paragraph is 🟢. On the user's word (2026-12-03) the stack
    merged into main in order (#187, #195, #201, #203, #220), tag
    `v0.24.0` at `2f99951` (#220's merge), and the self-pin PR moves
    the kit's own pins to it. The loop is off (the stopped shot removed
    `loop.json`).
38. [x] Write the requirements document for a planned wrap inside a unit
    (the user, 2026-12-01). Session 197: `docs/features/planned-wrap.md`,
    signed at r3 (r4), 4 criteria, 10 checks, 0 OPEN. Only the loop's
    wrap marks a run; a stop record wins over the mark; run-restart's SC5
    and its non-goal get an amendment line that points here (Decision 1).
    The PO seat took Claude's recommendations from Q8 on.
40. [x] Write the design document for launcher-finds-pane:
    `/sdlc:product-specification-interview launcher-finds-pane design`
    (the engineer seat's interview), then intake, G1 and the build. Its
    requirements are signed at r3 (Next 39, session 191). Decision 4 there
    (a 5-minute wait before the stop) changes the launcher's
    `stopped: session exited` stop, which sb2 built; the design reads
    sb3's launcher first if sb3 has merged. Session 198 (branch
    `session-198-launcher-finds-pane-design`, `3227d9f`): drafted on the
    engineer seat's delegation from O5, checks at r2 read 0 findings and
    0 OPEN. Session 199: the engineer seat signed the solution half at r4
    on r3 (issue #229 answered); output done. Then a draft PR on main
    after #216, intake. Session 200 reopened both for SC5, the start from
    `/resume-session` (lf4): requirements signed at r8 on r7, the design
    checked at r6. Session 201: the engineer seat signed the solution half
    at r8 on r7. Session 202: intake, ready-green (`e85103c`); the user
    ratified the Terms follow, space, pane-id and claude-pane and added
    the words tab and focus. Session 203: G1 passed (`g1-green`); the
    user checked all 11 items in one answer and signed on requirements
    r7 and design r7; the gaps are Next actions 32. The build is Next 43.
44. [x] Make `/sdlc loop on` start the launcher too (the user, 2026-12-07,
    session 204): in a herdr pane with no launcher running, it opens a
    new tab of the space that does not take focus and starts a launcher
    there that watches that pane, as lf4 does for `/resume-session`.
    Session 204 did it by hand: `loop.py on`, `herdr tab create --no-focus`
    in `w9`, then `herdr_loop.py w9:pW` in the new tab. It reopens
    launcher-finds-pane's requirements before the build; the non-goal
    "No first start" still holds. ADR 0043 keeps herdr commands out of
    the kit's core, so the design places the call, as for SC5. Ahead of
    Next 43 by the user's word, so lf4 carries it. Session 204 (branch
    `session-204-loop-on-starts-launcher`): requirements reopened at r10,
    checked r11 with one OPEN (SC5 holds five checks). Session 205: on
    the PO seat's yes to #232 the five folded into SC5.1 to SC5.3, signed
    at r15 on r14 (`9cfa0e7`); the design reopened against r14, `loop.py
    on` runs the config's `loop: start:` command (this repo: `python
    herdr/herdr_start.py`), signed at r13 on r12 (`d135408`); draft PR
    #233 on main. Session 206 (2026-12-08): intake again, ready-green
    (`9cb48fd`), `Ready:` rows requirements r16 and design r14; G1 passed
    again (`g1-green`), the user checked all 11 items in one answer and
    signed on requirements r14 and design r12. The build is Next 43.
43. [x] Build launcher-finds-pane's four units by `/sdlc execute
    launcher-finds-pane {unit}`, one unit at a time from
    `lf1-pane-arguments`, then `lf2-find-pane`, `lf3-follow` and
    `lf4-resume-start` (the release, kit 0.25.0). PR #233 (the contract
    and G1 record, read from requirements r14 and design r12) merged at
    `b4dca4b`. The test lists take up Next actions 32. lf3 and lf4 each
    need a manual receipt on a live herdr. Numbered 43 because PR #226
    holds Next 41 and 42. Session 207 (2026-12-09): lf1 done (`a5ad346`,
    Two-Key PASS, 6 of 6 mutations), draft PR #234 on main. Next is
    `lf2-find-pane`, on a branch from `session-207-lf1-pane-arguments`
    (stacked on #234); with no argument, lf2 retires lf1's usage exit.
    Session 208 (2026-12-09): lf2 done (`5f770cc`, Two-Key PASS, 9 of 9
    mutations), draft PR stacked on #234; Next actions 32's lf2 half
    closed (decision 6 pinned; a failed `git` call ruled, reading B).
    Next is `lf3-follow`, on a branch from `session-208-lf2-find-pane`;
    `herdr/README.md:83` still says the launcher types only into the
    pane its argument names (the Dev verifier's advisory, for lf4).
    Session 209 (2026-12-09): lf3 done (`3e70f0f`, test added at
    `4116e99`; Two-Key PASS, 12 of 12 mutations), draft PR stacked on
    #235; the session-exited stop now waits 5 minutes for a follow;
    `herdr/README.md` gives the follow. Session 210 (2026-12-09): lf3's
    live receipt PASS, in a worktree so the session's own pane was
    another repo's: the moved line about a minute after `/exit`, `waiting
    {N}m left` carried to the new pane, the old pane cleared, the user's
    screenshot (untracked `RECEIPT_launcher-finds-pane-lf3_2026-12-09/`).
    Next is `lf4-resume-start` on a branch from `session-209-lf3-follow`.
    For lf4 too: the launcher's pane shows `git`'s `fatal: not a git
    repository` for each Claude pane in a folder that is no repo (stderr
    not captured; cosmetic). Session 211 (2026-12-10, branch
    `session-211-lf4-resume-start`): lf4 built (`121a119`, the 30 s bound
    fixed at `5fb666c`), receipts 3864 passed, Dev verifier PASS; the run
    stopped at two-key on the QA verifier's question (10 of 11: no test
    pins the tree kill on a timeout). Next: restart `/sdlc execute
    launcher-finds-pane lf4-resume-start` with Claude's amendment, by the
    handoff in the untracked `RECEIPT_launcher-finds-pane-lf4_2026-12-10/`.
    Session 212 (2026-12-13, same branch): Claude's amendment test
    `ecd71a0` (the tree kill; trial: the no-op mutant and `121a119` fail
    it), receipts 3865 passed, Two-Key PASS (Dev verifier round 2, QA
    verifier 15 of 15), lf4 done, draft PR #237 stacked on #236. Live
    receipt part 1 PASS (`manual.md` in the same folder): `/sdlc loop on`
    printed the started line, the session pane kept the focus. Found:
    herdr 0.9.5's `pane process-info` lists only `pwsh` as the new pane's
    foreground, not the launcher's `python`, so the start's live-launcher
    check (SC5.2) misses a live launcher on Windows, and a second
    `/resume-session` would open a second tab. Next: rule the check
    (Claude recommends: alive when `launcher.json`'s `pid` runs, read
    first, with process-info kept), fix it on #237 by a Developer round,
    then part 2: a live `/resume-session` after session 212's self-wrap,
    with its started line and a screenshot. Deferred (reading C): reuse
    the tab a stopped launcher leaves. Session 213 (2026-12-14, same
    branch, plan `7cbd840`): live receipt part 2 PASS at the session's
    start (the started line, the session pane kept the focus; the user's
    screenshot pending). The user ruled the check: a launcher is alive
    when `launcher.json`'s `pid` is a running python process (ctypes on
    Windows, never `os.kill(pid, 0)`), the foreground check kept. Claude's
    amendment tests `905b3e4` (red at `b31d80c`); a restart opened at
    green by `task.py stop`; the Developer's fix `669d9f5`
    (`python_running`); receipts 3869 passed; Dev verifier PASS, with
    advisories: the design's term (`:160`), case 2 (`:206`, `:216`),
    decision 10 (`:233`) and `herdr/README.md:113` name only the
    foreground check; older cases use the fixed pid 4242; a Linux zombie
    reads alive. The QA verifier stopped on a question at 7 of 8: the
    exit-status mutant survives, since `QueryFullProcessImageNameW`
    fails on an ended process (measured: error 31, the parent's handle
    held), so the check is redundant on Windows. Session 214 (2026-12-14,
    same branch, plan `fe32dda`): the restart at two-key took that
    answer; Dev verifier PASS, QA verifier PASS (5 of 5); lf4 done,
    pushed; #237's body lists the ruling (K) and the equivalent mutant
    (L); the PR step opened #238, a duplicate on main, closed. Next: the
    design text after K (the term "A launcher is alive" `:160`, case 2
    `:206` and `:216`, decision 10 `:233`) for the engineer seat's
    signature, with `herdr/README.md:113`; then the release (kit
    0.25.0). Backlog: execute.md's E9 runs `gh pr create` when the
    branch already has a stacked PR, and gh opens a second one on main.
    Session 215 (2026-12-14, in a loop, plan `c086170`): the design
    reopened at r15 for K (Sources, Risks and cost, case 2, decision 10,
    Notes) with `herdr/README.md:113` (`e863617`); the engineer seat
    signed at r17 (r18, issue #239); intake again (`3d62220`): `Ready:`
    rows requirements r17 and design r19, the contract unchanged. Next:
    G1 again, `/sdlc g1 launcher-finds-pane`, since its record holds
    design r12 (only K's five places changed); then the release (kit
    0.25.0). Session 216 (2026-12-14, in a loop, plan `8ce4bc2`): G1.1
    and G1.2 read clean again (no schema, no hard core in scope); the 11
    G1.3 readings drafted, all checked, on requirements r14 and design
    r17, asked on issue #240; no reply in 55 minutes, self-wrapped.
    Next: the user's word on #240, then `g1-record review` and
    `g1-check`; then the release (kit 0.25.0). Session 217 (2026-12-14,
    in a loop, plan `9645e23`): #240 closed as asked again on #241, the
    11 readings shown in the session; the user's "Yes" signed G1.3 as
    Johnathan Hyden, seat user, all 11 checked, answered together;
    `g1-check` reads `g1-green`. Session 218 (2026-12-14, in a loop,
    plan `04f65dc`): #237's SC002 (`e863617` touched `herdr/README.md`
    with no `Contract:` trailer) fixed by a reword with the tree
    unchanged; on the user's word (issue #242) the stack merged into
    main in order (#234, #235, #236, #237), tag `v0.25.0` at `82fa83b`
    (#237's merge), and the self-pin PR moves the kit's own pins to it.
45. [x] Build resume-session's three units by `/sdlc execute resume-session
    {unit}`. ks3 is built (session 246, PR #303 on
    `session-244-resume-session-ks3`, stacked on #298): `e86e854`, 24 tests
    in `tests/test_resume_session_restart.py`, the suite 3992 passed,
    Two-Key PASS (QA verifier 7 of 7 mutations caught), kit 0.26.0. The user
    ruled on issue #301 that the second Developer run's result stands, so no
    third run was made. The test-retirer amended 52 tests in the five
    launcher test files and retired none (issue #300). The same branch holds
    `c38dff8`, the user's bug of 2026-12-20: each launcher that ended left
    its `sdlc-loop` tab and the next start opened one more; `herdr_start.py`
    now reuses the repo's open tab (13 test cases, Dev verifier PASS in
    session 247, no blocking defect, its advisories are Next actions 39).
    ks2 is built
    (session 243, PR #298 on `session-243-resume-session-ks2`, stacked on
    #295): `skills/resume-session/SKILL.md` and ADR 0044, 19 tests in
    `tests/test_resume_session_skill.py`, Two-Key PASS (QA verifier 9 of 9
    mutations caught; the user confirmed its exit code on issue #297). The
    Dev verifier's four wording advisories on the skill go to ks3, which
    rewrites the go-on rule: the cold-start's go-on against the wait
    constraint, no way named to read `HERDR_PANE_ID`, `--no-loop` with the
    loop on, and the no-skill bullet's place. ks1 is built (session 242, PR #295 on
    `session-242-resume-session-ks1`, stacked on #290): `herdr_start.py
    --resume [--no-loop]`, 18 tests in `tests/test_herdr_start_resume.py`,
    Two-Key PASS (the QA verifier's by the user's ruling on issue #294,
    advisory 34). The session also added the new test file to the scope
    (issue #291) and rewrote the contract in the controlled words (issue
    #292: 45 lang-check findings that failed CI on #288 and #290). The kit ships
    `/resume-session`, and it turns the session loop on when it is off
    (the user, session 237, 2026-12-18). Requirements signed at r4 on r3
    (session 238, PR #282). Design signed at r8 on r7 (session 240, PR
    #286). The contract `specs/resume-session/contract.yaml` reads
    ready-green (session 240, PR #288): `ks1-resume-mode` (`herdr_start.py
    --resume`), `ks2-kit-skill` (the skill, ADR 0044) and
    `ks3-restart-goes-on` (the go-on rule, the launcher types
    `/sdlc:resume-session`, kit 0.26.0). G1 is green (session 241, branch
    `session-241-resume-session-g1`, stacked on PR #288): the user signed
    all 11 items over requirements r3 and design r7; G1.1 and G1.2 had
    nothing in scope. On item 8, the design's three edges with no check id
    go into the test lists: ks1's holds `--resume` with a failed `loop.py
    on` or herdr call (`herdr-loop: cannot start the launcher (herdr exit
    {N})`) and `--no-loop` with `loop.json` and no launcher (one starts);
    ks2's holds a listed `cairn` skill whose `status` call fails (read as
    no skill).
46. [x] Release 0.26.0: tag `v0.26.0` at `261ce32` (#304's merge). The stack
    (#282 to #303) went to main in one merge, #303's, before Next 41's 0.25.1
    (the user, session 247, 2026-12-20: "until the main branch has the
    skill"). #288 and #290 fail the required checks alone, so no merge in
    order could pass. The page sweep and the live restart test are done (PR
    #304, receipt `RECEIPT_resume-session-ks3_2026-12-20/manual.md`). The
    user accepted SC1.1 as it stands (issue #306): the restarted session goes
    on by itself, and Claude Code condenses its report (Next actions 40). Next
    41's branch holds main since session 247 and is kit 0.26.1 there (PR #270).
42. [x] Build planned-wrap's three units by `/sdlc execute planned-wrap
    {unit}`. pw3 is built (session 251, 2026-12-20, in a loop, plan
    `d8691b3`, PR #316 stacked on #315): `pw3-loop-wrap` at `cb0f5df`, 17
    tests (22 cases) appended to `tests/test_planned_wrap.py`, suite 4311,
    both verifiers PASS in round 1 (the QA verifier ran 5 of its 14
    mutations within the 600 s cap, 5 caught; the Orchestrator ran all 14
    in the background, 14 of 14 caught, exit 0). It releases kit 0.27.0: the
    signed design gives pw3 the next version once 0.26.0 and 0.26.1
    shipped first (`docs/features/planned-wrap.design.md:139`). QA and the
    Dev verifier asked whether the user accepts that; Claude ruled it from
    the design with no stop, and the PR asks for the user's yes. pw2 is
    built (session 250, plan `3af0e7c`, PR #315 stacked on #314):
    `pw2-restart-flow` at `39ab190`, 11 tests, both verifiers PASS in round
    1 (7 of 7). pw1 is built (session 249, plan `7ccee74`, PR #314 stacked
    on #276): `pw1-mark` at `a438717`, 37 tests (49 cases), both verifiers
    PASS in round 1 (7 of 7). G1 passed (session 236, plan `c97b1e0`):
    G1.3 signed with all 11 items checked by the user (issue #278) over
    requirements r3 and design r3. The requirements are signed at r3
    (session 197), the design at r3 (r4) (session 234); intake wrote the
    contract ready-green (session 235, draft PR #276), and the user
    confirmed the three units (issue #277).
48. [x] Release 0.27.0: tag `v0.27.0` at `2fd049d`, #316's merge (session
    252, 2026-12-20, the user on issue #317: "Merge it for me"). Claude
    retargeted #314, #315 and #316 to main, and the one merge closed all
    four PRs of the stack. The self-pin App's PR #318 merged itself at
    `47c8620`. The Dev verifier's three advisories on `cb0f5df` are fixed
    at `13ad266`. SC1.1's manual receipt waits for a build: the first
    planned wrap of an `/sdlc execute` session in this repo's loop, with
    the plugin at 0.27.0, whose next session shows `Execution restarted
    after a planned wrap: ...` and asks nothing. That session records it.
    Recorded: session 258 wrapped `loop-edges/le2-start` at write-tests,
    and session 259 (2026-12-22) showed `Execution restarted after a
    planned wrap: loop-edges unit le2-start, task write-tests, round 2.`
    and went on with no question.
49. [x] loop-edges, the user's pick (session 252, 2026-12-20): the launcher's
    open code items as one small contract, three units. `le3-pins` is built
    by the session (session 262, 2026-12-23, plan `8a66f3d`, PR #331) at
    `fbc4a22` and `572b837`: 12 tests (26 cases) in
    `tests/test_loop_edges_pins.py`, 15 of 15 mutations caught
    (`prove.py --mutations`), the suite green (4444 passed). It ships kit
    0.27.1. No verifier graded it, by the signed design (Consult case 3):
    the PR review is its gate.
    `le2-start` is done (session 261, `6c1db5f` on `8f7d45c`, `2d059b5`,
    `1d48fab` and `f2511b0`, PR #331): 29 tests (104 cases), the suite green
    (4418 passed), both verifiers PASS, 23 of 23 mutations caught. The Dev
    verifier graded it in session 259 and did not run again: no code changed
    after its PASS, and the user's ruling on issue #342 answered its one
    question. The design
    is amended at r6 (`97bd536`) on the user's yes on issue #341: `at` in
    `start.lock` carries its UTC offset, and an `at` more than 60 seconds in
    the future counts as abandoned. For the PR review, two readings by
    Claude that the ruling does not name: the 60-second bound in the future
    also holds for the file's modified time, and an `at` with no offset does
    not parse. r6 carries no `Signed:` row. The rulings that stand (#333,
    #334, #337) are in the design now. Left for later: a loop folder that
    cannot be written ends the start with no line, a full disk while it
    writes the lock ends it with a traceback, though its docs say it always
    exits 0 (the user ruled later on issue #342, asked again as #343 and
    #344; the empty lock left behind is stale after 60 seconds), a stale
    lock that
    cannot be deleted leaves a `.stale` file, and `herdr/README.md:159` with
    `docs/usage/session-loop.md:58` say a resume turns the loop on, with no
    word that a young start lock leaves it off. Its requirements document,
    `docs/features/loop-edges.md`, is signed at r4 (session 253): five
    criteria, 15 checks, 0 OPEN. Its design,
    `docs/features/loop-edges.design.md`, drafted on the engineer seat's
    delegation (session 254), is signed at r4 (session 255, issue #327):
    three units, 0 findings, 0 OPEN. The own tab's record is `tab.json`,
    and `le3-pins` is built by the session, since the team's red proof
    takes no test that passes before the build. Its contract,
    `specs/loop-edges/contract.yaml`, validates ready-green (session 255,
    issue #328): three units confirmed by the user, five terms ratified and
    `hung` amended. G1 passed (session 256, issue #329): all 11 items
    checked on the user's one yes, answered together. `le1-launcher` is
    built (session 257, draft PR #331, `03ca7b1`): both verifiers PASS in
    round 1, 7 of 7 mutations caught, SC1.1 proven on the kit machine. The
    user ruled on issue #330 that a report's temporary file, held by a
    process the report started, stays in the temp folder with no later
    cleanup. The contract takes Next actions
    29, 30 and 39, and pins 24 and 32 as the code behaves today (issue
    #321).
51. The remaining gates, in order (the user, session 263). The run is
    delegated since session 270, and the user renewed it on 2026-12-27 with
    the merges, after the tripwire of session 283 (issue #372): Claude
    merges green PRs, takes its own recommended answers and signs in the
    user's name, and stops only for a real concern. Next step: G3, the inner
    loop (G3.1 formatter, G3.2 analyzer battery, G3.3 strict compile), its
    third unit `gi3-green-holds`, on the branch `session-294-g3-gi3`
    (draft PR #387).
    Session 298 built the last two behaviors; the suite is green and the
    Dev verifier gave PASS, but the QA verifier gave FAIL (231 of 233
    mutations caught): two tests are missing and the code is right. That
    was the third failed round, so the run waits for the user's word on
    fresh rounds. Section 14 of the branch's `plan.md` holds the steps for
    `/sdlc execute g3-implementation gi3-green-holds`; its 38 rulings and
    the grades are on issue #386.
    `gi2-format` is built (session 292): `ruff.toml` pins ruff 0.15.17, each
    Python file has its layout and passes its rules, and `git blame` skips
    the layout commit `0076c35`; both verifiers PASS, its 14 rulings on
    issue #384. From here on, each new or changed Python file needs `python
    -P -m ruff format --config ruff.toml {file}` and `python -P -m ruff
    check --config ruff.toml {file}` before its commit, or
    `tests/test_g3_format.py` fails: say it in QA's and the Developer's
    briefs until `gi4` puts it there, and QA runs both before the red run,
    since the red record holds the file's hash. `gi1-declaration` is built (session 291): `g3-check` with no
    option, both verifiers PASS, its 24 rulings on issue #382. G3 has passed
    G1 and G2: the user signed both reviews in
    session 289, on r3 and r3 (issue #380). Its requirements (session 285)
    and its design (`docs/features/g3-implementation.design.md`, session 286) are
    signed, and its contract is ready-green (session 287): five criteria, 15
    checks, seven units, `gi1-declaration` to `gi7-tree-release`, and kit
    0.29.0. Its feature list is
    `NOTES_g3-feature-list_2026-12-27.md` (session 284): F1 to F8 kept, F9
    to F13 struck (Next actions 49). Each gate is one feature. G2
    is built and live here:
    six units, the last `gd6-venue-release` (PR #370), released as kit
    0.28.0; its rulings are on issues #357, #360, #362, #364 and #368. G3 is
    the first feature that passes G2, so it owes G2 two manual receipts. The
    live `/sdlc g2` review with a person (SC3.1) is half met: the user
    answered the 7 items in session 289, but as one list with drafted
    answers, and SC3.1 asks for one item at a time. The other is met: the
    commit `b622c12` of `gi1` holds its red record (SC1.1). The threat model
    of `declared-commands` stands since session 287
    (`specs/threats/declared-commands.yaml`), so G2.4 reads done for it. Twelve of the 57 conditions are enforced in this
    repo: G0.1 to G0.3, G1.1 to G1.3, G2.1 to G2.5 and G4.12; G2.1 by
    its refusal alone (Next actions 47). Forty-five are only specified: G3
    has 3, G4 11, G5 7, G6 3, G7 5, G8 3, G9 4, G10 3, PL-DOC 3 and PL-PIPE
    3. Learned in G2: after each change to a schema under
    `taskcontract/schemas/`, run `python -m taskcontract g1-record lint
    {feature}`, or G1 refuses the next task. The whole suite runs as four
    parts at once, `-n 4 --dist worksteal` each, the files dealt by their
    measured seconds and the last part `tests` with the others' files
    ignored: 6 minutes, near the limit of 16 processors. The Developer
    cannot run it inside one call, and the wall hook refuses it any narrower
    one: the Orchestrator runs it and sends back the failing assertions. A
    run of `prove.py --record` on this repository's own files needs `-n
    auto` or a split, since one file can pass the 10-minute cap.
    `PYTEST_ADDOPTS='-k ...'` runs a unit's own tests alone in a file of
    many, and `prove.py` hands it on: 28 mutations then took 96 seconds. A
    Developer's work splits in two runs at once when the two share no file.
    No unit's yet: `contract_scope` (`taskcontract/scope_check.py`) raises
    `KeyError` on a contract that holds `!!bool maybe`, so `g2-record
    review` on such a feature shows a traceback; `tests/conftest.py` can
    turn git's background maintenance off for every toy repository (fixed in
    `tests/test_g2_green.py` alone); the `--follow` pane redraws on a
    watched file alone, so G2.2, G2.4 and G2.5 can be stale (the page says
    so); `skills/sdlc/flows/restart.md` R5 says that the run's base is for
    E5, and E3 reads it too; no test holds seven facts of `gd6`'s pages that
    its QA verifier named at approve-tests; and five wording points of its
    Dev verifier. ADR 0045's Decision leaves out that a done unit keeps its
    record. On G2's gate page, an abuse case's check of a contract built
    before G2 had no red run, and a runner that is not pytest and crashes
    with exit 1 reads red. `docs/usage/g2.md` does not say that `done`
    stands in `.sdlc/progress`, which a fresh clone lacks, nor that a test
    declared with a pin may be an ordinary red one.
50. [x] The release of loop-edges as kit 0.27.1 (session 270, 2026-12-25,
    under the user's delegation). An independent verifier reviewed `le3-pins`
    and found one false changelog sentence, fixed at `359a61d`. PR #331
    merged at `d817c24`, which closed #319 too, `v0.27.1` is tagged there,
    and the App's PR #355 merged itself.
41. [x] The release of kit 0.26.1 and self-pin's live receipt (session 249,
    2026-12-20, the user's yes on issue #312). The App `sdlc-kit-self-pin`
    (id 6315797, private, no webhook; Contents, Workflows and Pull requests
    read and write) is installed on this repository alone, its id in the
    Actions variable `SELF_PIN_APP_ID`, its key in the secret
    `SELF_PIN_APP_KEY`. `v0.26.1` is tagged at `83bca41`, #270's merge, which
    carried the whole stack (#247 to #270) into main in session 248 on the
    user's word. The tag's run (50669428465) is the receipt of SC1.1, SC2.1
    and SC2.2: it opened PR #313, which moved the two pins and nothing else,
    `test` and `contracts` passed, and the App merged it with no click at
    `f055b96`, three minutes after the tag. The ruleset read again by `gh
    api` still requires both checks, and its
    `require_extra_approval_for_unattributed_changes` did not block the
    App's commit. Kit 0.26.0 shipped first (session 247), so the 0.25.1 that
    the signed design names became 0.26.1.
47. [x] Build self-pin's three units (the history of Next 41). Session 233 (2026-12-17, in a loop, plan `bcc1cbe`, branch
    `session-233-self-pin-sp3`, PR #270 stacked on #269):
    `sp3-watch-checks` built at `bce40e3` (suite 4106), Dev verifier
    PASS in round 1, QA verifier PASS (10 of 10 mutations caught); the
    test list passed in round 2, after round 1 left SC3.2's chain (a
    `continue-on-error` on a step) and the PR staying open after the
    25-minute window unpinned. Measured 2026-12-17: `gh pr checks
    --json` exits 0 on pending checks, and with no check reported it
    exits 1 with `no checks reported` (none at all) or `no required
    checks reported` (none required); the watch reads both as no
    result. Claude ruled a rerun also closes older self-pin PRs
    (Decision 8). Open for the live run or later, none in the design:
    `gh pr checks` under a `GITHUB_TOKEN` with `checks: read` alone is
    untested; a failed `gh pr create` leaves the branch pushed, so a
    rerun's push is rejected; the PR body says auto-merge is on before
    the call; `gh pr list` reads 30 PRs at most; a third tag push
    cancels a waiting run; a rerun whose check still fails files a
    second SC3.1 issue; a failed check waits for the other's result, up
    to 25 minutes, before its issue. Session 232
    (2026-12-17, in a loop, plan `f8cff30`, branch
    `session-232-self-pin-sp2`, PR #269 stacked on #268):
    `sp2-open-pr` built at `d3c1d6d` and `a8053a2` (suite 4000), both
    verifiers PASS in round 2 (12 of 12 mutations caught). Round 1's
    Dev verifier passed it with an advisory that Claude raised to
    blocking: the open-PR list named no repository, so a fork's branch
    `self-pin/{tag}` would have got auto-merge on this public repo;
    the list now reads `isCrossRepository`, a field the design's
    Sources row does not name yet. Claude answered the questions of
    QA, the QA verifier and the Developer from the design: the tests
    stay in `tests/test_self_pin.py`; sp2 pins the failures of its own
    git and gh calls (exit 1, no later write, no untrue line), and
    SC3.2 stays with sp3. The first green run rewrote the kit's real
    pins: three sp1 cases with a newer tag ran in the repo's folder,
    so every test of the file now runs in a temp folder. For
    `sp3-watch-checks`: draft its tests alone and append them at
    placement, since `prove.py` reads red only when every test of the
    file fails; a rerun that finds its own PR open closes no older
    self-pin PR, so a first run that failed at a close leaves that PR
    open; a failed `gh pr create` leaves the branch pushed, so a
    rerun's push is rejected; the PR body says auto-merge is on before
    the call that turns it on; `gh pr list` reads 30 PRs at most; the
    push uses the App's token only through the workflow's checkout
    step (the design does not settle the first four). Merge order:
    #247, #249, #255, #262, #268, #269.
    Session 231 (2026-12-17, in a loop, plan
    `5dc239b`, branch `session-231-self-pin-sp1`, PR #268 stacked on
    #262): `sp1-read-pins` built at `b424bee` and `e4b09f8` (suite 3921),
    both verifiers PASS in round 2 (12 of 12 mutations caught). QA's two
    questions were answered by Claude from the design: sp1 owns no test
    of the workflow file, and a tag equal to the newest pin with another
    pin older prints SC4.2's line. The Dev verifier failed round 1 on an
    ignored `gh issue create` failure; Claude added one test (3 cases).
    For `sp3-watch-checks`: no test pins the exit code of a failed
    `git show`. For any later amendment: `prove.py` places the scratch
    draft over the committed test file, so copy an amended test file to
    the scratch draft before the two-key. Session 230 (2026-12-17, in a loop, plan
    `8980453`, same branch, PR #262): the user signed G1.3 with all 11
    items checked (stop #267; #266 closed as replaced) and `g1-check`
    reads `g1-green`. For `sp3-watch-checks`, a gap the design's Risks do
    not name: with one run going and one waiting, a third tag push
    cancels the waiting run under GitHub's concurrency rule (Claude's
    reading, not tested), so that run opens no PR and files no issue.
    Session 229 (2026-12-16, in a loop, plan `1e20c40`, same branch,
    PR #262): R1 read ready-green, G1.1 and G1.2 read no schema and no
    hard core in scope; Claude drafted all 11 G1.3 items as checked (item
    9 as not applicable: the design records no reason for no property
    spec) and asked the user to sign them (stop #266); no reply in 55
    minutes, so the session self-wrapped with no review recorded. Session
    228 (2026-12-16, in a loop, plan `d930a7f`, same branch, PR #262)
    fixed G1.3 items 7 and 8: non-goal 1 now also names closing an older
    self-pin PR, deleting its branch and filing the `needs-ruling`
    issues; SC3.1 and SC3.2 joined as SC3.1 and SC3.2 is now a run that
    fails before its PR merges (`Self-pin {tag}: the run failed`), so
    SC3 keeps three checks under ready check 3 (the Next had named it
    SC3.4); the design's last workflow step, `if: failure() ||
    cancelled()`, files it with the run's `GITHUB_TOKEN` and no
    checkout, for a release-form tag alone. Both seats signed (stop
    #264: requirements r13 signs r12, design r17 signs r16); intake
    re-authored the contract on the user's word (stop #265), ready-green
    (`f42ebcf`, Ready rows r14 and r18), lang-check 7 findings rewritten
    to 0. Session 227 (2026-12-16, in a
    loop, plan `748ef6e`, same branch, PR #262): G1.1 and G1.2 read no
    schema and no hard core in scope; the user signed G1.3 on Claude's
    readings (stop #263) with 7 and 8 unchecked, on requirements r9 and
    design r12; `g1-check` reads G1.3 failed (RS301). Session 226
    (2026-12-16, in a loop, plan `0d71d59`, same branch): the engineer
    seat confirmed the design against requirements r7 (r6, r7 signs r6;
    stop #259, #257 closed). Intake then found `sp1-read-pins` with four
    checks and no `+`, past a unit's three sketch entries (schema
    `maxItems: 3`): the design's Units row joined SC4.2+SC4.3 (r8), the
    checks ran again (r9, 0 OPEN) and the seat signed (r11 signs r10,
    stop #260). Intake: `specs/self-pin/contract.yaml` ready-green
    (`bab74d5`), three units kept by the user (stop #261), entities
    `pin`, `needs-ruling`, `release-unit`, `consumer`; `Ready:` rows
    (requirements r9, design r12); 53 lang-check findings rewritten to 0
    with no dictionary change. Advisory: the design's checks before
    signing (E3) do not test a unit past three checks with no `+`; intake
    found it at I4. Session 225 (2026-12-15, in a loop, plan `9597253`,
    branch `session-225-self-pin-resign` stacked on #255): the PO seat's
    checks ran again (r6: 44 findings, CL006 40 and CL008 4, as at r2;
    ready check 4 holds on Non-goals line 52, so its OPEN went: 0 OPEN),
    and the PO seat signed (r8 signs r7, issue #256: "Yes"). No section's
    text changed; the design names no OPEN; the self-wrap came on #257's
    timer, with the design untouched. Session 224
    (2026-12-15, in a loop, plan `9a6dade`): the user kept
    `ready-check-4` at I5 (issue #254); unit `rc4-bounded-line` built
    (`891f682`, ready check 4 at `signing.md:64` now takes "a line that
    bounds each new authorization" when the standing line does not hold),
    the contract's prose moved into the controlled register (`9424a27`);
    receipts 3869 passed, dev verifier PASS with 2 advisories; PR #255,
    stacked on #249. Merge order: #247, #249, #255. Session 222
    (2026-12-14, in a loop, plan `ec370a0`): intake parked the pair
    (`e769c81`, one `Parked:` row in each table) on ready check 4: Q9 of
    the requirements interview lets the standing line "No new
    authorizations are added." not hold, but ready check 4 still asks
    for it (`signing.md:64`). The user ruled (issue #251) that the fix
    goes first, through a small maintenance contract (origin
    `g9-maintenance`, no G1). Requirements signed
    at r3 (session 220, PR #247); design
    signed at r3 (session 221, PR #249, stacked on #247): after a release
    tag push the self-pin PR opens and merges with no click (the user,
    session 197: "Are self pin PRs worth my time?"); `test` and
    `contracts` stay the gate. The credential is a GitHub App the user
    makes before sp3's tag (Contents, Workflows and Pull requests read
    and write; `SELF_PIN_APP_ID`, `SELF_PIN_APP_KEY`): the run's
    `GITHUB_TOKEN` cannot push the pin change to
    `.github/workflows/sdlc.yml`. The release PR then closes its own
    Next. Session 221 (2026-12-14, in a loop, plan `67b3645`): the
    engineer seat took Claude's recommendations from O4 on; 0 findings,
    0 OPEN; one risk, main's ruleset's undocumented
    `require_extra_approval_for_unattributed_changes`, measured at the
    first live run.

## Next actions

Opener: Next 26, G1's open edges, is closed (B6 last, session 161). The
engine's M0 passed G1 and its unit 1 ran G2.5 by hand (`d2dafba`),
so the user's 2026-10-20 hold on G2's venue and G1's open edges is
lifted. The readings of PRs #116 and #119 that cost something entered
design r16 and closed with `s8-honest-reads` (session 157). The Haiku receipts agent's question
closed with Next 8: Two-Key now takes its receipts from `receipts.py`
alone. `s10-words-and-folds` folded `g1.py`'s `Ready:` row reader and
`tree.drift`'s into `g1.ready_revision` (session 159);
`progress._target` has one caller left.

1. [x] The pilot's config line, in the engine's session; the engine's
   install ref moves to the release that carries G1 (pull, not push).
   Its feature document needs a new intake before its G1.3 can pass:
   its `Ready:` rows read `signed r3` (reading 3, kept in session 93).
   Done in the engine's own sessions, found in session 121: its CI pin
   moved to `v0.20.0` at `6d0c999` (2026-10-18), `G1` joined
   `active_gates` at `7fecf43`, intake wrote r9 from the request half at
   r7, and G1.3 passed all 11 items, signed by the engineer seat on
   requirements r7 and design r7, at `1da34dd` (2026-10-20).

2. Deferred from 0.18.0's sweep (Two-Key's advisories, rounds 1 to 3),
   measured in session 162 against main at `0c2f9f6` and the engine's
   record (`E:/ImSimProject/engine`: `m0-window-vulkan-cleared-frame`
   and `subset-lint`, each through both interview runs and intake). The
   2026-10-05 feedback named none. A consumer met four of the 27, and
   the measure found a fifth; each is a unit candidate, in no unit yet:
   - S3 never asks for each output kind (`solution.md:50`, unchanged
     since 0.18.0): in both designs ready check 12 found outputs S3 had
     not drawn, each closed by a way back after signing (engine
     `subset-lint.design.state.yaml:326,332`,
     `m0-window-vulkan-cleared-frame.design.state.yaml:246,252`).
   - No step writes the Record: O6 writes "(none: intake writes the
     record)" (`opening.md:36`; a test pins the string) and intake never
     names it. Both features wrote it by hand at merge (engine
     `b1b11b7`, `e029f96`).
   - After a ready intake the design's Contract block still reads
     "(none: intake writes `specs/{id}/contract.yaml`)" (engine
     `subset-lint.design.md:615`,
     `m0-window-vulkan-cleared-frame.design.md:322`), and the status
     line moved to merged by hand (`b1b11b7`), against ADR 0036.
   - I3's "contract already exists, ASK" says nothing for a re-intake
     (`intake.md:26`): m0's re-intake removed the r3 contract by hand,
     since the write-guard denies a session on a ready contract (engine
     `7116a92`).
   - Found by the measure: O5 records material "under
     `answers.{section}` with `source: material`" (`opening.md:34`).
     Both engine runs read that as a mapping, and the draft check reads
     a mapping as no entries (`taskcontract/lang.py:482-484`), so it
     reports 0 findings on 0 checks. Each run reshaped its answers by
     hand before the check (engine `subset-lint.state.yaml:129`,
     `subset-lint.design.state.yaml:325`).
   Parked: each stands on main, and the engine never ran its path or ran
   it with no symptom. Each is a change of behavior or a sentence a test
   pins word for word.
   - The interview: E2 gives a free path (`CHANGELOG.md`) no exemption
     (both designs had no release unit, so E2 skipped); P6 writes
     `next: P1` before Q15 proposes a changed check's scenario again
     (the engine went back twice, no check changed); Q14 names `amends`
     but never asks it, and its record has no field for it; the
     "sections written" count is one a seat cannot check (all four
     documents wrote it, no symptom); Q15 withheld the scenario for a
     check Q11 accepted, as thin (`d3`); a state-file line with an
     unquoted colon makes the file unreadable and no step says to quote
     (`d3`; the same class broke the engine's hand-written
     `specs/components.yaml`, `1da34dd`); S12 routes into E1 to E5 in
     the same turn (`d3`); a design run lets a unit hold four or more
     checks with no `+`, and I4 places only a pair a `+` joins (`d5`;
     every engine unit holds two or three).
   - Intake: I5 still offers `strike` on a feature document.
   - The command: with a repo dictionary that cannot be read, `--draft`
     prints its `CL000` line and still ends `(no dictionary here - door
     at rest)` (`lang.py:566-599`); it runs no rule of `vocab-check`,
     while `docs/usage/feature-document.md:202` and the contract's SC2.1
     say "through the vocabulary check".
   - Pages: `docs/controlled-language.md` never names `CL014` or
     `--draft`; `docs/usage/install.md` section 2 never says the
     interview needs the plugin, nor pins its `pip` line; "each heading
     followed by its tag" (the interview's `SKILL.md:56`), where
     Traceability and the Appendix carry tags on their blocks (a test
     pins it; the engine writes no tag lines, by its own ruling);
     `skills/sdlc/SKILL.md:97` uses "parked" for a contract held at
     draft and for a parked pair.
   Closed by the measure. Gone on main: S6's release unit (E2 asks the
   seat when the rows leave it unclear); E6's way back into a
   request-half section (a design run writes nothing there); the case
   with no engineer seat (a design run always asks for one); S2 calling
   the engineer seat's places refusals (they are the PO seat's now);
   `intake.md`'s two meanings of "above" (one left); `MAP.md:41` (the
   file left in the Cairn 2.0 migration). Kept as history:
   `docs/features/feature-document.md:413`'s "eighteen sections", a
   signed record of a released feature whose count ADR 0037 amends.
3. Prerequisite 7: feature documents for the 15 contracts without one,
   each through its own interview.
4. Small, parked: `test-retirer.js` has its agent wait on the whole
   suite, and the run dies when the agent returns (session 68); hand the
   suite run to the session. Its overlay cannot delete a file, and its
   `tar` step needs `--force-local` under Git Bash (session 69). t4's
   four Two-Key advisories (USAGE's "The `G0` verdict still reads from
   the validator" unqualified; three wrap nits; the ratified Diagnostic
   term, `specs/vocabulary/diagnostic.yaml`, still says "under its
   condition", which only a ratification changes);
   `taskcontract/__main__.py:85`'s `--follow` help still describes the
   0.15.0 pane; Two-Key's wording advisories (CHANGELOG's and ADR 0032's
   "a closed contract reads done whatever its verdicts read" omit the
   later-record limit); two test gaps (no pane test for a `parts:` list
   without `evidence` hiding a seat; `tests/conftest.py`'s row pattern
   splits a plain name at its first ` [`).
5. Deferred, carried: `glossary-alias-disjointness` (parked by the user,
   2026-09-26; it needs a pair before it unparks, and reads G1.3 `failed`
   with RS302 until then, requirements r10); `derived-language` (prerequisite 5); ADR 0029's appendix
   copy and Gherkin for project-tree; flag the Claude pane itself; the
   hook's key action and its four known edges, in its README;
   `.sdlc/config.yaml` still lists `plan.workflow.json` as a free path;
   the advisories at `a800c34:STATE.md` Next actions 4; `spec-doc-type`;
   the demo intake; wave B; 5b; the G4.6 finding;
   `no-check-reads-the-source-document`; the prototype renderer's two gaps
   (`styled-rendering`); honest and dishonest functions, conditions on
   checking and generating tests
   (`NOTES_honest-functions_2026-10-04.md`, a feature document once it
   becomes work); `document-split`'s three later features (the fourth
   case computed from a list of public contract paths, Claude's review
   of a design in a fresh context, a PR brief for the final reviewer);
   the tree names no feature in flight (the user, 2026-10-07); a design
   run's opening fixes no shape for its copy of the terms
   (`opening.md`); the interview's `SKILL.md` reads `$1` as the second
   word under this harness; `STATE.md` runs past 800 lines against its
   one-page contract, most of them Standing practice (session 89, the
   audit's `BUDGET-STATE`); the document theory
   (`NOTES_document-theory_2026-10-10.md`, session 91): the feature and
   design formats in the shapes agreed there, a feature of its own
   through the interview, with its open points (an area level in the
   tree, how the test is sat); that file's example, the tree opening on
   unfinished work, is the 2026-10-07 idea above, with a question on a
   test labelled SC2.3; a lean Claude Code launch profile, the user's to
   handle and no kit feature (`NOTES_lean-system-prompt_2026-10-11.md`,
   session 94): a replacement system prompt and a trimmed tool set,
   about 17K fixed tokens against 44K, nothing installed; the process's
   cost, what session 96 left parked
   (`NOTES_process-cost_2026-10-12.md`): a custom agent type with a
   smaller start than the 50K each agent pays before it reads a file,
   and Gemma for a narrow check with no tools, called from a script.
6. Left by session 107's sweep of `s6-release`'s advisories: `README.md`'s
   "What ships today" omits the tree and the vocabulary layer, and its
   "54 specified conditions" row reads 57 in `docs/gates.md`.
7. `w1-session-size`'s Two-Key advisories (session 113): the hook looks
   for `.sdlc/workflow.md` in the event's `cwd`, so it goes silent once a
   session's `cwd` moves to a subfolder; `hooks.json` runs bare `python`,
   which exits non-zero on a machine without it; `main()` leaves the
   stdout write unguarded; ADR 0039's "only this repository holds one"
   holds since w2 (session 115).

8. `w2-workflow-file`'s Two-Key advisories (session 115): the reader
   skips a diagram line it cannot parse (`ghost(Ghost)`, `a --- b`), so a
   node in another shape escapes every check; a second row for one node
   is ignored with no refusal; the table reader takes the line after the
   header as its separator, whatever it holds. None touches the real file.

9. A watched `node` session (the user's question, session 123):
   `taskcontract node` starts an interactive `claude` with no prompt, no
   log and none of the spawn watchdog's three marks
   (`docs/usage/node.md:15-27`), so no session can watch one it starts.
   Parked: execution-team's e4 and e5 give the session the Orchestrator
   seat through workflows, which report progress and notify at their end.

10. Four enforcement gaps, found against Dave Kiss's talk "Eulogy for the
    Software Engineer" (session 124), in no feature yet: the
    `protect-main` ruleset requires a PR but no status check, so a red
    `ci` or `sdlc` run still merges; no CI job runs the declared test
    command before a merge (G4.11, named only in
    `.github/workflows/sdlc.yml:31-33`; e1 declares the command); the kit
    has no root `CLAUDE.md`, so no session loads `README.md`,
    `ARCHITECTURE.md` or the ADRs; no hook checks the `Theory:` trailer
    here, and none of the eight commits before session 124 carries one.

11. `e2-scripts`' Two-Key advisories (session 125), for e4 to e6: on
    Windows `prove.py`'s timeout kills only the direct child, so a
    `test.bat` that starts a hung program may outlast it (`receipts.py`
    kills the tree; e6's batch run meets this first); a build that
    cannot start names the test command in its 254 line;
    `--mutations` with an empty list passes with no mutation run, so
    the QA verifier must give at least one; `tarfile`'s `filter="data"`
    needs Python 3.10.12 or later, under `requires-python >=3.10`.
    `e3-wall`'s (session 126): the hook splits a Bash command into words
    only, so a walled path glued to a shell operator (`cat
    tests/run_a.bat;`) is one word that misses a glob entry (folder
    entries still hold); on Windows a Git Bash path (`/e/repo/tests/...`)
    resolves outside the root and passes. Both stand on the usage page
    among the calls that can still pass. ADR 0040 (e4) amends ADR
    0039's "a plugin hook never blocks" for `hooks/wall.py`.
12. For e5: the wall refuses the end of a walled task when the contract's
    id starts a walled path. e4's manual receipt
    (`RECEIPT_execution-team-e4_2026-10-27/team_start.md`, run A): with
    `wall.code: [greet/]` and contract `greet`, the hook refused the
    session's own `progress done greet/greeting/write-tests`, since the
    task file still named QA. e4's flow removes the task file after
    `progress done`; e5's `task.py end --unit {contract}/{unit}` meets
    the same hook. Closed by e5 (session 129): the flow removes the task
    file before each `task.py end`, `fail` and `stop`, as QA's tests pin.
13. The wall refuses the Developer's run of a declared `test.command`
    that names a walled folder: probe (session 129) `python -P -m pytest
    tests -q -n auto` under `functional: [tests/]` gives `Task green:
    Developer reads no functional test: tests`. A defect of e3 with e4
    (e4's receipt ran `pytest -q`). The kit's declaration dropped the
    word at `60c52b7`; every consumer whose command names its functional
    folder still meets it. Session 129's reading: the hook passes the
    declared `test.command` and `test.build` word for word. Closed by
    session 133 (`a4d5e44`, kit 0.21.1): it does, and the kit's command
    names `tests` again.
14. `e5-rounds`' Two-Key advisories and questions (session 129), for e6:
    the flow passes verifier text to Bash in double quotes (`--reason
    "{reasons}"`, `--question "{question}"`), so backticks, `$` and quotes
    in a reason run or break the call (a file would not); after a
    QA-channel FAIL at two-key, prove-red cannot prove red against code
    already green (session 129 ran it at the unit's base by hand; the
    QA verifier takes no `--at`); a QA verifier question at two-key
    reports "from Dev verifier"; the rounds file outlives an abandoned
    run; `gh pr create` has no failure path past a non-zero exit; the
    stop sample's join (`: ` and `, `) differs from the flow's `; `; the
    design's e5 row reads "Retirements: none" and names
    `gh pr create --draft` alone (the flow pushes first). A headless
    `claude -p` session kills a background workflow after 10 minutes of
    waiting (the QA verifier's two-key, 22:18 to 22:28), so the
    parent session ran that member twice. Session 133 (`b7beb4c`, kit
    0.21.1) closed the quoting (single quotes), prove-red after a
    two-key FAIL (it runs at the run's base, `--at`), the question's
    name (`qa-verifier`) and the join (the stop sample's); the
    `gh pr create` failure path was closed already (E9). Still open: the
    rounds file after an abandoned run (Next 24 decides what a stopped
    run keeps); the design's e5 row text (a signed document, no behavior
    turns on it); the 10-minute kill (Claude Code's limit).
15. `e6-batch-run`'s findings (session 131): while a task file stands,
    the wall refuses the Orchestrator's own calls as the running
    member's (`Glob **/*` during write-tests, refused as QA's), since
    `hooks/wall.py` reads only the task file's operator; the usage page
    now says so, and the design never drew it. The flow records tasks,
    never a check, so after a green run the tree reads the unit `doing`
    and its checks `to do`. On Windows the team's Git Bash puts GNU
    `find` and `sort` before System32's, so a batch suite must put
    System32 first itself (the engine's `test.bat` before its first team
    run). The Dev verifier's advisories on the fixture: a name holding
    `&` or `^` breaks `greet.bat`; its prompt points at feature-document
    sections a consumer's document may not have. Its round 3 advisories
    on the release: `standing-practice.md:13-14` still says Two-Key's
    receipts agent runs on Haiku; the changelog's e2 bullet says
    `receipts.py` runs `test.file`, though it runs the receipts file's
    lists; its e4 bullet and `ARCHITECTURE.md:38` say each member is a
    workflow, though the Orchestrator and `receipts` are not. Session 133
    (kit 0.21.1) closed the Orchestrator's refusal (the hook holds only a
    call with an `agent_id`, `a4d5e44`), the tree after a green run (the
    flow closes the unit, `b7beb4c`), the Dev verifier's sections
    (`b7beb4c`) and the three stale pages (`255892d`, `7e51796`). Still
    open: the engine's `test.bat` puts System32 first (the engine's
    repository); `&` or `^` in the fixture's name (no consumer runs it).
16. Session 133's Two-Key advisories, in no unit yet: the hook cuts each
    `--opt=value` word to its value before it compares with the declared
    commands, so a declared word of that form never matches (the usage
    page states the limit); the flow's `"reasons": {reasons}` arg is a
    joined string the Orchestrator must put in JSON quotes, and the flow
    never says so; the unit's close (`progress done {contract}/{unit}`)
    has no failure path; the hook runs `git` (once, twice while a task
    runs) for each of the session's own calls before it reads
    `agent_id`, which could pass them first.
17. The interview's W1 (`skills/product-specification-interview/flows/output.md`)
    offers the Google Docs form as Markdown to paste; the user (session
    135) wants a link to a real Google Doc, or no question at all. The
    route exists: the styled-rendering prototype writes a .docx, and the
    Workspace connector's `import_to_google_doc` takes it from
    `~/.workspace-mcp/attachments` by a `file:///` URL (sessions 32, 50).
18. `rs2-restart`'s Two-Key advisories and receipt findings (session
    142), for rs3 to rs5: E3's `keep --value '{draft}'` and E7's
    `--value '{receipts}'` carry no quoting rule, and the SC2.1 receipt's
    E7 call failed once on a Windows path's backslashes (`--file` avoids
    both); `--answer` on a unit with no stop record reaches the members
    as text, not an object; `restart --go` removed a task file that named
    another unit (fixed by rs4); the restart reads no progress record, though the usage
    page, `restart.md` and the design say it does; `end --run` leaves the
    empty contract folder. And the kit's `test.file` runs without `-n
    auto`, so the QA verifier's four mutations on `tests/test_restart.py`
    (about 170 s a run) outlast the 600 s Bash cap.
19. `rs3-fresh-rounds`'s Two-Key advisories (session 143), for rs4 and
    rs5: `--fresh` clears the channel on a stop of any kind, and on an
    abandoned run, though only a third FAIL's enough ruling passes it;
    `--enough` is named only in `restart.md`, not in `execute.md`'s E2
    (at 11,991 of 12,000 characters); the not-enough block stands
    between R3 and R4 outside a numbered step. And the QA verifier
    starts each two-key with more mutations than the 600 s cap holds (7,
    then 9, about 100 s a run), so each round lost one killed run before
    it cut to four.
20. `rs4-abandoned`'s Two-Key advisories and review findings (session
    144), for rs5: `--go`'s help text (`task.py:200`) still says it
    removes the task file, though it now removes one only when it names
    the unit; R4's `--fresh` paragraph opens "On yes", which an
    abandoned run's yes could be read to reach, and only the first
    paragraph's "never `--fresh`" settles it; no test pins that R1's
    abandoned path goes through R5, the defect the session's review
    caught. And the SC5.1 receipt's three headless launches read 1.40M
    from the cache, against a plan of 0.4M to 0.7M: each re-reads E1's
    and E2's files over 7 to 13 messages before its first flow call.
21. `rs5-release`'s findings (session 145). The team's flow has no
    notion of a manual-receipt check: approve-tests requires every sketch
    pinned by a test (`qa-verifier.js:131`), and the Dev verifier grades
    two-key on the files as they stand, so a unit whose checks are
    receipts fails both until the session's answer or the receipt lands
    first. After a third FAIL the answer reaches only the channel's member
    (`restart.md` R3), never the verifier whose bar it sets. A text test
    of "reads only" over flow prose invites an open-ended hunt; the
    allow-list lint held only under the user's bar. `task.py restart`
    drops `read_progress`'s problem lines, so a progress file that does
    not parse shows as "no record" lines with no reason; `RESTART_ORDER`
    copies the seven tasks' order; the module docstring's `--go` sentence
    reads "the task file, the task file only when it names this unit".
    The restart line carries the whole kept draft (about 10K characters
    at an approve-tests stop). The QA verifier's two-key ran `prove.py`
    with `-n auto` added to fit the 600 s cap, and started with 12
    mutations before cutting to nine.
22. Score seat prompts on behavior, not only form (the user, session 155,
    after DSPy's "program, don't prompt", dspy.ai). PromptLang checks a
    prompt's form; nothing checks that an edited seat prompt still reaches
    the verdicts it reached before, so a prompt can drift unseen. The
    untracked `RECEIPT_*` folders hold past runs whose verdicts are known: a
    replay of a changed seat prompt against them, scored by verdict
    agreement, would catch the drift before it ships. The same replay runs
    when a seat's model changes, and records tokens per verdict beside the
    agreement (the user, session 201, after a video's private benchmark of
    real bugs rerun on each new model). Later, on that score
    alone: mine the verifiers' FAIL reasons for seat-prompt edits (DSPy's
    GEPA). Not before e7.
23. Give `prove.py`'s export a git (e7's two-key, session 156). The
    export is a `git archive` with no `.git`, so a pin that asks git
    fails the mutation pass's baseline and no mutation runs. e7's
    `listed()` falls back to the file's presence there (`471622f`), so a
    mutant that only untracks a file goes uncaught. And `prove.py`
    overlays `{scratch}/draft/` on the export, so after a hand amendment
    a stale kept draft shadows the committed test: e7's QA verifier
    deleted it to pass its baseline. Clear or refresh the draft before
    two-key.
24. [x] session-loop's G1.3 gaps (session 168), checked by the user with each
    gap recorded here. Item 8: two external dependencies have no failure
    criterion: herdr failing under the launcher's pane calls, and `gh`
    unreachable or signed out (only the missing label has one); the loop
    falls back to today's hand restart. Item 9: the timer's minute rule
    (design Constraints: the stop plus 55 minutes, cut to the minute,
    moved off :00 and :30) has no property spec; at l1's approve-tests,
    pin it as one: for any stop time, the timer lands 54 to 56 minutes
    later and never at :00 or :30. Item 9 closed in session 169:
    `tests/test_loop_files.py` sweeps every second of one day and the
    last hour of three month and year ends. Item 8 ruled (session 252,
    issue #321): herdr's half is 32's decision 6, pinned. A failed `gh`
    call prints one line, files no issue, and the stop goes on as an
    ordinary stop with no timer. Next 49 pins it. Closed: `le3-pins`
    (session 262).
25. A timing flake (session 169): `tests/test_pane_renders.py::
    test_sc4_3_a_source_change_renders_within_two_seconds` failed once at
    2.22 s against its 2.0 s bound under `-n auto`, then passed. Session
    188: 2.58 s in sb1's receipts, 1.90 s alone right after. It cost sb1 a
    Developer round, since a red receipt is a failed round whatever failed.
    Session 192: 3 runs of 3 under `-n auto` (3.67 s, 2.16 s, 3.32 s); it
    cost sb3 a round and a stop, and the user ruled sb3's receipts deselect
    it and run it alone. The fix (a wider bound, or the test alone in the
    declared receipts) is still open.
26. [x] The loop's go-on rule lives only in the user-global `/resume-session`
    (session 182); say it in the kit's SessionStart line too
    (`hooks/loop_on.py`), for a user whose skill lacks it. No SC1 check
    covers a restarted session going on with Next: SC1.1 reads only that
    its ready-state names Next. Next 45 ships the skill in the kit. Closed
    by 0.26.0 (session 252's check): the kit ships `/sdlc:resume-session`,
    and `tests/test_resume_session_restart.py` pins its go-on rule (SC1.2,
    SC1.3).
27. The checks before a design's signature hold none for a unit of more
    than three sketch entries; intake has found one five times (the
    latest in session 184, sb1's six).
28. [x] session-loop-sidebar's G1.3 gaps (session 185), checked by the user
    with each gap recorded here. Item 8: the design states a failed herdr
    report (one line, 5 seconds, a retry), a `due` in the past
    (`waiting 0m left`) and a half-written `waiting.json` (keeps the last
    value for one poll), and no check id covers them; a whole
    `waiting.json` with a bad `due` is stated nowhere. Pin the failed
    report at sb1's approve-tests and the `waiting.json` cases at sb3's;
    the bad `due` needs a ruling there. Item 9: no property spec. At
    sb1's approve-tests: a token is reported only when its value changes
    or its last report failed. At sb3's: for any `due` and clock, the
    minutes are the whole minutes left, never below 0. Closed (session
    252's check): `tests/test_herdr_loop_sidebar.py` pins each case, the
    bad `due` as its Open detail 1.
29. [x] sb1's two Two-Key advisories (session 188). Closed by sb2
    (`8e6329e`): `herdr_loop.py`'s module docstring named neither the
    sidebar reports nor loop off's exit 0. Open: on Windows
    `subprocess.run`'s timeout waits for the pipe after the kill, so a
    child of herdr that holds the pipe would stretch a report past 5
    seconds; not seen on a real herdr. Closed: `le1-launcher` (session 257).
30. [x] While `os.replace` cannot move a sentinel, the launcher only tries the
    move again: it reads no loop off, exit or hang until the move succeeds.
    0.23.0 has this for a `continue` sentinel, sb2's set-aside at start for
    an old `self-wrap` or `pick` one (session 190); not seen on a real run.
    Closed: `le1-launcher` (session 257).
31. A PR review packet (the user, session 201: a large diff goes unread,
    and the final PR review is the only human gate). Trace each signed
    criterion to its test, receipt and hunks; list the hunks no criterion
    explains, which the user reads; the rest rests on mutation-proven
    receipts. Start it as a feature document by interview.
32. launcher-finds-pane's G1.3 gaps (session 203), checked by the user
    with each gap recorded here. Item 8: the design states herdr's
    failure (decision 6: `cannot list herdr's panes`, exit 2, and no
    Claude pane during a follow; decision 12: `cannot start the
    launcher`, exit 0), and no check covers it; a failed `git rev-parse`
    is stated nowhere. Pin decision 6 at lf2's approve-tests and
    decision 12 at lf4's; the failed `git` call needs a ruling at lf2.
    Item 9: no property spec, because the search and the follow are
    small case tables, each case a check; the invariants are design
    constraints 3 and 6. Item 6, a note: a launcher's tab stays open
    after the launcher exits, so `herdr_start.py` leaves one tab for each
    automatic stop, and for each `/sdlc loop off` then `/sdlc loop on`
    (session 206's G1); rule at lf4 whether the start reuses its tab.
    Session 252's check: decisions 6 and 12 are pinned
    (`tests/test_herdr_loop_pane.py:642`, `tests/test_herdr_start.py:64`),
    and the start reuses its tab since 0.26.0. The failed `git rev-parse`
    ruled (issue #321): a failed `git -C {cwd}` call counts that pane as
    not the repo's, and a failed `--show-toplevel` falls back to the cwd,
    with no line, as `herdr/herdr_loop.py:232-248` does. `le3-pins`
    (session 262) pins the failed `--absolute-git-dir` in the start and in a
    launcher given no pane, as SC5.3 says. Open: no test pins that call in a
    launcher given its pane (`herdr/herdr_loop.py:345-348`, the path each
    started launcher takes) nor the `--show-toplevel` fallbacks
    (`herdr/herdr_loop.py:283-285`, `herdr/herdr_start.py:388-390`), the pane
    search's call is pinned in part, and no check of loop-edges names them
    (the review of PR #331, session 270).
33. [x] `docs/usage/session-loop.md:66` says `/sdlc loop off` "clears all of
    it", but only a running launcher clears, and only the pane's three
    tokens: the space's `sdlc_loop` stays until a launcher starts again
    (`herdr/herdr_loop.py:28-34`; seen in session 197 after session 195's
    `/exit`). CHANGELOG 0.24.0 states it right. (Numbered 31 on PR #226,
    33 at its merge with main.) Fixed in session 252.
34. The QA verifier's mutation run at two-key reads one test file, the
    unit's red-proven one. A unit whose old path an existing test file pins
    (ks1: no `--resume`, pinned by `tests/test_herdr_start.py`, which
    passes at base and so cannot join a red proof) reads FAIL on a mutation
    that the other file catches (session 242: `resume-always-on`, 36 cases
    failing there; the user ruled PASS on issue #294). The fix: the run
    takes every test file of the contract scope that the mutated file's
    tests live in, or the draft names them.
35. [x] ks1's Dev verifier advisory (session 242): the module docstring of
    `herdr/herdr_start.py` still says the start "prints at most one line"
    and its usage names neither `--resume` nor `--no-loop`; line 4's "the
    step `/resume-session` gains" reads stale until ks2 ships the skill.
    ks2 or ks3 can fix it, since both touch the start's pages. Done:
    session 247, `00ce4ae`.
36. A member's `questions` that only confirm stop the run like a real one
    (session 243): the Developer's two at green (issue #296: plain text,
    and the go-on rule waits for ks3) and the QA verifier's beside its
    two-key PASS (issue #297: no exit-code line, which the Bash tool prints
    only on a non-zero exit). A two-key restart runs both verifiers again,
    so the session closed two-key on both PASS grades by the user's ruling.
    The fix: the members' prompts tell a question from a note, and say that
    the Bash tool shows no line for exit 0. Session 245 hit it again: the
    Developer's one entry beside a passing suite was a note on a chained
    command the hook refused (issue #301), and the stop, unanswered,
    self-wrapped the session.
37. The execute flow has no task for a design's Retirements (session 245):
    ks3's row names five launcher test files, which the wall bars the
    Developer from, so the Developer stopped at green (issue #300). The
    session ran the test-retirer by hand, with the new `herdr_loop.py` as its
    overlay and its test command cut to the five files. The fix: a retire
    task before green when the unit's row lists retirements.
38. [x] ks3's Dev verifier advisories (session 246), for the 0.26.0 release
    sweep: `herdr/README.md` item 6 and `docs/usage/session-loop.md` say the
    start prints nothing in a repo where no loop has run, which holds only
    without `--resume`, and no page documents `--resume`; the 0.26.0
    changelog date; `docs/components.md`'s session-loop row lacks
    `skills/resume-session/SKILL.md`; `herdr_start.py` line 4 (item 35).
    Three of ks2's four stay open in the skill: no way named to read
    `HERDR_PANE_ID`, `--no-loop` with the loop on, and the no-skill bullet's
    place. Done: session 247, `00ce4ae`. The three skill leftovers are in
    the 0.26.1 skill (session 252's read).
39. [x] The tab reuse's Dev verifier advisories (session 247, `c38dff8`): the
    start reads a tab as free by its label, its one pane, no agent and the
    repo's folder. So it types the launcher's command into a shell of the
    user's own that runs something in a tab of that label, and a second start
    in the moment before the first launcher writes `launcher.json` types into
    that launcher's pane. No test covers either. And
    `specs/launcher-finds-pane/contract.yaml` still says "from a new tab",
    which the user's ruling of 2026-12-20 replaced: the sentence is the
    user's to change. Ruled (session 252, issue #321): the sentence reads
    "from its space's one `sdlc-loop` tab, reused when free, else a new
    tab". The start reuses only the tab `launcher.json` names as its own,
    and it takes an atomic lock before it types. Next 49 makes all three.
    Closed: `le2-start` (session 261) and `le3-pins` (session 262).
40. [x] Claude Code condenses a message written between tool calls (session 247,
    measured on 2.1.353): the screen and the transcript keep one or two
    sentences marked `summary`, and the full text is not kept. So the ready
    state of a restarted session (SC1.1) shows as one sentence, never as its
    three lines. Twelve live sessions billed 147 to 438 output tokens there
    and kept 86 to 237 characters. Three rewordings of the skill changed
    nothing. A message that ends a turn is kept whole, so a fix would put the
    report in the closing message, which is a change to the signed SC1.2.
    Grade a live receipt by the billed tokens too, not by the kept text alone.
    Closed (session 252, issue #321): no change to SC1.2, as the user
    accepted SC1.1 on #306. The condensing is Claude Code's, not the kit's.
41. [x] `pw1-mark`'s Dev verifier advisories (session 249), taken by
    `pw3-loop-wrap` at `cb0f5df` (session 251),
    which adds to the same test file: no test holds the user's ruling on
    issue #311 (`task.py wrap` on a `run.json` that does not parse marks
    nothing and prints the `has no run.json` line); and `task.py`'s
    docstring says a file that does not parse is absent "except to
    `restart`, which reports it", though `restart` reads such a
    `wrapped.json` as absent and reports nothing.
42. A team member cannot run the whole suite or a long mutation run
    (session 249): the suite takes about 460 s now and has taken 761 s, a
    foreground call is killed at 600 s, and the wall refuses the Developer
    any narrower pytest command. In session 249 the Developer checked by
    hand and the session ran the suite, and the QA verifier ran from a
    session copy of `qa-verifier.js` whose two-key command carries
    `PYTEST_ADDOPTS="-n auto"` (one serial run of `test_planned_wrap.py`
    takes 213 s). The fix in the kit: the members' prompts say so, and
    `.sdlc/config.yaml`'s `test.file` runs with `-n auto` (item 18).
43. The team has no path for a test that passes before the build (loop-edges'
    design, Decision 6): `prove.py`'s red proof wants every test to fail, and
    the QA verifier reads a test of today's code as a defect. `le3-pins` was
    built by the session for that reason, proven by mutations alone.
44. loop-edges' leftovers in `herdr/herdr_start.py`. A loop folder that cannot
    be written ends the start with no line. A full disk while it writes the
    lock ends it with a traceback, though its docs say it always exits 0 (the
    user ruled later: issues #342, #343 and #344). A stale lock that cannot be
    deleted leaves a `.stale` file. And `herdr/README.md:159` with
    `docs/usage/session-loop.md:58` say a resume turns the loop on, with no
    word that a young start lock leaves it off.
45. At the launcher's start, a sidebar report that fails goes again at once,
    not 2 seconds later: `watch` refreshes the sidebar before its loop and
    again in the first poll (session 262). A herdr that hangs costs two
    5-second waits there, and the line can print twice.
46. English steps that translate to code (the user, session 263, for later):
    an LLM writes logic in fixed English phrases, a checker rejects any line
    that matches none, and a program translates the steps to Python and then
    other languages. The phrases, the construct taxonomy, the sources and a
    first trial are in `NOTES_english-steps_2026-12-24.md`. A feature
    document once it becomes work, in a repo of its own on Claude's
    recommendation.
47. G2.1's design-level model check, F8 of G2's feature list (struck for now
    by the user, session 264): a model of the chosen design that TLC or the P
    checker passes, for each hard core. Neither the kit nor the engine
    declares a hard core, so nothing would use it. Build it when a repo
    declares its first: until then a declared hard core reads `to do` at
    G2.1 and keeps G2 shut for the features that touch it. G1.2's checker
    code (`taskcontract/g1.py`) is the start.
48. The red run of G2.5 can still record a behavior pin with no proof in
    two rare cases (`gd1-red-record`, session 270). A test that depends on
    something outside the export, or that is flaky, fails in the pin run
    whatever the mutation does: a run of the fresh export with no mutation
    first would show it, at one more run a pin. A `setUp` of `unittest` that
    fails counts as the test's own failure. One message is wrong, with no
    record left: a run that `pytest.exit` ends names a test `?`. Also open:
    no test covers a pin whose name spans two classes with different ids
    (`workflows/tools/prove.py`, `prove_unit`), and `docs/conventions/prove-py.md`
    step 3 does not say that such a pin gets no run.
49. What G3's feature list struck (session 284,
    `NOTES_g3-feature-list_2026-12-27.md`). House conventions compiled into
    analyzer rules from a ratified registry (F9, ADR 0009): build it when a
    repository ratifies its first registry; until then a house rule enters
    as one more declared command. A baseline of findings that only shrinks
    (F10): build it when a repository with findings wants G3 on. A Python
    overlay in `/sdlc init`, as .NET has one (F13): build it when a new
    Python repository adopts the kit. The same commands on the merged result
    (F12) are G4.1, the first item of G4's feature list.
50. G3's review gaps (session 288), each with the place that closes it.
    G1.3 item 8: the design says what a tool that is not there does, and no
    check covers it. At `gi1`'s approve-tests pin both cases: a command that
    cannot start gives message 1 with the system's reason, and `python -m`
    with no such module gives message 2 with `unknown`, so the version is
    read from stdout alone (the error on stderr can hold Python's own number
    in a path). A failed `git` call
    refuses and never passes (session 294, rulings 2 and 3 of issue #386).
    G1.3 item 9: no property spec. At `gi5`'s approve-tests: for any text, a
    construct inside a string is no suppression, and a line moved between two
    files of the change is no new one. At `gi4`'s: `g3-check --fix` changes
    no file that `wall.functional` matches. G1.3 item 10: the `g3` block has
    no JSON schema, and Python checks it, as it checks `g1` and `g2`. A
    schema of `.sdlc/config.yaml` would cover all three: no unit's yet. G1.3
    item 11: no component is declared here, so the item was read as not
    applying, though it makes fuzzing mandatory for a parser at a trust
    boundary, and `gi1` adds one. At `gi1`'s approve-tests: any YAML value
    under `g3` gives a message, never a traceback. G2.4: the abuse case
    `shell-text` names SC1.1, whose words hold no shell text: at `gi1`'s
    approve-tests add a file name and an argument that hold some. Closed
    in session 292: who changes the test files (rulings 1 and 4 of issue
    #384: QA fixes their errors, the Orchestrator runs the formatter).
51. From the tests of `gi1` (session 290). No unit's yet: one print of the
    tree reads the whole vocabulary 66 times, twice for each of the 33
    contracts (`vocabulary.py`'s `load_terms`, through `checker.py`), 23.5
    of its 27 profiled seconds, so each `task.py start` and `end` takes 15
    seconds; one read for each print would do. Four ruled details of
    `g3-check` that no test pins, none of which can make a condition read
    done: a bad `pin` on an entry with no `verify` is ignored, a bad `fix`,
    `version` or `left_out` there is refused, `--root` and `--json` do not
    exist, and a command has no time limit. At `gi4`'s approve-tests
    (ruling 24 of issue #382): on Windows a declared `.cmd` or `.bat` runs
    through `cmd.exe`, so `--fix`, which puts a file name of the tree in the
    command, must not run a name that holds shell text. At `gi3`, which
    opens `g3.py` again, the Dev verifier's wording notes: the docstring
    says that the verify commands run, though one at another version does
    not, calls a profile's command "declared", and reads as if a fix command
    runs; the docstring of `tests/test_g3_check.py` says that each test
    makes a repository, and the two profile tests make none.
52. From the build of `gi2` (session 292), for `gi6`: `_table` in
    `taskcontract/workflow.py` reads `_i` after its loop, though an underscore
    marks an unused name, and mypy goes into the exact list of the `test`
    extra that `tests/test_pane.py` holds. At the next change of
    `tests/test_g3_format.py`, which its red record's hash holds still: its
    docstring says that the two SC5.2 tests stay red until the unit's last
    commit, and they turned green at the ignore file's, `bb23988`.

## Open questions

- small-session-flow, two gaps for the design's next text row (w3's
  Two-Key advisories, recorded in session 117). The missing-file line,
  `Node {id} did not start: no workflow file at .sdlc/workflow.md.`,
  which the user ruled in session 116 and `USAGE.md` states, stands in
  no design text. And `node` ends on a Python traceback when the
  `claude` that `shutil.which` found cannot be run (`Popen` raises
  `OSError`); the design draws no line for it.
- How does the user's subscription weigh a cached read against a fresh
  token (session 96)? The shares of the process's cost rest on the
  API's weights. The `/usage` readings of `s5-start`'s two sessions are
  the first measure (`USAGE-readings.md` in the s5 receipt folder).
- A hand-written file that stops the print or a command (sessions 94
  and 95; the two handoff files name each with its receipt). On main
  G1's three readers hold their known causes, the tree holds whatever a
  reader ends on, `tree.build` holds whatever G1's part of a build ends
  on, and the print writes a character its output cannot hold as its
  escape. `s9-one-line-refusals` (session 158) closed the five older
  causes: a contract that is not UTF-8 or holds a number past 4300
  digits, the loader's ValueError in `tree._load`, `contract_scope` and
  `g1._seat`, `g1-check`'s bare readers, and a character outside the
  code page through a pipe. Still open: the tree ends on a vocabulary
  file that is not UTF-8 or holds a date no calendar holds; it reads
  that file through `checker.py` and `vocabulary.py`, outside
  `g1-requirements-spec`'s scope (QA's question, session 158). Left
  from round 4, advisory: an error of another cause that passes
  before the second build prints under G1's name for that one print. A
  `g1.exempt` entry that is no text prints whole in its problem line,
  however long.
- G1.3 (session 92; PR #112's body names each). The user kept all 12
  readings at the review (session 93), so a feature with no feature
  document cannot pass G1; since `s5-start` it can start no task, and
  that case is Next 26's first edge (session 147). Design r16 named the
  six cases and a seventh from the review, an item that does not apply
  to the feature; `s10-words-and-folds` (session 159) pins their words,
  and R5 now says that `checked` covers such an item. Three edges left as they are: a shortened flag (`--check`)
  is taken; a name or a section may hold a terminal escape; on Windows
  an id in capitals reaches the same contract. A path
  `docs/features/<id>.design.md` that is a folder counts as no design
  document.
- Session 89's delegation stands in this file, in memory and in the
  user's global `CLAUDE.md`, in no ADR and not in `CONVENTIONS.md`.
  Record it in either, or wait for the metrics review? Beside it: the
  delegation rests on Two-Key as the independent check, and its scripts
  stand untracked on this machine (the `.claude/workflows/` question
  below).
- G1.2, for the engineer seat (session 90; PR #109's body names each).
  - P has had no live run. Its two calls, its configuration as a text
    file of `p check`'s arguments, and its exit codes (0, 1 and 2, from
    `ExitCode.cs` at `260da92`) are read, not run. What `p check`
    returns with several test cases and none named is not measured;
    since `s8-honest-reads`, `model` refuses a configuration with no
    `-tc`. P writes inside the project's folder.
  - `g1-check` on a damaged kit schema exits 2 with
    `G1.2 (KitFault: ...)` since `s9-one-line-refusals` (the Developer's
    reading, session 158); no test pins it. `s9` closed the three paths
    that ended either writer on a traceback.
  - Overlap's tail, under USAGE's stated limit: a second name for one
    folder (a link, an absolute path with no drive, two Unicode forms
    of a name, a Windows short name) is not seen.
- G1.1, one edge for the engineer seat (session 88; Two-Key's
  advisories on `79b4a5b`). Session 102 closed two others: a feature
  whose schemas stand under two `g1.schemas` entries now gets one record
  that holds a run for each, and a contract whose scope cannot be read
  reads G1.1 `to do`, which `lint` refuses. `s8-honest-reads` closed two
  more: `lint` with no `g1.schemas` key, and patterns that match no file.
  `s10-words-and-folds` closed the refusal lines no test pinned: the
  design adopts each, and `tests/test_g1_words_pinned.py` holds them.
  - `buf` has had no live run: its exit code on a violation (100, from
    memory), its JSON report (one object a line) and where an older
    release prints its version are read from its reference page and a
    stand-in.
- The second machine after `d6`'s merge: its plugin update is not
  tested, and whether that machine holds a combined document with no
  `Ready:` row is not known. Such a document now meets its own message
  there and is split by hand.
- A pair through intake whose design table holds no `Ready:` row prints
  no mark for the design: the `drift-mark` term and USAGE name one
  drift mark for a design, the stale one. Add `design: no "Ready:" row`
  through a term amendment and a USAGE sentence, or leave it?
- The `google_workspace` server still fails to connect after a restart
  with `uv` installed (`Connection closed`, session 82). What stops its
  start, and does its Google token still hold?
- The way back from a finished state can ask a seat to sign twice: once
  at the section's write, under `SKILL.md`'s constraint on a write
  after a signature, and once at P7 or E7 after the checks run again.
  The requirements run reads so since `d1`, the design run since `d3`.
  The feature document's edge says "the checks run again, and the PO
  seat signs again". One signature, at the signature step, or both?
- A design run paused between O1 and O6 holds a state file and no
  design document, so DESIGN CONFIRM has no table to read and no
  document to take a row. The sources decide nothing here. Skip the
  step until r1 stands, or leave it?
- The interview's flows ask one question at a time, and session 74's
  seat answered in batches of proposed text. Does the flow gain a batch
  path, or does the rule stay and the session keep its own practice?
- This feature's own document holds no Gherkin block and reads "eighteen
  sections" at line 413; the Record waits for a step no release has
  built. Write the 14 scenarios and the count through a text row and
  both signatures, or leave the document as the record of how it was
  written? And which feature carries the Record's step?
- Should USAGE section 2 say the interview, and intake on a feature
  document, need the plugin channel, or should the copy line carry both
  skill folders? On the copy channel, intake's ready-check questions
  point into the interview's folder. Beside it (session 73): section 2's
  `pip` line carries no tag and does not say the interview's draft
  checks need the package.
- `lang-check --draft` runs none of vocab-check's own rules on a draft
  term, as the feature document's Interfaces draws it. A term with a
  definition under 20 characters (VT002) or a name that fails the slug
  pattern (VT006) reads clean before the PO seat signs and fails once
  intake writes its term file. Add the two rules to the command, or
  leave them to intake? (f3's Two-Key, an advisory.)
- `lang` skips an ALL-CAPS token before it matches a glossary phrase, so
  "OPEN mark" never matches its own term (`mark` reads unknown); the
  contract says "an OPEN". Fix in `lang.py`, or leave?
- The `intake-seat` term says a seat is never delegated to an agent, while
  a delegated session's approvals record `--by claude` (sessions 40 to 42,
  45 to 47, 52 to 54, 61 to 63, 68 to 72). Does the term need a word for
  a delegated approval? Beside it: G0.3's unit confirmation repeated the
  engineer seat's signature on project-tree and tree-first-level.
- A feature before intake's id compares as an exact string, so on
  Windows `docs/features/Ready.md` beside `specs/ready/` shows as a
  second feature. Leave it, or match ids without case?
- `lang-check` does not resolve a plural of a glossary term (`features`
  against Feature, `halves` against Half).
- Should `page:` print a URL (the kit's repo at the pinned tag)?
- Push `E:\herdr-sdlc` to GitHub, so herdr can install it as a plugin?
- Which request carries `no-check-reads-the-source-document`?
- d6's two open advisories, wording only (USAGE section 8's
  `confirmed_by` label; the G0.2 hook test's replace).
- `taskcontract/__init__.py` says `__version__ = "0.3.0"`; nothing reads it.
- `/sdlc audit` drops a `W001` warning beside an error.
- Should TC016 ride the parked line?
- Track `.claude/workflows/`? Its four scripts hold the session method and
  exist only on this machine; the Two-Key grade prompt still names a
  Co-Authored-By line, and another machine has none of them.
- Ratify 5b? The hook command per stack? The four metrics for wave B.
- The engine's `plan.md` holds an uncommitted edit; the engine session's
  to commit.
