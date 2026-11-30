import unittest

from experiment import calibrate, select_stations


class ProtocolTests(unittest.TestCase):
    def test_training_coverage_ties_and_missing_pairs(self):
        series = {"B": [2, 3, 4], "C": [1, None, 2], "A": [1, 2, 3], "D": [1, None, 2]}
        self.assertEqual(select_stations(series), ("A", ["B", "C"]))

    def test_fit_uses_only_observed_pairs(self):
        self.assertEqual(calibrate([3, 5, None, 9], [1, 2, 1000, 4]), (1, 2))
