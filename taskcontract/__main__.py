"""python -m taskcontract - CLI for the G0.1 definition-of-ready check."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .checker import PROFILES, load_schema, validate_path
from .g1 import main_g1_check, main_g1_record
from .g2 import main_g2_check, main_g2_record
from .g3 import main_g3_check
from .graph import main_graph
from .interface import main_interface
from .lang import main_lang_check, main_lang_draft, main_lang_extract
from .progress import RUNS, main_progress
from .scaffold import ORIGINS, scaffold
from .scope_check import main_scope_check
from .suppression_audit import main_audit
from .tree_view import main_tree
from .vocabulary import (
    VOCAB_DIR,
    list_terms,
    load_glossary_schema,
    registry_size,
    scaffold_term,
    validate_vocab_root,
)
from .workflow import main_node


def _escape_stdout() -> None:
    """Standard output writes a character its encoding cannot hold as its
    backslash escape, the way Python writes standard error."""
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        try:
            reconfigure(errors="backslashreplace")
        except (ValueError, OSError):
            pass  # a stream that cannot change: the write is its own


def _review_arguments(review: argparse.ArgumentParser) -> None:
    """The arguments of a gate's `review`. No option is required, and each
    appends, so the writer sees a repeat: it refuses a second `--by`, `--seat`
    or `--checked`, while `--unchecked` is given once for each unchecked item."""
    review.add_argument("id", help="the feature's id: its contract's id")
    review.add_argument(
        "--by",
        action="append",
        default=[],
        metavar="NAME",
        help="the signer's name; given once",
    )
    review.add_argument(
        "--seat",
        action="append",
        default=[],
        metavar="SEAT",
        help="the signer's seat, a value of the ratified intake-seat term; given once",
    )
    review.add_argument(
        "--checked",
        action="append",
        default=[],
        metavar="N,N,...",
        help="the numbers of the checked items, one list",
    )
    review.add_argument(
        "--unchecked",
        action="append",
        default=[],
        metavar="N=SECTION",
        help="one unchecked item and the section it concerns (repeatable)",
    )


def main(argv=None) -> int:
    _escape_stdout()
    parser = argparse.ArgumentParser(
        prog="taskcontract",
        description="Validate task contracts (G0.1 definition-of-ready, ADR 0006).",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    val = sub.add_parser("validate", help="validate task-contract files")
    val.add_argument("files", nargs="+", help="contract files (YAML or JSON)")
    val.add_argument(
        "--profile",
        choices=PROFILES,
        default="ready",
        help="ready = the G0.1 gate (default); draft admits blocked dependencies",
    )
    val.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit violations as a JSON array (the agent loop substrate)",
    )
    val.add_argument(
        "--schema", type=Path, default=None, help="override the packaged schema file"
    )
    new = sub.add_parser(
        "new", help="scaffold a red contract skeleton at specs/<id>/contract.yaml (F11)"
    )
    new.add_argument("id", help="task id (schema pattern: lowercase, digits, hyphens)")
    new.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ (default: cwd)",
    )
    new.add_argument(
        "--origin",
        choices=ORIGINS,
        default="human-request",
        help="where the request comes from; g8-escape and g9-maintenance "
        "are gated by no G1 (default: human-request)",
    )
    vocab = sub.add_parser(
        "vocab-check",
        help="validate the specs/vocabulary/ glossary at the door (ADR 0017)",
    )
    vocab.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ (default: cwd)",
    )
    vocab.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit violations as a JSON array (the agent loop substrate)",
    )
    vocab.add_argument(
        "--schema",
        type=Path,
        default=None,
        help="override the packaged glossary schema file",
    )
    vlist = sub.add_parser(
        "vocab-list", help="computed glossary listing - no stored index (ADR 0017 V5)"
    )
    vlist.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ (default: cwd)",
    )
    vadd = sub.add_parser(
        "vocab-add",
        help="scaffold a draft term skeleton at specs/vocabulary/<slug>.yaml",
    )
    vadd.add_argument(
        "slug", help="term slug (schema pattern: lowercase, digits, hyphens)"
    )
    vadd.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ (default: cwd)",
    )
    lang = sub.add_parser(
        "lang-check",
        help="controlled-language door: tier-1 rules over registry-bound "
        "prose fields (form checked; meaning not checked)",
    )
    lang.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ (default: cwd)",
    )
    lang.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit findings in the note+findings envelope",
    )
    lang.add_argument(
        "--schema",
        type=Path,
        default=None,
        help="override the packaged dictionary schema file",
    )
    lang.add_argument(
        "--draft",
        type=Path,
        default=None,
        metavar="STATE",
        help="check the drafts in an interview's state file instead of "
        "specs/: its new terms, statement, non-goals, checks and "
        "each unit's done_means; writes nothing",
    )
    lext = sub.add_parser(
        "lang-extract",
        help="report-only calibration harvest: candidate words, banned hits, "
        "per-contract census; writes nothing",
    )
    lext.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ (default: cwd)",
    )
    graph = sub.add_parser(
        "graph",
        help="render one contract's unit dependency graph as Mermaid (ADR 0024)",
    )
    graph.add_argument("file", help="contract file (YAML or JSON)")
    interface = sub.add_parser(
        "interface",
        help="print a Python file's public signatures with no bodies: what a "
        "seat may read of code it is walled from",
    )
    interface.add_argument("file", help="the .py file, from the cwd or absolute")
    tree = sub.add_parser(
        "tree",
        help="print the work as one tree, derived from the repo's files at each run (ADR 0031)",
    )
    tree.add_argument(
        "node", nargs="?", metavar="NODE", help="one item's id, as the tree prints it"
    )
    tree.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ and .sdlc/ (default: cwd)",
    )
    tree.add_argument(
        "--follow",
        action="store_true",
        help="keep a pane on the current task, redrawn when a source changes, "
        "running the config's tree.notify once each time the current "
        "task arrives at an approval, never again on a redraw at the "
        "same task; Ctrl-C exits",
    )
    node = sub.add_parser(
        "node",
        help="start one node's claude session with the agent model and effort "
        "its row in .sdlc/workflow.md names",
    )
    node.add_argument(
        "node_id",
        metavar="id",
        help="the node's id, as the workflow file's diagram names it",
    )
    node.add_argument(
        "--print", action="store_true", help="print the line and start nothing"
    )
    node.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds .sdlc/ (default: cwd)",
    )
    progress = sub.add_parser(
        "progress", help="record the work's progress under .sdlc/progress/ (ADR 0031)"
    )
    actions = progress.add_subparsers(dest="action", required=True)
    run = actions.add_parser(
        "run",
        help="run a check's command and record red or green beside what it expected",
    )
    run.add_argument("check", help="the check's id, as the tree prints it")
    run.add_argument(
        "--expect",
        choices=RUNS,
        default="green",
        help="the result the run should give (default: green)",
    )
    run.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ and .sdlc/ (default: cwd)",
    )
    run.add_argument(
        "argv",
        nargs="+",
        metavar="COMMAND",
        help="the command and its arguments, after --",
    )
    start = actions.add_parser("start", help="record a task step doing")
    start.add_argument("item", help="the task's id, as the tree prints it")
    done = actions.add_parser(
        "done", help="record a task step done, or close a unit or a contract"
    )
    done.add_argument(
        "item", help="the task's, unit's or contract's id, as the tree prints it"
    )
    done.add_argument(
        "--by",
        default=None,
        metavar="SEAT",
        help="the seat that approved; approve-tests and approve-commit need it",
    )
    block = actions.add_parser(
        "block", help="record a task step blocked, with its reason"
    )
    block.add_argument("item", help="the task's id, as the tree prints it")
    block.add_argument(
        "--reason", default=None, metavar="TEXT", help="why the step is blocked; needed"
    )
    for action in (start, done, block):
        action.add_argument(
            "--root",
            type=Path,
            default=Path("."),
            help="repo root that holds specs/ and .sdlc/ (default: cwd)",
        )
    audit = sub.add_parser(
        "suppression-audit",
        help="G4.10 four-vector diff check: no new weakening of gating constraints",
    )
    audit.add_argument(
        "--base",
        default=None,
        help="diff base sha (default: resolved from the Actions event)",
    )
    audit.add_argument("--head", default="HEAD", help="diff head (default: HEAD)")
    audit.add_argument("--repo", default=".", help="repository to diff (default: cwd)")
    audit.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit findings as a JSON array (the agent loop substrate)",
    )
    scope = sub.add_parser(
        "scope-check",
        help="G4.12: every commit in the range stays within the scope of the "
        "contract its Contract: trailer names",
    )
    scope.add_argument(
        "--base",
        default=None,
        help="range base sha (default: resolved from the Actions event)",
    )
    scope.add_argument("--head", default="HEAD", help="range head (default: HEAD)")
    scope.add_argument(
        "--root",
        default=".",
        help="repo root that holds specs/ and .sdlc/ (default: cwd)",
    )
    scope.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit findings in the note+findings envelope",
    )
    g1_record = sub.add_parser(
        "g1-record",
        help="append one G1 record to .sdlc/g1/<id>.yaml, a committed file (ADR 0038)",
    )
    kinds = g1_record.add_subparsers(dest="kind", required=True)
    lint = kinds.add_parser(
        "lint",
        help="G1.1: run the pinned linter on each boundary schema in the "
        "feature's scope and record what it reports",
    )
    lint.add_argument("id", help="the feature's id: its contract's id")
    model = kinds.add_parser(
        "model",
        help="G1.2: run the declared checker on the model of each hard core "
        "in the feature's scope and record whether it passes",
    )
    model.add_argument("id", help="the feature's id: its contract's id")
    review = kinds.add_parser(
        "review",
        help="G1.3: record a named person's answer to each of the 11 review "
        "items, on the revisions the contract was derived from",
    )
    _review_arguments(review)
    g1_check = sub.add_parser(
        "g1-check",
        help="G1's verdict for one feature, read from its records and "
        "declarations; runs no tool and writes nothing (ADR 0038)",
    )
    g1_check.add_argument("id", help="the feature's id: its contract's id")
    g1_check.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ and .sdlc/ (default: cwd)",
    )
    g1_check.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit findings in the note+findings envelope",
    )
    g2_record = sub.add_parser(
        "g2-record", help="append one G2 record to .sdlc/g2/<id>.yaml, a committed file"
    )
    g2_kinds = g2_record.add_subparsers(dest="kind", required=True)
    _review_arguments(
        g2_kinds.add_parser(
            "review",
            help="G2.3: record a named person's answer to each of the 7 review "
            "items, on the revisions the contract was derived from",
        )
    )
    g2_check = sub.add_parser(
        "g2-check",
        help="G2's verdict for one feature, read from its records, contract "
        "and documents; runs no test and writes nothing",
    )
    g2_check.add_argument("id", help="the feature's id: its contract's id")
    g2_check.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repo root that holds specs/ and .sdlc/ (default: cwd)",
    )
    g2_check.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit findings in the note+findings envelope",
    )
    g3_check = sub.add_parser(
        "g3-check",
        help="G3's verdict on the whole tree: runs the conditions' verify "
        "commands in the working directory, and writes a file only with --record",
    )
    g3_check.add_argument(
        "--unit",
        default=None,
        metavar="CONTRACT/UNIT",
        help="also read the unit's change, with git; G3 must be active for the feature",
    )
    g3_check.add_argument(
        "--record",
        action="store_true",
        help="append the run, clean or failed, to .sdlc/g3/CONTRACT.yaml; needs --unit",
    )
    args = parser.parse_args(argv)

    if args.command == "graph":
        return main_graph(args)

    if args.command == "interface":
        return main_interface(args)

    if args.command == "tree":
        return main_tree(args)

    if args.command == "node":
        return main_node(args)

    if args.command == "progress":
        return main_progress(args)

    if args.command == "suppression-audit":
        return main_audit(args)

    if args.command == "scope-check":
        return main_scope_check(args)

    if args.command == "g1-record":
        return main_g1_record(args)

    if args.command == "g1-check":
        return main_g1_check(args)

    if args.command == "g2-record":
        return main_g2_record(args)

    if args.command == "g2-check":
        return main_g2_check(args)

    if args.command == "g3-check":
        return main_g3_check(args)

    if args.command == "lang-check":
        if args.draft is not None:
            return main_lang_draft(args)
        return main_lang_check(args)

    if args.command == "lang-extract":
        return main_lang_extract(args)

    if args.command == "new":
        try:
            path = scaffold(args.id, root=args.root, origin=args.origin)
        except (ValueError, FileExistsError, OSError) as exc:
            print(f"taskcontract new: {exc}", file=sys.stderr)
            return 1
        print(f"created {path}")
        print("fill every TODO, then loop to green:")
        print(f"  python -m taskcontract validate {path} --profile ready")
        return 0

    if args.command == "vocab-add":
        try:
            path = scaffold_term(args.slug, root=args.root)
        except (ValueError, FileExistsError, OSError) as exc:
            print(f"taskcontract vocab-add: {exc}", file=sys.stderr)
            return 1
        print(f"created {path}")
        print("author the term, then loop to green:")
        print("  python -m taskcontract vocab-check")
        return 0

    if args.command == "vocab-list":
        rows, unreadable = list_terms(args.root)
        for term, kind, status, name in rows:
            print(f"{term:24} {kind:10} {status:10} {name}")
        for path in unreadable:
            print(f"unreadable: {path} (run vocab-check)")
        by_status = [
            sum(1 for r in rows if r[2] == s)
            for s in ("ratified", "draft", "deprecated")
        ]
        print(
            f"terms: {len(rows)} (ratified {by_status[0]}, "
            f"draft {by_status[1]}, deprecated {by_status[2]})"
        )
        return 0

    if args.command == "vocab-check":
        schema_doc = load_glossary_schema(args.schema)
        violations, count = validate_vocab_root(args.root, schema_doc=schema_doc)
        errors = [v for v in violations if v.severity == "error"]
        if args.as_json:
            print(json.dumps([vars(v) for v in violations], indent=2))
        else:
            for violation in violations:
                print(violation.line)
            if not errors:
                state = f"{count} terms" if count else "no vocabulary here"
                entries = registry_size(args.root)
                if entries is not None:
                    state += f", registry {entries} constraints"
                print(f"vocab-green: {Path(args.root) / VOCAB_DIR} ({state})")
        return 1 if errors else 0

    schema_doc = load_schema(args.schema)
    violations = []
    for file in args.files:
        violations.extend(
            validate_path(file, profile=args.profile, schema_doc=schema_doc)
        )

    errors = [v for v in violations if v.severity == "error"]
    if args.as_json:
        print(json.dumps([vars(v) for v in violations], indent=2))
    else:
        for violation in violations:
            print(violation.line)
        if not errors:
            for file in args.files:
                print(f"{args.profile}-green: {file}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
