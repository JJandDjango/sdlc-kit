# Session metrics

> One row a build session, appended at the wrap. Started 2026-10-08
> (session 89), when the user delegated to Claude the approvals between
> plan approval and the work PR's review. A first look comes after five
> build rows past the marker, the full review after ten.

The record answers one question: do the gates and the delegation give
more consistent, less buggy, streamlined work? Five to ten rows can show
a broken delegation. They cannot prove that quality improved.

## Measures

1. **Delivered**: the session shipped its named deliverable.
2. **Rounds**: Two-Key rounds to PASS.
3. **Defects**: defects that failed a Two-Key round, code / wording.
   Advisories are not counted.
4. **Escaped**: defects found after the merge, charged to the session
   that shipped them. The cell changes when one is found.
5. **Touches**: replies Claude needed from the user between plan
   approval and PR review. The target is 0.
6. **Tokens**: agent tokens in thousands, the total and each role.
7. **Delegated**: approvals Claude gave / approvals or readings the user
   overturned at PR review.
8. **Deferred**: lines added to / closed on the deferred list.

A blank cell was never recorded. Wall-clock time is left out: no
reliable source measures it. Only a session that ships a unit gets a row.

## The tripwire

A delegated item returns to the user at once on either event: one
escaped defect traced to an approval Claude gave, or two overturns of
the same kind at PR review.

## Rows

