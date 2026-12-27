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
