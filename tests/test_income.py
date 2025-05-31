# tests/test_income.py
"""Tests for income calculations"""

import pytest
from datetime import date
from tax_calculator.calculations.income import (
    calculate_gross_income,
    calculate_taxable_social_security,
    calculate_agi,
)
from tax_calculator import ValidatedTaxpayer


class TestIncomeCalculations:
    """Test income calculation functions"""

    def test_calculate_gross_income_simple(self):
        """Test simple gross income calculation"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=50000, interest=500, dividends=1000)

        gross_income = calculate_gross_income(taxpayer)
        assert gross_income == 51500

    def test_calculate_gross_income_with_capital_gains(self):
        """Test gross income with capital gains"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(
            wages=60000, capital_gains={"short_term": 2000, "long_term": 5000}
        )

        gross_income = calculate_gross_income(taxpayer)
        assert gross_income == 67000

    def test_taxable_social_security_single_low_income(self):
        """Test Social Security taxation for single low income"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1960, 1, 1)
        )

        # Provisional income below threshold
        taxable_ss = calculate_taxable_social_security(15000, 12000, taxpayer)
        assert taxable_ss == 0

    def test_taxable_social_security_single_mid_income(self):
        """Test Social Security taxation for single mid income"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1960, 1, 1)
        )

        # Provisional income in 50% bracket
        taxable_ss = calculate_taxable_social_security(25000, 20000, taxpayer)
        # Provisional = 25000 + 10000 = 35000
        # Taxable = min(20000 * 0.5, (35000 - 25000) * 0.5) = min(10000, 5000) = 5000
        assert taxable_ss == 5000

    def test_calculate_agi_with_deductions(self):
        """Test AGI calculation with above-the-line deductions"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=70000, interest=1000)
        taxpayer.set_deductions(
            above_the_line={"student_loan_interest": 2500, "ira_contribution": 6000}
        )

        agi = calculate_agi(taxpayer)
        # 71000 - 2500 - 6000 = 62500
        assert agi == 62500

    def test_calculate_agi_with_self_employment(self):
        """Test AGI with self-employment income"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(business_income=50000)

        agi = calculate_agi(taxpayer)
        # Should deduct half of SE tax
        # SE base = 50000 * 0.9235 = 46175
        # SE tax = 46175 * 0.153 = 7064.775
        # Deduction = 7064.775 / 2 = 3532.39
        # AGI = 50000 - 3532.39 = 46467.61
        assert pytest.approx(agi, rel=1e-2) == 46467.61
