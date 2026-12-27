"""The work as one derived tree (ADR 0031).

The tree is computed at every print and never stored: ADR 0024's rule for
the unit graph, carried to the whole work. `build` reads the contracts under
specs/, the files directly under docs/features/, `active_gates` from
.sdlc/config.yaml, the findings under .sdlc/findings/, each contract's
progress file under .sdlc/progress/, and the two name lists the package
ships (data/gates.yaml, data/tasks.yaml).
When a contract's active `G0` verdict shows, it also runs the validator on
that contract, and for the `G0` verdicts it runs git twice: once for `HEAD`,
once for the contract files that differ from it. A caller that passes a
verdict cache (the `--follow` pane) keeps the validator's reading per
contract, the verdict's and its conditions', between prints, and the
validator runs only for a contract the cache lacks; those two git calls
run at every print that shows one. An active `G2` verdict has git calls of
its own, named below. It opens each `*.md` file
directly under docs/features/, a contract's for its revision table and a
feature before intake's for its title line and its revision table. A file
there whose name ends `.design.md` is a design document, the second of a
pair: it is opened for its revision table only, and only when its
requirements document, docs/features/<id>.md, stands beside it. A
contract's id holds no dot, by the schema's pattern, so no valid contract's
document ends `.design.md`; a contract folder named `x.design` would still
read docs/features/x.design.md as its own. The tree prints none of their
other words but a signer, and writes no file.
While `active_gates` lists `G1`, it also reads G1's sources, afresh at
every print and through the readers `g1-check` calls, so the two give one
reading: `g1.exempt` and `g1.schemas` from .sdlc/config.yaml,
specs/components.yaml, and for each contract G1 is active for its record
file under `.sdlc/g1`, with the files on disk those name and the items
list the package ships. It stores none of that, in a verdict cache or
elsewhere, and starts no linter and no checker. With `G1` absent from
`active_gates` it names none of them in a problem line and reads none of
them but specs/components.yaml, a source of G2's too, while `G2` is listed.
A build that has read `G1` in `active_gates` and ends on any exception is
made again, whole, without G1's readings: it still reads the config's
`g1.exempt`, so an exempt feature prints as before, each other feature
holds G1 active with each G1 condition and verdict reading `to do`, and the
one G1 problem line, after every line but G2's, is
`unreadable G1 reading: G1 (<reason>)`, so no G1 text stops the print and
nothing unproven reads `done`. While `G2` is listed, the second build reads
it as the first does, specs/components.yaml with it. A contract whose
`provenance.origin` is `g8-escape` or `g9-maintenance` is gated by no G1:
its `G1` verdict stands as an exempt feature's does.

While `active_gates` lists `G2`, it reads G2's sources the same way, through
`g2.py`'s readers, which `g2-check` calls: `g2.exempt` from
.sdlc/config.yaml, specs/boundaries.yaml, the component declaration, the
documents' revisions, the items list the package ships, and for each
contract G2 is active for its record file under `.sdlc/g2`. For the trust
boundaries and public contracts in such a contract's scope it also reads
the threat models, the contracts their abuse cases name and, by one `git
cat-file` for each baseline, whether `HEAD` holds it; and it reads the test
files that red records name. With `G2` absent from
`active_gates` it reads no `g2.exempt`, boundary declaration, threat model
or `.sdlc/g2` record, and names none in a problem line; the component
declaration is G1's source too, and the drift marks read the documents'
revisions at every print. A feature that `g2.exempt` names, letter for
letter, or whose contract is born of an escape or maintenance, prints as
with `G2` out of `active_gates`, save that where a later gate is active for
it, its `G2` verdict stands inactive at `G2`'s place in the kit's order.
G2's problem lines follow all of G1's, the `unreadable G1 reading` lines
too: the `g2.exempt` list when it is no list, else each of its entries that
can be made a text and names no feature; then, each when it cannot be used,
the boundary declaration, the threat models, each such line once, a file's
lines at the place of the first trust boundary in the declaration that names
it, and each record file in id order; then one `unreadable G2 reading:
<id>/G2/<condition> (<reason>)` for each reader that raised,
whose condition reads `to do`. When G2's part ends on any other exception,
each G2 condition of each feature G2 is active for, or cannot be read for,
reads `to do`, G1's readings stand, and the one G2 problem line, the last,
is `unreadable G2 reading: G2 (<reason>)`.

The gates stand first, at the repository level, each opening first into
its conditions, the named parts gates.yaml lists in its page's order. A
finding names a gate and never a contract (ADR 0023's form bans
identifiers), so each finding stands once: under the condition its `gate:`
field names when its gate lists that condition, such as G3.1, else under
the gate, after its conditions. A gate a finding names shows even when it
is not active. Then each feature, in one order by id: each contract, and
each feature before intake, a `*.md` file directly under docs/features/
whose id has no specs/<id>/contract.yaml, at the level `feature`; a file
whose name ends `.design.md` is never a feature, and one with no
requirements document beside it prints nothing. Each shows its verdict at
every gate active for it, then its inactive next gate (the first gate in the
kit's order after the last active one, `G0` when none is active, none after
the last), each verdict opening into its gate's conditions; then a
contract's units, each unit's seven tasks and its checks. While `G1` is
listed, a feature the `g1.exempt` list names, letter for letter, takes `G1`
out of its active gates: its next gate follows from the others, and its `G1`
verdict stands inactive at `G1`'s place in the kit's order, so under `G0`
and `G1` it prints as under `G0` alone. A feature before intake
shows no unit; after its verdicts come its two halves, `<id>/request` and
`<id>/solution`, at the level `half`.

Every item but a finding carries one of six statuses; a finding records
none, so it shows its kind. A task step reads its last record in the
contract's progress file, a check its last run judged by what the run
expected, and a close of a unit or contract reads every task and check
under it done, never a verdict or a condition; `G2.5` reads which units are
done. A check whose last run was
green as expected names that run's command and `HEAD`, and `dirty` when the
run recorded it. A task that reads done by its own done record names that
record's `HEAD`, the seat it gives an approval, and `dirty`; a task that
reads blocked by its own record names its reason. A unit or contract that
reads done names its latest close's `HEAD` and `dirty`. A close neither
adds evidence to the items under it nor hides theirs. An active `G0`
verdict reads the validator at the draft and ready profiles and names the
command and the `HEAD` it read, and `dirty` when its contract file differs
from `HEAD`; each of its conditions reads the same rule over the codes it
owns, and one that is not done carries its rules' messages as its
diagnostics, the draft profile's when it failed, else the ready profile's.
A contract the tree cannot read as a mapping reads only its `G0.1` so,
since the joins behind the other two never ran on it. Warnings never count.
A contract's active `G1` verdict reads each of its conditions from
`g1.py`'s reader of it, over the scope `scope_check.contract_scope` gives:
the status, and under one that failed each finding's message whole as a
diagnostic, in the reader's order. Its `G1.3` condition that reads done or
failed names its last review as its evidence, save when no feature document
stands: `by <seat>`, then ` at <requirements>` and `, design <design>`, each
only when the record holds it as `r` and digits. The verdict itself rolls up
its three conditions, with no evidence and no diagnostic of its own.
A contract's active `G2` verdict reads each of its five conditions as
`g2-check` does: the status, and under one that failed each finding's
message as a diagnostic, in the reader's order. `G2.5` takes each unit's
state from the same build. Its `G2.3` condition that reads done or failed
names the review that was judged, the last one of the current revisions, as
`G1.3` names its own. The verdict rolls up all five.
A verdict at any other gate, an inactive verdict and their conditions
read `to do`, as does each verdict of a feature before intake and each of
its conditions, with no evidence and no diagnostic. A gate item rolls up
each feature's verdict at its gate but an inactive one, and each of its
conditions that condition across the same verdicts, a closed contract's
verdicts counting as they read: the first of `failed`, `waiting on a
seat`, `blocked` and `doing` any reads, else `done` or `to do` when every
one reads it, else `doing`, and `to do` when none counts. One that is not
done carries, as its diagnostics, `<feature> holds <id> at <status>` for
each feature whose verdict or condition is not done, in the features'
order. A finding counts in no roll-up, nor does a half at a gate item. A
unit, a contract or a feature before intake rolls up its children but an
inactive verdict, a feature's halves among them. A unit or a contract so
reads `done` only when every other child does, and a feature before
intake never reads `done`, reading `doing` in its place. A closed
contract's verdicts never count either, so it reads `done` once its units
do, or at once when it shows none, while each verdict keeps its reading.

The current task is derived from the task states, never stored: the task
whose `doing` record is latest, else the first `to do` task in the contract
with the latest record. An approval that holds it reads `waiting on a seat`
and names its unit's `confirmed_by` seats as its evidence, `seat: <seats>`:
in order, each once, by the text rule, joined by `, `; none when the field
is not a list or gives no seat. An active `G1.3` or `G2.3` condition that
reads done or failed names its review's seat, save a `G1.3` that failed for
want of a feature document, and an approval done by its own record the seat
that record gives.

Each item carries its plain name from one source field, unchanged but for
its whitespace: a contract's `title`, a unit's `done_means`, a check's
sketch line, a finding's `statement`, and the name gates.yaml or tasks.yaml
gives a gate, a verdict's gate, a condition or a task. The field's ends are
stripped and each line break reads as one space; a field that is absent,
not text or blank gives no plain name, save that a contract then reads
`(no title)`, as does one the tree cannot read as a mapping. The tree reads
a contract's title from the contract, never from its feature doc. A
feature before intake's plain name is the text after the first ` - ` of
its doc's first `# ` line, by the same rule. It reads `(no title)` when
the doc has no such line, no text after the ` - `, or cannot be read as
text, and the tree prints no problem line for it. A design document's
title line is never read. A contract alone carries a summary, its `intent`
by the same rule. Links come from two fields only: a unit's `depends_on`
entries, as the unit graph reads them, each linked once in the order of its
first appearance, and a finding's `gate:` value as written. A contract with
a file at docs/features/<id>.md, and each feature before intake, carries
that path as its feature doc reference. A line prints its plain name after
its id, then its links, the reference and the summary after the marks and
evidence.

A contract carries at most one drift mark from its feature doc, read afresh
at every print from that doc's revision table, the first table in the file.
A row counts when its last cell opens on `r<N>:`, and a text row is a
counted row that opens, after `r<N>:` and its blanks, on none of `Ready:`,
`Measured:`, `Signed:` or `Parked:`; the document's revision is the highest
N of a text row, so a `Signed:` row, a signature or not, never ages it, and
the contract's is the `rM` that the first `derived from rM` in the newest
`Ready:` row naming one gives, the lower row winning a tie. The mark reads
`no feature document` when no file is at docs/features/<id>.md, `no
"Ready:" row` when no `Ready:` row names an `rM` or the file cannot be read
as text, and `stale: document rD, contract from rM` when the document's
revision is higher; else there is none, and the contract matches its
document. A contract the tree cannot read as a mapping carries it too. A
contract with a pair carries at most one more, from the design document,
after the feature doc's. That mark reads `stale: design rD, contract from
rM`, given by the same rule when the design document's revision is higher
than the `rM` that its own table's newest `Ready:` row names. The design
document adds no other mark, so none when its table names no `rM`, none when
it cannot be read as text, and none when no requirements document stands
beside it.

A feature before intake carries one mark from the same table, `no contract:
document rN`, rN the highest N of a text row wherever it stands, or `no
revision table` when the table holds no text row or the file cannot be
read as text. A pair carries a second after it, from the design
document's table by the same rule: `design rN`, or `design: no revision
table`; before intake no mark says a design is stale. A row signs a half
(ADR 0034) when its last cell opens `r<N>:`, its blanks, then `Signed:
request half` or `Signed: solution half`, case as shown, one space between
the words and the half's name ending at a word's end, free words after;
when a text row stands above it; and when its `Revised By` cell, the one
before the last, is not blank, so a row of fewer than three cells signs
nothing. It signs the text row above it with the highest N. Of a half's
signatures the highest own N counts, the lower row winning a tie; a signed
half reads `done` and names `by <signer> at rN`, the signer that cell
stripped and rN the row it signs, and a half with none reads `to do`. Each
table counts alone: the request half reads the requirements document's
table and no other, and where a design document stands, its table alone
gives the solution half, a `Signed: solution half` row in the requirements
document counting for nothing. A half carries no mark, link, doc reference,
summary, diagnostic or page.

Each item but a gate, a condition, a task, the no-gate item, a feature
before intake and its verdicts names the file it is read from, a half its
feature doc, a pair's solution half the design document, and a unit or
check the keys to its entry there; `reference` turns that into the entry's
line, parsing the file afresh, so only the query calls it; a half's line is
its counting signature's row, else 1. A gate, a verdict, a condition and a
task carry the kit page their list gives, a condition its gate's.
"""

