import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.analyze_media import inspect_media, parse_scene_times, parse_silence_events


class AnalyzeMediaTests(unittest.TestCase):
    @patch("scripts.analyze_media.shutil.which", side_effect=lambda name: "/usr/bin/ffprobe" if name == "ffprobe" else None)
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
        self.assertEqual(report["analysis"]["scene_detection"], "skipped")

    def test_parse_scene_timestamps(self):
        log = "[Parsed_showinfo] n:1 pts_time:1.250 fmt:yuv420p\\n[Parsed_showinfo] n:2 pts_time:3.500"
        self.assertEqual(parse_scene_times(log), [1.25, 3.5])

    def test_parse_silence_intervals(self):
        log = "silence_start: 1.2\\nsilence_end: 2.7 | silence_duration: 1.5"
        self.assertEqual(parse_silence_events(log), [
            {"start_seconds": 1.2, "end_seconds": 2.7, "duration_seconds": 1.5}
        ])

    def test_missing_input_is_reported(self):
        with self.assertRaises(FileNotFoundError):
            inspect_media(Path("definitely-missing-file.mp4"))


if __name__ == "__main__":
    unittest.main()
