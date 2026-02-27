from collections.abc import Sequence
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


class SQLExecutionError(RuntimeError):
    """Raised when SQL execution fails."""


def execute_sql(database_url: str, sql: str) -> tuple[list[str], list[dict[str, Any]]]:
    engine = create_engine(database_url)
    try:
        with engine.connect() as connection:
            result = connection.execute(text(sql))
            if result.returns_rows:
                rows = result.mappings().all()
                columns = list(result.keys())
                return columns, [dict(row) for row in rows]

            connection.commit()
            return [], [{"affected_rows": result.rowcount}]
    except SQLAlchemyError as exc:
        raise SQLExecutionError(str(exc)) from exc
    finally:
        engine.dispose()


def format_rows_as_markdown(columns: Sequence[str], rows: list[dict[str, Any]], max_rows: int) -> str:
    if not rows:
        return "无返回结果"

    display_rows = rows[:max_rows]
    if not columns:
        columns = list(display_rows[0].keys())

    header = " | ".join(columns)
    divider = " | ".join(["---"] * len(columns))
    body = [
        " | ".join(str(row.get(col, "")) for col in columns)
        for row in display_rows
    ]
    suffix = ""
    if len(rows) > max_rows:
        suffix = f"\n... 共 {len(rows)} 行，仅展示前 {max_rows} 行"
    return "\n".join([header, divider, *body]) + suffix