from __future__ import annotations

import functools
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import checker, g1, g2
from .graph import units as unit_rows
from .progress import Record, head_id, read_progress, run_git
from .scope_check import contract_scope

DATA_DIR = Path(__file__).resolve().parent / "data"
GATES_PATH = DATA_DIR / "gates.yaml"
TASKS_PATH = DATA_DIR / "tasks.yaml"

STATUSES = ("to do", "doing", "done", "failed", "blocked", "waiting on a seat")
TO_DO, DOING, DONE, FAILED, BLOCKED, WAITING = STATUSES
# A parent takes the first of these that any child reads. A gate item takes
# the first any feature's counted verdict reads, and each of its conditions
# the first that condition reads under those verdicts.
ROLL_UP = (FAILED, WAITING, BLOCKED, DOING)
NO_GATE = "none"
FORM = "TEMPLATE.yaml"  # the findings form, never a finding
INACTIVE = "inactive"
NO_TITLE = "(no title)"  # a contract's plain name when it gives no title
# The one G0 condition an unreadable contract still reads: the schema's; the
# joins behind the others never run on a file that is not a mapping.
SCHEMA_CONDITION = "G0.1"
CURRENT = "current"
APPROVALS = ("approve-tests", "approve-commit")
DIRTY = "dirty"
# The names `tree: pane: parts:` takes, in the order a line prints them.
PARTS = ("id", "status", "marks", "evidence", "links", "doc", "summary")
# The values `tree: pane: fold:` takes: name the folded items, or count them.
FOLDS = ("names", "counts")

# A check's id is the ids in its sketch's trailing parentheses, where intake
# writes them, joined with "+"; parentheses that hold words name no id.
_TRAILING = re.compile(r"\(([^()]*)\)\s*$")
_CHECK_ID = re.compile(r"^[A-Za-z][A-Za-z0-9._-]*$")

# A contract's drift marks when it has no stale one.
NO_DOCUMENT = "no feature document"
NO_READY = g1.NO_READY
# A feature before intake's mark when its doc gives no text row.
NO_REVISION = "no revision table"
# A pair's second document, by its name's end, and the word its marks carry.
DESIGN_SUFFIX = ".design.md"
DESIGN = "design"
# A feature before intake's halves, each an id segment and a plain name.
HALVES = (("request", "Request half"), ("solution", "Solution half"))
# A feature doc's revision table: a pipe after a backslash never splits a
# cell; a counted row's last cell opens on `r<N>:`. `g1.ready_revision` reads
# a `Ready:` row, which names its `rM` by the first `derived from rM`.
# A text row opens on none of the four words, and only a text row ages
# anything; a signature's words after `r<N>:` are fixed (ADR 0034), the
# half's name ending at a non-word.
_PIPE = re.compile(r"(?<!\\)\|")
_REVISION = re.compile(r"r([0-9]+):\s*")
_NOT_TEXT = (g1.READY, "Measured:", "Signed:", "Parked:")
_SIGNED = re.compile(r"Signed: (request|solution) half(?!\w)")
# A revision as a review record's evidence prints it: `r` and ASCII digits,
# matched whole.
_NAMED = re.compile(r"r[0-9]+")


@dataclass
class Item:
    """One entry of the tree; `level` is gate, condition, none, finding,
    contract, feature (a feature before intake), verdict, half, unit, task or
    check."""

    id: str
    level: str
    status: str | None = TO_DO
    kind: str | None = None  # a finding's kind, shown where others show a status
    marks: list[str] = field(default_factory=list)
    children: list[Item] = field(default_factory=list)
    evidence: str | None = None  # what the status was read from
    links: list[str] = field(default_factory=list)  # each `<kind>: <target>`
    doc: str | None = None  # a contract's or a feature before intake's feature doc path
    name: str | None = None  # the plain name, by the text rule
    summary: str | None = None  # a contract's intent, by the text rule
    source: str | None = None  # the repo path of the file the item is read from
    place: tuple = ()  # the keys from that file's top to the item's entry
    line: int | None = None  # a half's signature row, its line in the file from 1
    # The kit page that defines a gate or a task; a verdict's or a condition's
    # is its gate's.
    page: str | None = None
    # A condition's messages from its rules, or a gate's or its condition's
    # `holds` lines, each on one line; never an item.
    diagnostics: list[str] = field(default_factory=list)
    # An approval's seats, its unit's `confirmed_by`; named only while it waits.
    seats: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class G0Reading:
    """The validator's reading of one contract: the verdict's status, the
    errors at the draft and ready profiles as (rule, message) pairs in the
    validator's order, and whether the tree reads the file as a mapping."""

    status: str
    draft: tuple[tuple[str, str], ...]
    ready: tuple[tuple[str, str], ...]
    mapping: bool


@dataclass(frozen=True)
class Finding:
    """One finding file: the gate it files under, its slug and kind, the
    `gate:` value it links to (None under the no-gate item) and its statement."""

    gate: str
    slug: str
    kind: str
    link: str | None
    statement: str | None


@dataclass(frozen=True)
class _Reading:
    """A task's or check's status by its last counted record, and that
    record's key: (at, the contract's folder position, the record's position)."""

    status: str
    key: tuple


