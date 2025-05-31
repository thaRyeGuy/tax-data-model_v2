# tests/test_credits.py
"""Tests for tax credit calculations"""

import pytest
from tax_calculator.calculations.credits import (
    calculate_child_tax_credit,
    calculate_education_credits,
    apply_credits,
)
from tax_calculator import ValidatedTaxpayer
from datetime import date


class TestCreditCalculations:
    """Test credit calculation functions"""

    def test_child_tax_credit_no_phase_out(self):
        """Test child tax credit without phase-out"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_credits(child_tax_credit_eligible_children=2)

        agi = 75000  # Below phase-out
        total, refundable = calculate_child_tax_credit(taxpayer, agi)

        # 2 children * $2000 = $4000 total
        # 2 children * $1700 = $3400 refundable
        assert total == 4000
        assert refundable == 3400

    def test_child_tax_credit_with_phase_out(self):
        """Test child tax credit with phase-out"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_credits(child_tax_credit_eligible_children=1)

        agi = 210000  # $10,000 over phase-out start
        total, refundable = calculate_child_tax_credit(taxpayer, agi)

        # Phase-out = (210000 - 200000) / 1000 * 50 = 500
        # Credit = 2000 - 500 = 1500
        assert total == 1500
        assert refundable == 1500  # Capped at credit amount

    def test_education_credits(self):
        """Test education credit calculations"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_credits(education_credits=2500)

        total, refundable = calculate_education_credits(taxpayer)

        # American Opportunity Credit is 40% refundable
        assert total == 2500
        assert refundable == 1000  # 2500 * 0.4

    def test_apply_credits_nonrefundable_only(self):
        """Test applying only non-refundable credits"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=50000)
        taxpayer.set_credits(dependent_care_credit=1000)

        tax_before_credits = 5000
        final_tax = apply_credits(tax_before_credits, taxpayer)

        # Non-refundable credit reduces tax but not below zero
        assert final_tax == 4000

    def test_apply_credits_with_refundable(self):
        """Test applying refundable credits"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=30000)
        taxpayer.set_credits(
            child_tax_credit_eligible_children=2, earned_income_credit=1500
        )

        tax_before_credits = 2000
        final_tax = apply_credits(tax_before_credits, taxpayer)

        # Should result in a refund (negative tax)
        assert final_tax < 0
