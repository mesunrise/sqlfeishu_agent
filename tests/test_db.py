from pathlib import Path

from app.db import execute_sql, format_rows_as_markdown


def test_execute_select_sqlite_file(tmp_path: Path) -> None:
    db_file = tmp_path / "demo.db"
    db = f"sqlite+pysqlite:///{db_file}"
    execute_sql(db, "CREATE TABLE demo(id INTEGER PRIMARY KEY, name TEXT)")
    execute_sql(db, "INSERT INTO demo(name) VALUES ('alice')")

    columns, rows = execute_sql(db, "SELECT id, name FROM demo")

    assert columns == ["id", "name"]
    assert rows == [{"id": 1, "name": "alice"}]


def test_format_rows() -> None:
    md = format_rows_as_markdown(
        ["id", "name"],
        [{"id": 1, "name": "alice"}, {"id": 2, "name": "bob"}],
        max_rows=1,
    )

    assert "id | name" in md
    assert "alice" in md
    assert "仅展示前 1 行" in md
