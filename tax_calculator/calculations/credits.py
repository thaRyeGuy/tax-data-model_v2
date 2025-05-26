"""Tax credit calculations"""

from typing import Tuple
from ..models import ValidatedTaxpayer
from ..constants import CHILD_TAX_CREDIT


def calculate_child_tax_credit(
    taxpayer: ValidatedTaxpayer, agi: float
) -> Tuple[float, float]:
    """Calculate Child Tax Credit and refundable portion"""
    credits = taxpayer.credits
    if "child_tax_credit_eligible_children" not in credits:
        return 0, 0

    num_children = credits["child_tax_credit_eligible_children"]
    filing_status = taxpayer.personal_info["filing_status"]

    # Base credit amount
    credit_per_child = CHILD_TAX_CREDIT["amount"]

    # Phase-out calculation
    phase_out_start = CHILD_TAX_CREDIT["phase_out"][filing_status]
    if agi > phase_out_start:
        reduction = ((agi - phase_out_start) // 1000) * 50
        credit_per_child = max(0, credit_per_child - reduction)

    total_credit = num_children * credit_per_child

    # Calculate refundable portion
    refundable_per_child = min(CHILD_TAX_CREDIT["refundable"], credit_per_child)
    refundable_amount = num_children * refundable_per_child

    return total_credit, refundable_amount


def calculate_earned_income_credit(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate Earned Income Credit (simplified)"""
    # This is a simplified version - actual EIC calculation is very complex
    credits = taxpayer.credits
    return credits.get("earned_income_credit", 0)


def calculate_education_credits(taxpayer: ValidatedTaxpayer) -> Tuple[float, float]:
    """Calculate education credits and refundable portion"""
    credits = taxpayer.credits
    total_education = credits.get("education_credits", 0)

    # American Opportunity Credit is 40% refundable
    refundable = total_education * 0.4

    return total_education, refundable


def apply_credits(tax_before_credits: float, taxpayer: ValidatedTaxpayer) -> float:
    """Apply all tax credits and return final tax"""
    from .income import calculate_agi

    agi = calculate_agi(taxpayer)

    # Calculate all credits
    ctc_total, ctc_refundable = calculate_child_tax_credit(taxpayer, agi)
    eic = calculate_earned_income_credit(taxpayer)
    edu_total, edu_refundable = calculate_education_credits(taxpayer)

    # Other non-refundable credits
    other_credits = taxpayer.credits.get("dependent_care_credit", 0)

    # Total credits
    total_nonrefundable = (
        (ctc_total - ctc_refundable) + (edu_total - edu_refundable) + other_credits
    )
    total_refundable = ctc_refundable + edu_refundable + eic

    # Apply non-refundable credits first
    tax_after_nonrefundable = max(0, tax_before_credits - total_nonrefundable)

    # Apply refundable credits (can create a refund)
    final_tax = tax_after_nonrefundable - total_refundable

    return final_tax
