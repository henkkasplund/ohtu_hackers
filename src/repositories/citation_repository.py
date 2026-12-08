from sqlalchemy import text

from config import db
from entities.citation import Citation

SORT_COLUMNS = {
    "added": "c.id",
    "author": "LOWER(c.author)",
    "title": "LOWER(c.title)",
    "year": "c.year",
}

SEARCH_FIELDS = {
    "author": ["c.author"],
    "title": ["c.title"],
    "publication": ["c.publisher", "c.journal", "c.booktitle", "c.url"],
    "type": ["rt.display_name"],
    "tag": ["c.tag"],
    "comment": ["c.comment"],
}


def set_done(todo_id):
    sql = text("UPDATE todos SET done = TRUE WHERE id = :id")
    db.session.execute(sql, {"id": todo_id})
    db.session.commit()


def create_todo(content):
    sql = text("INSERT INTO todos (content) VALUES (:content)")
    db.session.execute(sql, {"content": content})
    db.session.commit()


def get_reference_types():
    result = db.session.execute(
        text("SELECT id, name, display_name FROM reference_types")
    )
    return result.fetchall()


def get_all_citations():
    result = db.session.execute(
        text("""
            SELECT c.id, c.citation_key, c.tag, c.author, c.title, c.year, c.publisher,
            c.booktitle, c.journal, c.volume, c.pages, c.url, c.urldate,
            c.reference_type_name, c.comment, rt.display_name
            FROM citations c
            JOIN reference_types rt ON c.reference_type_name = rt.name
        """)
    )
    citations = result.fetchall()
    return [
        Citation(
            citation_id=row.id,
            citation_key=row.citation_key,
            tag=row.tag,
            author=row.author,
            title=row.title,
            year=row.year,
            publisher=row.publisher,
            booktitle=row.booktitle,
            journal=row.journal,
            volume=row.volume,
            pages=row.pages,
            url=row.url,
            urldate=row.urldate,
            reference_type_name=row.reference_type_name,
            reference_type_display_name=row.display_name,
            comment=row.comment,
        )
        for row in citations
    ]


def save_book(book):
    sql = text("""
        INSERT INTO citations (
            citation_key, tag, author, title, year, publisher,
            reference_type_name, comment
        )
        VALUES (
            :citation_key, :tag, :author, :title, :year, :publisher,
            :reference_type_name, :comment
        )
    """)
    db.session.execute(
        sql,
        {
            "citation_key": book.citation_key,
            "tag": book.tag,
            "author": book.author,
            "title": book.title,
            "year": int(book.year),
            "publisher": book.publisher,
            "reference_type_name": book.reference_type_name,
            "comment": book.comment,
        },
    )
    db.session.commit()


def save_article(article):
    sql = text("""
        INSERT INTO citations (
            citation_key, tag, author, title, year,
            journal, volume, pages, reference_type_name, comment
        )
        VALUES (
            :citation_key, :tag, :author, :title, :year,
            :journal, :volume, :pages, :reference_type_name, :comment
        )
    """)
    db.session.execute(
        sql,
        {
            "citation_key": article.citation_key,
            "tag": article.tag,
            "author": article.author,
            "title": article.title,
            "year": int(article.year),
            "journal": article.journal,
            "volume": article.volume,
            "pages": article.pages,
            "reference_type_name": article.reference_type_name,
            "comment": article.comment,
        },
    )
    db.session.commit()


def save_inproceedings(inproceedings):
    sql = text("""
        INSERT INTO citations (
            citation_key, tag, author, title, year,
            booktitle, reference_type_name, comment
        )
        VALUES (
            :citation_key, :tag, :author, :title, :year,
            :booktitle, :reference_type_name, :comment
        )
    """)
    db.session.execute(
        sql,
        {
            "citation_key": inproceedings.citation_key,
            "tag": inproceedings.tag,
            "author": inproceedings.author,
            "title": inproceedings.title,
            "year": int(inproceedings.year),
            "booktitle": inproceedings.booktitle,
            "reference_type_name": inproceedings.reference_type_name,
            "comment": inproceedings.comment,
        },
    )
    db.session.commit()


def save_online(online):
    sql = text("""
        INSERT INTO citations (
            citation_key, tag, author, title, year, url, urldate,
            reference_type_name, comment
        )
        VALUES (
            :citation_key, :tag, :author, :title, :year, :url, :urldate,
            :reference_type_name, :comment
        )
    """)
    db.session.execute(
        sql,
        {
            "citation_key": online.citation_key,
            "tag": online.tag,
            "author": online.author,
            "title": online.title,
            "year": int(online.year),
            "url": online.url,
            "urldate": online.urldate,
            "reference_type_name": online.reference_type_name,
            "comment": online.comment,
        },
    )
    db.session.commit()


