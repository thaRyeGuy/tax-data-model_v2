# tests/conftest.py
"""Pytest fixtures for tax calculator tests"""

import pytest
from datetime import date
from tax_calculator import ValidatedTaxpayer


@pytest.fixture
def single_taxpayer():
    """Create a single taxpayer fixture"""
    taxpayer = ValidatedTaxpayer()
    taxpayer.set_personal_info(
        ssn="123-45-6789",
        filing_status="single",
        date_of_birth=date(1990, 1, 1),
        is_blind=False,
        is_elderly=False,
    )
    return taxpayer


@pytest.fixture
def married_taxpayer():
    """Create a married filing jointly taxpayer fixture"""
    taxpayer = ValidatedTaxpayer()
    taxpayer.set_personal_info(
        ssn="987-65-4321",
        filing_status="married_filing_jointly",
        date_of_birth=date(1985, 6, 15),
        is_blind=False,
        is_elderly=False,
        dependents=[
            {
                "ssn": "111-22-3333",
                "name": "Child One",
                "relationship": "child",
                "date_of_birth": date(2015, 3, 10),
            }
        ],
    )
    return taxpayer


@pytest.fixture
def self_employed_taxpayer():
    """Create a self-employed taxpayer fixture"""
    taxpayer = ValidatedTaxpayer()
    taxpayer.set_personal_info(
        ssn="555-66-7777", filing_status="single", date_of_birth=date(1988, 9, 20)
    )
    taxpayer.set_income(business_income=75000)
    return taxpayer
