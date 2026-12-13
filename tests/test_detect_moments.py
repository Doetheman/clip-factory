import unittest

from stages.detect_moments import Candidate, _merge


class MergeCandidatesTest(unittest.TestCase):
    def test_later_higher_score_moves_peak_and_preserves_range_and_reasons(self):
        merged, = _merge([
            Candidate(0, 12, 8, 1, ["audio"]),
            Candidate(10, 22, 18, 3, ["audio", "chat"]),
        ], min_gap=5)

        self.assertEqual((merged.score, merged.peak_sec), (3, 18))
        self.assertEqual((merged.start_sec, merged.end_sec), (0, 22))
        self.assertCountEqual(merged.reasons, ["audio", "chat"])

    def test_tie_uses_earlier_peak_even_when_its_range_starts_later(self):
        merged, = _merge([
            Candidate(0, 40, 30, 3, ["audio"]),
            Candidate(8, 20, 12, 3, ["chat"]),
        ], min_gap=5)

        self.assertEqual((merged.score, merged.peak_sec), (3, 12))
        self.assertEqual((merged.start_sec, merged.end_sec), (0, 40))

    def test_chained_ranges_keep_winner_after_lower_score_and_later_tie(self):
        merged, = _merge([
            Candidate(25, 32, 29, 5, ["d"]),
            Candidate(0, 8, 4, 1, ["a"]),
            Candidate(9, 16, 12, 5, ["b"]),
            Candidate(17, 24, 20, 2, ["c"]),
        ], min_gap=3)

        self.assertEqual((merged.score, merged.peak_sec), (5, 12))
        self.assertEqual((merged.start_sec, merged.end_sec), (0, 32))
        self.assertCountEqual(merged.reasons, ["a", "b", "c", "d"])

    def test_ranges_at_minimum_gap_stay_distinct(self):
        result = _merge([
            Candidate(15, 22, 18, 4, ["chat"]),
            Candidate(0, 10, 6, 2, ["audio"]),
        ], min_gap=5)

        self.assertEqual(result, [
            Candidate(0, 10, 6, 2, ["audio"]),
            Candidate(15, 22, 18, 4, ["chat"]),
        ])
