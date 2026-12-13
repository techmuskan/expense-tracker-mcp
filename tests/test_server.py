import asyncio
import unittest

from expense_tracker_mcp_server.models import ExpenseInput
from expense_tracker_mcp_server.server import health_check, list_expenses, mcp, monthly_spending_audit, validate_month
from fastmcp import Client


class ValidationTests(unittest.TestCase):
    def test_expense_input_trims_and_validates_date(self) -> None:
        expense = ExpenseInput(amount=1, category=" Food ", expense_date="2026-12-13")
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.expense_date, "2026-12-13")

    def test_expense_input_rejects_invalid_date(self) -> None:
        with self.assertRaises(ValueError):
            ExpenseInput(amount=1, category="Food", expense_date="not-a-date")

    def test_month_and_limit_validation(self) -> None:
        self.assertEqual(validate_month("2026-12"), "2026-12")
        with self.assertRaises(ValueError):
            validate_month("2026-13")
        with self.assertRaises(ValueError):
            list_expenses(limit=0)

    def test_prompt_uses_requested_month(self) -> None:
        self.assertIn("2026-12", monthly_spending_audit("2026-12"))

    def test_health_check(self) -> None:
        response = asyncio.run(health_check(None))  # type: ignore[arg-type]
        self.assertEqual(response.status_code, 200)

    def test_mcp_protocol_exposes_tools(self) -> None:
        async def list_tool_names() -> list[str]:
            async with Client(mcp) as client:
                tools = await client.list_tools()
                return [tool.name for tool in tools]

        tool_names = asyncio.run(list_tool_names())
        self.assertCountEqual(
            tool_names,
            ["add_expense", "delete_expense", "get_monthly_report", "list_expenses", "set_category_budget"],
        )


if __name__ == "__main__":
    unittest.main()
