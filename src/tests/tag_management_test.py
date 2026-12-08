import unittest
from types import SimpleNamespace
from unittest.mock import patch

from sqlalchemy.exc import IntegrityError

from app import app
from util import UserInputError, validate_tag


class TestTagManagement(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        self.tag = SimpleNamespace(id=1, name="Gradu")

    def test_tags_page_shows_tag_management_controls(self):
        with patch(
            "app.citation_repository.get_all_tags", return_value=[self.tag]
        ):
            response = self.client.get("/tags")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'action="/add_tag"', response.data)
        self.assertIn(b'action="/delete_tag"', response.data)
        self.assertIn(b'value="1">Gradu</option>', response.data)

    def test_add_reference_page_does_not_show_tag_management_form(self):
        with (
            patch("app.citation_repository.get_all_tags", return_value=[]),
            patch("app.citation_repository.get_reference_types", return_value=[]),
        ):
            response = self.client.get("/add_reference")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b'action="/add_tag"', response.data)
        self.assertNotIn(b'id="new_tag_name"', response.data)
        self.assertNotIn(b'id="reference_type_name"', response.data)
        self.assertNotIn(b'id="doi"', response.data)
        self.assertIn(b'href="/tags"', response.data)

    def test_add_reference_requires_tag_before_other_fields(self):
        tags = [self.tag]
        with (
            patch("app.citation_repository.get_all_tags", return_value=tags),
            patch(
                "app.citation_repository.get_reference_types",
                return_value=[SimpleNamespace(name="book", display_name="Kirja")],
            ),
        ):
            initial_response = self.client.get("/add_reference")
            selected_tag_response = self.client.get(
                "/add_reference", query_string={"tag_name": "Gradu"}
            )
            selected_type_response = self.client.get(
                "/add_reference",
                query_string={
                    "tag_name": "Gradu",
                    "reference_type_name": "book",
                },
            )

        self.assertEqual(initial_response.status_code, 200)
        self.assertIn(b'id="tag_name"', initial_response.data)
        self.assertNotIn(b'id="reference_type_name"', initial_response.data)
        self.assertNotIn(b'id="citation_key"', initial_response.data)
        self.assertIn(b'id="reference_type_name"', selected_tag_response.data)
        self.assertNotIn(b'id="citation_key"', selected_tag_response.data)
        self.assertIn(b'id="citation_key"', selected_type_response.data)
        self.assertIn(b'name="tag_name" value="Gradu"', selected_type_response.data)

    def test_add_tag_saves_tag_and_redirects(self):
        with (
            patch("util.citation_repository.tag_exists", return_value=False),
            patch("app.citation_repository.add_tag") as add_tag,
        ):
            response = self.client.post(
                "/add_tag", data={"tag_name": "  New   Tag  "}
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/tags")
        add_tag.assert_called_once_with("New Tag")

    def test_add_tag_rejects_blank_name(self):
        with (
            patch("util.citation_repository.tag_exists") as tag_exists,
            patch("app.citation_repository.add_tag") as add_tag,
        ):
            response = self.client.post(
                "/add_tag", data={"tag_name": "   "}
            )

        self.assertEqual(response.status_code, 400)
        tag_exists.assert_not_called()
        add_tag.assert_not_called()

    def test_add_tag_rejects_duplicate_name(self):
        duplicate_error = IntegrityError(
            "INSERT INTO tags", {}, Exception("duplicate")
        )
        with (
            patch("util.citation_repository.tag_exists", return_value=False),
            patch(
                "app.citation_repository.add_tag", side_effect=duplicate_error
            ),
        ):
            response = self.client.post(
                "/add_tag", data={"tag_name": "Gradu"}
            )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Tagi on jo olemassa.".encode(), response.data)

    def test_delete_tag_deletes_selected_tag_and_redirects(self):
        with patch("app.citation_repository.delete_tag") as delete_tag:
            response = self.client.post("/delete_tag", data={"tag_id": "1"})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/tags")
        delete_tag.assert_called_once_with("1")

    def test_delete_tag_requires_selection(self):
        with patch("app.citation_repository.delete_tag") as delete_tag:
            response = self.client.post("/delete_tag", data={"tag_id": ""})

        self.assertEqual(response.status_code, 400)
        delete_tag.assert_not_called()


class TestTagValidation(unittest.TestCase):
    @patch("util.citation_repository.tag_exists", return_value=False)
    def test_valid_tag_is_trimmed_and_internal_spaces_are_collapsed(
        self, tag_exists
    ):
        result = validate_tag("  Research   Methods  ")

        self.assertEqual(result, "Research Methods")
        tag_exists.assert_called_once_with("Research Methods")

    @patch("util.citation_repository.tag_exists")
    def test_empty_tag_is_rejected_without_database_lookup(self, tag_exists):
        for value in (None, "", "   "):
            with self.subTest(value=value), self.assertRaisesRegex(
                UserInputError, "Tagin nimi ei voi olla tyhjä."
            ):
                validate_tag(value)

        tag_exists.assert_not_called()

    @patch("util.citation_repository.tag_exists", return_value=True)
    def test_existing_tag_is_rejected(self, tag_exists):
        with self.assertRaisesRegex(UserInputError, "Tagi on jo olemassa."):
            validate_tag("  Research   Methods ")

        tag_exists.assert_called_once_with("Research Methods")
