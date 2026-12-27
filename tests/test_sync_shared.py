import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import sync_shared  # noqa: E402


class SyncSharedTest(unittest.TestCase):
    def test_copies_match_sources(self):
        self.assertEqual(sync_shared.sync(check=True), [])


if __name__ == "__main__":
    unittest.main()
