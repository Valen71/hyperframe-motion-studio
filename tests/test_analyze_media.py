import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.analyze_media import inspect_media


class AnalyzeMediaTests(unittest.TestCase):
    @patch("scripts.analyze_media.shutil.which", return_value="/usr/bin/ffprobe")
    @patch("scripts.analyze_media.subprocess.run")
    def test_reports_video_and_audio_streams(self, run, _which):
        run.return_value = subprocess.CompletedProcess(
            args=["ffprobe"], returncode=0,
            stdout=json.dumps({
                "format": {"format_name": "mov,mp4", "duration": "12.5", "size": "2048", "bit_rate": "9000"},
                "streams": [
                    {"codec_type": "video", "codec_name": "h264", "width": 1080, "height": 1920, "avg_frame_rate": "30/1"},
                    {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000", "channels": 2},
                ],
            }), stderr=""
        )
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source.mp4"
            source.write_bytes(b"mock")
            report = inspect_media(source)
        self.assertEqual(report["duration_seconds"], 12.5)
        self.assertEqual(report["video"]["width"], 1080)
        self.assertTrue(report["has_audio"])
        self.assertEqual(report["audio"][0]["codec"], "aac")

    def test_missing_input_is_reported(self):
        with self.assertRaises(FileNotFoundError):
            inspect_media(Path("definitely-missing-file.mp4"))


if __name__ == "__main__":
    unittest.main()
