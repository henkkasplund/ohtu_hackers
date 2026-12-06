import unittest
from util import get_columns, DEFAULT_COLUMNS, COLUMN_LABELS


class TestResolveColumns(unittest.TestCase):
    def test_empty_selection_falls_back_to_default(self):
        self.assertEqual(get_columns([]), DEFAULT_COLUMNS)

    def test_unknown_columns_are_ignored(self):
        self.assertEqual(get_columns(["title", "password"]), ["title"])

    def test_only_unknown_columns_falls_back_to_default(self):
        self.assertEqual(get_columns(["citation_key"]), DEFAULT_COLUMNS)

    def test_order_is_canonical(self):
        self.assertEqual(get_columns(["tag", "author"]), ["author", "tag"])

    def test_all_columns_including_comment(self):
        self.assertEqual(get_columns(list(COLUMN_LABELS)), list(COLUMN_LABELS))