def citation_key_exists(citation_key):
    sql = text("SELECT 1 FROM citations WHERE citation_key = :citation_key")
    result = db.session.execute(sql, {"citation_key": citation_key}).fetchone()
    return result is not None


def citation_key_exists_except(citation_key, citation_id):
    sql = text("""
        SELECT 1 FROM citations
        WHERE citation_key = :citation_key AND id != :citation_id
    """)
    result = db.session.execute(
        sql,
        {"citation_key": citation_key, "citation_id": citation_id},
    ).fetchone()
    return result is not None


def get_citation_by_id(citation_id):
    sql = text("""
        SELECT c.id, c.citation_key, c.tag, c.author, c.title, c.year, c.publisher,
               c.booktitle, c.journal, c.volume, c.pages, c.url, c.urldate,
               c.reference_type_name, c.comment, rt.display_name
        FROM citations c
        JOIN reference_types rt ON c.reference_type_name = rt.name
        WHERE c.id = :id
    """)
    row = db.session.execute(sql, {"id": citation_id}).fetchone()

    if row is None:
        return None

    return Citation(
        citation_id=row.id,
        citation_key=row.citation_key,
        tag=row.tag,
        author=row.author,
        title=row.title,
        year=row.year,
        publisher=row.publisher,
        booktitle=row.booktitle,
        journal=row.journal,
        volume=row.volume,
        pages=row.pages,
        url=row.url,
        urldate=row.urldate,
        reference_type_name=row.reference_type_name,
        reference_type_display_name=row.display_name,
        comment=row.comment,
    )


def update_book(citation_id, book):
    sql = text("""
        UPDATE citations
        SET citation_key = :citation_key,
            tag = :tag,
            author = :author,
            title = :title,
            year = :year,
            publisher = :publisher,
            reference_type_name = :reference_type_name,
            comment = :comment
        WHERE id = :citation_id
    """)
    db.session.execute(
        sql,
        {
            "citation_id": citation_id,
            "citation_key": book.citation_key,
            "tag": book.tag,
            "author": book.author,
            "title": book.title,
            "year": int(book.year),
            "publisher": book.publisher,
            "reference_type_name": book.reference_type_name,
            "comment": book.comment,
        },
    )
    db.session.commit()


def update_article(citation_id, article):
    sql = text("""
        UPDATE citations
        SET citation_key = :citation_key,
            tag = :tag,
            author = :author,
            title = :title,
            year = :year,
            journal = :journal,
            volume = :volume,
            pages = :pages,
            reference_type_name = :reference_type_name,
            comment = :comment
        WHERE id = :citation_id
    """)
    db.session.execute(
        sql,
        {
            "citation_id": citation_id,
            "citation_key": article.citation_key,
            "tag": article.tag,
            "author": article.author,
            "title": article.title,
            "year": int(article.year),
            "journal": article.journal,
            "volume": article.volume,
            "pages": article.pages,
            "reference_type_name": article.reference_type_name,
            "comment": article.comment,
        },
    )
    db.session.commit()


def update_inproceedings(citation_id, inproceedings):
    sql = text("""
        UPDATE citations
        SET citation_key = :citation_key,
            tag = :tag,
            author = :author,
            title = :title,
            year = :year,
            booktitle = :booktitle,
            reference_type_name = :reference_type_name,
            comment = :comment
        WHERE id = :citation_id
    """)
    db.session.execute(
        sql,
        {
            "citation_id": citation_id,
            "citation_key": inproceedings.citation_key,
            "tag": inproceedings.tag,
            "author": inproceedings.author,
            "title": inproceedings.title,
            "year": int(inproceedings.year),
            "booktitle": inproceedings.booktitle,
            "reference_type_name": inproceedings.reference_type_name,
            "comment": inproceedings.comment,
        },
    )
    db.session.commit()


def update_online(citation_id, online):
    sql = text("""
        UPDATE citations
        SET citation_key = :citation_key,
            tag = :tag,
            author = :author,
            title = :title,
            year = :year,
            url = :url,
            urldate = :urldate,
            reference_type_name = :reference_type_name,
            comment = :comment
        WHERE id = :citation_id
    """)
    db.session.execute(
        sql,
        {
            "citation_id": citation_id,
            "citation_key": online.citation_key,
            "tag": online.tag,
            "author": online.author,
            "title": online.title,
            "year": int(online.year),
            "url": online.url,
            "urldate": online.urldate,
            "reference_type_name": online.reference_type_name,
            "comment": online.comment,
        },
    )
    db.session.commit()


