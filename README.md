# SQL Feishu Agent

一个轻量 Python 服务：
1. 接收外部请求中的 SQL + 数据库连接串。
2. 在目标数据库执行 SQL。
3. 执行失败时同步返回错误。
4. 执行成功时将结果推送到飞书群机器人。

## 架构设计

- API 层：`FastAPI`
- SQL 执行层：`SQLAlchemy`（通过 `database_url` 动态连接）
- 通知层：飞书自定义机器人 Webhook
- 配置层：`.env` + `pydantic-settings`

核心流程：

```text
调用方 -> POST /run-sql -> 执行 SQL
                          |- 失败: 返回错误
                          |- 成功: 结果格式化 -> 推送飞书 -> 返回成功
```

## 快速启动

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 环境变量

见 `.env.example`：

- `FEISHU_WEBHOOK_URL`：飞书机器人 webhook
- `FEISHU_SECRET`：飞书机器人加签 secret（可选）
- `MESSAGE_MAX_ROWS`：推送消息中最多展示行数
- `MESSAGE_MAX_CHARS`：推送消息最大字符数

## API 示例

### 健康检查

```bash
curl http://127.0.0.1:8000/health
```

### 运行 SQL 并推送飞书

```bash
curl -X POST http://127.0.0.1:8000/run-sql \
  -H 'Content-Type: application/json' \
  -d '{
    "database_url": "sqlite+pysqlite:///./demo.db",
    "sql": "SELECT 1 AS ok",
    "channel_name": "数据巡检群",
    "trace_id": "req-2026-001"
  }'
```

## 安全建议（生产）

- 为调用方增加鉴权（JWT/API Key）。
- 对 SQL 类型做白名单限制（如只读 `SELECT`）。
- 将数据库连接串从请求体改为服务端预设数据源 ID。
- 对 webhook 失败接入重试队列（如 Celery/RQ）。
