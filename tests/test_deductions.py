# tests/test_deductions.py
"""Tests for deduction calculations"""

import pytest
from datetime import date
from tax_calculator.calculations.deductions import (
    calculate_standard_deduction,
    calculate_itemized_deductions,
    calculate_qbi_deduction,
    calculate_total_deductions,
)
from tax_calculator import ValidatedTaxpayer


class TestDeductionCalculations:
    """Test deduction calculation functions"""

    def test_standard_deduction_single(self):
        """Test standard deduction for single filer"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )

        deduction = calculate_standard_deduction(taxpayer)
        assert deduction == 14600

    def test_standard_deduction_married_jointly(self):
        """Test standard deduction for married filing jointly"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789",
            filing_status="married_filing_jointly",
            date_of_birth=date(1990, 1, 1),
        )

        deduction = calculate_standard_deduction(taxpayer)
        assert deduction == 29200

    def test_standard_deduction_elderly(self):
        """Test additional standard deduction for elderly"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789",
            filing_status="single",
            date_of_birth=date(1990, 1, 1),
            is_elderly=True,
        )

        deduction = calculate_standard_deduction(taxpayer)
        # 14600 + 1950 = 16550
        assert deduction == 16550

    def test_itemized_deductions_basic(self):
        """Test basic itemized deductions"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 8000,
                "mortgage_interest": 10000,
                "charitable": 2000,
            },
        )

        agi = 80000
        itemized = calculate_itemized_deductions(taxpayer, agi)
        # 8000 + 10000 + 2000 = 20000
        assert itemized == 20000

    def test_itemized_salt_cap(self):
        """Test SALT deduction cap"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 10000,  # At cap
                "mortgage_interest": 5000,
            },
        )

        agi = 100000
        itemized = calculate_itemized_deductions(taxpayer, agi)
        # 10000 + 5000 = 15000
        assert itemized == 15000

    def test_medical_expense_floor(self):
        """Test medical expense AGI floor"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_deductions(
            standard_or_itemized="itemized", itemized_amounts={"medical": 10000}
        )

        agi = 100000
        itemized = calculate_itemized_deductions(taxpayer, agi)
        # Medical floor = 100000 * 0.075 = 7500
        # Deductible = 10000 - 7500 = 2500
        assert itemized == 2500

    def test_qbi_deduction_basic(self):
        """Test basic QBI deduction"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(business_income=50000)

        agi = 50000
        taxable_before_qbi = 35000

        qbi = calculate_qbi_deduction(taxpayer, agi, taxable_before_qbi)
        # Basic QBI = 50000 * 0.20 = 10000
        # Limit = 35000 * 0.20 = 7000
        # QBI deduction = min(10000, 7000) = 7000
        assert qbi == 7000

    def test_total_deductions_standard(self):
        """Test total deductions with standard deduction"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=50000)
        taxpayer.set_deductions(standard_or_itemized="standard")

        agi = 50000
        deduction, qbi = calculate_total_deductions(taxpayer, agi)

        assert deduction == 14600  # Standard deduction
        assert qbi == 0  # No business income
