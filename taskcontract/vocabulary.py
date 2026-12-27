"""Validate the specs/vocabulary/ glossary at the door (ADR 0017 V1).

Same thin-wrapper discipline as checker.py: the glossary-term schema is
the single source of truth for per-file shape; this module reshapes raw
jsonschema errors into stable VTnnn diagnostics and adds the two checks
a per-file schema cannot express - the filename/term stable-ID rule and
relation-ref resolution across the directory (closed world at the door,
per the ADR's import ruling).
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from .checker import Violation, _leaf_errors

GLOSSARY_SCHEMA_PATH = (
    Path(__file__).resolve().parent / "schemas" / "glossary-term.schema.json"
)
REGISTRY_SCHEMA_PATH = (
    Path(__file__).resolve().parent / "schemas" / "constraint-registry.schema.json"
)
VOCAB_DIR = Path("specs") / "vocabulary"
RESERVED_STEMS = {
    "constraints",
    "dictionary",
}  # registry (V6) + controlled-language dictionary (F1) - own schemas, never terms


def load_glossary_schema(schema_path: Path | None = None) -> dict:
    return json.loads((schema_path or GLOSSARY_SCHEMA_PATH).read_text(encoding="utf-8"))


def load_registry_schema(schema_path: Path | None = None) -> dict:
    return json.loads((schema_path or REGISTRY_SCHEMA_PATH).read_text(encoding="utf-8"))


DATE_FIELDS = ("since", "sunset")


def _normalized(instance):
    """YAML parses bare dates as datetime.date; the schema wants ISO strings.

    Only clean dates normalize - a full timestamp stays foreign and fails
    the date pattern, which is the intended rejection.
    """
    if isinstance(instance, dict):
        for field in DATE_FIELDS:
            value = instance.get(field)
            if isinstance(value, datetime.date) and not isinstance(
                value, datetime.datetime
            ):
                instance[field] = value.isoformat()
    return instance


def _forbidden_fields(err) -> list[str]:
    """Field names a failed `not: {required: [...]}` branch forbids."""
    negated = err.validator_value if isinstance(err.validator_value, dict) else {}
    required = negated.get("required", [])
    return required if isinstance(required, list) else []


def _classify(err) -> tuple[str, str]:
    path = list(err.absolute_path)
    kw = err.validator

    if kw == "required":
        name = err.message.split("'")[1] if "'" in err.message else "?"
        if name == "values":
            return "VT004", "kind 'value-set' requires values (the closed set)"
        if name == "sunset":
            return "VT007", "status 'deprecated' requires sunset (0013 pattern)"
        return "VT001", f"missing required field '{name}'"
    if kw == "not":
        forbidden = _forbidden_fields(err)
        if "values" in forbidden:
            return "VT004", "values allowed only on kind 'value-set'"
        if "sunset" in forbidden:
            return "VT007", "sunset allowed only on status 'deprecated'"
        return "VT002", err.message
    if kw == "additionalProperties":
        return "VT005", err.message
    if path[:1] == ["term"] and kw == "pattern":
        return (
            "VT006",
            f"term must match ^[a-z][a-z0-9-]{{2,63}}$ (got {err.instance!r})",
        )
    if path[:1] == ["definition"] and kw in ("minLength", "maxLength"):
        return "VT002", f"definition must be 20-1200 chars (got {len(err.instance)})"
    if path[:1] == ["relations"]:
        return "VT008", f"malformed relations: {err.message}"
    return "VT002", err.message


def validate_term_path(
    file, schema_doc: dict | None = None, known_terms: set[str] | None = None
) -> list[Violation]:
    """Validate one term file; known_terms=None skips ref resolution (single-file mode)."""
    name = str(file)
    path_obj = Path(file)
    try:
        instance = _normalized(yaml.safe_load(path_obj.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError) as exc:
        return [Violation(name, "$", "VT000", f"unreadable term file: {exc}")]

    doc = schema_doc or load_glossary_schema()
    seen: set[tuple[str, str, str]] = set()
    violations: list[Violation] = []
    for err in _leaf_errors(Draft202012Validator(doc).iter_errors(instance)):
        rule, message = _classify(err)
        key = (err.json_path, rule, message)
        if key not in seen:
            seen.add(key)
            violations.append(Violation(name, err.json_path, rule, message))

    if isinstance(instance, dict):
        term = instance.get("term")
        if isinstance(term, str) and term != path_obj.stem:
            violations.append(
                Violation(
                    name,
                    "$.term",
                    "VT003",
                    f"term '{term}' must equal the filename '{path_obj.stem}' (stable-ID rule)",
                )
            )
        if known_terms is not None:
            relations = instance.get("relations")
            if isinstance(relations, dict):
                for rel, refs in relations.items():
                    if not isinstance(refs, list):
                        continue
                    for ref in refs:
                        if isinstance(ref, str) and ref not in known_terms:
                            violations.append(
                                Violation(
                                    name,
                                    f"$.relations.{rel}",
                                    "VT009",
                                    f"relation ref '{ref}' names no term file",
                                )
                            )

    violations.sort(key=lambda v: (v.path, v.rule))
    return violations


TERM_SKELETON = """\
# Glossary term - vocabulary layer (ADR 0017 V1). Fill every TODO, then loop:
#   python -m taskcontract vocab-check
# Ratification is the human act: flip status draft -> ratified in review
# (class-S edit; the PR merge is the interim approval record).

