import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.transcribe_media import segments_to_data, timestamp, write_srt


class TranscriptionHelpersTests(unittest.TestCase):
    def test_timestamp_rounding(self):
        self.assertEqual(timestamp(65.125), "00:01:05,125")

    def test_word_segments_are_exported(self):
        segment = SimpleNamespace(
            start=0.0, end=1.2, text=" Halo dunia ",
            words=[
                SimpleNamespace(word=" Halo", start=0.0, end=0.4, probability=0.98),
                SimpleNamespace(word=" dunia", start=0.4, end=1.2, probability=0.95),
            ],
        )
        rows = segments_to_data([segment])
        self.assertEqual(rows[0]["text"], "Halo dunia")
        self.assertEqual(rows[0]["words"][1]["text"], "dunia")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "captions.srt"
            write_srt(rows, output)
            content = output.read_text(encoding="utf-8")
        self.assertIn("00:00:00,400 --> 00:00:01,200", content)
        self.assertIn("dunia", content)

    def test_segment_fallback_when_word_timestamps_missing(self):
        row = {"start": 1.0, "end": 2.0, "text": "Kalimat utuh", "words": []}
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "captions.srt"
            write_srt([row], output)
            self.assertIn("Kalimat utuh", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
