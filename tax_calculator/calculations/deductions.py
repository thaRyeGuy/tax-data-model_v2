"""Deduction calculations"""

from typing import Dict, Tuple
from ..models import ValidatedTaxpayer
from ..constants import (
    STANDARD_DEDUCTIONS,
    ADDITIONAL_STANDARD_DEDUCTION,
    SALT_DEDUCTION_LIMIT,
    MEDICAL_AGI_FLOOR,
    CHARITABLE_AGI_LIMIT,
    QBI_RATE,
    QBI_PHASE_OUT,
)


def calculate_standard_deduction(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate standard deduction amount"""
    personal_info = taxpayer.personal_info
    filing_status = personal_info["filing_status"]

    deduction = STANDARD_DEDUCTIONS[filing_status]

    # Additional deduction for elderly/blind
    if personal_info.get("is_elderly", False):
        if filing_status in ["single", "head_of_household"]:
            deduction += ADDITIONAL_STANDARD_DEDUCTION["single"]
        else:
            deduction += ADDITIONAL_STANDARD_DEDUCTION["married"]

    if personal_info.get("is_blind", False):
        if filing_status in ["single", "head_of_household"]:
            deduction += ADDITIONAL_STANDARD_DEDUCTION["single"]
        else:
            deduction += ADDITIONAL_STANDARD_DEDUCTION["married"]

    return deduction


def calculate_itemized_deductions(taxpayer: ValidatedTaxpayer, agi: float) -> float:
    """Calculate total itemized deductions"""
    itemized = taxpayer.deductions.get("itemized_amounts", {})
    total = 0

    # Medical expenses exceeding 7.5% of AGI
    medical = itemized.get("medical", 0)
    deductible_medical = max(0, medical - (agi * MEDICAL_AGI_FLOOR))
    total += deductible_medical

    # State and local taxes (capped)
    salt = min(itemized.get("state_local_taxes", 0), SALT_DEDUCTION_LIMIT)
    total += salt

    # Mortgage interest
    total += itemized.get("mortgage_interest", 0)

    # Charitable contributions (limited by AGI)
    charitable = itemized.get("charitable", 0)
    max_charitable = agi * CHARITABLE_AGI_LIMIT
    total += min(charitable, max_charitable)

    # Casualty losses
    total += itemized.get("casualty_losses", 0)

    return total


def calculate_qbi_deduction(
    taxpayer: ValidatedTaxpayer, agi: float, taxable_income_before_qbi: float
) -> float:
    """Calculate Qualified Business Income deduction"""
    business_income = taxpayer.income.get("business_income", 0)
    if business_income <= 0:
        return 0

    filing_status = taxpayer.personal_info["filing_status"]
    threshold = QBI_PHASE_OUT[filing_status]

    # Basic QBI deduction
    tentative_qbi = business_income * QBI_RATE

    # Phase-out for high earners (simplified)
    if agi > threshold:
        # Complex calculation simplified
        tentative_qbi *= 0.5

    # Cannot exceed 20% of taxable income
    max_qbi = taxable_income_before_qbi * QBI_RATE

    return min(tentative_qbi, max_qbi)


def calculate_total_deductions(
    taxpayer: ValidatedTaxpayer, agi: float
) -> Tuple[float, float]:
    """Calculate total deductions and QBI deduction"""
    deductions = taxpayer.deductions

    # Determine standard vs itemized
    if deductions.get("standard_or_itemized") == "itemized":
        deduction_amount = calculate_itemized_deductions(taxpayer, agi)
    else:
        deduction_amount = calculate_standard_deduction(taxpayer)

    # Calculate QBI deduction separately (applied after regular deductions)
    taxable_before_qbi = max(0, agi - deduction_amount)
    qbi_deduction = calculate_qbi_deduction(taxpayer, agi, taxable_before_qbi)

    return deduction_amount, qbi_deduction
