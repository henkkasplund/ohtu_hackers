import unittest
from util import parse_year, year_range


class TestParseYear(unittest.TestCase):
    def test_valid_year(self):
        self.assertEqual(parse_year("2008"), 2008)

    def test_whitespace_is_stripped(self):
        self.assertEqual(parse_year(" 2008 "), 2008)

    def test_invalid_values_give_none(self):
        for value in (None, "", "abc", "-5", "20.5"):
            with self.subTest(value=value):
                self.assertIsNone(parse_year(value))


class TestYearRange(unittest.TestCase):
    def test_reversed_range_is_swapped(self):
        self.assertEqual(year_range(2020, 2000), (2000, 2020))

    def test_valid_range_is_unchanged(self):
        self.assertEqual(year_range(2000, 2020), (2000, 2020))

    def test_open_ends_are_kept(self):
        self.assertEqual(year_range(2000, None), (2000, None))
        self.assertEqual(year_range(None, 2020), (None, 2020))
