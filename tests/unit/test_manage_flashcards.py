import pytest
from unittest.mock import patch, MagicMock

import manageFlashcards

from manageFlashcards import ManageFlashcards
from flashcard import Flashcard
from ruler import Ruler
from nation import Nation
from dynasty import Dynasty
from era import Era
from regions import Regions


# Sample historical data
@pytest.fixture
def historical_data():
    ruler = Ruler(
        name="Louis XIV",
        title="King",
        reign="1643-1715",
        dynasty="Bourbon",
        era="Early Modern"
    )

    nation = Nation(
        name="France",
        longevity="843-present"
    )

    return ruler, nation


# Sample flashcards
@pytest.fixture
def flashcards():
    return [
        Flashcard(
            indexNum=1,
            front="Question 1",
            back="Answer 1"
        ),
        Flashcard(
            indexNum=2,
            front="Question 2",
            back="Answer 2"
        )
    ]


# Test screen clearing
def test_clear_screen():
    manager = ManageFlashcards()

    with patch("manageFlashcards.os.system") as mock_system:
        manager.clearScreen()

    expected = (
        "cls" if manageFlashcards.os.name == "nt"
        else "clear"
    )

    mock_system.assert_called_once_with(expected)


# Test retrieving dynasty information
def test_get_dynasty_info():
    manager = ManageFlashcards()
    session = MagicMock()

    dynasty = Dynasty(
        name="Bourbon",
        founded="1272"
    )

    session.exec.return_value.first.return_value = dynasty

    result = manager.getDynastyInfo(session, "Bourbon")

    assert result == ("Bourbon", "1272")
    session.exec.assert_called_once()


# Test a ruler without a dynasty
@pytest.mark.parametrize("dynasty_name", [None, ""])
def test_get_dynasty_info_missing(dynasty_name):
    manager = ManageFlashcards()
    session = MagicMock()

    result = manager.getDynastyInfo(session, dynasty_name)

    assert result == (None, None)
    session.exec.assert_not_called()


# Test retrieving associated regions
def test_get_regions_info():
    manager = ManageFlashcards()
    session = MagicMock()

    regions = [
        Regions(
            location="Western Europe",
            biome="Temperate Forest"
        )
    ]

    session.exec.return_value.all.return_value = regions

    result = manager.getRegionsInfo(session, "Louis XIV")

    assert result == regions
    session.exec.assert_called_once()


