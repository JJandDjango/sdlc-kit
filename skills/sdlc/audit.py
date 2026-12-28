"""Audit an SDLC gate spine - report-only health check for /sdlc audit.

Deterministic, REPORT-ONLY: audit never writes, creates, or modifies
anything. Detection is automated; fixes stay with the user (or the
contract flow). Stdlib-only at import; PyYAML and the taskcontract
package are probed at run time - absence is a *finding* with the install
hint, never a crash.

Invoked two ways:
  1. By the /sdlc skill (`/sdlc audit`), or
  2. Directly:  python audit.py [--cwd DIR] [--format text|json]

Exit codes:
  0 - clean (INFO findings allowed)
  1 - at least one WARN or ERROR finding
  2 - no gate spine here (no .sdlc/ and no SDLC.md), or bad usage

Finding codes:
  SPINE-MISSING     a payload surface is absent (.sdlc/*, SDLC.md,
                    specs/README.md, the CI workflow)
  KIT-MISSING       PyYAML / taskcontract unavailable - parse and contract
                    checks skipped (install: pip install "git+https://github.com/JJandDjango/sdlc-kit.git")
  CONFIG-PARSE      .sdlc/config.yaml is not valid YAML          (ERROR)
  CONFIG-KEYS       config lacks kit / adoption / stack / active_gates
  CLOCKS-PARSE      .sdlc/clocks.yaml is not valid YAML          (ERROR)
  REDS-PARSE        .sdlc/reds.yaml is not valid YAML            (ERROR)
  REDS-SCHEMA       a reds entry lacks the ledger fields
                    {id, condition, class, clock_origin, window, status}
  CONTRACT-INVALID  a specs/*/contract.yaml fails the ready profile (ERROR)
  CONTRACT-PARKED   a contract fails ready on unresolved dependencies
                    (TC003) and nothing but a declaration it has yet to
                    make (TC017, TC018, named on the line) - a legal
                    parked draft                                  (INFO)
  CONTRACT-WARNED   a contract is ready-green with warnings only
                    (e.g. W001 sunset window)                     (INFO)
  CONTRACT-ORPHAN   a specs/<dir>/ carries no contract.yaml
  ID-MISMATCH       a contract's id differs from its directory name
  VOCAB-INVALID     a specs/vocabulary/ term fails the door check (ERROR)
  LANG-INVALID      the controlled-language door reports errors
                    (dictionary health or prose rules)            (ERROR)
  LANG-EXEMPT       an exempt contract carries prose findings at
                    warning severity (standing red, ratchet)      (INFO)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import namedtuple
from pathlib import Path

SEVERITY_RANK = {"ERROR": 0, "WARN": 1, "INFO": 2}

PIP_HINT = 'pip install "git+https://github.com/JJandDjango/sdlc-kit.git"'

# The two declarations the ready profile requires (ADR 0030). A parked
# draft may owe them, so they ride the parked line rather than flipping
# the verdict to invalid.
DECLARATION_RULES = frozenset({"TC017", "TC018"})

SURFACES = (
    "SDLC.md",
    ".sdlc/config.yaml",
    ".sdlc/clocks.yaml",
    ".sdlc/reds.yaml",
    "specs/README.md",
    ".github/workflows/sdlc.yml",
)

CONFIG_KEYS = ("kit", "adoption", "stack", "active_gates")
REDS_ENTRY_KEYS = ("id", "condition", "class", "clock_origin", "window", "status")

Finding = namedtuple("Finding", ["severity", "code", "message", "path"])


def _yaml_module():
    try:
        import yaml

        return yaml
    except ImportError:
        return None


def _taskcontract():
    try:
        from taskcontract.checker import load_schema, validate_path

        return load_schema, validate_path
    except ImportError:
        return None


def _check_surfaces(cwd: Path, findings: list[Finding]) -> None:
    for rel in SURFACES:
        if not (cwd / rel).is_file():
            findings.append(Finding("WARN", "SPINE-MISSING", f"{rel} is absent", rel))


def _load_yaml(cwd: Path, rel: str, code: str, yaml, findings: list[Finding]):
    path = cwd / rel
    if not path.is_file():
        return None  # SPINE-MISSING already covers absence
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as exc:  # yaml.YAMLError or OSError
        findings.append(Finding("ERROR", code, f"{rel} does not parse: {exc}", rel))
        return None


def _check_yaml_surfaces(cwd: Path, findings: list[Finding]) -> None:
    yaml = _yaml_module()
    if yaml is None:
        findings.append(
            Finding(
                "WARN",
                "KIT-MISSING",
                f"PyYAML unavailable - parse checks skipped ({PIP_HINT})",
                "",
            )
        )
        return

    config = _load_yaml(cwd, ".sdlc/config.yaml", "CONFIG-PARSE", yaml, findings)
    if isinstance(config, dict):
        missing = [k for k in CONFIG_KEYS if k not in config]
        if missing:
            findings.append(
                Finding(
                    "WARN",
                    "CONFIG-KEYS",
                    f"config lacks {missing}",
                    ".sdlc/config.yaml",
                )
            )

    _load_yaml(cwd, ".sdlc/clocks.yaml", "CLOCKS-PARSE", yaml, findings)

    reds = _load_yaml(cwd, ".sdlc/reds.yaml", "REDS-PARSE", yaml, findings)
    if reds is not None:
        entries = reds.get("reds") if isinstance(reds, dict) else None
        if not isinstance(entries, list):
            findings.append(
                Finding(
                    "WARN",
                    "REDS-SCHEMA",
                    "reds.yaml must carry a top-level `reds:` list",
                    ".sdlc/reds.yaml",
                )
            )
        else:
            for i, entry in enumerate(entries):
                missing = (
                    [k for k in REDS_ENTRY_KEYS if k not in entry]
                    if isinstance(entry, dict)
                    else list(REDS_ENTRY_KEYS)
                )
                if missing:
                    findings.append(
                        Finding(
                            "WARN",
                            "REDS-SCHEMA",
                            f"reds[{i}] lacks {missing}",
                            ".sdlc/reds.yaml",
                        )
                    )


def _check_contracts(cwd: Path, findings: list[Finding]) -> None:
    specs = cwd / "specs"
    if not specs.is_dir():
        return

    # specs/vocabulary/ is the glossary, not a task dir (ADR 0017 V1).
    task_dirs = sorted(
        d for d in specs.iterdir() if d.is_dir() and d.name != "vocabulary"
    )
    contracts = [d / "contract.yaml" for d in task_dirs]
    for d, contract in zip(task_dirs, contracts, strict=True):
        if not contract.is_file():
            findings.append(
                Finding(
                    "WARN",
                    "CONTRACT-ORPHAN",
                    f"specs/{d.name}/ carries no contract.yaml",
                    f"specs/{d.name}",
                )
            )

    present = [c for c in contracts if c.is_file()]
    if not present:
        return

    tc = _taskcontract()
    if tc is None:
        findings.append(
            Finding(
                "WARN",
                "KIT-MISSING",
                f"taskcontract unavailable - contract checks skipped ({PIP_HINT})",
                "",
            )
        )
        return
    load_schema, validate_path = tc
    schema_doc = load_schema()
    yaml = _yaml_module()

    for contract in present:
        rel = contract.relative_to(cwd).as_posix()
        violations = validate_path(contract, profile="ready", schema_doc=schema_doc)
        # Older pip kits predate Violation.severity - treat all as errors there.
        errors = [v for v in violations if getattr(v, "severity", "error") == "error"]
        warnings = [v for v in violations if getattr(v, "severity", "error") != "error"]
        rules = {v.rule for v in errors}
        # A parked contract is one whose only ready failure is a blocked
        # dependency. Since ADR 0030 the ready profile also requires two
        # declarations, and a draft that carries neither is still legal
        # (SC4.1), so a declaration miss beside TC003 must not turn the
        # verdict to invalid - it rides the parked line instead (SC4.3).
        if errors and "TC003" in rules and rules <= {"TC003", *DECLARATION_RULES}:
            blockers = "; ".join(v.message for v in errors if v.rule == "TC003")
            owed = sorted(rules & DECLARATION_RULES)
            still = f"; still to declare: {', '.join(owed)}" if owed else ""
            findings.append(
                Finding(
                    "INFO",
                    "CONTRACT-PARKED",
                    f"legal draft parked on {blockers}{still}",
                    rel,
                )
            )
        elif errors:
            head = "; ".join(f"{v.rule} {v.message}" for v in errors[:3])
            more = f" (+{len(errors) - 3} more)" if len(errors) > 3 else ""
            findings.append(Finding("ERROR", "CONTRACT-INVALID", head + more, rel))
        elif warnings:
            head = "; ".join(f"{v.rule} {v.message}" for v in warnings[:3])
            findings.append(Finding("INFO", "CONTRACT-WARNED", head, rel))

        if yaml is not None:
            try:
                doc = yaml.safe_load(contract.read_text(encoding="utf-8"))
            except Exception:
                doc = None  # TC000 already reported by validate_path
            if isinstance(doc, dict) and doc.get("id") not in (
                None,
                contract.parent.name,
            ):
                findings.append(
                    Finding(
                        "WARN",
                        "ID-MISMATCH",
                        f"contract id {doc.get('id')!r} != directory "
                        f"{contract.parent.name!r}",
                        rel,
                    )
                )


def _check_vocabulary(cwd: Path, findings: list[Finding]) -> None:
    vocab = cwd / "specs" / "vocabulary"
    if not vocab.is_dir():
        return  # the layer activates on presence
    try:
        from taskcontract.vocabulary import validate_vocab_root
    except ImportError:
        findings.append(
            Finding(
                "WARN",
                "KIT-MISSING",
                f"vocabulary door unavailable - term checks "
                f"skipped (update the kit: {PIP_HINT})",
                "",
            )
        )
        return
    violations, _count = validate_vocab_root(cwd)
    errors = [v for v in violations if getattr(v, "severity", "error") == "error"]
    by_file: dict[str, list] = {}
    for v in errors:
        by_file.setdefault(v.file, []).append(v)
    for file, batch in sorted(by_file.items()):
        rel = (
            Path(file).relative_to(cwd).as_posix() if Path(file).is_absolute() else file
        )
        head = "; ".join(f"{v.rule} {v.message}" for v in batch[:3])
        more = f" (+{len(batch) - 3} more)" if len(batch) > 3 else ""
        findings.append(Finding("ERROR", "VOCAB-INVALID", head + more, rel))


def _check_language(cwd: Path, findings: list[Finding]) -> None:
    if not (cwd / "specs" / "vocabulary" / "dictionary.yaml").is_file():
        return  # the door is at rest - absence is green by design
    try:
        from taskcontract.lang import lang_check
    except ImportError:
        findings.append(
            Finding(
                "WARN",
                "KIT-MISSING",
                f"controlled-language door unavailable - lang "
                f"checks skipped (update the kit: {PIP_HINT})",
                "",
            )
        )
        return
    violations, _armed = lang_check(cwd)
    by_file: dict[str, list] = {}
    warned: dict[str, int] = {}
    for v in violations:
        severity = getattr(v, "severity", "error")
        if severity == "error":
            by_file.setdefault(v.file, []).append(v)
        elif severity == "warning":
            warned[v.file] = warned.get(v.file, 0) + 1
    for file, batch in sorted(by_file.items()):
        rel = (
            Path(file).relative_to(cwd).as_posix() if Path(file).is_absolute() else file
        )
        head = "; ".join(f"{v.rule} {v.message}" for v in batch[:3])
        more = f" (+{len(batch) - 3} more)" if len(batch) > 3 else ""
        findings.append(Finding("ERROR", "LANG-INVALID", head + more, rel))
    for file, count in sorted(warned.items()):
        rel = (
            Path(file).relative_to(cwd).as_posix() if Path(file).is_absolute() else file
        )
        findings.append(
            Finding(
                "INFO",
                "LANG-EXEMPT",
                f"{count} prose findings at warning severity "
                f"(standing red - ratchet on next edit)",
                rel,
            )
        )


def audit(cwd: Path) -> tuple[list[Finding], bool]:
    """Run every check. Returns (findings, is_spine)."""
    is_spine = (cwd / ".sdlc").is_dir() or (cwd / "SDLC.md").is_file()
    if not is_spine:
        return [], False

    findings: list[Finding] = []
    _check_surfaces(cwd, findings)
    _check_yaml_surfaces(cwd, findings)
    _check_contracts(cwd, findings)
    _check_vocabulary(cwd, findings)
    _check_language(cwd, findings)
    findings.sort(key=lambda f: (SEVERITY_RANK[f.severity], f.code, f.path))
    return findings, True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit an SDLC gate spine (report-only)."
    )
    parser.add_argument(
        "--cwd", default=".", help="Repository root (default: current directory)."
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    cwd = Path(args.cwd).resolve()
    findings, is_spine = audit(cwd)

    if not is_spine:
        print(
            "No SDLC gate spine here (no .sdlc/ and no SDLC.md) - run /sdlc to initialize.",
            file=sys.stderr,
        )
        return 2

    if args.format == "json":
        print(json.dumps([f._asdict() for f in findings], indent=2))
    else:
        for f in findings:
            location = f" [{f.path}]" if f.path else ""
            print(f"{f.severity:5}  {f.code:16} {f.message}{location}")
        worst = [f for f in findings if f.severity in ("ERROR", "WARN")]
        if not findings:
            print("clean - no findings")
        elif not worst:
            print(f"clean - {len(findings)} informational finding(s)")
        else:
            print(f"{len(worst)} finding(s) need attention")

    return 1 if any(f.severity in ("ERROR", "WARN") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
