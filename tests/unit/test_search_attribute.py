import pytest
from unittest.mock import patch, MagicMock

import searchAttribute
from ruler import Ruler
from rulerInt import RulerInt
from nation import Nation


# Sample historical data for unit testing
@pytest.fixture
def search_results():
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

    ruler_link = RulerInt(
        rulers=ruler.name,
        reigns=ruler.reign,
        nations=nation.name
    )

    return [(ruler, ruler_link, nation)]


# Test database search functions
@pytest.mark.parametrize(
    "search_function, query, expected_column",
    [
        (searchAttribute.rulerSearch, "Louis", "ruler.name"),
        (searchAttribute.nationSearch, "France", "nation.name"),
        (searchAttribute.reignSearch, "1643", "ruler.reign"),
    ]
)
def test_search_functions(
    search_function, query, expected_column, search_results
):
    session = MagicMock()
    session.exec.return_value.all.return_value = search_results

    result = search_function(session, query)

    assert result == search_results
    session.exec.assert_called_once()

    statement = session.exec.call_args.args[0]
    condition = statement.whereclause

    assert str(condition.left) == expected_column
    assert condition.right.value == f"%{query}%"


# Test selecting a valid search result
def test_choose_from_results_valid(search_results):
    with patch("builtins.input", return_value="1"):
        result = searchAttribute.chooseFromResults(search_results)

    assert result == (
        search_results[0][0],
        search_results[0][2]
    )


# Test an empty set of search results
def test_choose_from_results_empty(capsys):
    result = searchAttribute.chooseFromResults([])

    assert result is None
    assert "No matches found" in capsys.readouterr().out


# Test cancelling result selection
def test_choose_from_results_cancel(search_results):
    with patch("builtins.input", return_value="0"):
        result = searchAttribute.chooseFromResults(search_results)

    assert result is None


# Test invalid selection followed by valid selection
@pytest.mark.parametrize("invalid_choice", ["abc", "99", "-1", ""])
def test_choose_from_results_invalid(
    invalid_choice, search_results, capsys
):
    with patch(
        "builtins.input",
        side_effect=[invalid_choice, "1"]
    ):
        result = searchAttribute.chooseFromResults(search_results)

    assert result == (
        search_results[0][0],
        search_results[0][2]
    )

    assert "invalid choice" in capsys.readouterr().out.lower()


# Test routing to the correct search function
@pytest.mark.parametrize(
    "choice, function_name",
    [
        ("1", "rulerSearch"),
        ("2", "nationSearch"),
        ("3", "reignSearch"),
    ]
)
def test_get_search_choice(
    choice, function_name, search_results
):
    session = MagicMock()

    selected = (
        search_results[0][0],
        search_results[0][2]
    )

    with patch(
        "builtins.input",
        side_effect=[choice, "query"]
    ), patch(
        f"searchAttribute.{function_name}",
        return_value=search_results
    ) as mock_search, patch(
        "searchAttribute.chooseFromResults",
        return_value=selected
    ) as mock_choose:

        result = searchAttribute.getSearchChoice(session)

    mock_search.assert_called_once_with(session, "query")
    mock_choose.assert_called_once_with(search_results)
    assert result == selected


# Test an invalid search option followed by cancellation
def test_get_search_choice_invalid(capsys):
    session = MagicMock()

    with patch(
        "builtins.input",
        side_effect=["9", "1", "Louis", "n"]
    ), patch(
        "searchAttribute.rulerSearch",
        return_value=[]
    ), patch(
        "searchAttribute.chooseFromResults",
        return_value=None
    ):
        result = searchAttribute.getSearchChoice(session)

    assert result is None
    assert "Invalid Choice" in capsys.readouterr().out


# Test retrying an unsuccessful search
def test_get_search_choice_retry(search_results):
    session = MagicMock()

    selected = (
        search_results[0][0],
        search_results[0][2]
    )

    with patch(
        "builtins.input",
        side_effect=["1", "Unknown", "y", "1", "Louis"]
    ), patch(
        "searchAttribute.rulerSearch",
        side_effect=[[], search_results]
    ) as mock_search, patch(
        "searchAttribute.chooseFromResults",
        side_effect=[None, selected]
    ):
        result = searchAttribute.getSearchChoice(session)

    assert result == selected
    assert mock_search.call_count == 2


# Test successfully choosing a ruler
def test_choose_ruler_success(search_results, capsys):
    session = MagicMock()

    selected = (
        search_results[0][0],
        search_results[0][2]
    )

    with patch(
        "searchAttribute.getSearchChoice",
        return_value=selected
    ) as mock_choice:
        result = searchAttribute.chooseRuler(session)

    mock_choice.assert_called_once_with(session)
    assert result == selected

    output = capsys.readouterr().out
    assert "Louis XIV" in output
    assert "France" in output


# Test cancelling ruler selection
def test_choose_ruler_cancel(capsys):
    session = MagicMock()

    with patch(
        "searchAttribute.getSearchChoice",
        return_value=None
    ):
        result = searchAttribute.chooseRuler(session)

    assert result is None
    assert "No ruler selected" in capsys.readouterr().out