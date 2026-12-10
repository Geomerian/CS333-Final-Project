import csv
import pytest

from unittest.mock import patch, MagicMock, call

import databaseCreator

from nation import Nation
from dynasty import Dynasty
from era import Era
from ruler import Ruler
from rulerInt import RulerInt
from regions import Regions
from regionsInt import RegionsInt


# Test database table initialization
def test_create_db_and_tables():
    with patch(
        "databaseCreator.SQLModel.metadata.create_all"
    ) as mock_create:

        databaseCreator.create_db_and_tables()

    mock_create.assert_called_once_with(
        databaseCreator.engine
    )


# Test retrieving an existing record
def test_get_or_create_existing():
    session = MagicMock()

    existing_nation = Nation(
        name="France",
        longevity="843-present"
    )

    session.exec.return_value.first.return_value = (
        existing_nation
    )

    result = databaseCreator.get_or_create(
        session,
        Nation,
        name="France",
        longevity="843-present"
    )

    assert result is existing_nation

    session.exec.assert_called_once()
    session.add.assert_not_called()
    session.commit.assert_not_called()
    session.refresh.assert_not_called()


# Test creating a new record
def test_get_or_create_new():
    session = MagicMock()

    session.exec.return_value.first.return_value = None

    result = databaseCreator.get_or_create(
        session,
        Nation,
        name="France",
        longevity="843-present"
    )

    assert isinstance(result, Nation)
    assert result.name == "France"
    assert result.longevity == "843-present"

    session.add.assert_called_once_with(result)
    session.commit.assert_called_once()
    session.refresh.assert_called_once_with(result)


# Test constructing a composite primary key query
def test_get_or_create_composite_key():
    session = MagicMock()

    session.exec.return_value.first.return_value = None

    result = databaseCreator.get_or_create(
        session,
        RulerInt,
        rulers="Louis XIV",
        reigns="1643-1715",
        nations="France"
    )

    assert result.rulers == "Louis XIV"
    assert result.reigns == "1643-1715"
    assert result.nations == "France"

    statement = session.exec.call_args.args[0]

    conditions = {
        str(condition.left): condition.right.value
        for condition in statement.whereclause.clauses
    }

    assert conditions == {
        "rulerint.rulers": "Louis XIV",
        "rulerint.reigns": "1643-1715",
        "rulerint.nations": "France"
    }

    session.add.assert_called_once_with(result)
    session.commit.assert_called_once()


# Sample historical CSV data
@pytest.fixture
def historical_row():
    return {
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
    }


# Helper function to create a temporary CSV file
def write_test_csv(tmp_path, row):
    csv_path = tmp_path / "historical_test.csv"

    with open(csv_path, "w", newline="") as csvfile:
        writer = csv.DictWriter(
            csvfile,
            fieldnames=list(row.keys())
        )

        writer.writeheader()
        writer.writerow(row)

    return csv_path


# Test loading historical data with and without a dynasty
@pytest.mark.parametrize("has_dynasty", [True, False])
def test_load_database(
    tmp_path, historical_row, has_dynasty
):
    row = historical_row.copy()

    if not has_dynasty:
        row["Dynasty"] = ""
        row["Dynasty Founded"] = ""

    csv_path = write_test_csv(tmp_path, row)

    # Simulate get_or_create without database operations
    def create_model(session, model, **kwargs):
        return model(**kwargs)

    with patch(
        "databaseCreator.Session"
    ) as mock_session, patch(
        "databaseCreator.get_or_create",
        side_effect=create_model
    ) as mock_get_or_create:

        session = mock_session.return_value.__enter__.return_value

        databaseCreator.loadDatabase(csv_path)

    expected_calls = [
        call(
            session,
            Nation,
            name="France",
            longevity="843-present"
        )
    ]

    if has_dynasty:
        expected_calls.append(
            call(
                session,
                Dynasty,
                name="Bourbon",
                founded="1272"
            )
        )

    expected_calls.extend([
        call(
            session,
            Era,
            eraName="Early Modern",
            eraRange="1500-1800"
        ),
        call(
            session,
            Ruler,
            name="Louis XIV",
            reign="1643-1715",
            title="King",
            dynasty="Bourbon" if has_dynasty else None,
            era="Early Modern"
        ),
        call(
            session,
            RulerInt,
            rulers="Louis XIV",
            reigns="1643-1715",
            nations="France"
        ),
        call(
            session,
            Regions,
            location="Western Europe",
            biome="Temperate Forest"
        ),
        call(
            session,
            RegionsInt,
            rulers="Louis XIV",
            reigns="1643-1715",
            location="Western Europe"
        )
    ])

    assert mock_get_or_create.call_args_list == expected_calls


# Test handling a missing CSV file
def test_load_database_missing_file(tmp_path):
    missing_path = tmp_path / "missing.csv"

    with patch("databaseCreator.Session"):
        with pytest.raises(FileNotFoundError):
            databaseCreator.loadDatabase(missing_path)