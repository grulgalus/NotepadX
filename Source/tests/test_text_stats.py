import unittest
from unittest.mock import patch

import paged_file


class TextStatsTests(unittest.TestCase):
    def test_python_fallback_counts_unicode_lines(self):
        content = "\ud800\ncoffee ☕ and tea\n"
        with patch.object(paged_file, "_RUST_MEASURE_TEXT", None):
            self.assertEqual(paged_file.measure_text_stats(content), (3, 16))

    def test_large_text_stats_match_python_implementation(self):
        content = "x" * paged_file.RUST_TEXT_STATS_MIN_CHARS + "\n☕😀\n"
        expected = paged_file._measure_text_stats_python(content)
        self.assertEqual(paged_file.measure_text_stats(content), expected)


if __name__ == "__main__":
    unittest.main()
