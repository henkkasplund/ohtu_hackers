# pylint: disable=protected-access
import io
import json
import urllib.error
from unittest.mock import MagicMock, patch

from flask import Flask

import doi_import


def _mock_urlopen_payload(payload: dict):
    raw = json.dumps(payload).encode("utf-8")
    cm = MagicMock()
    cm.__enter__.return_value.read.return_value = raw
    return cm


def _create_client():
    app = Flask(__name__)
    app.secret_key = "test-secret"
    app.register_blueprint(doi_import.doi_bp)

    @app.route("/add_reference")
    def add_reference():
        return "add_reference"

    return app.test_client()


def test_normalize_doi_strips_prefixes_and_whitespace():
    assert doi_import.normalize_doi("  10.1145/3479592  ") == "10.1145/3479592"
    assert doi_import.normalize_doi("https://doi.org/10.1145/3479592") == "10.1145/3479592"
    assert doi_import.normalize_doi("HTTP://DX.DOI.ORG/10.1145/3479592") == "10.1145/3479592"
    assert doi_import.normalize_doi("doi:10.1145/3479592") == "10.1145/3479592"


def test_format_authors_and_empty_cases():
    authors, key_part = doi_import._format_authors([])
    assert authors == ""
    assert key_part == ""

    raw = [
        {"given": "Ada", "family": "Lovelace!"},
        {"given": "", "family": ""},
        {"given": "Grace", "family": "Hopper"},
    ]
    authors, key_part = doi_import._format_authors(raw)
    assert authors == "Ada Lovelace! and Grace Hopper"
    assert key_part == "lovelace"


def test_extract_year_fallback_order_and_missing():
    assert doi_import._extract_year({"published": {"date-parts": [[2024, 5, 1]]}}) == "2024"
    assert doi_import._extract_year({"published-print": {"date-parts": [[2020]]}}) == "2020"
    assert doi_import._extract_year({"published-online": {"date-parts": [[2021]]}}) == "2021"
    assert doi_import._extract_year({"issued": {"date-parts": [[2019]]}}) == "2019"
    assert doi_import._extract_year({"published": {"date-parts": []}}) == ""
    assert doi_import._extract_year({}) == ""


def test_map_reference_type():
    for ctype in ("book", "monograph", "edited-book", "reference-book"):
        assert doi_import._map_reference_type(ctype) == "book"
    assert doi_import._map_reference_type("proceedings-article") == "inproceedings"
    for ctype in ("posted-content", "dataset", "web-resource"):
        assert doi_import._map_reference_type(ctype) == "online"
    assert doi_import._map_reference_type("journal-article") == "article"


def test_format_pages():
    assert doi_import._format_pages("10-25") == "10--25"
    assert doi_import._format_pages("10--25") == "10--25"
    assert doi_import._format_pages(" 42 ") == "42"


def test_fetch_doi_metadata_article_and_empty_optionals():
    payload = {
        "message": {
            "type": "journal-article",
            "title": ["  Test Paper  "],
            "author": [{"given": "Jane", "family": "Doe"}],
            "published": {"date-parts": [[2023]]},
            "container-title": ["  Journal of Tests  "],
            "publisher": " TestPub ",
            "volume": "12",
            "page": "1-9",
        }
    }
    with patch("urllib.request.urlopen", return_value=_mock_urlopen_payload(payload)):
        meta = doi_import.fetch_doi_metadata("10.1000/test")

    assert meta["reference_type_name"] == "article"
    assert meta["citation_key"] == "doe2023"
    assert meta["author"] == "Jane Doe"
    assert meta["title"] == "Test Paper"
    assert meta["year"] == "2023"
    assert meta["journal"] == "Journal of Tests"
    assert meta["booktitle"] == ""
    assert meta["publisher"] == "TestPub"
    assert meta["volume"] == "12"
    assert meta["pages"] == "1--9"
    assert meta["url"] == ""
    assert meta["doi"] == "10.1000/test"


def test_fetch_doi_metadata_inproceedings_and_online_and_minimal():
    conf_payload = {
        "message": {
            "type": "proceedings-article",
            "title": ["Conf Paper"],
            "container-title": ["Conf Proc"],
        }
    }
    with patch("urllib.request.urlopen", return_value=_mock_urlopen_payload(conf_payload)):
        meta = doi_import.fetch_doi_metadata("10.1000/conf")
    assert meta["reference_type_name"] == "inproceedings"
    assert meta["booktitle"] == "Conf Proc"
    assert meta["journal"] == ""
    assert meta["citation_key"] == ""

    online_payload = {
        "message": {
            "type": "dataset",
            "title": [],
            "container-title": [],
            "URL": "https://example.org/data",
        }
    }
    with patch("urllib.request.urlopen", return_value=_mock_urlopen_payload(online_payload)):
        meta = doi_import.fetch_doi_metadata("10.1000/data")
    assert meta["reference_type_name"] == "online"
    assert meta["url"] == "https://example.org/data"
    assert meta["title"] == ""


def test_import_doi_empty_input():
    test_client = _create_client()
    resp = test_client.post("/import_doi", data={"doi": "   "})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/add_reference")


def test_import_doi_success_redirects_with_query():
    test_client = _create_client()
    payload = {
        "message": {
            "type": "journal-article",
            "title": ["Sample Title"],
            "author": [{"given": "Linus", "family": "Torvalds"}],
            "published": {"date-parts": [[1991]]},
            "container-title": ["comp.os.minix"],
        }
    }
    with patch("urllib.request.urlopen", return_value=_mock_urlopen_payload(payload)):
        resp = test_client.post(
            "/import_doi",
            data={"doi": "https://doi.org/10.1000/linux", "tag_name": "Gradu"},
        )

    assert resp.status_code == 302
    assert "/add_reference?" in resp.headers["Location"]
    assert "title=Sample+Title" in resp.headers["Location"]
    assert "tag_name=Gradu" in resp.headers["Location"]


def test_import_doi_http_404_and_other_http_error():
    test_client = _create_client()

    err_404 = urllib.error.HTTPError(
        url="https://api.crossref.org/works/x",
        code=404,
        msg="Not Found",
        hdrs=None,
        fp=io.BytesIO(b""),
    )
    with patch("urllib.request.urlopen", side_effect=err_404):
        resp = test_client.post("/import_doi", data={"doi": "10.1000/missing"})
    assert resp.status_code == 302

    with test_client.session_transaction() as sess:
        flashes = sess.get("_flashes", [])
    assert any("ei löytynyt" in msg for _, msg in flashes)

    err_503 = urllib.error.HTTPError(
        url="https://api.crossref.org/works/x",
        code=503,
        msg="Service Unavailable",
        hdrs=None,
        fp=io.BytesIO(b""),
    )
    with patch("urllib.request.urlopen", side_effect=err_503):
        resp = test_client.post("/import_doi", data={"doi": "10.1000/down"})
    assert resp.status_code == 302

    with test_client.session_transaction() as sess:
        flashes = sess.get("_flashes", [])
    assert any("HTTP 503" in msg for _, msg in flashes)


def test_import_doi_network_and_json_errors():
    test_client = _create_client()
    errors = (
        urllib.error.URLError("offline"),
        TimeoutError("timed out"),
        ValueError("bad json"),
    )
    for exc in errors:
        with patch("urllib.request.urlopen", side_effect=exc):
            resp = test_client.post("/import_doi", data={"doi": "10.1000/err"})
        assert resp.status_code == 302

    with test_client.session_transaction() as sess:
        flashes = sess.get("_flashes", [])
    assert any("yhteyttä" in msg for _, msg in flashes)
