import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "generate_sfx.py"
SPEC = importlib.util.spec_from_file_location("generate_sfx", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class CueValidationTests(unittest.TestCase):
    def test_example_config_is_valid(self):
        config = json.loads((Path(__file__).parents[1] / "config" / "sfx-cues.example.json").read_text())
        MODULE.validate_cues(config["cues"])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaises(SystemExit):
            MODULE.validate_cues([
                {"id": "same", "description": "first"},
                {"id": "same", "description": "second"}
            ])

    def test_unsafe_ids_are_rejected(self):
        with self.assertRaises(SystemExit):
            MODULE.validate_cues([{"id": "../oops", "description": "test"}])


if __name__ == "__main__":
    unittest.main()