term: {slug}

# Display name.
name: TODO

# The meaning, stated so drift is checkable (20-1200 chars).
definition: TODO

# entity | relation | attribute | value-set
kind: entity

# Optional relations - refs must name files in this directory:
# relations:
#   is_a: []
#   part_of: []
#   disjoint_with: []

# value-set kind only - the closed set:
# values: []

status: draft
since: {today}

# Extraction provenance (brownfield births) - paths or URLs:
# sources: []
"""


def scaffold_term(
    slug: str,
    root: Path | str = ".",
    schema_doc: dict | None = None,
    today: datetime.date | None = None,
) -> Path:
    """Write specs/vocabulary/<slug>.yaml under root; refuse bad slugs and clobbers.

    Born draft with a VT002 tripwire definition - a fresh term can never
    pass the door vacuously, mirroring the contract skeleton's TC007.
    The slug pattern comes from the schema - single source of truth.
    """
    doc = schema_doc or load_glossary_schema()
    pattern = doc["properties"]["term"]["pattern"]
    if not re.fullmatch(pattern, slug):
        raise ValueError(f"term {slug!r} must match {pattern}")
    if slug in RESERVED_STEMS:
        raise ValueError(f"term {slug!r} is reserved for the constraint registry")
    path = Path(root) / VOCAB_DIR / f"{slug}.yaml"
    if path.exists():
        raise FileExistsError(
            f"{path} already exists (terms are edited, never re-scaffolded)"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = (today or datetime.date.today()).isoformat()
    path.write_text(TERM_SKELETON.format(slug=slug, today=stamp), encoding="utf-8")
    return path


def list_terms(root=Path(".")):
    """(rows, unreadable) for the computed listing - no stored index, ever.

    rows: (term, kind, status, name) sorted by term. unreadable: paths the
    loader skipped - the listing names them, the door explains them.
    """
    vocab = Path(root) / VOCAB_DIR
    if not vocab.is_dir():
        return [], []
    terms = load_terms(root)
    rows = [
        (
            slug,
            str(terms[slug].get("kind", "?")),
            str(terms[slug].get("status", "?")),
            str(terms[slug].get("name", "?")),
        )
        for slug in sorted(terms)
    ]
    unreadable = [
        p
        for p in sorted(vocab.glob("*.yaml"))
        if p.stem not in RESERVED_STEMS and p.stem not in terms
    ]
    return rows, unreadable


def load_terms(root=Path(".")) -> dict[str, dict]:
    """Term slug -> parsed doc for every parseable term under <root>/specs/vocabulary/.

    Unreadable or non-mapping files are simply absent here - the door
    (vocab-check) is where they get reported; the join then sees their
    refs as unresolved, which is the right compound failure.
    """
    vocab = Path(root) / VOCAB_DIR
    terms: dict[str, dict] = {}
    if not vocab.is_dir():
        return terms
    for file in sorted(vocab.glob("*.yaml")):
        if file.stem in RESERVED_STEMS:
            continue
        try:
            doc = _normalized(yaml.safe_load(file.read_text(encoding="utf-8")))
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(doc, dict):
            terms[file.stem] = doc
    return terms


def coverage_join(
    contract_file, instance, root, today: datetime.date | None = None
) -> list[Violation]:
    """G0 coverage join (ADR 0017 V3): every entities ref resolves ratified-only.

    Missing and draft terms are unresolved dependencies - the remedy is a
    small vocabulary task, never failing the work itself. Deprecated terms
    warn inside their sunset window and error past it (V7c).
    """
    refs = instance.get("entities") if isinstance(instance, dict) else None
    if not isinstance(refs, list):
        return []
    name = str(contract_file)
    today = today or datetime.date.today()
    terms = load_terms(root)
    out: list[Violation] = []
    for i, ref in enumerate(refs):
        if not isinstance(ref, str):
            continue  # shape is the schema's finding, not the join's
        path = f"$.entities[{i}]"
        term = terms.get(ref)
        if term is None:
            out.append(
                Violation(
                    name,
                    path,
                    "TC010",
                    f"entity '{ref}' names no vocabulary term - fork a vocabulary "
                    f"task (specs/vocabulary/{ref}.yaml)",
                )
            )
            continue
        status = term.get("status")
        if status == "ratified":
            continue
        if status == "deprecated":
            sunset_raw = term.get("sunset")
            try:
                sunset = datetime.date.fromisoformat(str(sunset_raw))
            except (TypeError, ValueError):
                sunset = None
            if sunset is None or sunset < today:
                tail = f"sunset {sunset_raw} passed" if sunset else "sunset unknown"
                out.append(
                    Violation(
                        name, path, "TC012", f"entity '{ref}' is deprecated ({tail})"
                    )
                )
            else:
                out.append(
                    Violation(
                        name,
                        path,
                        "W001",
                        f"entity '{ref}' is deprecated, sunset {sunset_raw} "
                        f"(inside the notice window)",
                        severity="warning",
                    )
                )
            continue
        out.append(
            Violation(
                name,
                path,
                "TC011",
                f"entity '{ref}' is not ratified (status: {status}) - draft does "
                f"not resolve; ratify the term or fork the vocabulary task",
            )
        )
    return out


SEAT_TERM = "intake-seat"
TC_UNCONFIRMED = "TC016"
TC_NO_ROSTER = "TC018"

# G0.3's declaration (ADR 0030): the roster the confirmation join reads is
# required at ready, so its absence cannot leave the join inactive. Two
# wordings, because a term that does not exist and a term that is not
# ratified need different remedies. One per contract, at `$`.
TC018_ABSENT = (
    f"no seat roster - the term '{SEAT_TERM}' does not exist; author "
    f"specs/vocabulary/{SEAT_TERM}.yaml (a value-set of the seats this repo "
    f"recognizes) and ratify it before any contract reaches ready"
)
TC018_UNRATIFIED = (
    "seat roster not ratified - '{term}' is {status}; ratify "
    "specs/vocabulary/{term}.yaml before any contract reaches ready"
)


def confirmation_join(contract_file, instance, root) -> list[Violation]:
    """G0.3 unit confirmation (ADR 0025): every unit names who answered.

    The roster is a *ratified* `intake-seat` term in the sibling
    vocabulary (a value-set: the seats this repo recognizes). Since ADR
    0030 it is required rather than arming: a repo with no term, or a
    term still at draft, reports TC018 once per contract with the file
    to write, because a join that reads nothing cannot report green
    honestly. With the roster ratified, a unit with no `confirmed_by`
    fails, and so does any seat the term does not list, exactly as
    before. Ready profile only; the caller decides that, like the
    coverage join.
    """
    if not isinstance(instance, dict):
        return []
    name = str(contract_file)
    term = load_terms(root).get(SEAT_TERM)
    if term is None:
        return [Violation(name, "$", TC_NO_ROSTER, TC018_ABSENT)]
    status = term.get("status")
    if status != "ratified":
        return [
            Violation(
                name,
                "$",
                TC_NO_ROSTER,
                TC018_UNRATIFIED.format(term=SEAT_TERM, status=status),
            )
        ]
    raw_values = term.get("values")
    seats = (
        {v for v in raw_values if isinstance(v, str)}
        if isinstance(raw_values, list)
        else set()
    )
    roster = ", ".join(sorted(seats)) or "<none>"

    out: list[Violation] = []
    decomposition = instance.get("decomposition")
    if not isinstance(decomposition, list):
        return out
    for i, unit in enumerate(decomposition):
        if not isinstance(unit, dict):
            continue
        uid = unit.get("id") if isinstance(unit.get("id"), str) else f"#{i}"
        confirmed = unit.get("confirmed_by")
        if not isinstance(confirmed, list):
            out.append(
                Violation(
                    name,
                    f"$.decomposition[{i}]",
                    TC_UNCONFIRMED,
                    f"unit '{uid}' has no confirmed_by - the seat term "
                    f"'{SEAT_TERM}' is ratified here (seats: {roster}); take the "
                    f"intake answer for this unit",
                )
            )
            continue
        for j, seat in enumerate(confirmed):
            if isinstance(seat, str) and seat not in seats:
                out.append(
                    Violation(
                        name,
                        f"$.decomposition[{i}].confirmed_by[{j}]",
                        TC_UNCONFIRMED,
                        f"seat '{seat}' is not a value of '{SEAT_TERM}' "
                        f"(seats: {roster})",
                    )
                )
    return out


def validate_constraints(
    root=Path("."), schema_doc: dict | None = None, known_terms: set[str] | None = None
) -> list[Violation]:
    """Validate <root>/specs/vocabulary/constraints.yaml (ADR 0017 V6).

    VC000 unreadable - VC001 schema violation - VC002 subject names no
    term file - VC003 duplicate constraint id. Absent file = vacuously
    green (the registry, like the layer, activates on presence).
    """
    path = Path(root) / VOCAB_DIR / "constraints.yaml"
    if not path.is_file():
        return []
    name = str(path)
    try:
        instance = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return [Violation(name, "$", "VC000", f"unreadable registry: {exc}")]

    doc = schema_doc or load_registry_schema()
    seen: set[tuple[str, str, str]] = set()
    violations: list[Violation] = []
    for err in _leaf_errors(Draft202012Validator(doc).iter_errors(instance)):
        key = (err.json_path, "VC001", err.message)
        if key not in seen:
            seen.add(key)
            violations.append(Violation(name, err.json_path, "VC001", err.message))

    entries = instance.get("constraints") if isinstance(instance, dict) else None
    if isinstance(entries, list):
        if known_terms is None:
            known_terms = set(load_terms(root))
        ids: set[str] = set()
        for i, entry in enumerate(entries):
            if not isinstance(entry, dict):
                continue
            cid = entry.get("id")
            if isinstance(cid, str):
                if cid in ids:
                    violations.append(
                        Violation(
                            name,
                            f"$.constraints[{i}].id",
                            "VC003",
                            f"duplicate constraint id '{cid}'",
                        )
                    )
                ids.add(cid)
            subjects = entry.get("subjects")
            if isinstance(subjects, list):
                for j, ref in enumerate(subjects):
                    if isinstance(ref, str) and ref not in known_terms:
                        violations.append(
                            Violation(
                                name,
                                f"$.constraints[{i}].subjects[{j}]",
                                "VC002",
                                f"subject '{ref}' names no term file",
                            )
                        )

    violations.sort(key=lambda v: (v.path, v.rule))
    return violations


def registry_size(root=Path(".")) -> int | None:
    """Entry count of a parseable registry, else None (absent or unreadable)."""
    path = Path(root) / VOCAB_DIR / "constraints.yaml"
    if not path.is_file():
        return None
    try:
        instance = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return None
    entries = instance.get("constraints") if isinstance(instance, dict) else None
    return len(entries) if isinstance(entries, list) else None


def validate_vocab_root(root=Path("."), schema_doc: dict | None = None):
    """Validate every term and the constraint registry under <root>/specs/vocabulary/.

    Returns (violations, term_count). An absent or empty directory is
    vacuously green: this door checks the terms a repo has, not whether
    it has any. The ready profile is where absence is caught, by TC017
    and TC018 (ADR 0030).
    """
    vocab = Path(root) / VOCAB_DIR
    if not vocab.is_dir():
        return [], 0
    files = sorted(p for p in vocab.glob("*.yaml") if p.stem not in RESERVED_STEMS)
    doc = schema_doc or load_glossary_schema()
    known = {p.stem for p in files}
    violations: list[Violation] = []
    for file in files:
        violations.extend(validate_term_path(file, schema_doc=doc, known_terms=known))
    violations.extend(validate_constraints(root, known_terms=known))
    return violations, len(files)
