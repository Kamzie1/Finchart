import sqlite3
from pathlib import Path
import pandas as pd
import pytest

from src.database import Database
from src.importer import Importer


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    """Redirects APPDATA/HOME to a clean temp folder so real files are untouched."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    return tmp_path


@pytest.fixture
def sample_xtb_excel(tmp_path):
    """Creates a mock XTB Excel file matching: sheet_name=1, header=4, skipfooter=1."""
    file_path = tmp_path / "mock_xtb_report.xlsx"

    # Sheet 0 (ignored by Importer)
    summary_df = pd.DataFrame({"Summary": ["Account info"]})

    # Sheet 1: 4 junk rows before header (rows 0-3), headers on row 4, 1 footer row
    rows = [
        ["XTB Report", "", "", "", "", "", "", "", "", ""],
        ["Account: 12345", "", "", "", "", "", "", "", "", ""],
        ["Currency: PLN", "", "", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", "", "", ""],
        # Header row (index 4)
        ["id", "type", "instrument", "ticker", "category", "time", "amount", "comment", "product", "position_id"],
        # Data rows
        ["1000000001", "Stock purchase", "Apple", "AAPL.US", "Buy", "2026-01-10 14:30:00", -500.00, "OPEN BUY MPWR.US 0.01 @ 1358.00", "Stock", "2000000001"],
        ["1000000002", "Dividend", "Apple", "AAPL.US", "Div", "2026-02-15 09:00:00", 12.50, "AAPL dividend", "Stock", "2000000001"],
        # Footer row (skipped by skipfooter=1)
        ["Total", "", "", "", "", "", -487.50, "", "", ""],
    ]
    operations_df = pd.DataFrame(rows)

    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        operations_df.to_excel(writer, sheet_name="Cash Operations", index=False, header=False)

    return file_path


def test_database_creates_file_and_table_once(isolated_env):
    db_name = "finchart_test.db"

    # First open creates DB and table
    with Database(db_name) as db:
        tables = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='operations'"
        ).fetchall()
        assert len(tables) == 1

    # Second open succeeds without wiping existing data
    with Database(db_name) as db:
        db.execute(
            "INSERT INTO operations (id, amount) VALUES (?, ?)",
            ("9999999999", 100.0),
        ).fetchall()

    with Database(db_name) as db:
        rows = db.execute("SELECT id, amount FROM operations").fetchall()
        assert len(rows) == 1
        assert rows[0]["id"] == "9999999999"
        assert rows[0]["amount"] == 100.0


def test_database_rollback_on_error(isolated_env):
    db_name = "rollback_test.db"

    with pytest.raises(RuntimeError):
        with Database(db_name) as db:
            db.execute(
                "INSERT INTO operations (id, amount) VALUES (?, ?)",
                ("1111111111", 50.0),
            )
            raise RuntimeError("Simulated crash before commit")

    # Transaction should have been rolled back
    with Database(db_name) as db:
        rows = db.execute("SELECT * FROM operations")
        assert len(rows) == 0


def test_import_file_loads_rows_and_skips_footer(isolated_env, sample_xtb_excel):
    db_name = "import_test.db"
    importer = Importer(db_name)

    importer.import_file(str(sample_xtb_excel))

    with Database(db_name) as db:
        rows = db.execute("SELECT id, ticker, amount, size FROM operations ORDER BY id").fetchall()
        assert len(rows) == 2
        assert rows[0]["id"] == "1000000001"
        assert rows[0]["ticker"] == "AAPL.US"
        assert rows[0]["amount"] == -500.0
        assert rows[0]["size"] == 0.01
        assert rows[1]["id"] == "1000000002"
        assert rows[1]["amount"] == 12.5


def test_reimporting_same_file_raises_integrity_error(isolated_env, sample_xtb_excel):
    """Confirms current behavior: appending duplicate primary keys crashes."""
    db_name = "dup_test.db"
    importer = Importer(db_name)

    importer.import_file(str(sample_xtb_excel))

    with pytest.raises(sqlite3.IntegrityError):
        importer.import_file(str(sample_xtb_excel))