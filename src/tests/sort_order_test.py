import unittest
from util import sort_order


class TestResolveSortOrder(unittest.TestCase):
    def test_added_defaults_to_descending(self):
        self.assertEqual(sort_order("added", None, None), "desc")

    def test_other_columns_default_to_ascending(self):
        self.assertEqual(sort_order("author", None, None), "asc")
        self.assertEqual(sort_order("title", "", None), "asc")

    def test_invalid_order_falls_back_to_default(self):
        self.assertEqual(sort_order("year", "sideways", None), "asc")

    def test_flip_reverses_order(self):
        self.assertEqual(sort_order("added", "desc", "1"), "asc")
        self.assertEqual(sort_order("author", "asc", "1"), "desc")
