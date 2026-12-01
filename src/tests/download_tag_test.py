import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app import app
from entities.citation import Citation


class TestTagFilteredDownloads(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        self.gradu = SimpleNamespace(name="Gradu")
        self.project = SimpleNamespace(name="Project")
        self.book = Citation(
            citation_id=1,
            citation_key="Martin09",
            tag="Gradu",
            author="Robert Martin",
            title="Clean Code",
            year="2008",
            publisher="Prentice Hall",
            reference_type_name="book",
            reference_type_display_name="Kirja",
        )
        self.article = Citation(
            citation_id=2,
            citation_key="CBH91",
            tag="Project",
            author="Allan Collins",
            title="Cognitive apprenticeship",
            year="1991",
            journal="American Educator",
            volume="6",
            pages="38-46",
            reference_type_name="article",
            reference_type_display_name="Artikkeli",
        )

    def test_download_page_lists_tags_and_all_references_without_filter(self):
        with (
            patch(
                "app.citation_repository.get_all_citations",
                return_value=[self.book, self.article],
            ) as get_all,
            patch(
                "app.citation_repository.get_all_tags",
                return_value=[self.gradu, self.project],
            ),
            patch("app.citation_repository.get_citations_by_tag") as get_by_tag,
        ):
            response = self.client.get("/download")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'name="tag"', response.data)
        self.assertIn(b'value="Gradu"', response.data)
        self.assertIn(b'value="Project"', response.data)
        self.assertIn(b"@book{Martin09,", response.data)
        self.assertIn(b"@article{CBH91,", response.data)
        self.assertEqual(get_all.call_count, 2)
        get_by_tag.assert_not_called()

    def test_download_page_filters_references_by_tag(self):
        with (
            patch("app.citation_repository.get_all_citations") as get_all,
            patch(
                "app.citation_repository.get_all_tags",
                return_value=[self.gradu, self.project],
            ),
            patch(
                "app.citation_repository.get_citations_by_tag",
                return_value=[self.book],
            ) as get_by_tag,
        ):
            response = self.client.get("/download?tag=Gradu")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"@book{Martin09,", response.data)
        self.assertNotIn(b"@article{CBH91,", response.data)
        self.assertIn(
            b'href="/download/references.bib?tag=Gradu"', response.data
        )
        get_by_tag.assert_called_once_with("Gradu")
        get_all.assert_called_once_with()

    def test_bibtex_download_filters_references_by_tag(self):
        with (
            patch("app.citation_repository.get_all_citations") as get_all,
            patch(
                "app.citation_repository.get_citations_by_tag",
                return_value=[self.book],
            ) as get_by_tag,
        ):
            response = self.client.get("/download/references.bib?tag=Gradu")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/x-bibtex")
        self.assertIn(b"@book{Martin09,", response.data)
        self.assertNotIn(b"@article{CBH91,", response.data)
        get_by_tag.assert_called_once_with("Gradu")
        get_all.assert_called_once_with()

    def test_bibtex_download_without_tag_returns_all_references(self):
        with (
            patch(
                "app.citation_repository.get_all_citations",
                return_value=[self.book, self.article],
            ) as get_all,
            patch("app.citation_repository.get_citations_by_tag") as get_by_tag,
        ):
            response = self.client.get("/download/references.bib")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"@book{Martin09,", response.data)
        self.assertIn(b"@article{CBH91,", response.data)
        self.assertEqual(get_all.call_count, 2)
        get_by_tag.assert_not_called()

    def test_download_page_with_no_matching_tag_says_no_references(self):
        with (
            patch(
                "app.citation_repository.get_all_citations",
                return_value=[self.book],
            ),
            patch(
                "app.citation_repository.get_all_tags",
                return_value=[self.gradu, self.project],
            ),
            patch(
                "app.citation_repository.get_citations_by_tag",
                return_value=[],
            ) as get_by_tag,
        ):
            response = self.client.get("/download?tag=Unknown")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Ei tallennettuja viitteitä.".encode(), response.data)
        get_by_tag.assert_called_once_with("Unknown")

    def test_bibtex_download_with_no_matching_tag_returns_empty_file(self):
        with (
            patch(
                "app.citation_repository.get_all_citations",
                return_value=[self.book],
            ),
            patch(
                "app.citation_repository.get_citations_by_tag",
                return_value=[],
            ) as get_by_tag,
        ):
            response = self.client.get("/download/references.bib?tag=Unknown")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, b"")
        get_by_tag.assert_called_once_with("Unknown")