def delete_citation(citation_id):
    sql = text("DELETE FROM citations WHERE id = :id")
    db.session.execute(sql, {"id": citation_id})
    db.session.commit()


def add_tag(tag_name):
    sql = text("INSERT INTO tags (name) VALUES (:name)")
    db.session.execute(sql, {"name": tag_name})
    db.session.commit()


def tag_exists(tag_name):
    sql = text("SELECT EXISTS(SELECT 1 FROM tags WHERE name = :name)")
    return db.session.execute(sql, {"name": tag_name}).scalar()


def get_all_tags():
    sql = text("SELECT id, name FROM tags")
    return db.session.execute(sql).fetchall()


def _build_filters(filters):
    conditions = []
    params = {}

    query = filters.get("query")
    if query:
        fields = ["c.citation_key"]
        for column in filters.get("columns", []):
            fields.extend(SEARCH_FIELDS.get(column, []))
        likes = [f"LOWER({field}) LIKE :query" for field in fields]
        conditions.append("(" + " OR ".join(likes) + ")")
        params["query"] = f"%{query.strip().lower()}%"

    year_from = filters.get("year_from")
    if year_from is not None:
        conditions.append("c.year >= :year_from")
        params["year_from"] = year_from

    year_to = filters.get("year_to")
    if year_to is not None:
        conditions.append("c.year <= :year_to")
        params["year_to"] = year_to

    tag = filters.get("tag")
    if tag:
        conditions.append("c.tag = :tag")
        params["tag"] = tag

    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    return where_clause, params


def search_citations(filters=None, sort="added", order="desc", page=1, page_size=None):
    where_clause, params = _build_filters(filters or {})
    column = SORT_COLUMNS.get(sort, SORT_COLUMNS["added"])
    direction = "ASC" if order == "asc" else "DESC"
    order_by = f"{column} {direction}, c.id DESC"

    pagination_clause = ""
    if page_size is not None:
        pagination_clause = "LIMIT :limit OFFSET :offset"
        params["limit"] = page_size
        params["offset"] = page_size * (page - 1)

    sql = text(f"""
        SELECT c.id, c.citation_key, c.tag, c.author, c.title, c.year, c.publisher,
        c.booktitle, c.journal, c.volume, c.pages, c.url, c.urldate,
        c.reference_type_name, c.comment, rt.display_name
        FROM citations c
        JOIN reference_types rt ON c.reference_type_name = rt.name
        {where_clause}
        ORDER BY {order_by}
        {pagination_clause}
    """)

    citations = db.session.execute(sql, params).fetchall()
    return [
        Citation(
            citation_id=row.id,
            citation_key=row.citation_key,
            tag=row.tag,
            author=row.author,
            title=row.title,
            year=row.year,
            publisher=row.publisher,
            booktitle=row.booktitle,
            journal=row.journal,
            volume=row.volume,
            pages=row.pages,
            url=row.url,
            urldate=row.urldate,
            reference_type_name=row.reference_type_name,
            reference_type_display_name=row.display_name,
            comment=row.comment,
        )
        for row in citations
    ]


def get_citations_by_tag(tag_name):
    sql = text("""
        SELECT c.id, c.citation_key, c.tag, c.author, c.title, c.year, c.publisher,
               c.booktitle, c.journal, c.volume, c.pages, c.url, c.urldate,
                c.reference_type_name, c.comment, rt.display_name
        FROM citations c
        JOIN reference_types rt ON c.reference_type_name = rt.name
        WHERE c.tag = :tag_name
        ORDER BY c.id DESC
    """)
    citations = db.session.execute(sql, {"tag_name": tag_name}).fetchall()
    return [
        Citation(
            citation_id=row.id,
            citation_key=row.citation_key,
            tag=row.tag,
            author=row.author,
            title=row.title,
            year=row.year,
            publisher=row.publisher,
            booktitle=row.booktitle,
            journal=row.journal,
            volume=row.volume,
            pages=row.pages,
            url=row.url,
            urldate=row.urldate,
            reference_type_name=row.reference_type_name,
            reference_type_display_name=row.display_name,
            comment=row.comment,
        )
        for row in citations
    ]


def count_citations(filters=None):
    where_clause, params = _build_filters(filters or {})

    sql = text(f"""
        SELECT COUNT(*)
        FROM citations c
        JOIN reference_types rt ON c.reference_type_name = rt.name
        {where_clause}
    """)

    return int(db.session.execute(sql, params).scalar_one())


def delete_tag(tag_id):
    sql = text("DELETE FROM tags WHERE id = :id")
    db.session.execute(sql, {"id": tag_id})
    db.session.commit()