def gate_list() -> list[dict]:
    """The kit's gates in registry order, each an id, a name, a page and its
    conditions in the page's order, each an id and a name (G0's, G1's and
    G2's with rules)."""
    return yaml.safe_load(GATES_PATH.read_text(encoding="utf-8"))["gates"]


def task_list() -> list[dict]:
    """The seven tasks in order, each an id, a name and a page."""
    return yaml.safe_load(TASKS_PATH.read_text(encoding="utf-8"))["tasks"]


def build(
    root: Path, cache: dict[str, G0Reading] | None = None
) -> tuple[list[Item], list[str]]:
    """The tree in print order, and its problem lines.

    `cache` maps a contract id to its `G0` reading, the verdict's and its
    conditions', kept by the caller between prints; without one, every
    verdict is read afresh. It holds no `G1` or `G2` reading: each is read
    afresh, and only while `active_gates` lists it. G2's lines follow
    every other line, the `unreadable G1 reading` line below among them.

    A build that has read `G1` in `active_gates` and ends on any exception
    is made again, whole, as one that reads no G1 reading: it still reads
    the config's `g1.exempt`, so an exempt feature, and a contract born of
    an escape or maintenance, prints as in the first build, and each other
    feature holds G1 active with each G1 condition and verdict `to do`,
    with no diagnostic and no evidence, and no G1 problem line of the
    first build stands. The repository's G1 line and each of its
    conditions still name each feature that holds them, as
    `<feature> holds <id> at to do`, so those lines alone carry G1
    diagnostics. One line is then added, after every line but G2's:
    `unreadable G1 reading: G1 (<reason>)`, the reason as `_ended` gives it
    for the exception the first build ended on. A config or an exemption the
    second build cannot read holds the feature to G1. An exception that ends
    the second build propagates, as does one that ends a build that has not
    read `G1` there, with no second build; one that G2's part ends on is
    caught inside the build and ends none.
    """
    listed: list[str] = []
    try:
        items, problems, design = _build(root, cache, listed)
        return items, problems + design
    except Exception as exc:
        if g1.GATE not in listed:
            raise
        ended = exc
    # Outside the handler: what this build ends on is no G1 text's doing.
    items, problems, design = _build(root, cache, None)
    return items, problems + [
        f"unreadable G1 reading: {g1.GATE} ({_ended(ended)})"
    ] + design


def _build(
    root: Path, cache: dict[str, G0Reading] | None, listed: list[str] | None
) -> tuple[list[Item], list[str], list[str]]:
    """One build of the tree, as `build` returns it, with G2's problem lines
    apart from the others, to stand after them. `listed` takes the active
    gates as this build read them, for the caller; None makes the build that
    reads no G1 reading: it reads the config and who is exempt through
    `g1.py`, and calls neither `_g1_verdicts` nor `g1_problems`. It reads G2
    as the other build does."""
    problems: list[str] = []
    gates = {gate["id"]: gate for gate in gate_list()}
    tasks = {task["id"]: task for task in task_list()}
    order = list(gates)
    active = _in_order(active_gates(root, problems), order)
    upcoming = next_gate(active, order)
    if listed is not None:
        listed += active
    # None while `G1` is not listed: G1 is not read then. The build that
    # reads no G1 reading still reads who is exempt from the config, and
    # holds a feature it cannot read an exemption for to G1.
    config = _config(root, listed is not None) if g1.GATE in active else None
    findings = read_findings(root, problems)
    items = _gate_items(order, active, findings, gates)
    read = read_contracts(root, problems)
    ahead = read_features(root, {cid for cid, _ in read})
    # a contract born of an escape or maintenance is gated by no G1
    ungated = {cid for cid, instance in read if _ungated(instance, listed is not None)}
    exempt = {
        fid
        for fid in [cid for cid, _ in read] + ahead
        if config is not None
        and (fid in ungated or _exempts(config, fid, listed is not None))
    }
    # While `G2` is listed: the features it is not active for, and its part of
    # the build, which needs each unit's status.
    off, ended = _g2_off(root, read, ahead) if g2.GATE in active else (set(), None)
    design: list[str] = []
    read_design = None
    if g2.GATE in active:

        def read_design(items: list[Item]) -> None:
            design.extend(_g2_part(root, items, dict(read), ahead, ended))

    contracts = [
        _contract_item(
            root,
            cid,
            instance,
            active,
            upcoming,
            gates,
            tasks,
            cid in exempt,
            cid in off,
        )
        for cid, instance in read
    ]
    unread = derive(
        root,
        contracts,
        read_progress(root, problems),
        cache,
        config if listed is not None else None,
        read_design,
    )
    before = [
        _feature_item(root, fid, active, upcoming, gates, fid in exempt, fid in off)
        for fid in ahead
    ]
    for feature in before:
        _roll_up(feature)
    if config is not None and listed is not None:
        problems += g1_problems(root, config, [cid for cid, _ in read], ahead, exempt)
    problems += unread  # after every other line of the print but G2's
    # One order for both kinds: a contract's folder name is its id.
    features = sorted(contracts + before, key=lambda item: item.id)
    for item in items:
        if item.level == "gate":
            _gate_roll_up(item, features)
    items += features
    return items, problems, design


def _g2_off(
    root: Path, read: list[tuple[str, dict | None]], ahead: list[str]
) -> tuple[set[str], Exception | None]:
    """The features G2 is not active for while `active_gates` lists it, as
    `g2.is_active` reads each contract and each feature before intake, and the
    first exception a reading of that ended on. A feature it cannot be read
    for is held to G2."""
    off: set[str] = set()
    ended = None
    try:
        config = g1.read_config(root)
    except Exception as exc:
        return off, exc
    for fid, instance in read + [(fid, None) for fid in ahead]:
        try:
            if not g2.is_active(config, fid, instance or {}):
                off.add(fid)
        except Exception as exc:
            ended = exc if ended is None else ended
    return off, ended


def _g2_part(
    root: Path,
    contracts: list[Item],
    instances: dict[str, dict | None],
    ahead: list[str],
    ended: Exception | None,
) -> list[str]:
    """Set each active `G2` verdict and its conditions, and return G2's
    problem lines. `contracts` have their units' statuses. `ended` is what a
    G2 call before this ended on. With it, or with an exception here outside
    one reader, nothing is set, so each active G2 reads `to do`, and the one
    line says why."""
    if ended is None:
        try:
            readings, lines = _g2_readings(root, contracts, instances, ahead)
        except Exception as exc:
            ended = exc
    if ended is not None:
        return [f"unreadable G2 reading: {g2.GATE} ({_ended(ended)})"]
    for verdict, conditions in readings:
        for condition, status, diagnostics, evidence in conditions:
            condition.status = status
            condition.diagnostics = diagnostics
            condition.evidence = evidence
        verdict.status = _rolled([condition.status for condition in verdict.children])
    return lines


def _g2_readings(
    root: Path,
    contracts: list[Item],
    instances: dict[str, dict | None],
    ahead: list[str],
) -> tuple[list[tuple], list[str]]:
    """Each active `G2` verdict with its conditions' readings, from the
    readers `g2-check` calls, and G2's problem lines in their order; it sets
    nothing. Each reader is called on its own: one that raises gives its
    condition `to do` with no diagnostic and no evidence, and one line."""
    config = g1.read_config(root)
    declared: list[str] = []
    models: list[str] = []
    records: list[str] = []
    unread: list[str] = []
    readings: list[tuple] = []

    @functools.cache
    def declaration() -> dict | None:
        try:
            return g2.read_declaration(root)
        except g1.Unreadable as exc:
            declared.append(
                g2.UNREADABLE_DECLARATION.format(
                    path=g2.BOUNDARIES.as_posix(), reason=exc
                )
            )
            return None

    def readers_of(contract: Item, cid: str, scope: list[str]) -> dict:
        return {
            g2.CORES: lambda: g2.read_hard_cores(root, scope),
            g2.BASELINES: lambda: g2.read_baselines(root, cid, declaration(), scope),
            g2.REVIEW: lambda: g2.read_review(root, cid),
            g2.THREATS: lambda: g2.read_threats(
                root, cid, declaration(), scope, models
            ),
            g2.RED: lambda: g2.read_red(
                root, cid, instances.get(cid) or {}, done=g2.units_done(contract)
            ),
        }

    for contract in contracts:
        cid = contract.id
        verdict = next(
            (
                item
                for item in contract.children
                if item.level == "verdict"
                and item.id == f"{cid}/{g2.GATE}"
                and INACTIVE not in item.marks
            ),
            None,
        )
        if verdict is None:
            continue
        scope = contract_scope(root, cid) or []
        readers = readers_of(contract, cid, scope)
        conditions = []
        for condition in verdict.children:
            key = condition.id.rsplit("/", 1)[-1]
            if key not in readers:
                continue
            try:
                status, found = readers[key]()
            except Exception as exc:
                unread.append(
                    f"unreadable G2 reading: {cid}/{g2.GATE}/{key} ({_ended(exc)})"
                )
                continue
            diagnostics = (
                [" ".join(finding.message.splitlines()) for finding in found]
                if status == FAILED
                else []
            )
            evidence = (
                review_evidence(g2.judged_review(root, cid))
                if key == g2.REVIEW and status in (DONE, FAILED)
                else None
            )
            conditions.append((condition, status, diagnostics, evidence))
        readings.append((verdict, conditions))
        record = g2.G2_DIR / f"{cid}.yaml"
        try:
            g1._existing(root / record)
        except g1.Unreadable as exc:
            records.append(f"unreadable record: {record.as_posix()} ({exc})")
    if (
        not readings
    ):  # no condition asked for the declaration, read whenever G2 is listed
        declaration()
    if models:  # the features' lines, merged into the declaration's order
        entries = (declaration() or {}).get("trust_boundaries", [])
        openings = [
            g2.UNREADABLE_MODEL.format(path=entry["threat_model"], reason="")[:-1]
            if "threat_model" in entry
            else None
            for entry in entries
        ]
        models.sort(
            key=lambda line: next(
                (
                    n
                    for n, opening in enumerate(openings)
                    if opening is not None and line.startswith(opening)
                ),
                len(openings),
            )
        )
    exempt = _g2_exempt_problems(config, [contract.id for contract in contracts], ahead)
    lines = list(dict.fromkeys(g1._one_text_line(line) for line in declared + models))
    return readings, exempt + lines + records + unread


