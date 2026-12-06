import os
import unittest

from sqlalchemy import text

from config import app, db
from entities.citation import Citation
from repositories.citation_repository import (
    get_all_citations,
    get_citations_by_tag,
    get_citation_by_id,
    save_article,
    save_book,
    save_inproceedings,
    search_citations,
    update_article,
    update_book,
    update_inproceedings,
    count_citations,
)

os.environ["DATABASE_URL"] = "sqlite:///:memory:"


class CitationDatabaseTestCase(unittest.TestCase):
    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()

        db.session.execute(
            text("""
                CREATE TABLE IF NOT EXISTS reference_types (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    display_name TEXT NOT NULL
                )
            """)
        )
        db.session.execute(
            text("""
                CREATE TABLE IF NOT EXISTS citations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    citation_key TEXT UNIQUE NOT NULL,
                    tag TEXT NOT NULL,
                    author TEXT NOT NULL,
                    title TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    publisher TEXT,
                    booktitle TEXT,
                    journal TEXT,
                    volume TEXT,
                    pages TEXT,
                    reference_type_name TEXT NOT NULL,
                    url TEXT,
                    urldate TEXT,
                    comment TEXT
                )
            """)
        )
        db.session.execute(text("DELETE FROM citations"))
        db.session.execute(text("DELETE FROM reference_types"))
        db.session.execute(
            text("""
                INSERT INTO reference_types (name, display_name)
                VALUES
                    ('book', 'Kirja'),
                    ('article', 'Artikkeli'),
                    ('inproceedings', 'Konferenssijulkaisu')
            """)
        )
        db.session.execute(
            text("""
                INSERT INTO citations (
                    citation_key, tag, author, title, year, publisher,
                    reference_type_name, comment
                )
                VALUES
                    ('Jesse08', 'Gradu', 'Roope Ojala', 'PuuSaunat', 2008, 'Otava', 'book', 'Testikommentti'),
                    ('Kalle18', 'Gradu', 'Hessu Tassu', 'Reissumies', 2018, 'Ressu', 'book', NULL),
                    ('Markku97', 'Gradu', 'Väinö Kontti', 'Juusto ja Viini', 1997, 'FineDining', 'book', NULL)
            """)
        )
        db.session.commit()

    def tearDown(self):
        db.session.rollback()
        db.session.remove()
        db.engine.dispose()
        self.app_context.pop()


class TestSearchCitations(CitationDatabaseTestCase):
    def test_search_by_author_case_insensitive_partial_match(self):
        results = search_citations({"query": "roope", "columns": ["author"]})
        keys = [ref.citation_key for ref in results]
        self.assertEqual(keys, ["Jesse08"])
        self.assertTrue(all(isinstance(ref, Citation) for ref in results))

    def test_search_by_single_year_range(self):
        results = search_citations({"year_from": 2008, "year_to": 2008})
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].citation_key, "Jesse08")
        self.assertEqual(results[0].tag, "Gradu")
        self.assertEqual(results[0].author, "Roope Ojala")
        self.assertEqual(results[0].reference_type_display_name, "Kirja")
        self.assertEqual(results[0].comment, "Testikommentti")

    def test_search_by_year_from_only(self):
        results = search_citations({"year_from": 2000})
        self.assertEqual([ref.citation_key for ref in results], ["Kalle18", "Jesse08"])

    def test_search_by_year_to_only(self):
        results = search_citations({"year_to": 2000})
        self.assertEqual([ref.citation_key for ref in results], ["Markku97"])

    def test_search_by_year_range(self):
        results = search_citations({"year_from": 1990, "year_to": 2010})
        self.assertEqual([ref.citation_key for ref in results], ["Markku97", "Jesse08"])

    def test_search_by_query_and_year_range(self):
        columns = ["author"]
        results = search_citations(
            {"query": "Hessu", "columns": columns, "year_from": 2018, "year_to": 2018}
        )
        self.assertEqual([ref.citation_key for ref in results], ["Kalle18"])

        self.assertEqual(
            search_citations({"query": "Hessu", "columns": columns, "year_to": 2010}), []
        )

    def test_search_with_no_filters_returns_all(self):
        results = search_citations()
        self.assertEqual(len(results), 3)

    def test_comments_are_saved_updated_and_returned_for_each_type(self):
        citations = [
            (
                Citation(
                    citation_key="CommentBook",
                    tag="Gradu",
                    author="Book Author",
                    title="Book Title",
                    year="2020",
                    publisher="Publisher",
                    reference_type_name="book",
                    comment="Kirjan kommentti",
                ),
                save_book,
                update_book,
            ),
            (
                Citation(
                    citation_key="CommentArticle",
                    tag="Gradu",
                    author="Article Author",
                    title="Article Title",
                    year="2021",
                    journal="Journal",
                    reference_type_name="article",
                    comment="Artikkelin kommentti",
                ),
                save_article,
                update_article,
            ),
            (
                Citation(
                    citation_key="CommentProceedings",
                    tag="Gradu",
                    author="Proceedings Author",
                    title="Proceedings Title",
                    year="2022",
                    booktitle="Conference",
                    reference_type_name="inproceedings",
                    comment="Konferenssin kommentti",
                ),
                save_inproceedings,
                update_inproceedings,
            ),
        ]

        for citation, save, update in citations:
            with self.subTest(reference_type=citation.reference_type_name):
                save(citation)
                saved = next(
                    reference
                    for reference in get_all_citations()
                    if reference.citation_key == citation.citation_key
                )
                self.assertEqual(saved.comment, citation.comment)

                citation.comment = f"Päivitetty: {citation.comment}"
                update(saved.citation_id, citation)

                self.assertEqual(
                    get_citation_by_id(saved.citation_id).comment,
                    citation.comment,
                )
                self.assertEqual(
                    next(
                        reference
                        for reference in search_citations(
                            {"query": citation.author, "columns": ["author"]}
                        )
                        if reference.citation_key == citation.citation_key
                    ).comment,
                    citation.comment,
                )
                self.assertEqual(
                    next(
                        reference
                        for reference in get_citations_by_tag("Gradu")
                        if reference.citation_key == citation.citation_key
                    ).comment,
                    citation.comment,
                )

    def test_search_by_tag_returns_matching_citations(self):
        db.session.execute(
            text("""
                UPDATE citations
                SET tag = 'Project'
                WHERE citation_key = 'Kalle18'
            """)
        )
        db.session.commit()

        results = get_citations_by_tag("Project")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].citation_key, "Kalle18")
        self.assertEqual(results[0].tag, "Project")
        self.assertEqual(results[0].reference_type_display_name, "Kirja")

    def test_search_by_tag_returns_empty_list_for_unknown_tag(self):
        results = get_citations_by_tag("Unknown")

        self.assertEqual(results, [])


