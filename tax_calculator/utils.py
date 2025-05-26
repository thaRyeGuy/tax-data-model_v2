"""Utility functions for tax calculator"""

from datetime import date
from typing import Optional


def calculate_age(birth_date: date, as_of_date: Optional[date] = None) -> int:
    """Calculate age as of a given date"""
    if as_of_date is None:
        as_of_date = date.today()

    age = as_of_date.year - birth_date.year

    # Adjust if birthday hasn't occurred yet this year
    if (as_of_date.month, as_of_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    return age


def format_currency(amount: float) -> str:
    """Format amount as currency"""
    return f"${amount:,.2f}"


def is_dependent_qualifying_child(dependent: dict, tax_year: int) -> bool:
    """Check if dependent qualifies as a child for tax purposes"""
    relationship = dependent.get("relationship", "")
    if relationship not in ["child", "stepchild", "foster_child"]:
        return False

    age = calculate_age(dependent["date_of_birth"], date(tax_year, 12, 31))

    # Under 17 for Child Tax Credit
    if age < 17:
        return True

    # Under 24 if student
    if age < 24 and dependent.get("is_student", False):
        return True

    # Any age if permanently disabled
    if dependent.get("is_disabled", False):
        return True

    return False
