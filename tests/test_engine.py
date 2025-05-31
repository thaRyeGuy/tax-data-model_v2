# tests/test_engine.py
"""Integration tests for tax calculation engine"""

import pytest
from datetime import date
from tax_calculator import ValidatedTaxpayer, TaxCalculatorEngine, ValidationError


class TestTaxCalculatorEngine:
    """Test the main tax calculation engine"""

    def test_simple_single_taxpayer(self):
        """Test simple single taxpayer calculation"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1990, 1, 1)
        )
        taxpayer.set_income(wages=50000)
        taxpayer.set_deductions(standard_or_itemized="standard")
        taxpayer.set_withholdings(federal_income_tax_withheld=6000)

        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        assert results["agi"] == 50000
        assert results["taxable_income"] == 35400  # 50000 - 14600
        assert results["total_tax"] > 0
        assert results["effective_tax_rate"] > 0

    def test_married_with_children(self):
        """Test married couple with children"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789",
            filing_status="married_filing_jointly",
            date_of_birth=date(1985, 1, 1),
            dependents=[
                {
                    "ssn": "111-22-3333",
                    "name": "Child One",
                    "relationship": "child",
                    "date_of_birth": date(2015, 3, 10),
                },
                {
                    "ssn": "222-33-4444",
                    "name": "Child Two",
                    "relationship": "child",
                    "date_of_birth": date(2018, 7, 20),
                },
            ],
        )
        taxpayer.set_income(wages=120000, interest=1000, dividends=2000)
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 10000,
                "mortgage_interest": 15000,
                "charitable": 5000,
            },
        )
        taxpayer.set_credits(child_tax_credit_eligible_children=2)
        taxpayer.set_withholdings(federal_income_tax_withheld=15000)

        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        assert results["agi"] == 123000
        assert results["deduction_amount"] == 30000  # Itemized
        assert (
            results["total_tax"] < results["total_tax_before_credits"]
        )  # Credits applied

    def test_self_employed_with_qbi(self):
        """Test self-employed taxpayer with QBI deduction"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1988, 1, 1)
        )
        taxpayer.set_income(business_income=80000)
        taxpayer.set_deductions(standard_or_itemized="standard")
        taxpayer.set_withholdings(estimated_tax_payments=12000)

        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        assert results["self_employment_tax"] > 0
        assert results["qbi_deduction"] > 0
        assert results["agi"] < 80000  # Reduced by SE tax deduction

    def test_high_income_with_amt(self):
        """Test high income taxpayer subject to AMT"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1980, 1, 1)
        )
        taxpayer.set_income(
            wages=500000, interest=10000, capital_gains={"long_term": 100000}
        )
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 10000,
                "mortgage_interest": 30000,
                "charitable": 50000,
            },
        )
        taxpayer.set_withholdings(federal_income_tax_withheld=150000)

        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        assert results["amt"] > 0
        assert results["income_tax"] >= results["regular_tax"]  # May pay AMT

    def test_refund_scenario(self):
        """Test scenario resulting in refund"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789", filing_status="single", date_of_birth=date(1995, 1, 1)
        )
        taxpayer.set_income(wages=30000)
        taxpayer.set_deductions(standard_or_itemized="standard")
        taxpayer.set_withholdings(federal_income_tax_withheld=5000)

        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        assert results["refund_or_owed"] > 0  # Positive means refund

    def test_missing_required_data(self):
        """Test calculation with missing required data"""
        taxpayer = ValidatedTaxpayer()
        taxpayer.set_personal_info(
            ssn="123-45-6789",
            filing_status="single",
            # Missing date_of_birth
        )

        engine = TaxCalculatorEngine()
        with pytest.raises(Exception):  # Should raise error
            engine.calculate_final_tax(taxpayer)
