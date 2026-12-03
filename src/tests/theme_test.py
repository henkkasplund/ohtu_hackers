import unittest
from util import next_theme, safe_next_path


class TestTheme(unittest.TestCase):
    def test_dark_switches_to_light(self):
        self.assertEqual(next_theme("dark"), "light")

    def test_light_switches_to_dark(self):
        self.assertEqual(next_theme("light"), "dark")

    def test_missing_theme_is_treated_as_dark(self):
        self.assertEqual(next_theme(None), "light")


class TestSafeRedirectPath(unittest.TestCase):
    def test_local_path_is_kept(self):
        self.assertEqual(safe_next_path("/download"), "/download")
        self.assertEqual(safe_next_path("/?author=knuth"), "/?author=knuth")

    def test_unsafe_or_missing_path_goes_to_front_page(self):
        for path in (None, "", "https://ohtu_hackers.com", "//ohtu_hackers.com", "/\\ohtu_hackers.com"):
            with self.subTest(path=path):
                self.assertEqual(safe_next_path(path), "/")
