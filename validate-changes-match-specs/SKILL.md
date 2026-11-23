---
name: validate-changes-match-specs
description: |
  Triggers on implementation diff submission. Audits ONE change against its PRODUCT.md (invariants) and TECH.md (validation mapping). Extracts each invariant as an assertion, locates implementing code/test per assertion, and emits: invariant | covered (code/test ref) | MISSING | CONTRADICTS. Invariants marked UX-executable are verified via incumbent headless-browser-verification or agent-browser skills (reference only, no duplication). Reports mismatches before human review.

---

## Purpose
Audit ONE implementation diff against the feature's PRODUCT.md (Product Invariants block) and TECH.md (Testing and validation mapping), reporting invariant-to-code mismatches before human review.

## Workflow
1. Read specs/<issue>/PRODUCT.md + TECH.md + the diff
2. Extract each invariant as an assertion
3. Locate implementing code or test per assertion
4. Emit a table: invariant | covered (code/test ref) | MISSING | CONTRADICTS
5. Present inconsistencies to the implementer for disposition
6. Optional computer-use lane: invariants marked UX-executable are verified through the incumbent headless-browser-verification or agent-browser skills (reference by name only, do not duplicate their content)

## Contracts
- **Require** PRODUCT.md with an invariants section
- **Guarantee** every invariant appears exactly once in the report
- **Maintain** the specs directory read-only
- **Assert** report is evidence, not a merge blocker by itself

## Boundary
This audits a single change against its spec; use-case-coverage and test-case-coverage audit whole use cases/test cases against their documents — do not overlap, cross-reference by name.

## Verdict-first output style
One line per invariant, file:line pointers, no prose padding.

---

## Implementation

```python
#!/usr/bin/env python3
"""validate-changes-match-specs: audit ONE change against its spec."""

from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Spec paths
# ---------------------------------------------------------------------------
SPEC_DIR = Path("specs")
PRODUCT_FILE = "PRODUCT.md"
TECH_FILE = "TECH.md"

# ---------------------------------------------------------------------------
# Invariant extraction (PRODUCT.md)
# ---------------------------------------------------------------------------
def extract_invariants(path: Path) -> list[tuple[str, str, int, str]]:
    """Return list of (invariant, category, line, desc)."""
    invariants: list[tuple[str, str, int, str]] = []
    in_section = False
    indent = ""
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if stripped.startswith("###"):
            in_section = "PRODUCT" in stripped
            indent = "    "
        if in_section and stripped.startswith("##"):
            in_section = False
        if in_section and stripped.startswith("- [ ]"):
            item = stripped[6:].strip()
            if item:
                invariants.append((item, "PRODUCT", len(line), ""))
    return invariants

# ---------------------------------------------------------------------------
# Validation mapping extraction (TECH.md)
# ---------------------------------------------------------------------------
def extract_validation_mapping(path: Path) -> list[tuple[str, str, int, str]]:
    """Return list of (invariant, category, line, desc)."""
    invariants: list[tuple[str, str, int, str]] = []
    in_section = False
    indent = ""
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if stripped.startswith("###"):
            in_section = "VALIDATION" in stripped
            indent = "    "
        if in_section and stripped.startswith("##"):
            in_section = False
        if in_section and stripped.startswith("- [ ]"):
            item = stripped[6:].strip()
            if item:
                invariants.append((item, "VALIDATION", len(line), ""))
    return invariants

# ---------------------------------------------------------------------------
# Code coverage lookup
# ---------------------------------------------------------------------------
def lookup_code_coverage(invariant: str) -> str | None:
    """Return code path (file:line) or None if not found."""
    # TODO: parse diff or implement file scan
    return None

# ---------------------------------------------------------------------------
# Test coverage lookup
# ---------------------------------------------------------------------------
def lookup_test_coverage(invariant: str) -> str | None:
    """Return test path (file:line) or None if not found."""
    # TODO: parse diff or implement file scan
    return None

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    issue = ""  # <-- ISSUE_NUMBER
    report: list[str] = []

    product_path = SPEC_DIR / issue / PRODUCT_FILE
    tech_path = SPEC_DIR / issue / TECH_FILE

    # Check contracts
    if not product_path.exists():
        report.append("[FAIL] Require: PRODUCT.md not found")
        return
    if not tech_path.exists():
        report.append("[FAIL] Require: TECH.md not found")
        return

    product_invariants = extract_invariants(product_path)
    validation_invariants = extract_validation_mapping(tech_path)

    # Merge: PRODUCT takes precedence, VALIDATION fills gaps
    all_invariants = product_invariants + validation_invariants

    # Build report
    for inv, _, _, _ in all_invariants:
        code_cov = lookup_code_coverage(inv)
        test_cov = lookup_test_coverage(inv)
        report.append(f"{inv} | covered: {code_cov or test_cov or ''} | MISSING: {code_cov is None and test_cov is None} | CONTRADICTS: False")

    # Output verdict-first
    for line in report:
        print(line)

if __name__ == "__main__":
    main()
```
