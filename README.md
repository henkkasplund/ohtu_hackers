[![codecov](https://codecov.io/gh/henkkasplund/ohtu_hackers/graph/badge.svg?token=69XX0M8HNY)](https://codecov.io/gh/henkkasplund/ohtu_hackers)

# ohtu_hackers
ohtu 2026 miniproject

## Loppuraportti
[Raportti projektin kulusta](https://github.com/henkkasplund/ohtu_hackers/blob/main/loppuraportti.md)

## Pelisäännöt

[Ryhmän pelisäännöt](pelisaannot.md)

## Backlogit

[Projektin backlogit](https://github.com/users/henkkasplund/projects/1/views/1)

## Testikattavuus
[Testikattavuusraportti (Codecov)](https://codecov.io/gh/henkkasplund/ohtu_hackers)

Kattavuus mitataan vain yksikkötestattavista tiedostoista. Flask-reitit, tietokantakerros ja entiteetit on rajattu pois (`pyproject.toml`, `[tool.coverage.run]`), koska niitä testataan Robot-hyväksymistesteillä.

## Definition of done

- vaatimus analysoitu (käyty läpi daily scrumissa tai chatissä)
- suuniteltu
- ohjelmoitu
- testit tehtynä
- robot testit toimivat
- viety tuotantoympäristöön ja tarkistettu uudelleen, että se toimii

## Sovelluksen käyttöönotto
### Asentaa oikeat riippuvuudet
+ Vain ensimmäisellä kerralla, tai jos asennettu uusi riippuvuus uv add ...
+ uv sync
### Luo tietokannat 
+ uv run python src/db_helper.py
### Käynnistys 
+ uv run flask --app src/index run --port 5001

Tai
+ uv run flask --app src/index run --debug --port 5001

