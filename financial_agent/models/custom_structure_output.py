import enum
from pydantic import BaseModel, Field, create_model
from typing import Optional, List, Union, Literal
from datetime import datetime

def create_dynamic_category_enum(name: str, categories: list[str], default_enum: enum.Enum) -> enum.Enum:
    """Creates a dynamic Enum for categories, falling back to default if no custom categories."""
    if categories:
        # Ensure unique categories and valid enum names
        unique_categories = sorted(list(set(categories)))
        return enum.Enum(name, {cat.upper().replace(" ", "_").replace("-", "_"): cat.lower() for cat in unique_categories})
    return default_enum

def create_dynamic_financial_record_model(
    dynamic_spending_enum: enum.Enum,
    dynamic_income_enum: enum.Enum
) -> BaseModel:
    """Dynamically creates the FinancialRecord Pydantic model with custom enums."""

    DynamicItem = create_model(
        "DynamicItem",
        item=(str, ...),
        amount=(Optional[int], None),
        cost=(float, ...),
        category=(dynamic_spending_enum, ...),
        date_add=(datetime, ...),
        __base__=BaseModel
    )

    DynamicIncome = create_model(
        "DynamicIncome",
        income_name=(str, ...),
        income_type=(dynamic_income_enum, ...),
        value=(float, ...),
        date_add=(datetime, ...),
        __base__=BaseModel
    )

    DynamicExpenseRecord = create_model(
        "DynamicExpenseRecord",
        record_type=(Literal["expense"], "expense"),
        items=(List[DynamicItem], ...),
        __base__=BaseModel
    )

    DynamicEarningsRecord = create_model(
        "DynamicEarningsRecord",
        record_type=(Literal["earning"], "earning"),
        income=(List[DynamicIncome], ...),
        __base__=BaseModel
    )

    DynamicFinancialRecord = create_model(
        "DynamicFinancialRecord",
        record=(List[Union[DynamicExpenseRecord, DynamicEarningsRecord]], Field(description="The type of financial record to create")),
        __base__=BaseModel
    )
    return DynamicFinancialRecord