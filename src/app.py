import math

from flask import Response, jsonify, redirect, render_template, request, url_for, make_response
from sqlalchemy.exc import IntegrityError

import util
from bibtex import create_bibtex, create_bibtex_file
from config import app, test_env
from db_helper import reset_db
from doi_import import doi_bp
from repositories import citation_repository

app.register_blueprint(doi_bp)

PAGE_SIZE = 20


def _save_columns(response, columns):
    if request.args.get("columns_set"):
        response.set_cookie(
            "columns", ",".join(columns),
            max_age=60 * 60 * 24 * 365, samesite="Lax",
        )
    return response


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    sort = request.args.get("sort", "added")
    order = util.sort_order(
        sort, request.args.get("order"), request.args.get("flip")
    )
    default_order = util.sort_order(sort, None, False)
    submitted = request.args.getlist("cols") if request.args.get("columns_set") else None
    columns = util.choose_columns(submitted, request.cookies.get("columns"))

    year_from, year_to = util.year_range(
        util.parse_year(request.args.get("year_from")),
        util.parse_year(request.args.get("year_to")),
    )

    filters = {
        "query": query or None,
        "year_from": year_from,
        "year_to": year_to,
        "columns": columns,
    }

    reference_count = citation_repository.count_citations(filters)
    page_count = max(1, math.ceil(reference_count / PAGE_SIZE))

    if page < 1 or page > page_count:
        valid_page = max(1, min(page, page_count))
        response = redirect(url_for(
            "index",
            page=valid_page,
            q=query or None,
            year_from=year_from,
            year_to=year_to,
            sort=sort,
            order=order,
        ))
        return _save_columns(response, columns)

    references = citation_repository.search_citations(
        filters,
        page=page,
        page_size=PAGE_SIZE,
        sort=sort,
        order=order,
    )

    response = make_response(render_template(
        "index.html",
        references=references,
        search_query=query,
        search_year_from=year_from,
        search_year_to=year_to,
        page=page,
        page_count=page_count,
        sort=sort,
        order=order,
        default_order=default_order,
        columns=columns,
        column_labels=util.COLUMN_LABELS,
    ))
    return _save_columns(response, columns)


@app.route("/add_reference", methods=["GET", "POST"])
def add_reference():
    if request.method == "POST":
        reference_type_name = request.form.get("reference_type_name")

        try:
            if reference_type_name == "book":
                book = util.create_book_citation(request.form)
                util.validate_reference(book)
                citation_repository.save_book(book)
            elif reference_type_name == "article":
                article = util.create_article_citation(request.form)
                util.validate_reference(article)
                citation_repository.save_article(article)
            elif reference_type_name == "inproceedings":
                inproceedings = util.create_inproceedings_citation(request.form)
                util.validate_reference(inproceedings)
                citation_repository.save_inproceedings(inproceedings)
            elif reference_type_name == "online":
                online = util.create_online_citation(request.form)
                util.validate_reference(online)
                citation_repository.save_online(online)
            else:
                raise util.UserInputError("Tuntematon viitetyyppi!")
        except util.UserInputError as error:
            return str(error), 400

        return redirect("/")

    tags = citation_repository.get_all_tags()
    reference_types = citation_repository.get_reference_types()
    selected_tag = request.args.get("tag_name")
    if selected_tag not in {tag.name for tag in tags}:
        selected_tag = None
    selected_type = request.args.get("reference_type_name")
    if selected_tag is None and selected_type and tags:
        selected_tag = tags[0].name
    return render_template(
        "add_reference.html",
        reference_types=reference_types,
        selected_tag=selected_tag,
        selected_type=selected_type,
        tags=tags,
    )


