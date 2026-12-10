import pytest
from unittest.mock import patch

import main


# Test valid menu inputs
@pytest.mark.parametrize("choice", ["0", "1", "2", "3", "4"])
def test_menu_valid_input(choice):
    with patch("main.clearScreen"), \
         patch("builtins.input", return_value=choice):

        assert main.menu() == choice


# Test invalid menu inputs
@pytest.mark.parametrize("choice", ["abc", "", "-1", "1.5"])
def test_menu_invalid_input(choice, capsys):
    with patch("main.clearScreen"), \
         patch("builtins.input", return_value=choice):

        result = main.menu()

    assert result is None
    assert "Invalid choice" in capsys.readouterr().out


# Test screen clearing
def test_clear_screen():
    with patch("main.os.system") as mock_system:
        main.clearScreen()

    expected = "cls" if main.os.name == "nt" else "clear"
    mock_system.assert_called_once_with(expected)


# Test application initialization and termination
def test_main_initialization_and_exit(capsys):
    with patch("main.databaseCreator.create_db_and_tables") as mock_create, \
         patch("main.databaseCreator.loadDatabase") as mock_load, \
         patch("main.menu", return_value="0"):

        main.main()

    mock_create.assert_called_once()
    mock_load.assert_called_once_with("database.csv")

    assert "Exiting Program" in capsys.readouterr().out


# Test main menu routing
def test_main_menu_routing():
    with patch("main.databaseCreator.create_db_and_tables"), \
         patch("main.databaseCreator.loadDatabase"), \
         patch("main.ManageFlashcards") as mock_manager, \
         patch("main.QuizFlashcards") as mock_quiz, \
         patch("main.menu", side_effect=["1", "2", "3", "4", "0"]):

        main.main()

    manager = mock_manager.return_value
    quiz = mock_quiz.return_value

    manager.createFlashcard.assert_called_once()
    manager.deleteFlashcard.assert_called_once()
    quiz.quiz.assert_called_once()
    manager.displayFlashcards.assert_called_once_with(pause=True)


# Test invalid main menu options
@pytest.mark.parametrize("choice", [None, "5", "99"])
def test_main_invalid_option(choice, capsys):
    with patch("main.databaseCreator.create_db_and_tables"), \
         patch("main.databaseCreator.loadDatabase"), \
         patch("main.menu", side_effect=[choice, "0"]):

        main.main()

    assert "Invalid Option" in capsys.readouterr().out