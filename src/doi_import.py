import json
import re
import urllib.error
import urllib.parse
import urllib.request
from flask import Blueprint, flash, redirect, request, url_for

doi_bp = Blueprint("doi_import", __name__)

def normalize_doi(raw_doi: str) -> str:
    doi = raw_doi.strip()
    for prefix in (
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
        "doi:",
    ):
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):]
            break
    return doi.strip()


def _format_authors(raw_authors: list) -> tuple[str, str]:
    names = []
    for person in raw_authors:
        full_name = f"{person.get('given', '').strip()} {person.get('family', '').strip()}".strip()
        if full_name:
            names.append(full_name)

    first_family = ""
    if raw_authors:
        first_family = re.sub(r"\W+", "", raw_authors[0].get("family", "")).lower()

    return " and ".join(names), first_family


def _extract_year(msg: dict) -> str:
    for date_key in ("published", "published-print", "published-online", "issued"):
        parts = msg.get(date_key, {}).get("date-parts", [])
        if parts and parts[0]:
            return str(parts[0][0])
    return ""


def _map_reference_type(crossref_type: str) -> str:
    if crossref_type in ("book", "monograph", "edited-book", "reference-book"):
        return "book"
    if crossref_type == "proceedings-article":
        return "inproceedings"
    if crossref_type in ("posted-content", "dataset", "web-resource"):
        return "online"
    return "article"


def _format_pages(raw_page: str) -> str:
    pages = raw_page.strip()
    if "-" in pages and "--" not in pages:
        return pages.replace("-", "--")
    return pages


def fetch_doi_metadata(doi: str, timeout: float = 5.0) -> dict:
    encoded = urllib.parse.quote(doi, safe="")
    url = f"https://api.crossref.org/works/{encoded}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "CitationApp/1.0 (mailto:dev@example.com)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    msg = payload.get("message", {})
    author_str, first_family = _format_authors(msg.get("author", []))
    year = _extract_year(msg)
    ref_type = _map_reference_type(msg.get("type", ""))
    titles = msg.get("title", [])
    containers = msg.get("container-title", [])
    container = containers[0].strip() if containers else ""

    return {
        "reference_type_name": ref_type,
        "citation_key": f"{first_family}{year}" if (first_family or year) else "",
        "author": author_str,
        "title": titles[0].strip() if titles else "",
        "year": year,
        "journal": container if ref_type == "article" else "",
        "booktitle": container if ref_type == "inproceedings" else "",
        "publisher": msg.get("publisher", "").strip(),
        "volume": msg.get("volume", "").strip(),
        "pages": _format_pages(msg.get("page", "")),
        "url": msg.get("URL", "").strip() if ref_type == "online" else "",
        "doi": doi,
    }


@doi_bp.route("/import_doi", methods=["POST"])
def import_doi():
    doi = normalize_doi(request.form.get("doi", ""))
    tag_name = request.form.get("tag_name")
    if not doi:
        flash("Syötä kelvollinen DOI-tunniste.", "error")
        return redirect(url_for("add_reference", tag_name=tag_name))

    try:
        meta = fetch_doi_metadata(doi)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            flash("DOI-tunnistetta ei löytynyt.", "error")
        else:
            flash(f"DOI-haku epäonnistui (HTTP {exc.code}).", "error")
        return redirect(url_for("add_reference", tag_name=tag_name))
    except (urllib.error.URLError, TimeoutError, ValueError):
        flash("DOI-palveluun ei saatu yhteyttä.", "error")
        return redirect(url_for("add_reference", tag_name=tag_name))

    query_params = {k: v for k, v in meta.items() if v}
    if tag_name:
        query_params["tag_name"] = tag_name
    query = urllib.parse.urlencode(query_params)
    return redirect(f"{url_for('add_reference')}?{query}")
