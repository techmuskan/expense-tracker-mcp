# Expense Tracker MCP Server

A local **Model Context Protocol (MCP)** server built with **Python**, **FastMCP**, **Pydantic**, and **SQLite** that allows AI assistants like **Claude Desktop** to log, query, and audit personal expenses using natural language.

---

## Overview

Traditional expense trackers rely on manual form entry and rigid UI navigation. By exposing a local SQLite database through MCP primitives (**Tools**, **Resources**, and **Prompts**), this server lets an LLM record daily transactions, enforce monthly category budgets, and generate spending breakdowns directly inside a conversation.

---

## Architecture

```text
┌──────────────────────────────────────────────────────────┐
│               Claude Desktop / MCP Inspector             │
│                   (MCP Host / Client)                    │
└────────────────────────────┬─────────────────────────────┘
                             │ JSON-RPC 2.0 (STDIO / HTTP)
                             ▼
┌──────────────────────────────────────────────────────────┐
│                 FastMCP Server (server.py)               │
│  ├── Tools: add_expense, list_expenses,                  │
│  │          set_category_budget, get_monthly_report,     │
│  │          delete_expense                               │
│  ├── Resource: expenses://recent                         │
│  └── Prompt: monthly_spending_audit                      │
└────────────────────────────┬─────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────┐
│   Pydantic Input Validation (models.py)                  │
│             │                                            │
│             ▼                                            │
│   SQLite3 Persistence Layer (database.py -> expenses.db) │
└──────────────────────────────────────────────────────────┘

```

---

## Project Structure

```text
expense-tracker-mcp/
├── pyproject.toml                       # Project metadata and dependencies
├── uv.lock                              # Reproducible dependency lockfile
├── README.md                            # Project documentation
├── expenses.db                          # Auto-created SQLite database (gitignored)
└── src/
    └── expense_tracker_mcp_server/
        ├── __init__.py
        ├── models.py                    # Pydantic schemas for structured input validation
        ├── database.py                  # SQLite connection, schema setup, and CRUD queries
        └── server.py                    # FastMCP tools, resources, and prompt templates

```

---

## MCP Capabilities

### Tools (`@mcp.tool`)

| Tool | Parameters | Description |
| --- | --- | --- |
| `add_expense` | `amount`, `category`, `payment_mode`, `note`, `expense_date` | Validates and records a new expense entry in INR. |
| `list_expenses` | `category`, `month` (`YYYY-MM`), `limit` | Fetches recorded expenses with optional category and month filters. |
| `set_category_budget` | `category`, `monthly_limit` | Sets or updates a monthly budget cap for a spending category. |
| `get_monthly_report` | `month` (`YYYY-MM`) | Aggregates category-wise spending against configured monthly budgets. |
| `delete_expense` | `expense_id` | Deletes an expense record by its numeric ID. |

### Resources (`@mcp.resource`)

* **`expenses://recent`**: Exposes the 10 most recent transactions as read-only context for the AI assistant.

### Prompts (`@mcp.prompt`)

* **`monthly_spending_audit`**: Reusable prompt template that fetches the monthly report, flags categories exceeding 80% of their budget, and suggests cost-saving actions.

---

## Tech Stack

* **Language:** Python 3.12+
* **Package Manager:** `uv`
* **MCP Framework:** FastMCP (`4.x`)
* **Data Validation:** Pydantic v2
* **Database:** SQLite3 (Python standard library)

---

## Local Setup & Installation

### 1. Clone the repository

```bash
git clone [https://github.com/techmuskan/expense-tracker-mcp.git](https://github.com/techmuskan/expense-tracker-mcp.git)
cd expense-tracker-mcp

```

### 2. Install dependencies with `uv`

```bash
uv sync

```

### 3. Run the server (STDIO)

```bash
uv run python -m fastmcp.cli run src/expense_tracker_mcp_server/server.py

```

*(Or run over Streamable HTTP on port `8000`:)*

```bash
uv run python -m fastmcp.cli run src/expense_tracker_mcp_server/server.py --transport http --port 8000

```

---

## Claude Desktop Integration

Add the server configuration to your `claude_desktop_config.json` (pointing directly to your `.venv` Python interpreter):

```json
{
  "mcpServers": {
    "Expense Tracker": {
      "command": "C:\\path\\to\\expense-tracker-mcp\\.venv\\Scripts\\python.exe",
      "args": [
        "-m",
        "fastmcp.cli",
        "run",
        "C:\\path\\to\\expense-tracker-mcp\\src\\expense_tracker_mcp_server\\server.py"
      ]
    }
  }
}
```

Restart Claude Desktop after saving the configuration file.

## Example Prompts

* *"Log ₹180 for Food via UPI — canteen lunch."*
* *"Add ₹450 under Travel paid using RuPay Card."*
* *"Set my monthly Food budget to ₹2,000."*
* *"Show my category-wise spending report for 2026-12."*
* *"Delete expense #2."*