import json
import tempfile
import unittest
from pathlib import Path

from scripts.render_clip import ass_time, make_ass


class RenderClipTests(unittest.TestCase):
    def test_ass_timestamp(self):
        self.assertEqual(ass_time(61.23), "0:01:01.23")

    def test_word_karaoke_events_are_clipped_to_candidate(self):
        transcript = {"segments": [{
            "start": 1.0, "end": 3.0, "text": "Halo dunia",
            "words": [
                {"text": "Halo", "start": 1.0, "end": 1.8},
                {"text": "dunia", "start": 1.8, "end": 3.0},
            ],
        }]}
        ass = make_ass(transcript, 1.5, 2.5)
        self.assertIn("Dialogue:", ass)
        self.assertIn("{\\k30}Halo", ass)
        self.assertIn("{\\k70}dunia", ass)

    def test_missing_word_timestamps_do_not_fake_karaoke(self):
        ass = make_ass({"segments": [{"start": 0, "end": 2, "text": "No words", "words": []}]}, 0, 2)
        self.assertNotIn("Dialogue:", ass)


if __name__ == "__main__":
    unittest.main()
