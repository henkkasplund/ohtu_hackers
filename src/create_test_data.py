import util
from config import app
from entities.citation import Citation
from repositories import citation_repository


def create_test_data():
    tag_names = ["SivutustestiA", "SivutustestiB"]
    existing_tags = {tag.name for tag in citation_repository.get_all_tags()}

    for tag_name in tag_names:
        if tag_name not in existing_tags:
            citation_repository.add_tag(tag_name)

    added_count = 0

    for number in range(1, 51):
        citation_key = f"sivutustesti{number:03}"

        if citation_repository.citation_key_exists(citation_key):
            continue

        citation = Citation(
            citation_key=citation_key,
            author=f"Testitekijä {number % 2 + 1}",
            title=f"Sivutustestin kirja {number}",
            year=str(2020 + number % 3),
            reference_type_name="book",
            publisher="Testikustantaja",
            tag=tag_names[(number - 1) % 2],
        )

        util.validate_reference(citation)
        citation_repository.save_book(citation)
        added_count += 1

    print(f"Lisättiin {added_count} testiviitettä.")


if __name__ == "__main__":
    with app.app_context():
        create_test_data()
