"""Income and AGI calculations"""

from typing import Dict
from ..models import ValidatedTaxpayer
from ..constants import SOCIAL_SECURITY_RATE, SELF_EMPLOYMENT_FACTOR


def calculate_gross_income(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate total gross income from all sources"""
    income = taxpayer.income
    gross_income = 0

    # Add all income sources
    gross_income += income.get("wages", 0)
    gross_income += income.get("interest", 0)
    gross_income += income.get("dividends", 0)

    # Add capital gains
    if "capital_gains" in income:
        gross_income += income["capital_gains"].get("short_term", 0)
        gross_income += income["capital_gains"].get("long_term", 0)

    gross_income += income.get("business_income", 0)
    gross_income += income.get("retirement_distributions", 0)
    gross_income += income.get("unemployment", 0)
    gross_income += income.get("alimony_received", 0)
    gross_income += income.get("rental_income", 0)
    gross_income += income.get("farm_income", 0)

    # Calculate taxable Social Security
    ss_income = income.get("social_security", 0)
    if ss_income > 0:
        taxable_ss = calculate_taxable_social_security(
            gross_income, ss_income, taxpayer
        )
        gross_income += taxable_ss

    return gross_income


def calculate_taxable_social_security(
    provisional_income: float, ss_income: float, taxpayer: ValidatedTaxpayer
) -> float:
    """Calculate taxable portion of Social Security benefits"""
    filing_status = taxpayer.personal_info["filing_status"]
    provisional_income += ss_income * 0.5

    if filing_status == "married_filing_jointly":
        if provisional_income <= 32000:
            return 0
        elif provisional_income <= 44000:
            return min(ss_income * 0.5, (provisional_income - 32000) * 0.5)
        else:
            return min(ss_income * 0.85, 6000 + (provisional_income - 44000) * 0.85)
    else:  # Single, HoH, MFS
        if provisional_income <= 25000:
            return 0
        elif provisional_income <= 34000:
            return min(ss_income * 0.5, (provisional_income - 25000) * 0.5)
        else:
            return min(ss_income * 0.85, 4500 + (provisional_income - 34000) * 0.85)


def calculate_self_employment_deduction(income: Dict[str, float]) -> float:
    """Calculate deductible portion of self-employment tax"""
    se_income = income.get("business_income", 0)
    if se_income <= 0:
        return 0

    from .payroll import calculate_self_employment_tax_base

    se_tax = calculate_self_employment_tax_base(se_income)
    return se_tax / 2


def calculate_agi(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate Adjusted Gross Income (AGI)"""
    gross_income = calculate_gross_income(taxpayer)
    agi = gross_income

    # Apply above-the-line deductions
    deductions = taxpayer.deductions
    if "above_the_line" in deductions:
        above_line = deductions["above_the_line"]

        # Student loan interest
        agi -= above_line.get("student_loan_interest", 0)

        # IRA contributions
        agi -= above_line.get("ira_contribution", 0)

        # HSA contributions
        agi -= above_line.get("hsa_contribution", 0)

    # Self-employment tax deduction
    agi -= calculate_self_employment_deduction(taxpayer.income)

    return max(0, agi)
