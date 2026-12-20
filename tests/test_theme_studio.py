import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from theme_studio import engine

class EngineTests(unittest.TestCase):
    def test_atomic_state(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"active.json"
            engine.save(path,{"token":"test"})
            self.assertEqual(json.loads(path.read_text()),{"token":"test"})
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
    def test_reject_existing_transaction(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"active.json"
            path.touch()
            with self.assertRaises(RuntimeError):
                engine.apply(path)
    def test_root_rejected(self):
        with patch.object(engine.os,"geteuid",return_value=0):
            with self.assertRaises(RuntimeError):
                engine.preflight()
    def test_no_unverified_dbus_response(self):
        with patch.object(engine,"tool",return_value="qdbus"),patch.object(engine,"run",return_value=""):
            with self.assertRaises(RuntimeError):
                engine.evaluate("test")
    def test_restore_marker(self):
        s=engine.undo_script({"token":"abc","panels":[]})
        self.assertIn('var owner="abc"',s)
        self.assertIn('===owner',s)
    def test_no_old_panel_deletion(self):
        s=engine.apply_script("abc","6",[])
        self.assertNotIn(".remove()",s)
