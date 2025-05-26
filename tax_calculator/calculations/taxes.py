"""Tax calculation functions"""

from typing import Dict, Tuple
from ..models import ValidatedTaxpayer
from ..constants import (
    TAX_BRACKETS,
    CAPITAL_GAINS_RATES,
    AMT_EXEMPTIONS,
    AMT_PHASE_OUT,
    AMT_RATES,
    NIIT_THRESHOLDS,
    NIIT_RATE,
)


def calculate_tax_on_ordinary_income(
    taxable_income: float, filing_status: str
) -> float:
    """Calculate tax on ordinary income using tax brackets"""
    brackets = TAX_BRACKETS[filing_status]
    tax = 0

    for bracket in brackets:
        if taxable_income > bracket["min"]:
            taxable_in_bracket = min(
                taxable_income - bracket["min"],
                (
                    bracket["max"] - bracket["min"]
                    if bracket["max"] != float("inf")
                    else taxable_income
                ),
            )
            tax += taxable_in_bracket * bracket["rate"]

    return tax


def calculate_capital_gains_tax(
    ordinary_income: float, ltcg: float, qualified_divs: float, filing_status: str
) -> float:
    """Calculate tax on long-term capital gains and qualified dividends"""
    if ltcg + qualified_divs <= 0:
        return 0

    cg_income = ltcg + qualified_divs
    cg_brackets = CAPITAL_GAINS_RATES[filing_status]
    cg_tax = 0

    for bracket in cg_brackets:
        if ordinary_income + cg_income > bracket["min"]:
            # Capital gains stack on top of ordinary income
            cg_taxable_at_rate = min(
                max(0, ordinary_income + cg_income - bracket["min"]),
                (
                    bracket["max"] - bracket["min"]
                    if bracket["max"] != float("inf")
                    else cg_income
                ),
            )
            # Only tax the capital gains portion
            if ordinary_income < bracket["max"]:
                cg_portion = min(
                    cg_income,
                    cg_taxable_at_rate - max(0, ordinary_income - bracket["min"]),
                )
                cg_tax += max(0, cg_portion) * bracket["rate"]

    return cg_tax


def calculate_niit(taxpayer: ValidatedTaxpayer, magi: float) -> float:
    """Calculate Net Investment Income Tax"""
    filing_status = taxpayer.personal_info["filing_status"]
    threshold = NIIT_THRESHOLDS[filing_status]

    if magi <= threshold:
        return 0

    income = taxpayer.income
    investment_income = (
        income.get("interest", 0)
        + income.get("dividends", 0)
        + income.get("capital_gains", {}).get("short_term", 0)
        + income.get("capital_gains", {}).get("long_term", 0)
    )

    excess_magi = magi - threshold
    return min(investment_income, excess_magi) * NIIT_RATE


def calculate_regular_tax(taxable_income: float, taxpayer: ValidatedTaxpayer) -> float:
    """Calculate total regular income tax"""
    filing_status = taxpayer.personal_info["filing_status"]
    income = taxpayer.income

    # Separate ordinary income and preferential income
    ltcg = income.get("capital_gains", {}).get("long_term", 0)
    qualified_divs = income.get("qualified_dividends", 0)

    # Calculate ordinary income (taxable income minus preferential income)
    ordinary_income = max(0, taxable_income - ltcg - qualified_divs)

    # Tax on ordinary income
    ordinary_tax = calculate_tax_on_ordinary_income(ordinary_income, filing_status)

    # Tax on capital gains and qualified dividends
    cg_tax = calculate_capital_gains_tax(
        ordinary_income, ltcg, qualified_divs, filing_status
    )

    # Add NIIT
    from .income import calculate_agi

    agi = calculate_agi(taxpayer)
    niit = calculate_niit(taxpayer, agi)

    return ordinary_tax + cg_tax + niit


def calculate_amt_income(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate Alternative Minimum Taxable Income (AMTI)"""
    from .income import calculate_agi

    agi = calculate_agi(taxpayer)
    amti = agi

    # Add back certain itemized deductions
    itemized = taxpayer.deductions.get("itemized_amounts", {})

    # Add back state and local taxes
    amti += itemized.get("state_local_taxes", 0)

    # Add back miscellaneous deductions
    amti += itemized.get("miscellaneous", 0)

    return amti


def calculate_amt(taxpayer: ValidatedTaxpayer) -> float:
    """Calculate Alternative Minimum Tax"""
    filing_status = taxpayer.personal_info["filing_status"]
    amti = calculate_amt_income(taxpayer)

    # Apply AMT exemption
    exemption = AMT_EXEMPTIONS[filing_status]
    phase_out_threshold = AMT_PHASE_OUT[filing_status]

    # Phase out exemption for high earners
    if amti > phase_out_threshold:
        exemption_reduction = (amti - phase_out_threshold) * 0.25
        exemption = max(0, exemption - exemption_reduction)

    amt_base = max(0, amti - exemption)

    # Calculate AMT using two-tier rate structure
    amt = 0
    for i, rate_info in enumerate(AMT_RATES):
        if i == 0:
            # First tier
            taxable_at_rate = min(amt_base, AMT_RATES[1]["threshold"])
            amt += taxable_at_rate * rate_info["rate"]
        else:
            # Second tier
            if amt_base > rate_info["threshold"]:
                amt += (amt_base - rate_info["threshold"]) * rate_info["rate"]

    return amt
