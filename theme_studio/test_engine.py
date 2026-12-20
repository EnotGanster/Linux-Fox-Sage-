import tempfile
import unittest
from pathlib import Path
from engine import CATALOG, PROFILES, safe_tree, safe_destination

class TestCatalog(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(len(PROFILES), 8)
        for p in PROFILES.values():
            self.assertIn(p["source"], CATALOG["sources"])
            self.assertTrue(p["color"].endswith(".colors"))
            for key in ("style", "color"):
                self.assertNotIn("..", Path(p[key]).parts)
        for s in CATALOG["sources"].values():
            self.assertRegex(s["commit"], r"^[0-9a-f]{40}$")

    def test_passive_assets(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.svg").write_text("<svg/>")
            safe_tree(p)
            (p / "bad.sh").write_text("exit 0")
            with self.assertRaises(ValueError):
                safe_tree(p)

    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.svg").symlink_to("/etc/passwd")
            with self.assertRaises(ValueError):
                safe_tree(p)
            with self.assertRaises(ValueError):
                safe_destination(p / "a.svg", p)

if __name__ == "__main__":
    unittest.main()