def _g2_exempt_problems(
    config: dict, contracts: list[str], ahead: list[str]
) -> list[str]:
    """The line for a `g2.exempt` that is no list, else one for each of its
    entries that is the id of no contract and of no feature before intake, in
    the list's order. An entry that cannot be made a text gives none."""
    section = config.get("g2")
    if not isinstance(section, dict) or "exempt" not in section:
        return []
    if not isinstance(section["exempt"], list):
        return ["unreadable g2.exempt: .sdlc/config.yaml (it is no list)"]
    known = {*contracts, *ahead}
    return [
        f"g2.exempt names no feature: {' '.join(named.splitlines())}"
        for named in map(g2.as_text, section["exempt"])
        if named is not None and named not in known
    ]


def _config(root: Path, strict: bool) -> dict | None:
    """.sdlc/config.yaml as `g1.read_config` reads it. In the build that
    reads no G1 reading (`strict` false) a config that cannot be read at all
    reads as none, so no feature is exempt from G1."""
    try:
        return g1.read_config(root)
    except Exception:
        if strict:
            raise
        return None


def _exempts(config: dict, fid: str, strict: bool) -> bool:
    """Whether G1 is no active gate for the feature by the config; a feature
    the build that reads no G1 reading cannot read it for is held to G1."""
    try:
        return not g1.is_active(config, fid)
    except Exception:
        if strict:
            raise
        return False


def _ungated(contract, strict: bool) -> bool:
    """Whether the contract was born of an escape or maintenance; as
    `_exempts` reads it."""
    try:
        return g1.born_ungated(contract)
    except Exception:
        if strict:
            raise
        return False


def next_gate(active: list[str], order: list[str]) -> str | None:
    """The gate a contract's work reaches next: the first in the kit's order
    after the last active gate the kit lists; the first gate when none is
    active; None after the last."""
    known = [gate for gate in active if gate in order]
    if not known:
        return order[0] if order else None
    after = order.index(known[-1]) + 1
    return order[after] if after < len(order) else None


def text(value) -> str | None:
    """A source field as a plain name or a summary: ends stripped, each line
    break one space; None when the field is not text or is blank."""
    if not isinstance(value, str):
        return None
    return " ".join(value.strip().splitlines()) or None


def drift(path: Path, word: str = "document") -> str | None:
    """A contract's drift mark from the feature doc at `path`: `no feature
    document` when no file is there, `no "Ready:" row` when no `Ready:` row
    names an `rM` or the file cannot be read as text, `stale: document rD,
    contract from rM` when the document's revision, which leaves out the
    `Ready:`, `Measured:`, `Signed:` and `Parked:` rows, passed the
    contract's, else None. Only the first table is read, and none of its
    words print. `word` is the name the stale mark gives the document:
    `design` for a pair's design document, whose stale mark alone the
    caller keeps."""
    if not path.is_file():
        return NO_DOCUMENT
    lines = _lines(path)
    if lines is None:
        return NO_READY
    document = None
    contract = g1.ready_revision(lines)
    for _, n, rest, _ in _counted(lines):
        if not rest.startswith(_NOT_TEXT):
            document = n if document is None else max(document, n)
    if contract is None:
        return NO_READY
    if document is not None and document > contract:
        return f"stale: {word} r{document}, contract from r{contract}"
    return None


@dataclass(frozen=True)
class Signature:
    """The signature that counts for a half: its row's line in the file from
    1, the row's `Revised By` cell and the N of the text row it signs."""

    line: int
    signer: str
    signs: int


def revisions(lines: list[str] | None) -> tuple[int | None, dict[str, Signature]]:
    """A feature before intake's revision, the highest N of a text row in
    `lines`, and the signature that counts for each half a row signs, by the
    half's id segment; None and none when no text row stands in the first
    table or `lines` is None, the file not readable as text. A row signs the
    text row above it with the highest N; of a half's signatures, the highest
    own N counts, the lower row winning a tie. None of the table's words
    print but the signer."""
    if lines is None:
        return None, {}
    revision = None
    signed: dict[str, tuple[int, Signature]] = {}  # each half's own N and signature
    for number, n, rest, cells in _counted(lines):
        if not rest.startswith(_NOT_TEXT):
            revision = n if revision is None else max(revision, n)
            continue
        match = _SIGNED.match(rest)
        # The `Revised By` cell stands just before the changes; a row of
        # fewer than three cells has none.
        signer = cells[-2] if len(cells) >= 3 else ""
        if match is None or revision is None or not signer:
            continue
        half = match.group(1)
        if half not in signed or n >= signed[half][0]:  # a tie: the lower row wins
            signed[half] = (n, Signature(number, signer, revision))
    return revision, {half: signature for half, (_, signature) in signed.items()}


