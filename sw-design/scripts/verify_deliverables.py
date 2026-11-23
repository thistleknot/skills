"""Verify a full sw-design artifact inventory and byte integrity.

| Stage | Mechanism | Tag | Requirement |
|---|---|---|---|
| READ | Load workspace deliverables manifest | [mandatory] | R1 |
| CHECK | Check required kinds, paths, hashes and dependency order | [mandatory] | R2 |
| REPORT | Exit unsuccessfully on an incomplete chain | [contract] | R3 |

R1: WHEN invoked, read only the selected workspace manifest and indexed files.
R2: WHEN a file is absent, empty, outside workspace, stale, or lacks upstream IDs, fail.
R3: WHEN all inventory checks pass, report integrity only; semantic checks stay separate.
CLOSED: artifact titles and historical exports do not substitute for current deliverables.
Preconditions: manifest is JSON; file paths are workspace-relative.
Failure modes: JSON, I/O, or validation errors fail the command.
"""
import argparse
import hashlib
import json
from pathlib import Path


REQUIRED = frozenset({
    "requirements", "user_stories", "business_use_cases", "entity_model",
    "system_use_cases", "uml_source", "uml_render", "decisions", "ecore",
    "generated_classes", "tasks", "traceability", "validation",
})


def verify(workspace: Path) -> dict:
    """Check artifacts and return an inventory receipt.

    Args:
        workspace: Existing project root containing .specs/deliverables.json.

    Returns:
        Checked artifact count and kinds.

    Raises:
        ValueError: Inventory, dependency order, path or hash is invalid.
    """
    root = workspace.resolve(strict=True)
    manifest = json.loads((root / ".specs/deliverables.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        raise ValueError("Unsupported manifest schema")
    seen_ids, seen_paths, kinds = set(), set(), set()
    for item in manifest["artifacts"]:
        identifier, kind = item["id"], item["kind"]
        relative = Path(item["path"])
        target = (root / relative).resolve()
        if relative.is_absolute() or not target.is_relative_to(root):
            raise ValueError(f"Path escapes workspace: {relative}")
        if identifier in seen_ids or target in seen_paths:
            raise ValueError(f"Duplicate artifact ID/path: {identifier}")
        if not set(item["upstream"]).issubset(seen_ids):
            raise ValueError(f"Unknown or out-of-order upstream: {identifier}")
        if "history" in relative.parts:
            raise ValueError(f"Historical artifact cannot satisfy current deliverables: {identifier}")
        content = target.read_bytes()
        if not content or hashlib.sha256(content).hexdigest() != item["sha256"]:
            raise ValueError(f"Empty or stale artifact: {relative}")
        if item.get("covers", []) and not (kind == "requirements" and item["covers"] == ["user_stories"]):
            raise ValueError("Only a requirements catalog may also cover user_stories")
        seen_ids.add(identifier)
        seen_paths.add(target)
        kinds.update([kind, *item.get("covers", [])])
    missing = REQUIRED - kinds
    if missing:
        raise ValueError(f"Missing required deliverables: {sorted(missing)}")
    return {"passed": True, "artifacts": len(seen_ids), "kinds": sorted(kinds)}


def main() -> None:
    """Verify the CLI-selected workspace or fail with the exact defect."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.workspace), indent=2))


if __name__ == "__main__":
    main()
