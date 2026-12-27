import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_zip  # noqa: E402


class BuildZipTest(unittest.TestCase):
    def test_package_is_clean(self):
        self.assertEqual(build_zip.problems(ROOT), [])

    def test_contents(self):
        with tempfile.TemporaryDirectory() as folder:
            first = build_zip.build(ROOT, folder).read_bytes()
            path = build_zip.build(ROOT, folder)
            self.assertEqual(first, path.read_bytes())
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
                interface = json.loads(archive.read("plugin.json"))["extensions"]["com.openai"]["interface"]
        self.assertIn(".claude-plugin/plugin.json", names)
        self.assertIn(interface["logo"].removeprefix("./"), names)
        for skill in ("place-briefing", "trip-planner", "field-companion"):
            self.assertIn(f"skills/{skill}/SKILL.md", names)
        for name in names:
            self.assertFalse(name.startswith(("tests/", "shared/", "tools/", ".git")), name)
            self.assertNotIn("__pycache__", name)


if __name__ == "__main__":
    unittest.main()
