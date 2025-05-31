# tests/test_payroll.py
"""Tests for payroll and self-employment tax calculations"""

import pytest
from tax_calculator.calculations.payroll import (
    calculate_self_employment_tax_base,
    calculate_additional_medicare_tax,
    calculate_self_employment_tax,
)
from tax_calculator import ValidatedTaxpayer
from datetime import date


class TestPayrollCalculations:
    """Test payroll tax calculation functions"""

    def test_self_employment_tax_base_below_cap(self):
        """Test SE tax for income below SS wage base"""
        se_income = 50000
        se_tax = calculate_self_employment_tax_base(se_income)

        # SE base = 50000 * 0.9235 = 46175
        # SS tax = 46175 * 0.124 = 5725.70
        # Medicare = 46175 * 0.029 = 1339.08
        # Total = 7064.78
        assert pytest.approx(se_tax, rel=1e-2) == 7064.78

    def test_self_employment_tax_base_above_cap(self):
        """Test SE tax for income above SS wage base"""
        se_income = 200000
        se_tax = calculate_self_employment_tax_base(se_income)

        # SE base = 200000 * 0.9235 = 184700
        # SS tax = 168600 * 0.124 = 20906.40 (capped)
        # Medicare = 184700 * 0.029 = 5356.30
        # Total = 26262.70
        assert pytest.approx(se_tax, rel=1e-2) == 26262.70

    def test_additional_medicare_tax_single(self):
        """Test additional Medicare tax for single filer"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=150000)

        se_base = 100000
        additional = calculate_additional_medicare_tax(taxpayer, se_base)

        # Total Medicare wages = 150000 + 100000 = 250000
        # Excess over 200000 = 50000
        # Additional tax = 50000 * 0.009 = 450
        assert additional == 450

    def test_self_employment_tax_comprehensive(self):
        """Test comprehensive SE tax calculation"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=100000, business_income=150000)

        se_tax = calculate_self_employment_tax(taxpayer)

        # Base SE tax on business income
        # Plus additional Medicare on total income
        assert se_tax > 20000  # Should be substantial
