import re
from datetime import datetime
from urllib.parse import urlparse

from entities.citation import Citation
from repositories import citation_repository


COLUMN_LABELS = {
    "author": "Kirjoittaja",
    "title": "Otsikko",
    "year": "Vuosi",
    "publication": "Julkaisu",
    "type": "Tyyppi",
    "tag": "Tagi",
    "comment": "Kommentti",
}
DEFAULT_COLUMNS = ["author", "title", "year", "publication", "type", "tag"]


class UserInputError(Exception):
    pass


def validate_tag(tag_name):
    if not tag_name or not tag_name.strip():
        raise UserInputError("Tagin nimi ei voi olla tyhjä.")

    tag_name = " ".join(tag_name.split())
    if citation_repository.tag_exists(tag_name):
        raise UserInputError("Tagi on jo olemassa.")

    return tag_name


def validate_todo(content):
    if len(content) < 5:
        raise UserInputError("Todo content length must be greater than 4")

    if len(content) > 100:
        raise UserInputError("Todo content length must be smaller than 100")


def create_book_citation(form_data):
    citation_key = form_data.get("citation_key", "").strip()
    tag = form_data.get("tag_name", "").strip()
    author = form_data.get("author", "").strip()
    title = form_data.get("title", "").strip()
    year = form_data.get("year", "").strip()
    publisher = form_data.get("publisher", "").strip()
    comment = form_data.get("comment", "").strip()

    return Citation(
        citation_key=citation_key,
        tag=tag,
        author=author,
        title=title,
        year=year,
        reference_type_name="book",
        publisher=publisher,
        comment=comment,
    )


def create_article_citation(form_data):
    citation_key = form_data.get("citation_key", "").strip()
    tag = form_data.get("tag_name", "").strip()
    author = form_data.get("author", "").strip()
    title = form_data.get("title", "").strip()
    year = form_data.get("year", "").strip()
    journal = form_data.get("journal", "").strip()
    volume = form_data.get("volume", "").strip()
    pages = form_data.get("pages", "").strip()
    comment = form_data.get("comment", "").strip()

    return Citation(
        citation_key=citation_key,
        tag=tag,
        author=author,
        title=title,
        year=year,
        reference_type_name="article",
        journal=journal,
        volume=volume,
        pages=pages,
        comment=comment,
    )


def create_inproceedings_citation(form_data):
    citation_key = form_data.get("citation_key", "").strip()
    tag = form_data.get("tag_name", "").strip()
    author = form_data.get("author", "").strip()
    title = form_data.get("title", "").strip()
    year = form_data.get("year", "").strip()
    booktitle = form_data.get("booktitle", "").strip()
    comment = form_data.get("comment", "").strip()

    return Citation(
        citation_key=citation_key,
        tag=tag,
        author=author,
        title=title,
        year=year,
        reference_type_name="inproceedings",
        booktitle=booktitle,
        comment=comment,
    )


def create_online_citation(form_data):
    citation_key = form_data.get("citation_key", "").strip()
    tag = form_data.get("tag_name", "").strip()
    author = form_data.get("author", "").strip()
    title = form_data.get("title", "").strip()
    year = form_data.get("year", "").strip()
    url = form_data.get("url", "").strip()
    urldate = form_data.get("urldate", "").strip()
    comment = form_data.get("comment", "").strip()

    return Citation(
        citation_key=citation_key,
        tag=tag,
        author=author,
        title=title,
        year=year,
        reference_type_name="online",
        url=url,
        urldate=urldate,
        comment=comment,
    )


def validate_volume_and_pages(citation):
    if citation.volume and (
        not citation.volume.isdecimal() or int(citation.volume) <= 0
    ):
        raise UserInputError(
            "Vuosikerran täytyy olla positiivinen kokonaisluku!"
        )

    if (
        citation.pages
        and re.fullmatch(r"[0-9]+(-{1,2}[0-9]+)?", citation.pages) is None
    ):
        raise UserInputError(
            "Anna sivunumero tai sivuväli (esim. 38 tai 38-46)!"
        )


