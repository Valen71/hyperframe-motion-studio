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
        MODULE.validate_cues(MODULE.load_config(Path(__file__).parents[1] / "config" / "sfx-cues.example.json")["cues"])

    def test_original_earshot_sounds_format_is_supported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spec.json"
            path.write_text(json.dumps({"sounds": [{"name": "soft-pop", "want": "a soft pop"}]}))
            normalized = MODULE.load_config(path)
            self.assertEqual(normalized["cues"][0]["id"], "soft-pop")
            self.assertEqual(normalized["cues"][0]["description"], "a soft pop")
            MODULE.validate_cues(normalized["cues"])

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
