"""Payroll and self-employment tax calculations"""

from ..models import ValidatedTaxpayer
from ..constants import (
    SOCIAL_SECURITY_WAGE_BASE,
    SOCIAL_SECURITY_RATE,
    MEDICARE_RATE,
    ADDITIONAL_MEDICARE_RATE,
    SELF_EMPLOYMENT_FACTOR,
    MEDICARE_SURTAX_THRESHOLDS,
)


def calculate_self_employment_tax_base(se_income: float) -> float:
    """Calculate self-employment tax on business income"""
    if se_income <= 0:
        return 0

    # Apply 92.35% factor
    se_base = se_income * SELF_EMPLOYMENT_FACTOR

    # Social Security portion (12.4% on first wage base limit)
    ss_base = min(se_base, SOCIAL_SECURITY_WAGE_BASE)
    ss_tax = ss_base * (SOCIAL_SECURITY_RATE * 2)  # Employer + employee portions

    # Medicare portion (2.9% on all SE income)
    medicare_tax = se_base * (MEDICARE_RATE * 2)  # Employer + employee portions

    return ss_tax + medicare_tax


def calculate_additional_medicare_tax(
    taxpayer: ValidatedTaxpayer, se_base: float
) -> float:
    """Calculate additional Medicare tax for high earners"""
    filing_status = taxpayer.personal_info["filing_status"]
    threshold = MEDICARE_SURTAX_THRESHOLDS[filing_status]

    # Total Medicare wages
    total_medicare_wages = taxpayer.income.get("wages", 0) + se_base

    if total_medicare_wages <= threshold:
        return 0

    return (total_medicare_wages - threshold) * ADDITIONAL_MEDICARE_RATE


def calculate_self_employment_tax(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate total self-employment tax including additional Medicare"""
    se_income = taxpayer.income.get("business_income", 0)

    if se_income <= 0:
        return 0

    # Base SE tax
    base_se_tax = calculate_self_employment_tax_base(se_income)

    # Additional Medicare tax
    se_base = se_income * SELF_EMPLOYMENT_FACTOR
    additional_medicare = calculate_additional_medicare_tax(taxpayer, se_base)

    return base_se_tax + additional_medicare