@app.route(
    "/references/<int:citation_id>/edit_reference", methods=["GET", "POST"]
)
def edit_existing_reference(citation_id):
    reference = citation_repository.get_citation_by_id(citation_id)

    if reference is None:
        return "Viitettä ei löytynyt.", 404

    if request.method == "POST":
        reference_type_name = request.form.get("reference_type_name")

        try:
            if reference_type_name == "book":
                book = util.create_book_citation(request.form)
                util.validate_reference(book, exclude_citation_id=citation_id)
                citation_repository.update_book(citation_id, book)
            elif reference_type_name == "article":
                article = util.create_article_citation(request.form)
                util.validate_reference(
                    article, exclude_citation_id=citation_id
                )
                citation_repository.update_article(citation_id, article)
            elif reference_type_name == "inproceedings":
                inproceedings = util.create_inproceedings_citation(request.form)
                util.validate_reference(
                    inproceedings, exclude_citation_id=citation_id
                )
                citation_repository.update_inproceedings(
                    citation_id, inproceedings
                )
            elif reference_type_name == "online":
                online = util.create_online_citation(request.form)
                util.validate_reference(online, exclude_citation_id=citation_id)
                citation_repository.update_online(citation_id, online)
            else:
                raise util.UserInputError("Tuntematon viitetyyppi!")
        except util.UserInputError as error:
            return str(error), 400

        return redirect(f"/references/{citation_id}")

    tags = citation_repository.get_all_tags()
    reference_types = citation_repository.get_reference_types()
    return render_template(
        "edit_reference.html",
        reference_types=reference_types,
        selected_type=reference.reference_type_name,
        reference=reference,
        tags=tags,
    )


@app.route("/references/<int:citation_id>")
def show_reference(citation_id):
    reference = citation_repository.get_citation_by_id(citation_id)

    if reference is None:
        return "Viitettä ei löytynyt.", 404

    bibtex = create_bibtex(reference)
    return render_template("reference.html", reference=reference, bibtex=bibtex)


@app.route("/references/<int:citation_id>/delete", methods=["GET", "POST"])
def delete_reference(citation_id):
    reference = citation_repository.get_citation_by_id(citation_id)

    if reference is None:
        return "Viitettä ei löytynyt.", 404

    if request.method == "POST":
        citation_repository.delete_citation(citation_id)
        return redirect("/")

    return render_template("delete_reference.html", reference=reference)


@app.route("/download")
def download_references():
    selected_tag = request.args.get("tag")
    page = request.args.get("page", 1, type=int)
    tags = citation_repository.get_all_tags()

    filters = {"tag": selected_tag}
    reference_count = citation_repository.count_citations(filters)
    page_count = max(1, math.ceil(reference_count / PAGE_SIZE))

    if page < 1 or page > page_count:
        valid_page = max(1, min(page, page_count))
        return redirect(
            url_for(
                "download_references",
                page=valid_page,
                tag=selected_tag or None,
            )
        )

    filters = {"tag": selected_tag}
    references = citation_repository.search_citations(
        filters,
        page=page,
        page_size=PAGE_SIZE,
    )
    bibtex = [create_bibtex(ref) for ref in references]

    return render_template(
        "download.html",
        bibtex=bibtex,
        tags=tags,
        selected_tag=selected_tag,
        page=page,
        page_count=page_count,
    )


@app.route("/tags")
def show_tags():
    tags = citation_repository.get_all_tags()
    return render_template("tags.html", tags=tags)


@app.route("/add_tag", methods=["POST"])
def add_tag():
    try:
        tag_name = util.validate_tag(request.form.get("tag_name"))
        citation_repository.add_tag(tag_name)
    except util.UserInputError as error:
        return str(error), 400
    except IntegrityError:
        return "Tagi on jo olemassa.", 400

    return redirect("/tags")


@app.route("/delete_tag", methods=["POST"])
def delete_tag():
    tag_id = request.form.get("tag_id")
    if not tag_id:
        return "Tagi ei ole valittu.", 400

    citation_repository.delete_tag(tag_id)
    return redirect("/tags")


@app.route("/download/references.bib")
def download_references_bibtex():
    selected_tag = request.args.get("tag")
    references = citation_repository.get_all_citations()
    bibtex_file = create_bibtex_file(references)

    if selected_tag:
        references = citation_repository.get_citations_by_tag(selected_tag)
    else:
        references = citation_repository.get_all_citations()
    bibtex_file = create_bibtex_file(references)
    return Response(
        bibtex_file,
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": "attachment; filename=references.bib"},
    )


@app.route("/toggle_theme", methods=["POST"])
def toggle_theme():
    current = request.cookies.get("theme", "dark")
    response = redirect(util.safe_next_path(request.form.get("next")))
    response.set_cookie(
        "theme",
        util.next_theme(current),
        max_age=60 * 60 * 24 * 365,
        samesite="Lax",
    )
    return response


@app.route("/new_todo")
def new():
    return render_template("new_todo.html")


# testausta varten oleva reitti
if test_env:

    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({"message": "db reset"})