# Test creating flashcards for all eight attributes
@pytest.mark.parametrize(
    "choice, label, expected_value",
    [
        ("1", "Title", "King"),
        ("2", "Nation Longevity", "843-present"),
        ("3", "Era Name", "Early Modern"),
        ("4", "Era Range", "1500-1800"),
        ("5", "Dynasty", "Bourbon"),
        ("6", "Dynasty Founded", "1272"),
        ("7", "Biome", "Temperate Forest"),
        ("8", "Location", "Western Europe"),
    ]
)
def test_create_flashcard(
    choice, label, expected_value,
    historical_data, capsys
):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch(
        "manageFlashcards.chooseRuler",
        return_value=historical_data
    ), patch.object(
        manager, "clearScreen"
    ), patch.object(
        manager, "displayFlashcards"
    ), patch.object(
        manager,
        "getDynastyInfo",
        return_value=("Bourbon", "1272")
    ), patch.object(
        manager,
        "getRegionsInfo",
        return_value=[
            Regions(
                location="Western Europe",
                biome="Temperate Forest"
            )
        ]
    ), patch(
        "builtins.input",
        side_effect=[choice, "n"]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.get.return_value = Era(
            eraName="Early Modern",
            eraRange="1500-1800"
        )

        manager.createFlashcard()

    session.add.assert_called_once()
    session.commit.assert_called_once()

    created_card = session.add.call_args.args[0]

    assert isinstance(created_card, Flashcard)

    assert created_card.front == (
        f"Identify {label}: "
        "Louis XIV (1643-1715), France"
    )

    assert created_card.back == (
        f"{label}: {expected_value}"
    )

    session.refresh.assert_called_once_with(created_card)

    assert "Flashcard created" in capsys.readouterr().out


# Test cancelling flashcard creation
def test_create_flashcard_cancel():
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch(
        "manageFlashcards.chooseRuler",
        return_value=None
    ), patch.object(
        manager, "clearScreen"
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        manager.createFlashcard()

    session.add.assert_not_called()
    session.commit.assert_not_called()


# Test invalid attribute selection
def test_create_flashcard_invalid_attribute(
    historical_data, capsys
):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch(
        "manageFlashcards.chooseRuler",
        side_effect=[historical_data, None]
    ), patch.object(
        manager, "clearScreen"
    ), patch(
        "builtins.input",
        return_value="99"
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        manager.createFlashcard()

    session.add.assert_not_called()
    session.commit.assert_not_called()

    assert "Invalid Option" in capsys.readouterr().out


# Test missing dynasty attributes
@pytest.mark.parametrize(
    "choice, label",
    [
        ("5", "Dynasty"),
        ("6", "Dynasty Founded")
    ]
)
def test_create_flashcard_missing_dynasty(
    choice, label, historical_data
):
    manager = ManageFlashcards()

    ruler, nation = historical_data
    ruler.dynasty = None

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch(
        "manageFlashcards.chooseRuler",
        return_value=(ruler, nation)
    ), patch.object(
        manager, "clearScreen"
    ), patch.object(
        manager, "displayFlashcards"
    ), patch(
        "builtins.input",
        side_effect=[choice, "n"]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        manager.createFlashcard()

    card = session.add.call_args.args[0]

    assert card.back == f"{label}: N/A"


# Test creating multiple flashcards
def test_create_multiple_flashcards(
    historical_data, capsys
):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch(
        "manageFlashcards.chooseRuler",
        return_value=historical_data
    ), patch.object(
        manager, "clearScreen"
    ), patch.object(
        manager, "displayFlashcards"
    ), patch(
        "builtins.input",
        side_effect=["1", "invalid", "y", "2", "n"]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        manager.createFlashcard()

    assert session.add.call_count == 2
    assert session.commit.call_count == 2

    cards = [
        call.args[0]
        for call in session.add.call_args_list
    ]

    assert cards[0].back == "Title: King"
    assert cards[1].back == "Nation Longevity: 843-present"

    assert "Invalid Option" in capsys.readouterr().out


# Test displaying an empty collection
def test_display_flashcards_empty(capsys):
    manager = ManageFlashcards()

    with patch("manageFlashcards.Session") as mock_session:
        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = []

        manager.displayFlashcards()

    assert "No flashcards found" in capsys.readouterr().out


# Test displaying stored flashcards
@pytest.mark.parametrize("pause", [True, False])
def test_display_flashcards(flashcards, pause, capsys):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch(
        "builtins.input",
        return_value=""
    ) as mock_input:

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = flashcards

        manager.displayFlashcards(pause=pause)

    output = capsys.readouterr().out

    for card in flashcards:
        assert card.front in output
        assert card.back in output

    if pause:
        mock_input.assert_called_once()
    else:
        mock_input.assert_not_called()


# Test deleting from an empty collection
def test_delete_flashcard_empty(capsys):
    manager = ManageFlashcards()

    with patch("manageFlashcards.Session") as mock_session:
        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = []

        manager.deleteFlashcard()

    session.delete.assert_not_called()
    session.commit.assert_not_called()

    assert "No flashcards to delete" in capsys.readouterr().out


# Test cancelling deletion
def test_delete_flashcard_cancel(flashcards, capsys):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch.object(
        manager, "displayFlashcards"
    ), patch(
        "builtins.input",
        side_effect=["0", ""]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = flashcards

        manager.deleteFlashcard()

    session.delete.assert_not_called()
    session.commit.assert_not_called()

    assert "Deletion cancelled" in capsys.readouterr().out


# Test deleting a single flashcard
def test_delete_single_flashcard(flashcards, capsys):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch.object(
        manager, "displayFlashcards"
    ), patch.object(
        manager, "clearScreen"
    ), patch(
        "builtins.input",
        side_effect=["1", "1", "n"]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = flashcards
        session.get.return_value = flashcards[0]

        manager.deleteFlashcard()

    session.get.assert_called_once_with(Flashcard, 1)
    session.delete.assert_called_once_with(flashcards[0])
    session.commit.assert_called_once()

    assert "successfully deleted" in capsys.readouterr().out


# Test invalid deletion inputs
def test_delete_invalid_input(flashcards, capsys):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch.object(
        manager, "displayFlashcards"
    ), patch.object(
        manager, "clearScreen"
    ), patch(
        "builtins.input",
        side_effect=["9", "1", "abc", "99", "1", "bad", "n"]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = flashcards
        session.get.return_value = flashcards[0]

        manager.deleteFlashcard()

    session.delete.assert_called_once_with(flashcards[0])

    output = capsys.readouterr().out

    assert "Invalid Option" in output
    assert "No flashcard with number 99" in output


# Test deleting all flashcards
def test_delete_all_flashcards(flashcards, capsys):
    manager = ManageFlashcards()

    with patch(
        "manageFlashcards.Session"
    ) as mock_session, patch.object(
        manager, "displayFlashcards"
    ), patch(
        "builtins.input",
        side_effect=["2", ""]
    ):

        session = (
            mock_session.return_value
            .__enter__.return_value
        )

        session.exec.return_value.all.return_value = flashcards

        manager.deleteFlashcard()

    deleted_cards = [
        call.args[0]
        for call in session.delete.call_args_list
    ]

    assert deleted_cards == flashcards
    session.commit.assert_called_once()

    assert (
        "All flashcards have been successfully deleted"
        in capsys.readouterr().out
    )