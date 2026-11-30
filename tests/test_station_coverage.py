from io import StringIO
import unittest

from station_coverage import summarize_station


def audit(rows, year=2015):
    stream = StringIO("station,year,month,day,hour,PM2.5\n" + rows)
    return summarize_station(stream, "Pilot", year)


class CoverageTest(unittest.TestCase):
    def test_zero_missing_and_absent_are_distinct(self):
        summary = audit("Pilot,2015,1,1,0,0\nPilot,2015,1,1,2,NA\n")
        self.assertEqual(summary["observed_hours"], 1)
        self.assertEqual(summary["observed_zero_hours"], 1)
        self.assertEqual(summary["absent_row_hours"], 8758)
        self.assertEqual(summary["reported_missing_hours"], 1)

    def test_duplicate_after_reported_na_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate station-hour"):
            audit("Pilot,2015,1,1,0,NA\nPilot,2015,1,1,0,2\n")

    def test_invalid_calendar_fields_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "row 2"):
            audit("Pilot,2015,2,29,0,1\n")

    def test_full_leap_year_is_expected(self):
        summary = audit("Pilot,2016,2,29,23,2\nPilot,2015,1,1,0,3\n", 2016)
        self.assertEqual(summary["expected_hours"], 8784)
        self.assertEqual(summary["observed_hours"], 1)

    def test_nonfinite_number_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "nonfinite"):
            audit("Pilot,2015,1,1,0,nan\n")
