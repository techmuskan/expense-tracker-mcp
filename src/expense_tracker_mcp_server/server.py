from typing import Any
from fastmcp import FastMCP
from expense_tracker_mcp_server.database import (
    add_record,
    category_summary,
    delete_record,
    get_records,
    init_db,
    upsert_budget,
)
from expense_tracker_mcp_server.models import ExpenseInput

init_db()
mcp = FastMCP("Expense Tracker MCP")


@mcp.tool()
def add_expense(expense: ExpenseInput) -> str:
    """Log a new personal expense into the SQLite database."""
    new_id = add_record(
        amount=expense.amount,
        category=expense.category,
        payment_mode=expense.payment_mode,
        note=expense.note,
        expense_date=expense.expense_date,
    )
    return f"Logged expense #{new_id}: ₹{expense.amount:.2f} under {expense.category.title()} ({expense.payment_mode})."


@mcp.tool()
def list_expenses(category: str | None = None, month: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    """Retrieve expenses filtered by optional category or month (YYYY-MM)."""
    return get_records(category=category, month=month, limit=limit)


@mcp.tool()
def set_category_budget(category: str, monthly_limit: float) -> str:
    """Set or update a monthly spending budget (in INR) for a specific category."""
    if monthly_limit <= 0:
        return "Budget limit must be greater than 0."
    upsert_budget(category, monthly_limit)
    return f"Monthly budget for {category.title()} set to ₹{monthly_limit:.2f}."


@mcp.tool()
def get_monthly_report(month: str | None = None) -> dict[str, Any]:
    """Get category-wise spending vs. budget limits for a month (YYYY-MM, defaults to current month)."""
    summary = category_summary(month)
    total_spent = round(sum(item["spent"] for item in summary), 2)
    return {"total_spent_inr": total_spent, "breakdown": summary}


@mcp.tool()
def delete_expense(expense_id: int) -> str:
    """Delete an expense entry by its ID."""
    return f"Deleted expense #{expense_id}." if delete_record(expense_id) else f"Expense #{expense_id} not found."


@mcp.resource("expenses://recent")
def recent_expenses() -> list[dict[str, Any]]:
    """Latest 10 expenses for quick context."""
    return get_records(limit=10)


@mcp.prompt()
def monthly_spending_audit(month: str = "2026-12") -> str:
    """Prompt template to audit monthly expenses and highlight overspending."""
    return (
        f"Fetch the monthly report for {month} using get_monthly_report. "
        "Compare actual spending against monthly_limit for each category, "
        "highlight any category exceeding 80% of its budget, and suggest 2 practical ways to cut costs."
    )


if __name__ == "__main__":
    mcp.run()