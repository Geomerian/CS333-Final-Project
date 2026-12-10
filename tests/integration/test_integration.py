import os
import csv
import pytest

from unittest.mock import patch
from sqlalchemy.engine import make_url
from sqlmodel import SQLModel, Session, create_engine, select

import databaseCreator
import searchAttribute

from manageFlashcards import ManageFlashcards
from quizFlashcards import QuizFlashcards
from flashcard import Flashcard


# Configure an isolated PostgreSQL integration database
@pytest.fixture
def test_database(monkeypatch, tmp_path):
    url = os.environ.get("TEST_DATABASE_URL")

    if not url:
        pytest.fail("TEST_DATABASE_URL must be configured")

    parsed_url = make_url(url)

    if (
        parsed_url.database != "flashcard_test"
        or parsed_url.get_backend_name() != "postgresql"
    ):
        pytest.fail("An isolated PostgreSQL test database is required")

    engine = create_engine(url)

    monkeypatch.setattr(databaseCreator, "engine", engine)

    SQLModel.metadata.drop_all(engine)
    databaseCreator.create_db_and_tables()

    csv_path = tmp_path / "integration_data.csv"

    rows = [
        {
            "Nation": "France",
            "Nation Longevity": "843-present",
            "Dynasty": "Bourbon",
            "Dynasty Founded": "1272",
            "Era": "Early Modern",
            "Era Range": "1500-1800",
            "Ruler": "Louis XIV",
            "Reign": "1643-1715",
            "Title": "King",
            "Regions": "Western Europe",
            "Biome": "Temperate Forest"
        },
        {
            "Nation": "England",
            "Nation Longevity": "927-1707",
            "Dynasty": "Tudor",
            "Dynasty Founded": "1485",
            "Era": "Early Modern",
            "Era Range": "1500-1800",
            "Ruler": "Henry VIII",
            "Reign": "1509-1547",
            "Title": "King",
            "Regions": "British Isles",
            "Biome": "Temperate Forest"
        }
    ]

    with open(csv_path, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)

    try:
        databaseCreator.loadDatabase(csv_path)
        yield engine
    finally:
        SQLModel.metadata.drop_all(engine)
        engine.dispose()


# Helper: create a flashcard through the actual application
def create_card(ruler_name, attribute):
    manager = ManageFlashcards()

    with patch.object(manager, "clearScreen"), \
         patch(
             "builtins.input",
             side_effect=[
                 "1", ruler_name, "1", attribute, "n"
             ]
         ):
        manager.createFlashcard()


# Helper: retrieve persisted flashcards
def get_cards(engine):
    with Session(engine) as session:
        return session.exec(
            select(Flashcard).order_by(Flashcard.indexNum)
        ).all()


# IT1: CSV import and historical search integration
def test_csv_import_and_search(test_database):
    with Session(test_database) as session:
        results = searchAttribute.rulerSearch(
            session, "Louis"
        )

        assert len(results) == 1

        ruler, relationship, nation = results[0]

        assert ruler.name == "Louis XIV"
        assert nation.name == "France"
        assert relationship.rulers == ruler.name
        assert relationship.nations == nation.name

        nation_results = searchAttribute.nationSearch(
            session, "England"
        )

        assert len(nation_results) == 1
        assert nation_results[0][0].name == "Henry VIII"

        reign_results = searchAttribute.reignSearch(
            session, "1643"
        )

        assert len(reign_results) == 1
        assert reign_results[0][0].name == "Louis XIV"


# IT2: Search selection and flashcard creation
def test_search_and_create_flashcard(test_database):
    create_card("Louis", "1")

    cards = get_cards(test_database)

    assert len(cards) == 1

    assert cards[0].front == (
        "Identify Title: Louis XIV (1643-1715), France"
    )

    assert cards[0].back == "Title: King"


# IT3: Historical attributes, creation and display
def test_related_attributes_and_display(
    test_database, capsys
):
    create_card("Louis", "6")
    create_card("Louis", "8")

    capsys.readouterr()

    manager = ManageFlashcards()
    manager.displayFlashcards()

    output = capsys.readouterr().out

    assert "Dynasty Founded: 1272" in output
    assert "Location: Western Europe" in output
    assert "Louis XIV" in output


# IT4: Deletion affects subsequent quiz content
def test_delete_card_and_quiz(test_database, capsys):
    create_card("Louis", "1")
    create_card("Henry", "1")

    cards = get_cards(test_database)

    assert len(cards) == 2

    removed_card = cards[0]
    remaining_card = cards[1]

    manager = ManageFlashcards()

    with patch.object(manager, "clearScreen"), \
         patch(
             "builtins.input",
             side_effect=[
                 "1", str(removed_card.indexNum), "n"
             ]
         ):
        manager.deleteFlashcard()

    capsys.readouterr()

    quiz = QuizFlashcards()

    assert quiz.getFlashcardIDs() == [
        remaining_card.indexNum
    ]

    with patch.object(quiz, "clearScreen"), \
         patch("quizFlashcards.random.shuffle"), \
         patch("builtins.input", side_effect=["0"]):
        quiz.quiz()

    output = capsys.readouterr().out

    assert remaining_card.front in output
    assert removed_card.front not in output


# IT5: Created flashcards are usable in a real quiz
def test_create_and_navigate_quiz(
    test_database, capsys
):
    create_card("Louis", "1")
    create_card("Henry", "5")

    cards = get_cards(test_database)

    assert len(cards) == 2

    capsys.readouterr()

    quiz = QuizFlashcards()

    with patch.object(quiz, "clearScreen"), \
         patch(
             "quizFlashcards.random.shuffle",
             side_effect=lambda ids: ids.sort()
         ), patch(
             "builtins.input",
             side_effect=["1", "2", "1", "3", "0"]
         ):
        quiz.quiz()

    output = capsys.readouterr().out

    assert cards[0].front in output
    assert cards[0].back in output
    assert cards[1].front in output
    assert cards[1].back in output

    assert output.count(cards[0].front) == 2


# IT6: Deleting all cards prevents starting a quiz
def test_delete_all_and_empty_quiz(
    test_database, capsys
):
    create_card("Louis", "1")
    create_card("Henry", "5")

    manager = ManageFlashcards()

    with patch.object(manager, "clearScreen"), \
         patch(
             "builtins.input",
             side_effect=["2", ""]
         ):
        manager.deleteFlashcard()

    quiz = QuizFlashcards()

    assert quiz.getFlashcardIDs() == []

    capsys.readouterr()

    quiz.quiz()

    assert (
        "No flashcards found"
        in capsys.readouterr().out
    )