class TestSortCitations(CitationDatabaseTestCase):
    def test_default_order_is_newest_first(self):
        ids = [ref.citation_id for ref in search_citations()]
        self.assertEqual(ids, sorted(ids, reverse=True))

    def test_added_ascending_is_oldest_first(self):
        ids = [ref.citation_id for ref in search_citations(sort="added", order="asc")]
        self.assertEqual(ids, sorted(ids))

    def test_unknown_sort_falls_back_to_added(self):
        ids = [ref.citation_id for ref in search_citations(sort="DROP TABLE")]
        self.assertEqual(ids, sorted(ids, reverse=True))

    def test_sort_by_author_ascending(self):
        authors = [ref.author.lower() for ref in search_citations(sort="author", order="asc")]
        self.assertEqual(authors, sorted(authors))

    def test_sort_by_title_descending(self):
        titles = [ref.title.lower() for ref in search_citations(sort="title", order="desc")]
        self.assertEqual(titles, sorted(titles, reverse=True))


class TestVisibleColumnSearch(CitationDatabaseTestCase):
    def test_visible_title_is_searched(self):
        results = search_citations({"query": "saunat", "columns": ["title"]})
        self.assertEqual([ref.citation_key for ref in results], ["Jesse08"])

    def test_hidden_column_is_not_searched(self):
        results = search_citations({"query": "saunat", "columns": ["author"]})
        self.assertEqual(results, [])

    def test_key_is_always_searched(self):
        results = search_citations({"query": "kalle", "columns": []})
        self.assertEqual([ref.citation_key for ref in results], ["Kalle18"])

    def test_publication_searches_publisher(self):
        results = search_citations({"query": "otava", "columns": ["publication"]})
        self.assertEqual([ref.citation_key for ref in results], ["Jesse08"])

    def test_type_searches_display_name_and_count_matches(self):
        filters = {"query": "kirja", "columns": ["type"]}
        self.assertEqual(len(search_citations(filters)), 3)
        self.assertEqual(count_citations(filters), 3)

    def test_comment_is_searched_only_when_visible(self):
        hidden = search_citations({"query": "testikommentti", "columns": ["author", "title"]})
        self.assertEqual(hidden, [])

        visible = search_citations({"query": "testikommentti", "columns": ["comment"]})
        self.assertEqual([ref.citation_key for ref in visible], ["Jesse08"])

    def test_unknown_column_is_ignored(self):
        results = search_citations({"query": "roope", "columns": ["DROP TABLE"]})
        self.assertEqual(results, [])