| Session | Unit | Delivered | Rounds | Defects | Escaped | Touches | Tokens (K) | Delegated | Deferred |
|---|---|---|---|---|---|---|---|---|---|
| 78 | `document-split/d1-requirements` | yes | 1 | 0 / 0 | | | 667: drafter 198, retirer 159, developer 95, Two-Key 215 | 2 / | |
| 79 | `document-split/d2-design` | yes | 1 | 0 / 0 | | | 690: drafter 207, retirer 109, developers 114 + 58, Two-Key 202 | 2 / | |
| 80 | `document-split/d3-signing` | yes | 1 | 0 / 0 | | | 629: drafter 179, retirer 91, developers 107 + 60, Two-Key 192 | 2 / | |
| 81 | `document-split/d4-tree` | yes | 1 | 0 / 0 | | | 561: drafter 213, developers 94 + 75, Two-Key 179 | 2 / | |
| 82 | `document-split/d5-intake` | yes | 1 | 0 / 0 | | | 555: drafter 159, retirer 117, developer 78, Two-Key 201 | 2 / | |
| 83 | `document-split/d6-release` | yes | 1 | 0 / 0 | | | 546: drafter 199, developer 66, Two-Key 281 | 2 / | |
| 88 | `g1-requirements-spec/s1-lint` | yes | 2 | 2 / 0 | 4 | | 911: drafter 225, developers 104 + 60 + 69, Two-Key 205 + 247 | 2 / | |
| 89 | marker: the delegation starts (a talk session, no unit) | | | | | | | | |
| 90 | `g1-requirements-spec/s2-model` | yes | 2 | 1 / 1 | 2 | 4 | 965: drafter 212, developers 115 + 76 + 61 + 59, Two-Key 236 + 205 | 2 / 0 | 9 / 1 |
| 92 | `g1-requirements-spec/s3-review` | yes | 1 | 0 / 0 | | 0 | 781: drafters 232 + 129, developers 114 + 80, Two-Key 226 | 2 / 0 | |
| 94 + 95 | `g1-requirements-spec/s4-tree` | yes, in session 95 | 4, no PASS: the user waived round 5 | 5 / 1 | | 2 | 1,642: drafter 256, developers 144 + 71 + 102 + 89 + 61, Two-Key 256 + 207 + 242 + 214 | 2 / 0 | |
| 97 + 98 | `g1-requirements-spec/s5-start` | yes, in session 98 | 2 | 1 / 0 | 1 | 0 | 1,157: drafters 187 + 156, developers 96 + 65, Two-Key 239 + 203 + 211 | 2 / 0 | |
| 101 + 102 | `g1-requirements-spec/s1-lint`, the G1.1 record fix | yes, in session 102 | 1 | 0 / 0 | | 0 | 631: drafter 353, developer 93, Two-Key 185 | 2 / | 1 / 4 |
| 103 + 104 | `g1-requirements-spec/s6-release` | yes, in session 104 | 2 | 0 / 1 | | 0 | 730: drafter 299, Two-Key 220 + 211 | 2 / | 1 / 0 |
| 112 + 113 | `small-session-flow/w1-session-size` | yes, in session 113 | 1 | 0 / 0 | | 2 | 295: drafter 129, developer 70, Two-Key 96 | 2 / | 1 / 1 |
| 114 | `small-session-flow/w4-session-notes` | yes | 1 | 0 / 0 | | 0 | 93: Two-Key 93 | 2 / | 0 / 0 |
| 115 | `small-session-flow/w2-workflow-file` | yes | 1 | 0 / 0 | | 0 | 270: drafter 106, developer 70, Two-Key 94 | 2 / | 1 / 0 |
| 116 | `small-session-flow/w3-node-start` | yes | 1 | 0 / 0 | | 0 | 297: drafter 126, developer 70, Two-Key 101 | 2 / | 2 / 1 |
| 124 | `execution-team/e1-declaration` | yes | 3 | 0 / 2 | | 0 | 507: drafter 131, developer 75, Two-Key 301 (95, 108, 98) | 2 / | 0 / 0 |
| 125 | `execution-team/e2-scripts` | yes | 1 | 0 / 0 | | 0 | 499: drafter 152, retirer 103, developer 98, Two-Key 146 | 2 / | 1 / 0 |
| 126 | `execution-team/e3-wall` | yes | 1 | 0 / 0 | | 0 | 493: probe 117 (Haiku, two runs), drafter 195, developer 78, Two-Key 103 | 2 / | 1 / 0 |
| 127 + 128 | `execution-team/e4-team` | yes, in session 128 | 1 | 0 / 0 | 2 | 0 | 805: probe 205 (Haiku), drafter 280, developer 184 (127, fix 57), Two-Key 136 | 2 / | 1 / 0 |
| 129 | `execution-team/e5-rounds`, built by the shipped team | yes | 4 | 3 / 0 | | 1 | 1,846: QA 396 (three rounds), QA verifier 597 (approve-tests 412, prove-red 38, two-key 68 killed + 85 + 101), Developer 311 (four runs, one killed), Dev verifier 435 (four rounds) | 7 readings / | 2 / 1 |
| 131 | `execution-team/e6-batch-run`, the release, its receipt run by the shipped team | yes | 3 | 0 / 6 | | 0 | 755: the receipt's members 267 (run 1 QA 40 killed; run 2 QA 45, QA verifier 107 over three tasks, Developer 35, Dev verifier 40), the kit's Dev verifier 488 (141, 170, 177) | 6 readings / | 2 / 1 |
| 133 | `execution-team` fixes: e3-wall, e5-rounds with e4-team, the 0.21.1 release pages | yes | e3 2, e5 1, e6 2 | 0 / 2 | | 0 | 1,031: probe 41 (Haiku), QA 313 (118, 195), Developer 138 (66, 72; one run stopped before any edit), Dev verifier 539 (e3 90 + 84, e5 118, e6 128 + 119) | 11 readings / | 1 / 1 |
| 139 + 140 | `run-restart/rs1-stop-record`, built by the shipped team | yes, in session 140 | 2 | 0 / 1 | 1 | 24 | 1,019: QA 222 (139, 84), QA verifier 327 (approve-tests 93 + 102, prove-red 51, two-key 81), Developer 125, test-retirer 144, Dev verifier 201 (99, 102) | 12 readings / | 1 / 0 |
| 141 + 142 | `run-restart/rs2-restart`, built by the shipped team, restarted at green | yes, in session 142 | 1 | 0 / 0 | | 1 | 994: QA 193, QA verifier 257 (approve-tests 126, prove-red 51, two-key 80), Developer 324 (259, 64), test-retirer 109, Dev verifier 112 | 11 readings / | 1 / 1 |
| 143 | `run-restart/rs3-fresh-rounds`, built by the shipped team | yes | 2 | 1 / 0 | | 0 | 1,007: QA 243 (154, 89), QA verifier 443 (approve-tests 96 + 85, prove-red 51 + 52, two-key 75 + 84), Developer 145 (76, 69), Dev verifier 176 (86, 90) | 10 readings / | 1 / 0 |
| 144 | `run-restart/rs4-abandoned`, built by the shipped team | yes | 1 | 0 / 0 | | 0 | 634: QA 139, QA verifier 215 (approve-tests 92, prove-red 51, two-key 72), Developer 125 (66, 59), test-retirer 65, Dev verifier 91 | 9 readings / | 1 / 1 |
| 145 | `run-restart/rs5-release`, built by the shipped team, restarted twice in the session, kit 0.22.0 | yes | 2 | 1 / 0 | | 1 | 1,667: QA 570 (151, 159, 132, 128), QA verifier 654 (approve-tests 90 + 103 + 96 + 129 + 98, prove-red 52, two-key 86), Developer 147 (83, 64), test-retirer 106, Dev verifier 190 (96, 94) | 12 readings / | 2 / 1 |
| 149 | `g1-requirements-spec/s7-plain-request`, built by the shipped team, restarted at green, kit 0.22.1; test list the user's (tripwire) | yes | 1 | 0 / 0 | | 1 | 677: QA 201, QA verifier 118 (prove-red 52, two-key 66), Developer 152 (88, 64), test-retirer 121, Dev verifier 85 | 7 readings / | 0 / 1 |
| 156 | `execution-team/e7-agent-type`, built by the installed team, restarted at write-tests and at two-key; test list the user's (tripwire); QA's round 1 (session 155) not counted | yes | 1 | 1 / 0 | | 2 | 579: QA 80, QA verifier 208 (prove-red 53, two-key 75 + 80), Developer 109, Dev verifier 182 (98, 84) | 10 readings / | 1 / 1 |
| 157 | `g1-requirements-spec/s8-honest-reads`, the first build on e7's typed team (starts 18K to 27K against s7's 50K to 54K), restarted at green and at write-tests; test list the user's (tripwire) | yes | 2, no QA verifier PASS: the user ruled one mutant equivalent | 1 / 0 | | 3 | 1,164: QA 365 (225, recovery 89, round 2 51), QA verifier 157 (prove-red 20 + 20, two-key 52 + 65), Developer 302 (223, 50, 29), test-retirer 157, Dev verifier 183 (98, 85) | 12 readings / | 0 / 0 |
| 158 | `g1-requirements-spec/s9-one-line-refusals`, on e7's typed team with no restart; QA's and the Developer's questions answered in session; test list and two added rounds the user's (tripwire) | yes | 3 (test channel; rounds 2 and 3 changed no code) | 2 / 0 | | 3 | 960: QA 337 (217, amendment 25, round 2 48, round 3 47), QA verifier 215 (prove-red 20 + 20 + 20, two-key 43 + 72 + 40), Developer 219 (130, 57, 32), Dev verifier 189 (70, 55, 64) | 9 readings / | 0 / 0 |
| 159 | `g1-requirements-spec/s10-words-and-folds`, kit 0.22.2, on e7's typed team with no restart of the plugin; QA's and the Developer's questions answered in session; test list and the 22 green word pins the user's (tripwire) | yes | 1 | 0 / 0 | | 2 | 471: QA 239 (167, answer 72), QA verifier 87 (prove-red 20, two-key 67), Developer 73 (49, answer 24), Dev verifier 72 | 8 readings / | 1 / 0 |
| 169 | `session-loop/l1-loop-files`, on e7's typed team with no restart of the plugin; QA's question answered with the test list; the Developer's two notes taken as readings, no stop; test list the user's (tripwire) | yes | 1, no QA verifier PASS: the user ruled one mutant equivalent (9 of 10 caught) | 0 / 0 | | 2 | 347: QA 136 (80, answer 56), QA verifier 116 (approve-tests 65, prove-red 20, two-key 31), Developer 37, Dev verifier 58 | 5 readings / | 1 / 0 |
| 170 | `session-loop/l2-loop-launcher`, in `E:\herdr-sdlc` by a hand run of execute's tasks (the flow commits only in its own repo); the Developer's suite run refused by the wall hook, run by the Orchestrator as receipts; test list and one added test the user's (tripwire) | yes, the manual receipts to come | 1 (QA amended once at the user's approval) | 0 / 0 | 1 | 2 | 305: QA 116 (76, amendment 40), QA verifier 103 (approve-tests 51, prove-red 20, two-key 32, 8 of 8 caught), Developer 32, Dev verifier 54 | 7 readings / | 3 / 0 |
| 171 | `session-loop/l2-loop-launcher`'s two manual receipts, live in herdr panes on a scratch clone; SC1.1 failed (a finished, unseen turn reads `done`), fixed in `E:\herdr-sdlc` `27cb671` by a Developer and a zero-trust Verifier in one workflow, then passed with SC1.3 | yes | 1 (the fix) | 0 / 0 | | 3 | 162: Developer and Verifier in one workflow (mutants 2 of 2 caught) | 3 readings / | 0 / 0 |
| 172 + 173 | `session-loop/l3-loop-stops`, in `E:\herdr-sdlc` by the same hand run, split at the test list (tripwire); the user approved it with two readings and one added assertion (`gh` runs in the pane's folder) | yes | 1 | 0 / 0 | | 1 | 315: QA 96, QA verifier 119 (approve-tests 49, prove-red 21, two-key 49, 11 of 11 caught), Developer 38, Dev verifier 62 | 7 readings / | 3 / 2 |
| 175 + 176 | `session-loop/l4-loop-rules` by the normal `/sdlc execute`, split at the test list (tripwire, readings A to D); built and Two-Key PASS, the live sitting in session 177 | built; sitting open | 2 | 0 / 1 | | 4 | 457: QA 124, QA verifier 129 (approve-tests 68, prove-red 20, two-key 41, 8 of 8 caught), Developer 89 (58, round 2 31), Dev verifier 115 (62, 53) | 7 readings / | 2 / 0 |
| 178 | `session-loop/l4-loop-rules`'s stop-entry fix (design r17) by `/sdlc execute`: new tests in a new file, five older pins moved by the Orchestrator; test list the user's (tripwire, assertion A, reading B); the five-minute live receipt passed | yes | 1 | 0 / 0 | | 2 | 357: QA 99, QA verifier 149 (approve-tests 89, prove-red 20, two-key 40, 9 of 9 caught), Developer 38, Dev verifier 71 | 10 readings / | 0 / 1 |
| 186 + 187 + 188 | `session-loop-sidebar/sb1-sidebar-tokens` by `/sdlc execute`, in a loop, split at the test list (tripwire, readings A to D) and stopped once on a question; one line of the approved list amended by the user's word | yes | 1, no QA verifier PASS: the user ruled one mutant equivalent (10 of 11 caught) | 0 / 0 | | 5 | 543: QA 184 (105, 79), QA verifier 201 (approve-tests 62 + 64, prove-red 22 + 21, two-key 32), Developer 103 (53, 25, 25), Dev verifier 55 | 11 readings / | 1 / 0 |
| 189 + 190 | `session-loop-sidebar/sb2-sidebar-stops` by `/sdlc execute`, in a loop, split at the test list (tripwire, readings A to E); one sb1 test amended by the delegation | yes | 1 | 0 / 0 | | 1 | 382: QA 120, QA verifier 158 (approve-tests 101, prove-red 21, two-key 36, 8 of 8 caught), Developer 52, Dev verifier 52 | 10 readings / | 1 / 0 |
| 192 + 193 | `session-loop-sidebar/sb3-sidebar-waiting` by `/sdlc execute`, in a loop, split at the test list (tripwire, readings A to I); abandoned at green by the user and restarted; stopped on the receipts flake (#218) and on a surviving mutant (#219) | yes | 2: the QA verifier caught 7 of 8, then 7 of 7 after the user ruled the survivor equivalent | 0 / 0 | | 3 | 520: QA 136, QA verifier 179 (approve-tests 74, prove-red 22, two-key 40 + 43), Developer 109 (52, 27, 30), Dev verifier 96 | 15 readings / | 0 / 0 |
| 207 | `launcher-finds-pane/lf1-pane-arguments` by `/sdlc execute`, not in a loop; test list the user's (tripwire, readings A to C); stopped once on the Developer's question, answered from the design, restarted at green | yes | 1 | 0 / 0 | | 1 | 285: QA 71, QA verifier 102 (approve-tests 44, prove-red 23, two-key 36, 6 of 6 caught), Developer 62 (36, 27), Dev verifier 50 | 4 readings / | 0 / 0 |
| 208 | `launcher-finds-pane/lf2-find-pane` by `/sdlc execute`, not in a loop; test list the user's (readings A to C); stopped on QA's question (one test file in scope: proved red alone, appended to lf1's, sb2's precedent) and on the Developer's (the suite now runs 761 s, past the 600 s cap; an unparseable pane list, reading D), each answered and restarted | yes | 1 | 0 / 0 | | 1 | 436: QA 155 (78, 77), QA verifier 135 (approve-tests 57, prove-red 23, two-key 55, 9 of 9 caught), Developer 83 (53, 30), Dev verifier 63 | 4 readings / | 0 / 0 |
| 209 | `launcher-finds-pane/lf3-follow` by `/sdlc execute`, not in a loop; test list the user's (readings A to D, with Claude's amendment of 4 stops tests); the Developer's three questions answered from the design and restarted at green; its second round's question (the wall blocks the launcher files) taken as E7, not restarted; the QA verifier's two-key failed once (10 of 11), Claude added one test (trial: the mutant fails it) and round 2 passed | yes | 1 | 0 / 0 | | 2 | 500: QA 136, QA verifier 187 (approve-tests 65, prove-red 23, two-key 49 and 49, 12 of 12 caught), Developer 109 (75, 34), Dev verifier 69 | 6 readings / | 0 / 0 |
| 211, 212 | `launcher-finds-pane/lf4-resume-start` by `/sdlc execute`, not in a loop; test list the user's (readings A to E; QA folded the design's three test files into one); the Developer's four questions answered from the design (F to I) and restarted at green; the Dev verifier's round 1 failed (the 30 s bound killed only the shell on Windows), fixed at `5fb666c`; the QA verifier's two-key failed once (10 of 11), and in session 212 Claude added one test (J; trial: the no-op mutant and the old code fail it) and ran the receipts again (3865 passed); its round-3 question (a stale scratch draft it deleted) confirmed by Claude, not restarted | yes | 2 | 1 / 0 | | 2 | 938: QA 273 (124, 149), QA verifier 275 (approve-tests 64 and 75, prove-red 23, two-key 49 and 64, 15 of 15 caught), Developer 181 (120, 24, 37), Dev verifier 209 (80, 79, 50) | 6 readings / | 1 / 0 |
| 213, 214 | `launcher-finds-pane/lf4-resume-start`'s SC5.2 fix by `/sdlc execute`, in a loop; the live receipt found that the start missed a live launcher on Windows; the user ruled the pid check (K); Claude's amendment tests (red at the old head) and a restart opened at green by hand; the Dev verifier passed and the QA verifier stopped at 7 of 8 on a mutant that cannot fail on Windows; in session 214 Claude answered it from the measurement (L) and both verifiers passed; the PR step opened a duplicate PR, closed | yes | 1 | 0 / 0 | | 1 | 214 only, 79: QA verifier 34 (two-key, 5 of 5 caught), Dev verifier 45; session 213's rounds not recorded | 1 reading / | 0 / 0 |
| 231 | `self-pin/sp1-read-pins` by `/sdlc execute`, in a loop; QA's two questions answered by Claude from the design and restarted at write-tests; the Dev verifier's round 1 failed on an ignored `gh issue create` failure, which Claude had seen before the commit and left to `sp3-watch-checks`; Claude added one test (3 cases; trial: the round 1 code fails them) and round 2 passed; the QA verifier's note in its `questions` field (one mutation rewritten) checked against its run, not restarted | yes | 2 | 1 / 0 | | 0 | 439: QA 135 (71, 64), QA verifier 112 (approve-tests 50, prove-red 24, two-key 38, 12 of 12 caught), Developer 70 (41, 29), Dev verifier 123 (63, 60) | 3 readings, 1 test amendment / | 2 / 0 |
| 232 | `self-pin/sp2-open-pr` by `/sdlc execute`, in a loop; four member questions (QA's two, the QA verifier's one, the Developer's one) answered by Claude from the design, each restarted at its task; QA's draft came as its own file and was appended to sp1's at placement; the first green run rewrote the repo's two pinned files through three sp1 cases, found by Claude in `git status` and fixed with a temp-folder fixture before the commit; the Dev verifier passed round 1 with an advisory (a fork's PR could get auto-merge) that Claude raised to blocking; Claude added 3 cases, which fail on the round 1 code | yes | 2 | 1 / 0 | | 0 | 664: QA 211 (86, 124), QA verifier 216 (approve-tests 78, 73, prove-red 24, two-key 40, 12 of 12 caught), Developer 111 (52, 31, 27), Dev verifier 126 (81, 45) | 5 readings, 2 test amendments / | 5 / 0 |
| 233 | `self-pin/sp3-watch-checks` by `/sdlc execute`, in a loop; QA's draft came as its own file and was appended at placement; Claude measured gh's second "no result yet" wording (`no checks reported`) and added it to the draft before approval; approve-tests failed round 1 (SC3.2's chain from a failed step, and the PR staying open after the 25-minute window, unpinned) and passed round 2; the Developer's one question (the rerun's merge flags) answered by Claude from Decision 6 with no restart, since the code already held the answer; the Dev verifier's exit-8 advisory settled by a measurement on PR #270 | yes | 1 | 0 / 0 | | 0 | 625: QA 258 (162, 96), QA verifier 231 (approve-tests 87, 83, prove-red 24, two-key 37, 10 of 10 caught), Developer 60, Dev verifier 76 | 6 readings, 1 test amendment / | 3 / 1 |
| 242 | `resume-session/ks1-resume-mode` by `/sdlc execute`, in a loop; stopped four times (issues #291 to #294: the test file's scope line, the contract's 45 lang-check findings, two on the one-file mutation run); the QA verifier's two-key PASS the user's ruling | yes | 1, no computed QA verifier PASS: the user ruled the either-file count (10 of 10 caught) | 0 / 2 | | 4 | 541: QA 217 (96, answer 121), QA verifier 180 (approve-tests 62, prove-red 25, two-key 39 + 54), Developer 77 (49, answer 28), Dev verifier 67 | 4 readings / | 2 / 0 |
| 243 | `resume-session/ks2-kit-skill` by `/sdlc execute`, in a loop; stopped twice on questions that only confirmed (issues #296, #297); two-key closed on both PASS grades by the user's ruling, with no second run | yes | 1, every grade PASS in round 1 (QA verifier 9 of 9 caught) | 0 / 4 | | 2 | 326: QA 67, QA verifier 111 (approve-tests 49, prove-red 24, two-key 38; one approve-tests launch with no draft stopped at once, uncounted), Developer 78 (50, answer 28), Dev verifier 70 | 2 readings / | 1 / 0 |
| 244 | `resume-session/ks3-restart-goes-on` by `/sdlc execute`, in a loop; stopped once on QA's questions (issue #299: the new test file's scope line, no pin on the release files); the user then stopped the run at green (E6, round 1) to free the machine | no | 1, approve-tests and prove-red PASS in round 1 | 0 / 0 | | 2 | 268 before the stop: QA 183 (87, answer 96), QA verifier 85 (approve-tests 59, prove-red 25); the stopped Developer uncounted | 1 reading / | 0 / 0 |
| 245 | `resume-session/ks3-restart-goes-on` by `/sdlc execute`, restarted at green, in a loop; the Developer stopped on the five launcher test files behind its wall (issue #300: on the user's yes the test-retirer amended 52 tests, retired none), then green passed (suite 3979) but stopped on a note given as a question (issue #301, advisory 36), unanswered, so the session self-wrapped | no | 1, green done in round 1 (two Developer runs) | 0 / 0 | | 2 (#301 unanswered) | 124: Developer 81 (stopped 52, answer 29), test-retirer 44 | 1 reading (the restart's yes) / | 1 / 0 |
| 246 | `resume-session/ks3-restart-goes-on` by `/sdlc execute`, from the user's ruling on issue #301 (green stands, no third Developer run) to two-key, in a loop; first the user's bug, the start reusing the open `sdlc-loop` tab (`c38dff8`), written and tested by the session with no verifier's grade | yes | 1, every grade PASS in round 1 (QA verifier 7 of 7 caught) | 0 / 0 | | 1 | 112: Dev verifier 72, QA verifier 40 | 0 / | 1 / 0 |
| 249 | `planned-wrap/pw1-mark` by `/sdlc execute`, in a loop; the test list failed approve-tests in round 1 (a test that could not fail, `--go --fresh` unpinned) and passed in round 2; stopped once on the Developer's question (issue #311: a `run.json` that does not parse), restarted at green; the App and the 0.26.1 release ran beside it (issue #312) | yes | 1, both grades PASS in round 1 (QA verifier 7 of 7 caught) | 0 / 0 | | 1 | 572: QA 194 (97, 96), QA verifier 217 (approve-tests 76, 79, prove-red 24, two-key 37), Developer 109 (50, 59), Dev verifier 52 | 2 readings / | 2 / 1 |
| 250 | `planned-wrap/pw2-restart-flow` by `/sdlc execute`, in a loop; QA's two questions (the pinned length of `execute.md`, a test file outside the scope) answered by Claude from the contract's scope, then the draft written again on pw1's file and appended at placement | yes | 1, every grade PASS in round 1 (QA verifier 7 of 7 caught) | 0 / 0 | | 0 | 439: QA 214 (110, answer 104), QA verifier 116 (approve-tests 50, prove-red 24, two-key 42), Developer 45, Dev verifier 64 | 2 readings / | 0 / 0 |
| 251 | `planned-wrap/pw3-loop-wrap` by `/sdlc execute`, in a loop, the release unit (kit 0.27.0); QA's question and the Dev verifier's (the contract's `0.26.0`, already shipped) ruled by Claude from the signed design, no stop; the QA verifier's 14 mutations hit the 600 s cap, so it ran 5, and the Orchestrator ran all 14 in the background | yes | 1, every grade PASS in round 1 (QA verifier 5 of 5 caught; the Orchestrator's run 14 of 14) | 0 / 0 | | 0 | 450: QA 211, QA verifier 132 (approve-tests 53, prove-red 24, two-key 55), Developer 43, Dev verifier 64 | 1 reading (the version) / | 1 / 1 |
| 257 | `loop-edges/le1-launcher` by `/sdlc execute`, in a loop; stopped once on the Developer's question (issue #330: a report's temporary file that a process the report started still holds), restarted at green; the QA verifier's two-key `questions` held only a note that it inferred its exit code, so the Orchestrator ran the 7 tests itself (exit 0) and went on with no stop | yes | 1, every grade PASS in round 1 (QA verifier 7 of 7 caught) | 0 / 0 | | 1 | 347: QA 89, QA verifier 117 (approve-tests 50, prove-red 24, two-key 42), Developer 79 (41, answer 38), Dev verifier 63 | 1 reading (the note is no question) / | 0 / 0 |
| 258 | `loop-edges/le2-start` by `/sdlc execute`, in a loop; stopped nine times (issues #333 to #341): four on members' questions (#333, #334, #339, #340), two on auto mode blocking QA's run (#335, #336), one on a blocked Developer run with the Dev verifier's question (#337), two on the Dev verifier's failed rounds (#338, #341); the user wrapped the session after ruling the fix (#341) | no: built and pushed, not verified | 3, all failed by the Dev verifier; the QA verifier's two-key never ran | 2 / 3 | | 9 | 1,795: QA 651 (158, 103, 93, 96, 107, 94), QA verifier 512 (approve-tests 119, 119, 107, 93, prove-red 24 + 24 + 24), Developer 288 (90, 55, 77, 66), Dev verifier 344 (126, 115, 103) | 0 / | 3 / 0 |
| 259 | `loop-edges/le2-start` by `/sdlc execute`, in a loop; restarted after session 258's planned wrap with no question; the design amended first (r6, issue #341); the Developer's question (the usage page's exception) answered by Claude from the ruling on #341; stopped on the Dev verifier's question (issue #342, a full disk while the lock is written), no reply in 55 minutes, self-wrap | no: built, the Dev verifier PASS, the QA verifier's two-key not run | 1 so far, the Dev verifier PASS in round 1 after the amendment | 0 / 0 | | 1 | 500: QA 110, QA verifier 118 (approve-tests 94, prove-red 24), Developer 109 (67, answer 42), Dev verifier 163 | 3 readings (the bound on the file's time, an `at` with no offset, the usage page) / | 1 / 0 |
| 261 | `loop-edges/le2-start`'s last grade, in a loop; the full-disk question (#342, #343) asked a third time (#344) and ruled for later by the user; the run restarted at two-key with the QA verifier, and the Dev verifier's PASS of session 259 stands on the same commit | yes | 1 after the amendment, both verifiers PASS (QA verifier 23 of 23 caught) | 0 / 0 | | 1 | 83: QA verifier 83 (two-key) | 1 reading (the Dev verifier not run again) / | 0 / 0 |
| 262 | `loop-edges/le3-pins`, the release unit (kit 0.27.1), built by the session with no team run, in a loop: pins of code that already passed, so no red proof and no verifier, by the signed design; two of the pins first failed on the test's own faults (the launcher's first poll, a naive time near 1970), and the first suite run failed on the ruled sentence, which holds two words outside the dictionary | yes | none: 15 of 15 mutations caught, run by the session | 0 / 0 | | 0 | 0 | 2 readings (SC1.2's 2 seconds hold after the launcher's first poll, the ruled phrase quoted as one code span) / | 3 / 4 |
| 270 | `g2-design-architecture/gd1-red-record` by `/sdlc execute`, in a loop, the first unit under the user's delegation of the gates run (2026-12-25); issue #354 ruled by Claude's recommendation, session 269's draft taken up; the test list failed approve-tests in round 1 (an unlisted pass) and was reopened in round 3; stopped once on the Developer's six questions, answered by Claude; the mutations ran in a worktree whose `test.file` had `-n auto`, to fit the 600 s cap; PR #331's review, merge and the 0.27.1 release ran beside it | yes | 3: the Dev verifier FAIL (wording), FAIL (two tests of one printed id recorded as one proven pin), PASS; the QA verifier PASS in round 1 (7 of 7 caught) | 1 / 1 | 1: `g2.unit_of` matched a unit's label, not its `id` (found in session 272 before any release, fixed in `5c5e617`) | 0 | 1,639: QA 310 (92, 106, 112), QA verifier 453 (approve-tests 93, 111, 103, prove-red 25 + 25, two-key 96), Developer 423 (142, answer 80, 84, 117), Dev verifier 453 (162, 139, 152); beside it `le3-pins`' reviewer 178 | 14 readings (three on #354, six answers to the Developer, five rulings after round 2) / | 1 / 0 |
| 271, 272 | `g2-design-architecture/gd2-green-holds` by `/sdlc execute`, in a loop, under the user's delegation; 271 wrapped on the user's word at approve-commit, 272 went on there; the green channel's three rounds failed (the suite, a docstring, the unit's key), and the user gave three fresh ones on issue #358, where QA first added 8 tests | yes | 4 for the Dev verifier's side: receipts exit 1, FAIL (wording), FAIL (two defects of one cause), PASS; the QA verifier PASS in its one round (43 of 43 caught) | 1 / 1 | 1, in a test: git's background maintenance raced a comparison in `tests/test_g2_green.py` and failed CI on `main` once (found and fixed in session 280) | 1: the fresh rounds | 1,941: QA 435 (239, 94, 101), QA verifier 400 (approve-tests 139, 89, prove-red 25 + 25, two-key 123), Developer 496 (222, 85, 49, 61, 78), Dev verifier 610 (219, 191, 199) | 12 readings, all on issue #357 / | 8 / 0 |
| 273 | `g2-design-architecture/gd3-design-review` by `/sdlc execute`, in a loop, under the user's delegation; QA's two questions answered by Claude; the last round changed tests alone, so its `green` ran no Developer, and its two verifiers ran side by side; the PR's merge waits for the user (tripwire) | yes | the Dev verifier FAIL (one false sentence in `g2.md`), PASS, PASS; the QA verifier FAIL (23 of 24 caught, a gap in the tests), PASS (24 of 24 caught) | 0 / 1 | | 0 | 1,417: QA 289 (224, 65), QA verifier 498 (approve-tests 133, 114, prove-red 25 + 25, two-key 103, 98), Developer 195 (156, 39), Dev verifier 435 (149, 153, 133) | 6 readings, all on issue #360 / | 6 / 1 |
| 274, 275 | `g2-design-architecture/gd4-declarations` by `/sdlc execute`, in a loop, under the user's delegation; 274 ruled the readings and wrapped at the approved test list (round 1 failed on a fixture helper that no correct code could pass), 275 went on at `prove-red`; the Developer's three questions answered by Claude with no code change; the mutations ran in four groups at once, and Claude ran seven more on the behaviors that the QA verifier named as not covered; the PR's merge waits for the user (tripwire) | yes | 1: the Dev verifier PASS; the QA verifier PASS (28 of 28 caught, and Claude's 7 of 7) | 0 / 0 | | 0 | 977: QA 319 (211, 109), QA verifier 387 (approve-tests 131, 128, prove-red 25, two-key 103), Developer 133, Dev verifier 138 | 13 readings, all on issue #362 / | 8 / 0 |
| 276, 277, 278, 280 | `g2-design-architecture/gd5-tree-refusal` by `/sdlc execute`, in a loop, under the user's delegation; three rounds of the Dev verifier failed, and the user gave three fresh ones on issue #365, with G1's older hole fixed in the same unit; the user stopped the whole suite in session 278 and again in 279, which shipped nothing, and 280 went on at `approve-commit`; the user gave the merges back to Claude in 280 (tripwire), so #361, #363 and this unit's PR #367 were merged by it | yes | 4 for the Dev verifier: FAIL (wording), FAIL (wording), FAIL (a feature with the id `gates` that neither gate refused, and one sentence), PASS; the QA verifier PASS in its one round (48 of 48 caught) | 1 / 3 | | 2: the fresh rounds, the merges | 3,141: QA 681 (316, 131, 88, 65, 81), QA verifier 824 (approve-tests 200, 150, 112, 119, prove-red 25 + 25, two-key 193), Developer 690 (218, 60, 213, 160, 40), Dev verifier 946 (206, 249, 233, 258) | 27 readings, all on issue #364 / | 6 / 0 |
| 281, 282, 283 | `g2-design-architecture/gd6-venue-release` by `/sdlc execute`, in a loop, under the user's delegation; 281 ruled the 20 readings, 282 wrapped at the test list's failed round 1 (no test tied an exit code to a flow's end), 283 went from round 2 to the release; the Developer's round 1 was two runs at once over separate files, and the two verifiers ran side by side | yes | the Dev verifier FAIL (one false sentence on a usage page), PASS; the QA verifier FAIL (23 of 28 caught, five unproven past the 10-minute cap), PASS (30 of 30 caught) | 0 / 1 | 1: ruling 15, Claude's own, made the release commit move one of the two self-pins, so the App opened no PR for `v0.28.0` (found minutes after the tag, session 283; the tripwire fires) | 0 | 2,184: QA 410 (250, 160), QA verifier 617 (approve-tests 155, 169, prove-red 25, two-key 192, 76), Developer 614 (180 + 232, 117, 85), Dev verifier 543 (313, 230) | 20 readings and 4 corrections, all on issue #368 / | 5 / 0 |
| 290, 291 | `g3-implementation/gi1-declaration` by `/sdlc execute`, in a loop, under the user's delegation; the first unit of G3; 290 ruled the readings and wrapped at the approved, red and committed test list (approve-tests failed twice), 291 went on at `green`; the two verifiers ran side by side, and Claude ran 11 more mutations on the points that the QA verifier named as not covered | yes | 1: the Dev verifier PASS; the QA verifier PASS (36 of 36 caught, and Claude's 11 of 11) | 0 / 0 | | 0 | 993: QA and QA verifier 620 before `green` (three rounds, prove-red), Developer 115, QA verifier 105 (two-key), Dev verifier 153 | 24 readings, all on issue #382 / | 4 / 3 |
| 292, 293 | `g3-implementation/gi2-format` by `/sdlc execute`, in a loop, under the user's delegation; 292 built it and wrapped while the Dev verifier graded, 293 read the verdict and merged; QA's seat fixed the 60 analyzer errors in `tests/` before the list, and Claude ran the formatter; the suite ran first on a formatted throwaway clone; the two verifiers graded the unit's last commits, since three cases stay red until the ignore file | yes | 1: the Dev verifier PASS; the QA verifier PASS (49 of 49 caught); one red run of the suite before them, on an exact list in an older test | 0 / 0 | | 0 | 667: QA 240 (draft 128, test fixes 86, the exact list 26), QA verifier 182 (approve-tests 83, prove-red 25, two-key 74), Developer 77, Dev verifier 168 | 14 readings, all on issue #384 / | 2 / 1 |

## Notes on the baseline

- Sessions 78 to 88 are backfilled from `STATE.md`'s recorded figures
  and from `.sdlc/progress/`. Each unit's two delegated approvals are its
  `approve-tests` and `approve-commit`, both recorded `by: claude`.
- Sessions 84 to 87 shipped no unit (the design, an amendment, the terms
  and intake) and hold no row. Session 84's explorers took 897K tokens
  and its retirer 62K.
- Live-run seat agents (session 80: 66K and 63K) stand outside the
  totals, as in `STATE.md`'s count.
- Two gaps found after 0.19.0's release are not yet charged to a
  session: a design run's opening fixes no shape for its copy of the
  terms, and the interview's `SKILL.md` reads `$1` as the second word.

## Notes on the rows past the marker

- Session 90: the tripwire fired. The escaped defect is session 88's:
  `s1-lint` reads G1.1 `done` for a contract whose YAML cannot be read
  or that holds no `scope`. The developer of `s2-model` found it, Claude
  confirmed it with a live run, and the user counted it on 2026-10-09.
  It traces to the test list Claude approved, so from that day the user
  approves each test list.
- Session 90's four touches: the ruling on the escaped defect, and three
  approvals of added tests (three tests on review of the first developer
  round, then two amendments of one table). Claude approved the
  session's first list, 89 cases, before the event, and that list held
  the rule that lost round 1: when a hard core is in a feature's scope.
- Session 90's lost round cost 325K tokens: developers 61K and 59K, and
  the second grade at 205K. Its defects count 1 / 1: the rule in the
  code, and one USAGE sentence that claimed more than the rule did.
- Session 92: no approval stood before the PR review, on the user's
  ruling of 2026-10-11. The plan took none, and Claude approved both
  test lists. The touches count from that ruling: the session's first
  plan asked four rulings and was declined before it. The 12 readings
  in PR #112's body were each kept at the review, in session 93. The
  three live runs' seat agents took 173K more, outside the total. The
  deferred lines were not counted.
- Sessions 94 and 95 are one build and one row. Session 94 built
  `s4-tree` and stopped after three failed rounds, as its plan ruled;
  session 95 shipped it. The unit holds no Two-Key PASS. Rounds 1 to 3
  each failed on one class, a hand-written text that made G1's reading
  raise and so stopped the whole tree print: five defects in the code
  (a NUL in a schema folder; a date no calendar holds, in a record and
  in the component declaration; a lint record's path as a list; a
  `g1.exempt` entry Python cannot turn into text). Round 4 found no
  defect in the code and failed on one USAGE sentence Claude had
  written: an escape typed into an edit was decoded into its characters.
  That sentence was fixed and not regraded, and the user waived round 5
  on 2026-10-12.
- The two touches of that row: the ruling for a round 4 with one guard
  at the boundary, and the waiver. The four failed rounds cost 919K of
  the 1,642K. Session 94's plan read about 0.6 million. The 15 readings
  in PR #116's body were merged with none overturned, and the deferred
  lines were not counted.
- Escaped defects charged by that build, each a traceback in `g1-check`
  on main for a hand-written text. Session 88 (`s1-lint`) gains three:
  a NUL in a pin or a schema pattern's folder, a date no calendar holds
  in a record, and a lint record's path as a list. Session 90
  (`s2-model`) gains two: a NUL in a model configuration, and that date
  in `specs/components.yaml`. Each test list was Claude's approval. The
  user has not said whether these count for the tripwire; PR #116's
  body named them, and the user merged it.
- Sessions 97 and 98 are one build and one row, the first split at the
  test list on the user's ruling of 2026-10-12. Round 1's defect sat in
  the prompt half's behavior, counted as code: I9 ran a fifth kit
  command against the design's constraint 11, on a reading Claude
  approved in the test list. Two-Key caught it before the merge, so it
  did not escape. Round 2's receipts ran twice: the Haiku receipts agent
  returned with two commands still running, and the receipts were taken
  again on Opus (211K of the Two-Key total). The 12 readings in PR
  #119's body were merged with none overturned. The user's `/usage`
  readings at each session's start and end were no touch, and the
  deferred lines were not counted. Its Escaped cell reads 1 since
  session 147: I9 names G1 for a contract made from a plain request,
  which G1.3 can never pass, and the refusal then stops every task. The
  test list Claude approved held no test that takes G1's step on that
  path, so the tripwire fired (`NOTES_g1-plain-request-post-mortem_2026-11-12.md`).
- Sessions 101 and 102 are one build and one row, split at the test list
  as session 96 ruled; the fix reopened a done unit. The drafter took
  353K tokens against a plan of 200K, which came from `d4`'s smaller
  list. Round 1 passed with five advisories and no blocking defect: two
  pages stale until the later commits, the `lint` guard on a contract
  that is not UTF-8 or holds an impossible date has no test, and the
  commit message counted four tree tests where the diff edits the helper
  and two bodies. The Haiku receipts agent's first three-file call hit
  its 120 s limit and ran again in the foreground (155 s); no round was
  taken again. Eighteen older tests that pinned the flat record were
  amended and tried on the prototype first. No `/usage` readings were
  taken, on the user's ruling of 2026-10-17. The deferred count is one
  line added (the untested guard) and four closed (two edges, one
  refusal line, one docstring wrap).
- Sessions 103 and 104 are one build and one row, split at the test list.
  The drafter took 299K tokens against a plan of 200K, and no developer
  ran: the unit changes no code. Round 1 failed on one USAGE sentence the
  release left false (the kit computes no condition at any gate after G0,
  with G1 computed), found by the sweep; the fix was that sentence and one
  test, and a second round (211K of the 431K for both). Two of round 1's
  three reasons were Claude's: two `g1-check` receipts that exit 1 and 2 by
  design counted as failed receipts, so round 2 dropped them. Round 2
  passed with five advisories. The receipts ran in three parts, since the
  whole suite takes 607 s against the 600 s foreground cap; the Haiku
  receipts agent's results matched the session's own in both rounds. No
  `/usage` readings were taken. The deferred count is one line added (the
  sweep's advisories) and none closed.
- Sessions 112 and 113 are one build and one row, split at the test list
  (231K of context), and the first build on `prove.py` and `receipts.py`.
  The drafter took 129K tokens and 32 calls against `s6-release`'s 299K
  and 124. `receipts.py` ran the whole suite once in the background (2017
  passed, 453 s) with no agent, so Two-Key was its grader alone. Round 1
  passed with five advisories. The two touches: the user's G1.3
  signature, a review the plan missed, and part two's go-ahead at the
  resume. The live receipt's headless session (Sonnet 5.5, 367K of
  context) stands outside the total. The deferred count is one line added
  (the round's advisories) and one closed (the Haiku receipts agent's
  question).
- Session 114 built the first unit with no automated test, so no drafter
  or developer ran. Its two checks are manual receipts, each a script
  whose exit reads `status.py`'s output, recorded through `progress run`;
  `write-tests` and `prove-red` stay unrecorded. Round 1 passed with
  three advisories: the wrap fixed one (a list indent), the PR's opening
  makes another true, and the design's own SC4.2 receipt, at w2's
  session start, is backlog Next 10's opener. The SC4.2 headless session
  (Haiku 5.5, 102K tokens over two turns) stands outside the total, as
  w1's live receipt did.
- Session 115 built a unit with code in one session, from one command of
  the user's, with no split at the test list. The drafter took 106K
  tokens and 19 calls (w1's 129K and 32), the developer 70K and 12 calls,
  and `receipts.py` ran the whole suite once (2050 passed, 429 s). Round 1
  passed with four advisories: one goes to Next 11 (w3 rules the line for
  a missing workflow file), the other three are the one deferred line
  added.
- Session 116 built the feature's last unit in one session, with no
  split at the test list. The drafter took 126K tokens and 29 calls, the
  developer 70K and 14. Two-Key's grader was the first agent to run at a
  row's values (the execution row's `sonnet` and `high`, passed into the
  changed script): 101K tokens, 27 calls, 75 s. The whole suite ran
  three times at about 465 s each: on the prototype, then `receipts.py`
  before the unit commit (a sequencing slip, run again at the commit).
  Round 1 passed with three advisories: `USAGE.md` and
  `docs/components.md` never describe `node` (Next 12, with an unguarded
  `Popen` for the design's next text row), and the Ctrl+C note follows
  the plan's reading. Next 11 closed; Next 12 and 13 are the two lines
  added.
- Session 124 built execution-team's first unit in one session, its
  context peaking at 303K (over the 200K target). The drafter took 131K
  tokens and 36 calls, the developer 75K and 27. Both failed Two-Key
  rounds were one wording defect on one sentence: `task.py`'s docstring
  listed its outside dependencies "only". Claude's hand fix of round 1
  named PyYAML and missed jsonschema, which reaches the script through
  `g1`; round 2's grader proved it by blocking the package. The second
  fix dropped the list and swept every line that stated a later unit's
  work as present. The lesson: a fix to a factual claim is checked
  against the code, as the claim was. The prototype's whole-suite run
  found `test_g1_release.py` pinning 0.20.0's state (no red mark
  anywhere in USAGE), which refused the page the design writes red in
  e1. The count now leaves out that page, a reading from both documents'
  purpose. It is not charged as an escaped defect, since it held when it
  shipped. The deferred list added and closed nothing: its four lines
  sit in later units.
- Sessions 127 and 128 are one build and one row, split at the test list
  (session 127 passed its 200K target). The drafter took 280K tokens and
  89 calls against a plan of 150K to 250K. The manual receipt, the first
  run of `/sdlc execute` in a consumer, found a defect before Two-Key:
  the Developer ran its test file alone, a path behind its own wall, so
  the hook refused it. The fix was a test amendment and a 57K developer
  round; it is not counted, since no Two-Key round failed on it. Round 1
  passed with three advisories; the wrap fixed two wording ones. The
  receipt's three headless Haiku runs (6,501K, of which 5,859K cache
  reads, against a plan of 300K to 400K) stand outside the total, as
  w1's did. The deferred count is one line added (Next actions 12, the
  wall at a task's end, for e5) and none closed. Its Escaped cell reads 1
  since session 129: the wall refuses the Developer's run of a declared
  command that names a walled folder (Next actions 13).
- Session 129 is the first unit the shipped team built, on e4's
  one-round flow, so the session resumed a headless Sonnet Orchestrator
  for each round. Rounds counts the two-key task's four runs: the Dev
  verifier failed rounds 1 and 2 (the round shown after a failed round,
  then the reasons' detail), and the QA verifier failed round 3 on three
  uncaught mutations. The QA channel took four rounds, the fourth on the
  user's waiver of the cap, which is the one touch. The 7 readings are
  the PR body's items 2 to 7 and 9. Agents took 1,846K against a plan
  of about 1M; the headless Orchestrator read 31.0M from cache (347K
  output) against a plan of 3M to 6M, since each resume re-reads its
  whole context. The deferred count is two lines added (Next actions
  13 and 14) and one closed (12).
- Sessions 139 and 140 built rs1 from this interactive session by
  `scriptPath`, no headless Orchestrator. The Dev verifier stopped
  round 1 on scope alone: the design's Scope listed two test files and
  missed the two its own change breaks (the wording defect). The run
  stopped with rs1's own stop record; session 140 took the user's
  ruling, re-intook, and ran two-key again by hand, since rs2 is not
  built. The 24 touches are G1.3 twice (13 replies in 139, which the
  plan left out; 10 in 140, after the re-intake reopened it) and the
  scope ruling. Agents took 1,019K against a plan of 0.5M to 0.8M. The
  deferred line is the `--unit` drive-letter advisory, routed to rs2.
  Its Escaped cell reads 1 since session 142: a `c:` half of `--unit`
  left the git folder, and rs2 fixed it.
- Sessions 141 and 142 built rs2 the same way. Session 141 stopped the
  run at green on the Developer's two questions, with rs1's stop record;
  session 142 restarted green by hand through rs2's own `task.py
  restart`, with the handoff's answer, both questions settled from the
  design. The one touch is the restart's go-ahead. The QA verifier's
  four mutations outlasted the 600 s Bash cap (about 170 s a run), so it
  returned FAIL with no JSON; the session ran the same command and
  mutations file in the background, 4 of 4 caught, and counts no round.
  Agents took 994K against a plan of about 0.8M; the SC2.1 receipt's
  headless session (2.02M cache reads) stands outside the total. The
  deferred count is one line added (Next actions 18) and one closed (the
  drive-letter advisory).
- Session 143 built rs3 the same way, in one session. Every task passed
  round 1, but the QA verifier's two-key caught 3 of 4 mutations: no
  test stopped the run at a peer task before `--go --fresh`, though the
  plan's first reading pinned the peer-to-channel map. The QA channel's
  round 2 added five cases (`1893f47`); the code at `4d0ef1e` did not
  change, so the one defect is the test list's, counted as code. Each
  green run asked one question (the STOP line's extra clause; whether
  the tests changed after the code). The session settled both with no
  file changed and did not stop the run on them, against the flow's
  rule; they are two of the 10 readings, with the plan's eight. Agents
  took 1,007K against a plan of 0.7M to 0.9M. The deferred line is Next
  actions 19.
- Session 144 built rs4 the same way, in one session. Write-tests,
  approve-tests and prove-red passed round 1. Green made the 14 tests
  pass, but the session's review of the diff found R1's abandoned path
  going on "to R4, then R6", skipping R5's kept values; the session
  failed green round 1 with that reason and round 2 fixed it. No Two-Key
  round failed, so the defect is not counted, though no test caught it.
  Both verifiers passed their first run; the QA verifier's 10 mutations
  all ran under the 600 s cap (`tests/test_abandoned.py` runs in about
  40 s). The Developer's one question was the planned retirement and the
  QA verifier's a note on an exit code; neither stopped the run. They
  are two of the 9 readings, with the plan's seven. Agents took 634K
  against a plan of 0.9M to 1.1M; the SC5.1 receipt's three headless
  launches (1.40M cache reads, against 0.4M to 0.7M planned) stand
  outside the total. The deferred lines: Next actions 20 added, and
  18's cross-unit task file closed.
- Session 171: session 170's Escaped cell reads 1. Its launcher waited
  for herdr's `agent_status` to read exactly `idle`, but herdr 0.9.5
  reads a finished turn nobody has focused as `done`, so SC1.1's live
  run never restarted the pane. The design's Sources row named
  `agent_status` as the idle reading; the fakes assumed it. The test
  list was the user's, so the tripwire does not fire. Touches: the fix's
  ruling, the workflow opt-in, and keeping the trial clone. The trial
  sessions (Sonnet, three starts) stand outside the token total.
- Sessions 175 and 176: the first unit by the normal `/sdlc execute` since the
  herdr fold; split at the test list (tripwire). The restart read
  `abandoned` at approve-tests, and session 176 went on at E5. The
  Developer got the 11K interface note by a file pointer. Round 1's
  defect: the CHANGELOG said `/sdlc loop on` refuses without the label.
  Touches: the G1 re-sign, the test list, and the workflow opt-in in each
  session. The live sitting goes to session 177.
- Session 178: the fix round after session 177's sitting failed the stop
  entry. `/sdlc execute` names no fix round on a built unit: prove.py's
  red rule wants every test in the file to fail, so QA wrote a new file
  (told by the workflow's `pins` and `notes` arguments) and the
  Orchestrator moved the five older pins the fix changes, as session 101
  did. Touches: the signatures with the workflow opt-in, and the test
  list. The trial session (Sonnet, two turns) stands outside the token total.
- Sessions 186 to 188: the first unit built in a running loop. Session
  187's question got no reply in 55 minutes, so it wrapped itself. One
  receipts run lost to the render-timing flake (Next actions 25), which
  cost a Developer round with no code change. The QA verifier read 9 of
  11 caught: one mutation never applied (its two-line `old` had LF and
  the checkout CRLF; run again with CRLF, 41 tests caught it), and one
  dropped `force=True`, which nothing can see before sb2's clear at
  start. Touches: the workflow opt-in in each session (188's with the
  amendment), the test list, and the mutant's ruling.
- Sessions 189 and 190: the standing word in `CLAUDE.local.md` ran the
  workflows with no word asked, and 190 went on at E5 with no `Restart
  at` question. The QA verifier could not read its proof's exit code, so
  the Orchestrator ran the same mutations again (exit 0) and three more.
  The deferred count is one line added (Next actions 30); half of Next
  actions 29 closed.