def _lines(path: Path) -> list[str] | None:
    """A feature doc's lines, or None when it cannot be read as text."""
    try:
        return path.read_bytes().decode("utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def _counted(lines: list[str]):
    """(line, N, rest, cells) for each counted row of the first table: its
    line from 1, the N its last cell opens on, the words after `r<N>:` and
    its blanks, and its cells, blanks stripped."""
    for number, cells in _rows(lines):
        cell = cells[-1] if cells else ""
        match = _REVISION.match(cell)
        if match is not None:
            yield number, int(match.group(1)), cell[match.end() :], cells


def _rows(lines: list[str]):
    """(line, cells) for each row of the first table, the first run of lines
    that open on `|`: its line from 1 and its cells, blanks stripped; a row's
    one closing pipe is dropped first, and a row without it still counts."""
    started = False
    for number, line in enumerate(lines, start=1):
        row = line.strip()
        if not row.startswith("|"):
            if started:
                return
            continue
        started = True
        if row.endswith("|") and not row.endswith("\\|"):
            row = row[:-1]
        yield number, [cell.strip() for cell in _PIPE.split(row)[1:]]


def derive(
    root: Path,
    contracts: list[Item],
    progress: dict[str, list[Record]],
    cache: dict[str, G0Reading] | None = None,
    config: dict | None = None,
    design: Callable[[list[Item]], None] | None = None,
) -> list[str]:
    """Set every status under the contracts, the evidence, the G0 and G1
    conditions' diagnostics, with `design` the G2 conditions' diagnostics and
    evidence, and the current mark; the gate items and their conditions roll
    up after, from what this sets. `config` is .sdlc/config.yaml as
    `g1.read_config` gives it while `active_gates` lists `G1`, and None
    while it does not and in the build that reads no G1 reading; without it
    no G1 verdict is read, and each keeps `to do`. `design`, given while
    `active_gates` lists `G2`, reads G2: it is called with the contracts once
    their units have their statuses, and before the contracts take theirs.
    Returns one line per G1 reading that could not be made, as `_g1_verdicts`
    gives them."""
    readings: dict[str, _Reading] = {}
    # Each check's last run and each task's own last record, whatever closed
    # it after, and each unit's and contract's latest close.
    own: dict[str, Record] = {}
    latest: tuple[tuple, Item] | None = None  # the greatest counted key, its contract
    for position, contract in enumerate(contracts):
        key = _apply(contract, position, progress.get(contract.id, []), readings, own)
        if key is not None and (latest is None or key > latest[0]):
            latest = (key, contract)
    for contract in contracts:
        for item in _walk(contract):
            if item.level in ("task", "check") and item.id in readings:
                item.status = readings[item.id].status
            record = own.get(item.id)
            if record is None:
                continue
            if item.level == "check" and record.run == record.expect == "green":
                item.evidence = run_evidence(record)
            elif item.level == "task" and record.state == item.status == DONE:
                item.evidence = state_evidence(record)
            elif item.level == "task" and record.state == item.status == BLOCKED:
                item.evidence = f"because {record.reason}" if record.reason else None
    current = _current(contracts, readings, latest[1] if latest else None)
    if current is not None:
        if current.id.rsplit("/", 1)[-1] in APPROVALS:
            current.status = WAITING
            # Never blocked or done, so it has no evidence of its own.
            current.evidence = (
                f"seat: {', '.join(current.seats)}" if current.seats else None
            )
        current.marks.append(CURRENT)
    _verdicts(root, contracts, {} if cache is None else cache)
    unread = _g1_verdicts(root, contracts, config) if config is not None else []
    if design is not None:
        for contract in contracts:
            for child in contract.children:
                if child.level == "unit":
                    _roll_up(child)
        design(contracts)
    for contract in contracts:
        _roll_up(contract, contract.id in own)
        for item in _walk(contract):
            if (
                item.level in ("unit", "contract")
                and item.status == DONE
                and item.id in own
            ):
                item.evidence = state_evidence(own[item.id])
    return unread


def _apply(
    contract: Item,
    position: int,
    records: list[Record],
    readings: dict[str, _Reading],
    own: dict[str, Record],
) -> tuple | None:
    """Apply one contract's records in file order, noting each item's own
    last record that fits it; the greatest key counted."""
    index = {item.id: item for item in _walk(contract)}
    latest = None
    for n, record in enumerate(records):
        key = (record.at, position, n)
        placed = _place(record, index.get(record.item))
        if placed is None:
            continue
        own[record.item] = record
        for item, status in placed:
            readings[item.id] = _Reading(status, key)
        latest = key if latest is None or key > latest else latest
    return latest


def _place(record: Record, target: Item | None) -> list[tuple[Item, str]] | None:
    """What a record sets, or None where its kind does not fit its item."""
    if target is None:
        return None
    if record.run is not None:
        return (
            [(target, _judge(record.run, record.expect))]
            if target.level == "check"
            else None
        )
    if target.level == "task":
        return [(target, record.state)]
    if target.level in ("unit", "contract") and record.state == DONE:
        # A close: a done record for every task and check under it, never a verdict.
        return [
            (item, DONE) for item in _walk(target) if item.level in ("task", "check")
        ]
    return None


def _judge(run: str, expect: str) -> str:
    """A check run judged by its expectation: an expected red is under way."""
    if run != expect:
        return FAILED
    return DOING if run == "red" else DONE


def _current(
    contracts: list[Item], readings: dict[str, _Reading], latest: Item | None
) -> Item | None:
    """The task whose `doing` record is latest; else the first `to do` task
    in the contract with the latest counted record; else none."""
    doing = [
        (readings[item.id].key, item)
        for contract in contracts
        for item in _walk(contract)
        if item.level == "task"
        and item.id in readings
        and readings[item.id].status == DOING
    ]
    if doing:
        return max(doing, key=lambda pair: pair[0])[1]
    if latest is None:
        return None
    return next(
        (
            item
            for item in _walk(latest)
            if item.level == "task" and item.status == TO_DO
        ),
        None,
    )


def _verdicts(root: Path, contracts: list[Item], cache: dict[str, G0Reading]) -> None:
    """Each active `G0` verdict from the validator, with its command and
    `HEAD`, and `dirty` when its contract file differs from `HEAD`, and each
    of its conditions from the same reading over its own rules; it runs git
    twice, and only when an active `G0` shows. A reading in
    `cache` stands in for the validator, and each new reading joins it; the
    schema loads only when the validator runs. A contract the tree cannot
    read as a mapping reads only its schema condition; the others keep `to
    do` and list nothing."""
    verdicts = [
        (contract.id, item)
        for contract in contracts
        for item in contract.children
        if item.level == "verdict"
        and item.id == f"{contract.id}/G0"
        and INACTIVE not in item.marks
    ]
    if not verdicts:
        return
    rules = condition_rules()
    schema = None
    head = head_id(root)
    dirty = dirty_contracts(root)
    for cid, verdict in verdicts:
        path = f"specs/{cid}/contract.yaml"
        if cid not in cache:
            schema = checker.load_schema() if schema is None else schema
            cache[cid] = g0_status(root / path, schema)
        reading = cache[cid]
        verdict.status = reading.status
        verdict.evidence = (
            f"via python -m taskcontract validate {path} "
            f"--profile ready at {head}" + (f" {DIRTY}" if cid in dirty else "")
        )
        for condition in verdict.children:
            key = condition.id.rsplit("/", 1)[-1]
            if reading.mapping or key == SCHEMA_CONDITION:
                condition.status, condition.diagnostics = condition_reading(
                    reading, rules.get(key, [])
                )


def _g1_verdicts(root: Path, contracts: list[Item], config: dict) -> list[str]:
    """Each active `G1` verdict from the three readers `g1-check` calls,
    over the scope it reads, so the two cannot differ: each condition its
    reader's status, one that failed its findings' messages as its
    diagnostics, each on one line in the reader's order, and `G1.3` its
    review's evidence when it reads done or failed, save when no feature
    document stands. The verdict rolls up its conditions. A contract that
    is not UTF-8 has no scope to read. Nothing is kept between prints, and
    no tool starts.

    Each reader is called on its own. One that raises proves nothing, so
    its condition reads `to do` with no diagnostic and no evidence, the
    other two keep their readings, and one line is returned for it, in id
    order and then by condition. Any other call that raises here ends the
    build, which `build` then makes again with no G1 reading."""
    unread: list[tuple[str, str, str]] = []

    def readers_of(cid: str, scope: list[str]) -> dict:
        return {
            g1.LINT: lambda: g1.read_lint(root, cid, scope, config),
            g1.MODEL: lambda: g1.read_model(root, cid, scope),
            g1.REVIEW: lambda: g1.read_review(root, cid),
        }

    for contract in contracts:
        cid = contract.id
        verdict = next(
            (
                item
                for item in contract.children
                if item.level == "verdict"
                and item.id == f"{cid}/{g1.GATE}"
                and INACTIVE not in item.marks
            ),
            None,
        )
        if verdict is None:
            continue
        try:
            scope = contract_scope(root, cid) or []
        except UnicodeDecodeError:
            scope = []
        readers = readers_of(cid, scope)
        readings = {}
        for key, reader in readers.items():
            try:
                readings[key] = reader()
            except Exception as exc:
                readings[key] = (TO_DO, [])
                unread.append(
                    (
                        cid,
                        key,
                        f"unreadable G1 reading: {cid}/{g1.GATE}/{key} ({_ended(exc)})",
                    )
                )
        for condition in verdict.children:
            key = condition.id.rsplit("/", 1)[-1]
            if key not in readings:
                continue
            condition.status, found = readings[key]
            if condition.status == FAILED:
                condition.diagnostics = [
                    " ".join(finding.message.splitlines()) for finding in found
                ]
            # no feature document, RS302, leaves no review to name
            if key == g1.REVIEW and (
                condition.status == DONE
                or (
                    condition.status == FAILED
                    and not any(finding.rule == "RS302" for finding in found)
                )
            ):
                condition.evidence = review_evidence(
                    g1.last_record(root, cid, g1.REVIEW)
                )
        verdict.status = _rolled([condition.status for condition in verdict.children])
    return [line for _, _, line in sorted(unread)]


def _ended(exc: Exception) -> str:
    """What a reader or a build ended on: the exception's class name and
    its message, a line break in it read as one space; the class name
    alone when the message cannot be made. It never raises."""
    try:
        message = " ".join(str(exc).splitlines())
    except Exception:
        return type(exc).__name__
    return f"{type(exc).__name__}: {message}"


def review_evidence(record: dict | None) -> str | None:
    """A review record's evidence: `by <seat>`, the seat's ends stripped,
    then ` at <requirements>` and `, design <design>`, each only when the
    record holds it as a text of `r` and ASCII digits and nothing else;
    None when the record names no seat."""
    seat = record.get("seat") if isinstance(record, dict) else None
    if not isinstance(seat, str):
        return None
    evidence = f"by {seat.strip()}"
    for key, lead in (("requirements", " at "), (DESIGN, f", {DESIGN} ")):
        revision = record.get(key)
        if isinstance(revision, str) and _NAMED.fullmatch(revision):
            evidence += lead + revision
    return evidence


def _rolled(statuses: list[str]) -> str:
    """The ratified roll-up of the statuses an item counts: the first of
    ROLL_UP any reads, else `done` when all read it, else `doing` when one
    reads `done`, else `to do`."""
    first = next((status for status in ROLL_UP if status in statuses), None)
    if first is not None:
        return first
    if statuses and all(status == DONE for status in statuses):
        return DONE
    return DOING if DONE in statuses else TO_DO


def g1_problems(
    root: Path, config: dict, contracts: list[str], ahead: list[str], exempt: set[str]
) -> list[str]:
    """One line per G1 source that cannot be used, in this order: the
    `g1.exempt` list when it is no list, else each of its entries that is
    the id of no contract and of no feature before intake, in the list's
    order; `g1.schemas`; specs/components.yaml; then, in id order, the
    record file of each contract G1 is active for. An absent source gives
    no line, and each unreadable one counts as absent for the statuses, as
    `g1-check` reads it. A reader that ends on any other exception gives
    its usual line, with the exception's class name and message as the
    reason. Anything else that raises here ends the build, and none of
    these lines stands in the one `build` then makes. Called only while
    `active_gates` lists `G1`, and never in the build that reads no G1
    reading."""
    problems: list[str] = []
    section = config.get("g1")
    if isinstance(section, dict) and "exempt" in section:
        if not isinstance(section["exempt"], list):
            problems.append("unreadable g1.exempt: .sdlc/config.yaml (it is no list)")
        else:
            known = {*contracts, *ahead}
            problems += [
                f"g1.exempt names no feature: {' '.join(str(entry).splitlines())}"
                for entry in section["exempt"]
                if str(entry) not in known
            ]
    try:
        g1.schema_entries(config, root)
    except g1.Unreadable as exc:
        problems.append(f"unreadable g1.schemas: .sdlc/config.yaml ({exc})")
    except Exception as exc:
        problems.append(f"unreadable g1.schemas: .sdlc/config.yaml ({_ended(exc)})")
    try:
        g1.components(root)
    except g1.Unreadable as exc:
        problems.append(
            f"unreadable component declaration: {g1.COMPONENTS.as_posix()} ({exc})"
        )
    except Exception as exc:
        problems.append(
            f"unreadable component declaration: "
            f"{g1.COMPONENTS.as_posix()} ({_ended(exc)})"
        )
    for cid in contracts:
        if cid in exempt:
            continue
        record = g1.G1_DIR / f"{cid}.yaml"
        try:
            g1._existing(root / record)
        except g1.Unreadable as exc:
            problems.append(f"unreadable record: {record.as_posix()} ({exc})")
        except Exception as exc:
            problems.append(f"unreadable record: {record.as_posix()} ({_ended(exc)})")
    return problems


def run_evidence(record: Record) -> str | None:
    """A green run's evidence: its command, the `HEAD` it ran at, and `dirty`
    when a tracked file differed; each part only when the record has it."""
    parts = []
    if record.command is not None:
        parts.append(f"via {record.command}")
    if record.head is not None:
        parts.append(f"at {record.head}")
    if record.dirty:
        parts.append(DIRTY)
    return " ".join(parts) or None


def state_evidence(record: Record) -> str | None:
    """A done record's evidence: the seat it names, the `HEAD` it was
    written at, and `dirty` when a tracked file differed; each part only when
    the record has it."""
    parts = []
    if record.by is not None:
        parts.append(f"by {record.by}")
    if record.head is not None:
        parts.append(f"at {record.head}")
    if record.dirty:
        parts.append(DIRTY)
    return " ".join(parts) or None


def g0_status(path: Path, schema: dict) -> G0Reading:
    """The validator's reading: the errors at both profiles, the verdict
    they give (draft-red `failed`, ready-green `done`, `TC003` at ready
    `blocked`, else `to do`), and whether the file reads as a mapping, which
    decides whether the joins' conditions can read it. Warnings never count."""

    def errors(profile: str) -> tuple[tuple[str, str], ...]:
        try:
            found = checker.validate_path(path, profile=profile, schema_doc=schema)
        except (
            ValueError
        ) as exc:  # not UTF-8, a date no calendar holds: as a YAML error
            return (("TC000", f"unreadable contract: {exc}"),)
        return tuple((v.rule, v.message) for v in found if v.severity == "error")

    draft, ready = errors("draft"), errors("ready")
    return G0Reading(
        _g0(draft, ready),
        draft,
        ready,
        _load(path, path.parent, [], "contract") is not None,
    )


def condition_reading(reading: G0Reading, rules: list[str]) -> tuple[str, list[str]]:
    """A G0 condition's status by the verdict's rule over its own rules'
    errors, and its diagnostics: none when done, else the messages of the
    profile that decided it (draft when failed, ready otherwise), in the
    validator's order, each on one line and each text once."""
    draft = tuple(pair for pair in reading.draft if pair[0] in rules)
    ready = tuple(pair for pair in reading.ready if pair[0] in rules)
    status = _g0(draft, ready)
    if status == DONE:
        return status, []
    messages = draft if status == FAILED else ready
    return status, list(
        dict.fromkeys(" ".join(message.splitlines()) for _, message in messages)
    )


def _g0(draft: tuple, ready: tuple) -> str:
    """The rule over (rule, message) errors: draft-red `failed`, ready-green
    `done`, `TC003` at ready `blocked`, else `to do`."""
    if draft:
        return FAILED
    if not ready:
        return DONE
    return BLOCKED if any(rule == "TC003" for rule, _ in ready) else TO_DO


def condition_rules() -> dict[str, list[str]]:
    """The validator codes each G0 condition owns, by the condition's id.
    G1's and G2's conditions list codes too: `g1-check`'s, `g2-check`'s and,
    under G2.5, the red run's `DA501` to `DA503`. Such a condition takes its
    findings from its reader, so its codes are not read here."""
    g0 = next((gate for gate in gate_list() if gate.get("id") == "G0"), None)
    return {
        condition["id"]: list(condition.get("rules") or [])
        for condition in _conditions(g0)
    }


def dirty_contracts(root: Path) -> set[str]:
    """The ids whose specs/<id>/contract.yaml differs from `HEAD`: modified,
    staged or not, or not in `HEAD` at all. One git call for every contract;
    none outside git."""
    result = run_git(
        root,
        "--no-optional-locks",
        "status",
        "--porcelain",
        "-z",
        "--untracked-files=all",
        "--",
        ":(glob)specs/*/contract.yaml",
    )
    if result is None or result.returncode != 0:
        return set()
    dirty: set[str] = set()
    entries = iter(result.stdout.split("\0"))
    for entry in entries:
        if len(entry) < 4:
            continue
        if entry[0] in "RC":
            next(entries, None)  # a rename's or copy's source path follows
        # The path runs from the repo's top; its last three parts are ours.
        parts = entry[3:].split("/")
        if len(parts) >= 3:
            dirty.add(parts[-2])
    return dirty


def _roll_up(item: Item, closed: bool = False) -> None:
    """A unit's, contract's or feature before intake's status from its
    children's but an inactive verdict's, a feature's halves among them,
    and a closed contract's from its units' alone, `done` when it has none;
    a verdict done alone never starts its contract. A feature before intake
    never reads `done`: it reads `doing` in its place."""
    for child in item.children:
        if child.level == "unit":
            _roll_up(child)
    children = [
        child
        for child in item.children
        if INACTIVE not in child.marks and not (closed and child.level == "verdict")
    ]
    statuses = [child.status for child in children]
    first = next((status for status in ROLL_UP if status in statuses), None)
    if first is not None:
        item.status = first
    elif (statuses or closed) and all(status == DONE for status in statuses):
        item.status = DOING if item.level == "feature" else DONE
    elif any(child.status == DONE for child in children if child.level != "verdict"):
        item.status = DOING
    else:
        item.status = TO_DO


def _gate_roll_up(gate: Item, contracts: list[Item]) -> None:
    """A gate item's status from each feature's verdict at its gate, but an
    inactive one, and each of its conditions' from the same verdicts' own
    reading of it; a closed contract's verdicts count as they read, and a
    finding never counts. One that is not done names each feature holding
    it back, in the features' order."""
    gid = gate.id.split("/", 1)[1]
    verdicts = [
        (contract.id, child)
        for contract in contracts
        for child in contract.children
        if child.level == "verdict"
        and child.id == f"{contract.id}/{gid}"
        and INACTIVE not in child.marks
    ]
    _hold(gate, gid, [(cid, verdict.status) for cid, verdict in verdicts])
    for condition in gate.children:
        if condition.level != "condition":
            continue
        key = condition.id.rsplit("/", 1)[-1]
        _hold(
            condition,
            key,
            [
                (cid, child.status)
                for cid, verdict in verdicts
                for child in verdict.children
                if child.id == f"{verdict.id}/{key}"
            ],
        )


def _hold(item: Item, key: str, readings: list[tuple[str, str]]) -> None:
    """Set a gate's or condition's status from (feature, status) readings,
    the first of ROLL_UP any reads, else `done` or `to do` when all read it,
    else `doing`, and `to do` with none; and name each feature not done."""
    statuses = [status for _, status in readings]
    first = next((status for status in ROLL_UP if status in statuses), None)
    if first is not None:
        item.status = first
    elif all(status == TO_DO for status in statuses):
        item.status = TO_DO
    elif all(status == DONE for status in statuses):
        item.status = DONE
    else:
        item.status = DOING
    item.diagnostics = [
        f"{cid} holds {key} at {status}" for cid, status in readings if status != DONE
    ]


def _walk(item: Item):
    """The item and everything under it, in print order."""
    yield item
    for child in item.children:
        yield from _walk(child)


def active_gates(root: Path, problems: list[str]) -> list[str]:
    """`active_gates` from .sdlc/config.yaml; none when there is no config."""
    path = root / ".sdlc" / "config.yaml"
    if not path.is_file():
        return []
    doc = _load(path, root, problems, "config")
    gates = doc.get("active_gates") if doc is not None else None
    return [g for g in gates if isinstance(g, str)] if isinstance(gates, list) else []


def notify_command(root: Path) -> str | None:
    """`tree.notify` from .sdlc/config.yaml, as written; None when it is not
    set to text that holds more than blanks, or the config is missing or
    unreadable (the tree itself names an unreadable config)."""
    path = root / ".sdlc" / "config.yaml"
    if not path.is_file():
        return None
    doc = _load(path, root, [], "config")
    section = doc.get("tree") if doc is not None else None
    command = section.get("notify") if isinstance(section, dict) else None
    return command if isinstance(command, str) and command.strip() else None


def pane_settings(root: Path, problems: list[str]) -> dict[str, object]:
    """`tree.pane` from .sdlc/config.yaml: each key set to a usable value.
    `parts` is a list of names from PARTS, `fold` one of FOLDS; any other
    value of a present key is left out, with one line added to `problems`
    that names it, the parts line before the fold line. Nothing is added
    for a missing or unreadable config (the tree itself names an unreadable
    one) or an absent key."""
    path = root / ".sdlc" / "config.yaml"
    if not path.is_file():
        return {}
    doc = _load(path, root, [], "config")
    section = doc.get("tree") if doc is not None else None
    pane = section.get("pane") if isinstance(section, dict) else None
    if not isinstance(pane, dict):
        return {}
    settings: dict[str, object] = {}
    if "parts" in pane:
        parts = pane["parts"]
        # The value named: the first entry outside the names, or the whole value.
        bad = (
            [parts]
            if not isinstance(parts, list)
            else [
                entry
                for entry in parts
                if not (isinstance(entry, str) and entry in PARTS)
            ]
        )
        if bad:
            problems.append(
                f"pane parts ignored: {bad[0]} - give a list from {', '.join(PARTS)}"
            )
        else:
            settings["parts"] = parts
    if "fold" in pane:
        fold = pane["fold"]
        if isinstance(fold, str) and fold in FOLDS:
            settings["fold"] = fold
        else:
            problems.append(f"pane fold ignored: {fold} - give {' or '.join(FOLDS)}")
    return settings


def read_findings(root: Path, problems: list[str]) -> list[Finding]:
    """One finding per file under .sdlc/findings/, in file-name order."""
    folder = root / ".sdlc" / "findings"
    if not folder.is_dir():
        return []
    found: list[Finding] = []
    for path in sorted(folder.glob("*.yaml"), key=lambda p: p.name):
        if path.name == FORM:
            continue
        doc = _load(path, root, problems, "finding")
        if doc is not None:
            kind = doc.get("kind")
            gate = gate_of(doc.get("gate"))
            found.append(
                Finding(
                    gate,
                    path.stem,
                    "none" if kind is None else str(kind),
                    None if gate == NO_GATE else doc["gate"].strip(),
                    text(doc.get("statement")),
                )
            )
    return found


def gate_of(value) -> str:
    """The gate a finding's `gate:` field names; a condition names its gate
    by the part before its dot."""
    text = value.strip() if isinstance(value, str) else ""
    if not text or text == NO_GATE:
        return NO_GATE
    return text.split(".", 1)[0]


def read_contracts(root: Path, problems: list[str]) -> list[tuple[str, dict | None]]:
    """(id, contract) per specs/<id>/contract.yaml in folder order; None if unreadable."""
    specs = root / "specs"
    if not specs.is_dir():
        return []
    paths = sorted(specs.glob("*/contract.yaml"), key=lambda p: p.parent.name)
    return [
        (path.parent.name, _load(path, root, problems, "contract")) for path in paths
    ]


def read_features(root: Path, contracts: set[str]) -> list[str]:
    """The id of each feature before intake, in id order: each file named
    `*.md` directly in docs/features/ whose id is not in `contracts`, but
    never one whose name ends `.design.md`, a design document."""
    folder = root / "docs" / "features"
    if not folder.is_dir():
        return []
    ids = [
        path.name[: -len(".md")]
        for path in folder.iterdir()
        if path.name.endswith(".md")
        and not path.name.endswith(DESIGN_SUFFIX)
        and path.is_file()
    ]
    return sorted(fid for fid in ids if fid and fid not in contracts)


def title(lines: list[str] | None) -> str | None:
    """A feature doc's plain name: the text after the first ` - ` of the
    first `# ` line in `lines`, by the text rule; None when there is no such
    line, no text after it, or `lines` is None, the file not readable as
    text. No other line is read."""
    if lines is None:
        return None
    line = next((line for line in lines if line.startswith("# ")), None)
    if line is None or " - " not in line:
        return None
    return text(line.split(" - ", 1)[1])


def check_ids(sketches: list) -> list[str]:
    """One id per sketch line by the trailing-parentheses rule; a line that
    names none, or repeats an id, is `sketch-<n>` by its position from 1."""
    ids: list[str] = []
    for n, sketch in enumerate(sketches, start=1):
        named = _named(sketch)
        ids.append(named if named and named not in ids else f"sketch-{n}")
    return ids


def _named(sketch) -> str | None:
    match = _TRAILING.search(sketch) if isinstance(sketch, str) else None
    if match is None:
        return None
    parts = [part.strip() for part in match.group(1).split(",")]
    return "+".join(parts) if all(_CHECK_ID.match(part) for part in parts) else None


def _gate_items(
    order: list[str], active: list[str], findings: list[Finding], gates: dict[str, dict]
) -> list[Item]:
    """Each active gate and each gate a finding names, then the no-gate item.
    A gate opens into its conditions, each holding the findings that name
    it, then the gate's other findings."""
    named = [finding.gate for finding in findings]
    items = []
    for gate in _in_order(active + named, order):
        base = f"gates/{gate}"
        conditions = _condition_items(base, gates.get(gate))
        for condition in conditions:
            condition.children = _finding_items(
                condition.id, gate, condition.id.rsplit("/", 1)[-1], findings, gates
            )
        items.append(
            Item(
                base,
                "gate",
                marks=[] if gate in active else [INACTIVE],
                children=conditions + _finding_items(base, gate, None, findings, gates),
                name=_name(gates.get(gate)),
                page=_page(gates.get(gate)),
            )
        )
    if NO_GATE in named:
        items.append(
            Item(
                f"gates/{NO_GATE}",
                "none",
                children=_finding_items(
                    f"gates/{NO_GATE}", NO_GATE, None, findings, gates
                ),
            )
        )
    return items


def _finding_items(
    base: str,
    gate: str,
    condition: str | None,
    findings: list[Finding],
    gates: dict[str, dict],
) -> list[Item]:
    """The findings under `base`: those of `gate` whose `gate:` value is
    `condition` when its gate lists it, or with `condition` None, the rest."""
    return [
        Item(
            f"{base}/{finding.slug}",
            "finding",
            status=None,
            kind=finding.kind,
            name=finding.statement,
            links=[f"gate: {finding.link}"] if finding.link else [],
            source=f".sdlc/findings/{finding.slug}.yaml",
        )
        for finding in findings
        if finding.gate == gate and _condition_of(finding, gates) == condition
    ]


def _condition_of(finding: Finding, gates: dict[str, dict]) -> str | None:
    """The condition a finding stands under: its `gate:` value when its gate
    lists that condition, else None."""
    listed = [condition.get("id") for condition in _conditions(gates.get(finding.gate))]
    return finding.link if finding.link in listed else None


def _condition_items(base: str, entry: dict | None) -> list[Item]:
    """A gate's conditions under `base`, in its page's order, each reading
    `to do` until read or rolled up, with its name as its plain name and its
    gate's page."""
    return [
        Item(
            f"{base}/{condition.get('id')}",
            "condition",
            name=text(condition.get("name")),
            page=_page(entry),
        )
        for condition in _conditions(entry)
    ]


def _conditions(entry: dict | None) -> list[dict]:
    """The conditions a gate's entry in the kit's list gives, in order."""
    conditions = entry.get("conditions") if entry is not None else None
    return (
        [c for c in conditions if isinstance(c, dict)]
        if isinstance(conditions, list)
        else []
    )


def _contract_item(
    root: Path,
    cid: str,
    instance: dict | None,
    active: list[str],
    upcoming: str | None,
    gates: dict[str, dict],
    tasks: dict[str, dict],
    exempt: bool = False,
    off: bool = False,
) -> Item:
    """A contract with its drift marks, its feature doc's and then, for a
    pair, the design document's stale mark: the verdicts `_verdict_items`
    gives it, each opening into its gate's conditions; then its units. An
    unreadable contract keeps its verdicts and its marks, and shows no unit.
    `exempt` says G1 is listed and not active for it, by the `g1.exempt` list
    or its origin, and `off` that G2 is listed and not active for it."""
    doc = f"docs/features/{cid}.md"
    design = root / f"docs/features/{cid}{DESIGN_SUFFIX}"
    source = f"specs/{cid}/contract.yaml"
    mark = drift(root / doc)
    marks = [mark] if mark else []
    if mark != NO_DOCUMENT and design.is_file():
        stale = drift(design, DESIGN)
        # The stale mark is the only one a design document adds.
        if stale not in (None, NO_DOCUMENT, NO_READY):
            marks.append(stale)
    item = Item(
        cid,
        "contract",
        marks=marks,
        children=_verdict_items(cid, active, upcoming, gates, source, exempt, off),
        doc=doc if (root / doc).is_file() else None,
        name=(text(instance.get("title")) if instance is not None else None)
        or NO_TITLE,
        summary=text(instance.get("intent")) if instance is not None else None,
        source=source,
    )
    for index, uid, unit, deps in _units(instance):
        base = f"{cid}/{uid}"
        place = ("decomposition", index)
        sketches = unit.get("acceptance_sketch")
        sketches = sketches if isinstance(sketches, list) else []
        seats = _seats(unit.get("confirmed_by"))
        unit_item = Item(
            base,
            "unit",
            children=[
                Item(
                    f"{base}/{task}",
                    "task",
                    name=_name(entry),
                    page=_page(entry),
                    seats=seats if task in APPROVALS else [],
                )
                for task, entry in tasks.items()
            ],
            links=[f"depends_on: {cid}/{dep}" for dep in dict.fromkeys(deps)],
            name=text(unit.get("done_means")),
            source=source,
            place=place,
        )
        unit_item.children += [
            Item(
                f"{base}/{check}",
                "check",
                name=text(sketch),
                source=source,
                place=place + ("acceptance_sketch", n),
            )
            for n, (check, sketch) in enumerate(
                zip(check_ids(sketches), sketches, strict=True)
            )
        ]
        item.children.append(unit_item)
    return item


def _feature_item(
    root: Path,
    fid: str,
    active: list[str],
    upcoming: str | None,
    gates: dict[str, dict],
    exempt: bool = False,
    off: bool = False,
) -> Item:
    """A feature before intake: its plain name from its doc's title line,
    `(no title)` when that gives none, its revision mark, and its verdicts
    as a contract's, each reading `to do` from no file, its `G1` and `G2`
    verdicts too, whatever its record files hold; then its two halves,
    each `done` by the signature that counts for it, else `to do`. No unit.
    A pair adds the design document's mark after the doc's, `design rN` or
    `design: no revision table`, and reads its solution half from the
    design document's table alone, which that half then names. Each
    document is read once; the doc's revision, signatures and title use its
    lines, the design document's revision and signatures its own."""
    doc = f"docs/features/{fid}.md"
    design = f"docs/features/{fid}{DESIGN_SUFFIX}"
    lines = _lines(root / doc)
    revision, signatures = revisions(lines)
    marks = [
        f"no contract: document r{revision}" if revision is not None else NO_REVISION
    ]
    sources = {key: (doc, signatures) for key, _ in HALVES}
    if (root / design).is_file():
        design_revision, design_signatures = revisions(_lines(root / design))
        marks.append(
            f"{DESIGN} r{design_revision}"
            if design_revision is not None
            else f"{DESIGN}: {NO_REVISION}"
        )
        sources["solution"] = (design, design_signatures)
    halves = []
    for key, name in HALVES:
        source, signed = sources[key]
        signature = signed.get(key)
        halves.append(
            Item(
                f"{fid}/{key}",
                "half",
                status=DONE if signature else TO_DO,
                evidence=(
                    f"by {signature.signer} at r{signature.signs}"
                    if signature
                    else None
                ),
                name=name,
                source=source,
                line=signature.line if signature else None,
            )
        )
    return Item(
        fid,
        "feature",
        marks=marks,
        children=_verdict_items(fid, active, upcoming, gates, None, exempt, off)
        + halves,
        doc=doc,
        name=title(lines) or NO_TITLE,
    )


def _verdict_items(
    base: str,
    active: list[str],
    upcoming: str | None,
    gates: dict[str, dict],
    source: str | None,
    exempt: bool = False,
    off: bool = False,
) -> list[Item]:
    """A feature's verdict at each gate active for it, then the upcoming
    gate's marked `inactive`, each opening into its gate's conditions. With
    `exempt`, `G1` is no active gate for the feature: the upcoming gate
    follows from the others, and where that is not `G1`, its `G1` verdict
    still stands, marked `inactive`, at `G1`'s place in the kit's order. With
    `off`, `G2` is no active gate for the feature: its `G2` verdict stands,
    marked `inactive`, where `G2` is the upcoming gate or, at `G2`'s place,
    where a later gate is active."""
    order = list(gates)
    out = [gate for gate, taken in ((g1.GATE, exempt), (g2.GATE, off)) if taken]
    if out:
        active = [gate for gate in active if gate not in out]
        upcoming = next_gate(active, order)
    verdicts = [(gate, []) for gate in active]
    if upcoming is not None:
        verdicts.append((upcoming, [INACTIVE]))
    standing = [g1.GATE] if exempt else []
    if (
        off
        and g2.GATE in order
        and any(
            gate in order and order.index(gate) > order.index(g2.GATE)
            for gate in active
        )
    ):
        standing.append(g2.GATE)
    for stands in standing:
        if upcoming != stands:
            place = order.index(stands) if stands in order else len(order)
            at = next(
                (
                    n
                    for n, (gate, _) in enumerate(verdicts)
                    if gate in order and order.index(gate) > place
                ),
                len(verdicts),
            )
            verdicts.insert(at, (stands, [INACTIVE]))
    return [
        Item(
            f"{base}/{gate}",
            "verdict",
            marks=marks,
            children=_condition_items(f"{base}/{gate}", gates.get(gate)),
            name=_name(gates.get(gate)),
            source=source,
            page=_page(gates.get(gate)),
        )
        for gate, marks in verdicts
    ]


def _seats(value) -> list[str]:
    """A unit's `confirmed_by` seats in order, each once, by the text rule;
    none when it is not a list, and no entry that gives no text."""
    if not isinstance(value, list):
        return []
    return list(dict.fromkeys(seat for seat in map(text, value) if seat))


def _name(entry: dict | None) -> str | None:
    """A gate's or task's name from its entry in the kit's list, by the text rule."""
    return text(entry.get("name")) if entry is not None else None


def _page(entry: dict | None) -> str | None:
    """A gate's or task's kit page from its entry in the kit's list, as written."""
    page = entry.get("page") if entry is not None else None
    return page if isinstance(page, str) else None


def _units(instance: dict | None) -> list[tuple[int, str, dict, list[str]]]:
    """(index, id, unit, depends_on) per unit with a usable id; of a
    duplicate id (TC013), the first only, as the unit graph draws it
    (ADR 0024)."""
    if instance is None:
        return []
    decomposition = instance.get("decomposition")
    seen: set[str] = set()
    out: list[tuple[int, str, dict, list[str]]] = []
    for index, uid, deps in unit_rows(instance):
        if uid not in seen:
            seen.add(uid)
            out.append((index, uid, decomposition[index], deps))
    return out


def reference(root: Path, item: Item) -> str | None:
    """`<path>:<line>` for the item's source file, or None when it has none:
    a half's signature row, else the line its entry starts at, else 1. It
    parses the file afresh, so only the query calls it, and only for the
    items it prints."""
    if item.source is None:
        return None
    if item.line is not None:
        return f"{item.source}:{item.line}"
    node = _node(root / item.source, item.place) if item.place else None
    return f"{item.source}:{node.start_mark.line + 1 if node is not None else 1}"


def _node(path: Path, place: tuple):
    """The YAML node the keys in `place` lead to, or None where the file no
    longer holds it; a repeated key gives its last value, as the loader does."""
    try:
        node = yaml.compose(path.read_text(encoding="utf-8"), Loader=yaml.SafeLoader)
    except (yaml.YAMLError, OSError, ValueError):
        return None
    for key in place:
        if isinstance(key, int):
            if not isinstance(node, yaml.SequenceNode) or key >= len(node.value):
                return None
            node = node.value[key]
        elif isinstance(node, yaml.MappingNode):
            node = next(
                (
                    value
                    for name, value in reversed(node.value)
                    if isinstance(name, yaml.ScalarNode) and name.value == key
                ),
                None,
            )
            if node is None:
                return None
        else:
            return None
    return node


def _in_order(ids: list[str], order: list[str]) -> list[str]:
    """`ids` once each: the kit's gates in registry order, then any other id."""
    wanted = [gate for gate in dict.fromkeys(ids) if gate != NO_GATE]
    return [gate for gate in order if gate in wanted] + [
        gate for gate in wanted if gate not in order
    ]


def _load(path: Path, root: Path, problems: list[str], what: str) -> dict | None:
    """The YAML mapping at `path`, or None with one line added to `problems`."""
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        reason = (
            f"YAML error at line {mark.line + 1}" if mark is not None else "YAML error"
        )
    except (OSError, UnicodeDecodeError) as exc:
        reason = getattr(exc, "strerror", None) or "cannot be read"
    except ValueError:  # a date no calendar holds, or a number past the digit limit
        reason = "YAML error"
    else:
        if isinstance(doc, dict):
            return doc
        reason = "not a mapping"
    problems.append(f"unreadable {what}: {_rel(path, root)} ({reason})")
    return None


def _rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()
