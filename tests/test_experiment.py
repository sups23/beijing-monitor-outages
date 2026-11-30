import unittest

from experiment import calibrate, select_stations


class ProtocolTests(unittest.TestCase):
    def test_training_coverage_ties_and_missing_pairs(self):
        series = {"B": [2, 3, 4], "C": [1, None, 2], "A": [1, 2, 3], "D": [1, None, 2]}
        self.assertEqual(select_stations(series), ("A", ["B", "C"]))

    def test_fit_uses_only_observed_pairs(self):
        self.assertEqual(calibrate([3, 5, None, 9], [1, 2, 1000, 4]), (1, 2))

    def test_candidates_and_parent_blocks(self):
        from experiment import candidate_starts, select_starts

        target = [1] * 600
        donor = [1] * 600
        target[50] = None
        donor[350] = None
        candidates = list(candidate_starts(target, donor, split=24))
        starts = select_starts(candidates, split=24)
        self.assertEqual(starts, select_starts(candidates, split=24))
        self.assertGreater(len(starts), 4)
        for a, b in zip(starts, starts[1:]):
            self.assertGreaterEqual(b - a, 26)
        for s in starts:
            self.assertGreater(s, 24)
            self.assertNotIn(50, range(s - 1, s + 25))
            self.assertNotIn(350, range(s, s + 24))
        self.assertTrue(dict(candidates)[72])  # day four at midnight

    def test_truth_changes_scores_only(self):
        from experiment import reconstruct, mae

        donors = [1, 2, 3]
        one, two = reconstruct(0, 4, donors, (0, 1))
        self.assertEqual(one, [1, 2, 3])
        self.assertEqual(two, [1, 2, 3])
        self.assertEqual(mae(one, [1, 2, 3]), 0)
        self.assertEqual(mae(two, [4, 5, 6]), 3)
