# tests/test_taxes.py
"""Tests for tax calculations"""

import pytest
from tax_calculator.calculations.taxes import (
    calculate_tax_on_ordinary_income,
    calculate_capital_gains_tax,
    calculate_regular_tax,
    calculate_amt,
)
from tax_calculator import ValidatedTaxpayer
from datetime import date


class TestTaxCalculations:
    """Test tax calculation functions"""

    def test_calculate_tax_single_bracket_1(self):
        """Test tax calculation in first bracket"""
        tax = calculate_tax_on_ordinary_income(10000, "single")
        # 10000 * 0.10 = 1000
        assert tax == 1000

    def test_calculate_tax_single_bracket_2(self):
        """Test tax calculation spanning two brackets"""
        tax = calculate_tax_on_ordinary_income(50000, "single")
        # First bracket: 11600 * 0.10 = 1160
        # Second bracket: (47150 - 11600) * 0.12 = 4266
        # Third bracket: (50000 - 47150) * 0.22 = 627
        # Total: 1160 + 4266 + 627 = 6053
        assert tax == 6053

    def test_calculate_capital_gains_zero_rate(self):
        """Test capital gains at 0% rate"""
        cg_tax = calculate_capital_gains_tax(
            ordinary_income=30000,
            ltcg=10000,
            qualified_divs=2000,
            filing_status="single",
        )
        # Total income = 30000 + 12000 = 42000
        # All under 47025 threshold, so 0% rate
        assert cg_tax == 0

    def test_calculate_capital_gains_mixed_rates(self):
        """Test capital gains spanning multiple rates"""
        cg_tax = calculate_capital_gains_tax(
            ordinary_income=45000, ltcg=10000, qualified_divs=0, filing_status="single"
        )
        # Total income = 55000
        # First 47025 - 45000 = 2025 at 0%
        # Remaining 10000 - 2025 = 7975 at 15%
        # Tax = 0 + 7975 * 0.15 = 1196.25
        assert pytest.approx(cg_tax, rel=1e-2) == 1196.25

    def test_calculate_regular_tax_comprehensive(self):
        """Test comprehensive regular tax calculation"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(
            wages=80000, interest=1000, capital_gains={"long_term": 10000}
        )

        taxable_income = 70000  # After deductions
        regular_tax = calculate_regular_tax(taxable_income, taxpayer)

        # Ordinary income = 70000 - 10000 = 60000
        # Tax on ordinary: ~9700
        # Tax on LTCG: some at 0%, some at 15%
        # Plus potential NIIT
        assert regular_tax > 9000  # Approximate check

    def test_calculate_amt_low_income(self):
        """Test AMT for low income (no AMT)"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=50000)

        amt = calculate_amt(taxpayer)
        # Income below AMT exemption, should be 0 or very low
        assert amt < 1000

    def test_calculate_amt_high_income(self):
        """Test AMT for high income"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=300000)
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={"state_local_taxes": 10000},  # Add-back for AMT
        )

        amt = calculate_amt(taxpayer)
        # Should trigger AMT
        assert amt > 0
