import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate_assets


class DifficultyAnnotationTests(unittest.TestCase):
    def test_annotation_classifies_without_online_lookup(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            topic = root / "01. ARRAYS"
            topic.mkdir()
            solution = topic / "#9999 Sample Problem.java"
            solution.write_text(
                "// Difficulty: medium\nclass Solution {}\n",
                encoding="utf-8",
            )

            with (
                patch.object(generate_assets, "ROOT", root),
                patch.object(generate_assets, "CACHE_FILE", root / ".cache" / "metadata.json"),
                patch.object(generate_assets, "fetch_problem_metadata") as fetch_metadata,
            ):
                counts, unclassified = generate_assets.count_difficulties([solution])

            self.assertEqual(counts["Medium"], 1)
            self.assertEqual(unclassified, 0)
            fetch_metadata.assert_not_called()

    def test_missing_annotation_uses_automatic_lookup(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            topic = root / "01. ARRAYS"
            topic.mkdir()
            solution = topic / "#9999 Sample Problem.java"
            solution.write_text("class Solution {}\n", encoding="utf-8")

            metadata = {
                "id": 9999,
                "title": "Sample Problem",
                "difficulty": "Hard",
                "fetched_at": "2027-01-02T00:00:00+00:00",
            }
            with (
                patch.object(generate_assets, "ROOT", root),
                patch.object(generate_assets, "CACHE_FILE", root / ".cache" / "metadata.json"),
                patch.object(generate_assets, "fetch_problem_metadata", return_value=metadata) as fetch_metadata,
            ):
                counts, unclassified = generate_assets.count_difficulties([solution], force_refresh=True)

            self.assertEqual(counts["Hard"], 1)
            self.assertEqual(unclassified, 0)
            fetch_metadata.assert_called_once_with(9999)


if __name__ == "__main__":
    unittest.main()
