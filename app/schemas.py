from typing import Any

from pydantic import BaseModel, Field


class SQLRunRequest(BaseModel):
    database_url: str = Field(..., description="目标数据库连接串，例如 postgresql+psycopg://user:pass@host:5432/db")
    sql: str = Field(..., description="要执行的 SQL")
    channel_name: str = Field(..., description="飞书群名称或业务标识，便于消息中展示")
    trace_id: str | None = Field(default=None, description="可选，请求追踪 ID")


class SQLRunResponse(BaseModel):
    success: bool
    message: str
    trace_id: str | None = None
    row_count: int | None = None
    sample_rows: list[dict[str, Any]] | None = None
