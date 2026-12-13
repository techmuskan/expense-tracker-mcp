from pydantic import BaseModel, Field


class ExpenseInput(BaseModel):
    amount: float = Field(..., gt=0, description="Amount spent in INR")
    category: str = Field(..., min_length=2, description="Category like Food, Travel, Study, Bills")
    payment_mode: str = Field(default="UPI", description="UPI, Cash, RuPay Card, or NetBanking")
    note: str = Field(default="", description="Short description of the expense")
    expense_date: str | None = Field(default=None, description="Date in YYYY-MM-DD format (defaults to today)")