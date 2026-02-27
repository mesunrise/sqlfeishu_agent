from fastapi import FastAPI, HTTPException

from app.config import get_settings
from app.db import SQLExecutionError, execute_sql, format_rows_as_markdown
from app.feishu import FeishuNotifyError, send_text_message
from app.schemas import SQLRunRequest, SQLRunResponse

app = FastAPI(title="SQL to Feishu Service", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/run-sql", response_model=SQLRunResponse)
def run_sql(request: SQLRunRequest) -> SQLRunResponse:
    settings = get_settings()

    try:
        columns, rows = execute_sql(request.database_url, request.sql)
    except SQLExecutionError as exc:
        return SQLRunResponse(
            success=False,
            message=f"SQL 执行失败: {exc}",
            trace_id=request.trace_id,
        )

    result_table = format_rows_as_markdown(columns, rows, settings.message_max_rows)
    notify_text = (
        f"[SQL执行成功]\\n"
        f"渠道: {request.channel_name}\\n"
        f"TraceID: {request.trace_id or '-'}\\n"
        f"SQL:\\n{request.sql}\\n\\n"
        f"结果:\\n{result_table}"
    )
    notify_text = notify_text[: settings.message_max_chars]

    try:
        send_text_message(
            webhook_url=settings.feishu_webhook_url,
            message=notify_text,
            secret=settings.feishu_secret,
        )
    except FeishuNotifyError as exc:
        raise HTTPException(status_code=502, detail=f"飞书推送失败: {exc}") from exc

    return SQLRunResponse(
        success=True,
        message="SQL 执行成功，结果已推送到飞书",
        trace_id=request.trace_id,
        row_count=len(rows),
        sample_rows=rows[: min(len(rows), 5)],
    )
