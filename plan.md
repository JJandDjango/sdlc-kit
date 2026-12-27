# Session 288 plan: G3's two reviews, G1 and G2

**Deliverable:** G3 passes G1 and G2: the review of its requirements (G1.3, 11 items) and of its design (G2.3, 7 items), each recorded on the user's word; on `session-288-g3-g1`.

- **Project:** the SDLC kit: gates, contracts and agent roles for spec-first, agent-driven development.
- **Area:** gate G3, the inner loop: the checks that code passes before it leaves a developer's machine.
- **Feature:** G3 checks what each repository declares: a formatter, an analyzer set and a strict compile.
- **Step:** backlog Next 51: the two reviews, after intake and before the first unit, `gi1-declaration`.

## 1. The deliverable
`g1-check g3-implementation` prints `g1-green:`, and `g2-check g3-implementation` prints `g2-green:`, with the records committed under `.sdlc/g1/` and `.sdlc/g2/`.

## 2. Where this sits
The contract is ready-green (PR #378). G1.1, G1.2, G2.1, G2.2 and G2.4 read done. Only the two reviews are to do.

## 3. Steps
1. Check that PR #378 is merged and that this branch holds it.
2. Run `/sdlc g1 g3-implementation` as far as its items: `g1-record lint`, then `g1-record model`.
3. Read the two documents against G1.3's 11 items and G2.3's 7. Draft one line for each: checked or unchecked, with the section that shows it.
4. Stop once for the user: both lists in one message, name and seat filled in, one question.
5. On the yes, record both: `g1-record review`, then `g2-record review`. Run both checks.
6. Commit, open the PR, merge it on green checks, move backlog Next 51 to `/sdlc execute g3-implementation gi1-declaration`, and wrap.

**State (session 289):** steps 1 to 5 are done. The user took the 18 answers as drafted (issue #380, which replaced #379), both reviews are recorded, and both checks are green. Step 6 is in progress. The gaps of G1.3 items 10 and 11 joined Next actions 50 on the same yes.

**The drafts, all 18 checked, on requirements r3 and design r3, for Johnathan Hyden, seat `user`.** Five are judgment calls:
- G1.3 item 8: the design says what a missing tool does, and no check covers it (backlog, Next actions 50).
- G1.3 item 9: no property spec; `gi4` and `gi5` get them at their test lists (Next actions 50).
- G1.3 item 10: the `g3` block has no JSON schema; the design checks it in Python (Out of scope).
- G1.3 item 11: no component is declared, so the item reads as not applying; its text makes fuzzing mandatory for parsers at a trust boundary, and G3 adds one.
- G2.3 items 4 and 5: ADR 0046, written in this session as `proposed` (`c2d827d`), amends ADR 0008 and ADR 0021.

The rest, G1.3: 1, the 15 checks name visible behavior; 2, ten verbatim messages, and Consult case 1 settles "outside a unit"; 3 to 5, each check in one unit, seven units, 15 sketch entries; 6, no conflict found; 7, nothing excluded is specified. G2.3: 1 to 3, ADR 0046's Context, Alternatives and Consequences; 6, three structural rules, each with a planned test; 7, no typestate, with the reason in ADR 0046.

## 4. Where Claude stops for the user
Step 4, once. `docs/operators.md` says that human seats never delegate and names G1.3; both flows say that an agent never answers an item and never signs. G2 is also owed a live review with a person (its SC3.1), and this is that review. At the stop: `loop.py stop`, its timer, then the question. On the reply: `loop.py reply`.

## 5. Where Claude goes on alone
The two records of lint and model, the drafts, the commits, the push, the PR and its merge on green checks, and the wrap.

## 6. What could go wrong
- An item left unchecked fails its gate. The document changes, its seat signs again, and intake runs again before a new review.
- A review names the revisions in the `Ready:` rows (r3 and r3). A change to either document makes it stale.
- Item 11 of G1.3 asks for the component record's oracle answer: this repository declares no component.

## 7. Cost
No team run. Session 287 passed 200K tokens on one full read of both documents and one full print of `lang-check`. Read by section, and check one contract alone.

## 8. Not in this session
Any code, `gi1-declaration`, and the struck features (backlog, Next actions 49).

## 9. Words
- **G1.3:** the review of the requirements, 11 items, by a named person.
- **G2.3:** the review of the design, 7 items, by a named person.
- **Ready-green:** the contract passes the validator's `ready` profile.

## 10. What stands open
- `README.md` is 193 bytes over its budget of 2,048 (`/cairn audit`). `gi7-tree-release` trims it.
- G3 owes G2 one more receipt: a unit's commit that holds its red record (SC1.1), from `gi1-declaration`.
