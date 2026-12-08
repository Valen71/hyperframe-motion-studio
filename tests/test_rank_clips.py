import unittest

from scripts.rank_clips import rank_segments


class RankClipTests(unittest.TestCase):
    def test_scores_hook_and_question_candidates(self):
        payload = {
            "language": "id",
            "segments": [
                {"start": 0, "end": 10, "text": "Kenapa kita takut gagal?"},
                {"start": 10, "end": 22, "text": "Ternyata rahasianya adalah terus mencoba!"},
                {"start": 22, "end": 35, "text": "Jangan menyerah pada hidup."},
            ],
        }
        results = rank_segments(payload, min_duration=15, max_duration=40)
        self.assertTrue(results)
        self.assertTrue(any("Kenapa" in item["text"] for item in results))
        self.assertTrue(all(item["duration"] >= 15 for item in results))

    def test_empty_transcript(self):
        self.assertEqual(rank_segments({"segments": []}), [])

    def test_candidate_windows_do_not_overlap(self):
        payload = {"language": "en", "segments": [
            {"start": 0, "end": 12, "text": "The secret is simple."},
            {"start": 12, "end": 25, "text": "Never stop learning!"},
            {"start": 25, "end": 40, "text": "This is the truth."},
            {"start": 40, "end": 55, "text": "Why does it matter?"},
        ]}
        results = rank_segments(payload, min_duration=15, max_duration=30)
        for left, right in zip(results, results[1:]):
            self.assertLessEqual(left["end"], right["start"])


if __name__ == "__main__":
    unittest.main()
