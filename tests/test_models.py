# tests/test_models.py
"""Tests for taxpayer models"""

import pytest
from datetime import date
from tax_calculator import ValidatedTaxpayer, ValidationError


class TestValidatedTaxpayer:
    """Test ValidatedTaxpayer class"""

    def test_set_personal_info_valid(self, single_taxpayer):
        """Test setting valid personal info"""
        assert single_taxpayer.personal_info["ssn"] == "123-45-6789"
        assert single_taxpayer.personal_info["filing_status"] == "single"

    def test_set_personal_info_invalid_ssn(self):
        """Test setting invalid SSN"""
        taxpayer = ValidatedTaxpayer()
        with pytest.raises(ValidationError):
            taxpayer.set_personal_info(ssn="invalid")

    def test_set_income_valid(self, single_taxpayer):
        """Test setting valid income"""
        single_taxpayer.set_income(wages=50000, interest=500, dividends=1000)
        assert single_taxpayer.income["wages"] == 50000
        assert single_taxpayer.income["interest"] == 500

    def test_set_income_negative_wages(self, single_taxpayer):
        """Test setting negative wages (should fail)"""
        with pytest.raises(ValidationError, match="cannot be negative"):
            single_taxpayer.set_income(wages=-1000)

    def test_set_income_negative_business(self, single_taxpayer):
        """Test setting negative business income (should pass)"""
        single_taxpayer.set_income(business_income=-5000)
        assert single_taxpayer.income["business_income"] == -5000

    def test_set_deductions_standard(self, single_taxpayer):
        """Test setting standard deduction"""
        single_taxpayer.set_deductions(standard_or_itemized="standard")
        assert single_taxpayer.deductions["standard_or_itemized"] == "standard"

    def test_set_deductions_itemized(self, single_taxpayer):
        """Test setting itemized deductions"""
        single_taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 8000,
                "mortgage_interest": 10000,
                "charitable": 2000,
            },
        )
        assert (
            single_taxpayer.deductions["itemized_amounts"]["state_local_taxes"] == 8000
        )

    def test_salt_deduction_limit(self, single_taxpayer):
        """Test SALT deduction limit enforcement"""
        with pytest.raises(ValidationError, match="exceeds maximum allowed"):
            single_taxpayer.set_deductions(
                itemized_amounts={"state_local_taxes": 15000}
            )

    def test_student_loan_interest_limit(self, single_taxpayer):
        """Test student loan interest deduction limit"""
        with pytest.raises(ValidationError, match="cannot exceed"):
            single_taxpayer.set_deductions(
                above_the_line={"student_loan_interest": 3000}
            )

    def test_set_credits_valid(self, married_taxpayer):
        """Test setting valid credits"""
        married_taxpayer.set_credits(
            child_tax_credit_eligible_children=1, education_credits=2000
        )
        assert married_taxpayer.credits["child_tax_credit_eligible_children"] == 1

    def test_set_withholdings_valid(self, single_taxpayer):
        """Test setting valid withholdings"""
        single_taxpayer.set_withholdings(
            federal_income_tax_withheld=8000,
            social_security_withheld=3100,
            medicare_withheld=725,
        )
        assert single_taxpayer.withholdings["federal_income_tax_withheld"] == 8000

    def test_validate_complete_return_valid(self, single_taxpayer):
        """Test complete return validation"""
        single_taxpayer.set_income(wages=50000)
        assert single_taxpayer.validate_complete_return() is True

    def test_validate_complete_return_missing_income(self, single_taxpayer):
        """Test validation with missing income"""
        from tax_calculator.exceptions import MissingDataError

        with pytest.raises(MissingDataError, match="No income information"):
            single_taxpayer.validate_complete_return()

    def test_head_of_household_requires_dependent(self):
        """Test head of household requires dependent"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789",
            filing_status="head_of_household",
            date_of_birth=date(1990, 1, 1),
        )
        taxpayer.set_income(wages=50000)

        with pytest.raises(ValidationError, match="requires at least one dependent"):
            taxpayer.validate_complete_return()
