import unittest

from scripts.validate_research import _valid_source_publication_date


class ResearchPublicationDateTests(unittest.TestCase):
    def test_explicit_undated_marker_is_accepted(self):
        _valid_source_publication_date("undated", "fixture")

    def test_year_month_and_full_dates_are_accepted(self):
        for value in ("1988", "2005-12", "2017-01-31"):
            with self.subTest(value=value):
                _valid_source_publication_date(value, "fixture")

    def test_invalid_calendar_dates_are_rejected(self):
        for value in ("2026-13", "2026-02-30", "not-stated", ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _valid_source_publication_date(value, "fixture")


if __name__ == "__main__":
    unittest.main()
