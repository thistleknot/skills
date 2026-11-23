"""Regression checks for omitted design stages, stale bytes and escaped paths.

| Stage | Mechanism | Tag | Requirement |
|---|---|---|---|
| ARRANGE | Build isolated complete artifact chain | [mandatory] | R1 |
| MUTATE | Remove a stage, alter bytes, or escape root | [mandatory] | R2 |
| ASSERT | Require rejection of incomplete or invalid completion | [contract] | R3 |

EARS: WHEN any required output is absent or stale, completion SHALL fail.
CLOSED: passing inventory does not prove design semantics.
Preconditions: standard library and sibling verify_deliverables.py available.
Failure modes: unexpected acceptance or rejection fails this regression suite.
"""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from verify_deliverables import REQUIRED, verify


class DeliverableTests(unittest.TestCase):
    """Require an intact chain and reject materially incomplete substitutes."""
    def setUp(self) -> None:
        """Create one physical file per required stage in an isolated workspace."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / '.specs').mkdir()
        self.items = []
        for kind in sorted(REQUIRED):
            path = self.root / (kind + '.txt')
            path.write_bytes(kind.encode())
            self.items.append(dict(id=kind, kind=kind, path=path.name, upstream=[], sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        self.save()

    def save(self) -> None:
        """Persist the current fixture manifest."""
        (self.root / '.specs/deliverables.json').write_text(json.dumps(dict(schema_version=1, artifacts=self.items)), encoding='utf-8')

    def test_complete_physical_chain(self) -> None:
        """Accept the complete intact inventory."""
        self.assertTrue(verify(self.root)['passed'])

    def test_app_and_prd_cannot_replace_design(self) -> None:
        """Reject completion when the entity-model stage was omitted."""
        self.items = [item for item in self.items if item['kind'] != 'entity_model']
        self.save()
        with self.assertRaisesRegex(ValueError, 'Missing required'):
            verify(self.root)

    def test_stale_generated_output(self) -> None:
        """Reject a generated file changed after its recorded derivation."""
        (self.root / 'generated_classes.txt').write_text('stale output', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'stale'):
            verify(self.root)

    def test_escape_is_not_an_artifact(self) -> None:
        """Reject a manifest pointing outside the selected project."""
        self.items[0]['path'] = '../unrelated-file'
        self.save()
        with self.assertRaisesRegex(ValueError, 'escapes'):
            verify(self.root)


if __name__ == '__main__':
    unittest.main()
