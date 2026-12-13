from datetime import date

from pydantic import BaseModel, Field, field_validator


class ExpenseInput(BaseModel):
    amount: float = Field(..., gt=0, description="Amount spent in INR")
    category: str = Field(..., min_length=2, description="Category like Food, Travel, Study, Bills")
    payment_mode: str = Field(default="UPI", description="UPI, Cash, RuPay Card, or NetBanking")
    note: str = Field(default="", description="Short description of the expense")
    expense_date: str | None = Field(default=None, description="Date in YYYY-MM-DD format (defaults to today)")

    @field_validator("category", "payment_mode", mode="before")
    @classmethod
    def require_non_blank_text(cls, value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("must not be blank")
        return value.strip()

    @field_validator("expense_date")
    @classmethod
    def validate_expense_date(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError as exc:
            raise ValueError("must use YYYY-MM-DD format") from exc
