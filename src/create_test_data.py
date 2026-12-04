import util
from config import app
from entities.citation import Citation
from repositories import citation_repository


def create_test_data():
    tag_names = ["SivutustestiA", "SivutustestiB"]
    old_keys = {f"sivutustesti{number:03}" for number in range(1, 51)}
    old_keys.update(f"ref{number:02}" for number in range(1, 51))

    for reference in citation_repository.get_all_citations():
        if reference.citation_key in old_keys and reference.tag in tag_names:
            citation_repository.delete_citation(reference.citation_id)

    authors = [
        "Anna Korhonen",
        "Mikko Laine",
        "Sofia Nieminen",
        "Juha Virtanen",
        "Laura Salminen",
    ]
    titles = [
        "Tietokantojen perusteet",
        "Ohjelmistotuotanto käytännössä",
        "Web-sovellusten kehittäminen",
        "Automaattinen ohjelmistotestaus",
        "Käyttöliittymien suunnittelu",
    ]
    reference_types = ["book", "article", "inproceedings", "online"]
    existing_tags = {tag.name for tag in citation_repository.get_all_tags()}

    for tag_name in tag_names:
        if tag_name not in existing_tags:
            citation_repository.add_tag(tag_name)

    added_count = 0

    for number in range(1, 51):
        citation_key = f"ESIM{number:02}"

        if citation_repository.citation_key_exists(citation_key):
            continue

        reference_type = reference_types[(number - 1) % 4]
        citation = Citation(
            citation_key=citation_key,
            author=authors[(number - 1) % 5],
            title=titles[(number - 1) // 10],
            year=str(2020 + number % 3),
            reference_type_name=reference_type,
            tag=tag_names[(number - 1) % 2],
        )

        if reference_type == "book":
            citation.publisher = "Tietokirjakustannus"
            save = citation_repository.save_book
        elif reference_type == "article":
            citation.journal = "Tietojenkäsittelyn tutkimus"
            citation.volume = "12"
            citation.pages = f"{number}-{number + 9}"
            save = citation_repository.save_article
        elif reference_type == "inproceedings":
            citation.booktitle = "Ohjelmistokehityksen tutkimuspäivät"
            save = citation_repository.save_inproceedings
        else:
            citation.url = "https://studies.cs.helsinki.fi/ohtu/"
            citation.urldate = "2026-12-04"
            save = citation_repository.save_online

        util.validate_reference(citation)
        save(citation)
        added_count += 1

    print(f"Lisättiin {added_count} testiviitettä.")


if __name__ == "__main__":
    with app.app_context():
        create_test_data()
