FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MCP_TRANSPORT=streamable-http \
    PORT=8000 \
    EXPENSE_DB_PATH=/data/expenses.db

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
COPY src ./src

RUN pip install --no-cache-dir .

RUN mkdir -p /data

EXPOSE 8000

CMD ["expense-tracker-mcp-server"]
