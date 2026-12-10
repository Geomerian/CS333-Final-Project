import pytest
from unittest.mock import patch

import quizFlashcards
from quizFlashcards import QuizFlashcards
from flashcard import Flashcard


# Sample flashcards for unit testing
@pytest.fixture
def flashcards():
    return [
        Flashcard(
            indexNum=1,
            front="Who was Louis XIV?",
            back="King of France"
        ),
        Flashcard(
            indexNum=2,
            front="Who was Henry VIII?",
            back="King of England"
        )
    ]


# Test screen clearing
def test_clear_screen():
    quiz = QuizFlashcards()

    with patch("quizFlashcards.os.system") as mock_system:
        quiz.clearScreen()

    expected = (
        "cls" if quizFlashcards.os.name == "nt"
        else "clear"
    )

    mock_system.assert_called_once_with(expected)


# Test retrieving flashcard IDs
@pytest.mark.parametrize("has_cards", [True, False])
def test_get_flashcard_ids(flashcards, has_cards):
    quiz = QuizFlashcards()

    cards = flashcards if has_cards else []

    with patch("quizFlashcards.Session") as mock_session:
        session = mock_session.return_value.__enter__.return_value
        session.exec.return_value.all.return_value = cards

        result = quiz.getFlashcardIDs()

    expected = [1, 2] if has_cards else []

    assert result == expected
    session.exec.assert_called_once()


# Test retrieving an individual flashcard
def test_get_flashcard(flashcards):
    quiz = QuizFlashcards()

    with patch("quizFlashcards.Session") as mock_session:
        session = mock_session.return_value.__enter__.return_value
        session.get.return_value = flashcards[0]

        result = quiz.getFlashcard(1)

    assert result is flashcards[0]
    session.get.assert_called_once_with(Flashcard, 1)


# Test retrieving a nonexistent flashcard
def test_get_flashcard_missing():
    quiz = QuizFlashcards()

    with patch("quizFlashcards.Session") as mock_session:
        session = mock_session.return_value.__enter__.return_value
        session.get.return_value = None

        result = quiz.getFlashcard(99)

    assert result is None
    session.get.assert_called_once_with(Flashcard, 99)


# Test starting a quiz without flashcards
def test_quiz_empty(capsys):
    quiz = QuizFlashcards()

    with patch.object(
        quiz, "getFlashcardIDs", return_value=[]
    ), patch.object(
        quiz, "getFlashcard"
    ) as mock_get:

        quiz.quiz()

    mock_get.assert_not_called()

    assert "No flashcards found" in capsys.readouterr().out


# Helper function to simulate quiz interactions
def run_quiz(flashcards, choices, capsys):
    quiz = QuizFlashcards()

    card_lookup = {
        card.indexNum: card for card in flashcards
    }

    with patch.object(
        quiz,
        "getFlashcardIDs",
        return_value=list(card_lookup)
    ), patch.object(
        quiz,
        "getFlashcard",
        side_effect=card_lookup.__getitem__
    ) as mock_get, patch.object(
        quiz, "clearScreen"
    ), patch(
        "quizFlashcards.random.shuffle"
    ) as mock_shuffle, patch(
        "builtins.input",
        side_effect=choices
    ):

        quiz.quiz()

    output = capsys.readouterr().out

    return output, mock_get, mock_shuffle


# Test immediately exiting a quiz
def test_quiz_exit(flashcards, capsys):
    output, mock_get, mock_shuffle = run_quiz(
        flashcards, ["0"], capsys
    )

    assert flashcards[0].front in output
    assert "Exiting quiz" in output

    mock_get.assert_called_once_with(1)
    mock_shuffle.assert_called_once()


# Test flipping a flashcard
def test_quiz_flip(flashcards, capsys):
    output, mock_get, _ = run_quiz(
        flashcards, ["1", "0"], capsys
    )

    assert flashcards[0].front in output
    assert flashcards[0].back in output

    assert "Back of Flashcard 1/2" in output
    assert mock_get.call_count == 2


# Test flipping a flashcard back to its front
def test_quiz_flip_twice(flashcards, capsys):
    output, _, _ = run_quiz(
        flashcards, ["1", "1", "0"], capsys
    )

    assert output.count(flashcards[0].front) == 2
    assert output.count(flashcards[0].back) == 1


# Test moving to the next flashcard
def test_quiz_next(flashcards, capsys):
    output, mock_get, _ = run_quiz(
        flashcards, ["2", "0"], capsys
    )

    assert flashcards[0].front in output
    assert flashcards[1].front in output

    requested_ids = [
        call.args[0] for call in mock_get.call_args_list
    ]

    assert requested_ids == [1, 2]


# Test returning to the previous flashcard
def test_quiz_previous(flashcards, capsys):
    output, mock_get, _ = run_quiz(
        flashcards, ["2", "3", "0"], capsys
    )

    requested_ids = [
        call.args[0] for call in mock_get.call_args_list
    ]

    assert requested_ids == [1, 2, 1]
    assert output.count(flashcards[0].front) == 2


# Test attempting to move before the first flashcard
def test_quiz_previous_boundary(flashcards, capsys):
    output, mock_get, _ = run_quiz(
        flashcards, ["3", "0"], capsys
    )

    assert "This is the first flashcard" in output

    requested_ids = [
        call.args[0] for call in mock_get.call_args_list
    ]

    assert requested_ids == [1, 1]


# Test completing the quiz
def test_quiz_completion(flashcards, capsys):
    output, mock_get, _ = run_quiz(
        flashcards, ["2", "2", ""], capsys
    )

    assert "No more flashcards to test" in output
    assert mock_get.call_count == 2


# Test shuffling and resetting quiz navigation
def test_quiz_shuffle(flashcards, capsys):
    output, mock_get, mock_shuffle = run_quiz(
        flashcards, ["2", "4", "0"], capsys
    )

    assert "Flashcards successfully shuffled" in output
    assert mock_shuffle.call_count == 2

    requested_ids = [
        call.args[0] for call in mock_get.call_args_list
    ]

    assert requested_ids == [1, 2, 1]


# Test handling invalid quiz inputs
@pytest.mark.parametrize("invalid_choice", ["abc", "9", ""])
def test_quiz_invalid_input(
    flashcards, invalid_choice, capsys
):
    output, mock_get, _ = run_quiz(
        flashcards, [invalid_choice, "", "0"], capsys
    )

    assert "Invalid choice" in output

    requested_ids = [
        call.args[0] for call in mock_get.call_args_list
    ]

    assert requested_ids == [1, 1]


# Test that moving to the next card resets its visible side
def test_quiz_next_resets_side(flashcards, capsys):
    output, _, _ = run_quiz(
        flashcards, ["1", "2", "0"], capsys
    )

    assert flashcards[0].back in output
    assert flashcards[1].front in output
    assert flashcards[1].back not in output