def validate_comment(comment):
    if not comment:
        return
    if len(comment) > 200:
        raise UserInputError("Kommentin pituus ei saa ylittää 200 merkkiä!")
    if len(comment.splitlines()) > 4:
        raise UserInputError("Kommentti ei saa ylittää 4 riviä!")


def validate_online_url(citation):
    parsed_url = urlparse(citation.url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise UserInputError(
            "URL-osoitteen täytyy olla http- tai https-osoite!"
        )


# pylint: disable=duplicate-code
def validate_reference(citation, exclude_citation_id=None):
    reference_requirements = {
        "book": (
            (
                "citation_key",
                "tag",
                "author",
                "title",
                "year",
                "publisher",
            ),
            "Kaikki kirjan kentät ovat pakollisia!",
        ),
        "article": (
            (
                "citation_key",
                "tag",
                "author",
                "title",
                "journal",
                "year",
            ),
            "Artikkelin avain, tekijä, otsikko, lehti ja vuosi ovat pakollisia!",
        ),
        "inproceedings": (
            (
                "citation_key",
                "tag",
                "author",
                "title",
                "booktitle",
                "year",
            ),
            "Konferenssiviitteen kaikki kentät ovat pakollisia!",
        ),
        "online": (
            (
                "citation_key",
                "tag",
                "author",
                "title",
                "year",
                "url",
                "urldate",
            ),
            "Verkkoviitteen kaikki kentät ovat pakollisia!",
        ),
    }
    requirements = reference_requirements.get(citation.reference_type_name)
    if requirements is None:
        raise UserInputError("Tuntematon viitetyyppi!")
    required_fields = [getattr(citation, field) for field in requirements[0]]
    missing_fields_message = requirements[1]

    for value in required_fields:
        if not value or not value.strip():
            raise UserInputError(missing_fields_message)

    current_year = datetime.now().year
    if not citation.year.isdigit() or not (
        1 <= int(citation.year) <= current_year
    ):
        raise UserInputError(
            f"Vuoden täytyy olla kokonaisluku väliltä 1–{current_year}"
        )

    type_validators = {
        "article": validate_volume_and_pages,
        "online": validate_online_url,
    }
    type_validator = type_validators.get(citation.reference_type_name)
    if type_validator:
        type_validator(citation)

    if exclude_citation_id is None:
        duplicate_exists = citation_repository.citation_key_exists(
            citation.citation_key
        )
    else:
        duplicate_exists = citation_repository.citation_key_exists_except(
            citation.citation_key,
            exclude_citation_id,
        )

    if duplicate_exists:
        raise UserInputError(
            f"Viiteavain '{citation.citation_key}' on jo käytössä!"
        )
    validate_comment(citation.comment)
# pylint: enable=duplicate-code


def next_theme(current):
    return "dark" if current == "light" else "light"


def safe_next_path(path):
    if path and path.startswith("/") and not path.startswith("//") and "\\" not in path:
        return path
    return "/"


def sort_order(sort, order, flip):
    if order not in ("asc", "desc"):
        order = "desc" if sort == "added" else "asc"
    if flip:
        order = "asc" if order == "desc" else "desc"
    return order


def get_columns(selected):
    columns = [column for column in COLUMN_LABELS if column in selected]
    return columns if columns else list(DEFAULT_COLUMNS)


def choose_columns(submitted, cookie_value):
    if submitted is not None:
        return get_columns(submitted)
    return get_columns((cookie_value or "").split(","))

def parse_year(value):
    value = (value or "").strip()
    return int(value) if value.isdigit() else None


def year_range(year_from, year_to):
    if year_from is not None and year_to is not None and year_from > year_to:
        return year_to, year_from
    return year_from, year_to
