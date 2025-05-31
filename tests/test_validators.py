# tests/test_validators.py
"""Tests for validation rules"""

import pytest
from datetime import date, datetime
from tax_calculator.validators import TaxDataValidator
from tax_calculator.exceptions import ValidationError


class TestSSNValidation:
    """Test SSN/ITIN validation"""

    def test_valid_ssn(self):
        """Test valid SSN format"""
        assert TaxDataValidator.validate_ssn_or_itin("123-45-6789") is True

    def test_valid_itin(self):
        """Test valid ITIN format"""
        assert TaxDataValidator.validate_ssn_or_itin("900-70-1234") is True

    def test_invalid_format(self):
        """Test invalid SSN format"""
        with pytest.raises(ValidationError, match="Invalid SSN/ITIN format"):
            TaxDataValidator.validate_ssn_or_itin("12345")

    def test_all_zeros(self):
        """Test SSN with all zeros"""
        with pytest.raises(ValidationError, match="Invalid SSN"):
            TaxDataValidator.validate_ssn_or_itin("000-00-0000")

    def test_empty_ssn(self):
        """Test empty SSN"""
        with pytest.raises(ValidationError, match="SSN/ITIN is required"):
            TaxDataValidator.validate_ssn_or_itin("")


class TestFilingStatusValidation:
    """Test filing status validation"""

    def test_valid_filing_statuses(self):
        """Test all valid filing statuses"""
        valid_statuses = [
            "single",
            "married_filing_jointly",
            "married_filing_separately",
            "head_of_household",
        ]
        for status in valid_statuses:
            assert TaxDataValidator.validate_filing_status(status) is True

    def test_invalid_filing_status(self):
        """Test invalid filing status"""
        with pytest.raises(ValidationError, match="Invalid filing status"):
            TaxDataValidator.validate_filing_status("invalid_status")


class TestDateOfBirthValidation:
    """Test date of birth validation"""

    def test_valid_date_of_birth(self):
        """Test valid date of birth"""
        dob = date(1990, 1, 1)
        assert TaxDataValidator.validate_date_of_birth(dob) is True

    def test_future_date(self):
        """Test future date of birth"""
        future_date = date(datetime.now().year + 1, 1, 1)
        with pytest.raises(ValidationError, match="cannot be in the future"):
            TaxDataValidator.validate_date_of_birth(future_date)

    def test_too_old(self):
        """Test unreasonably old date of birth"""
        old_date = date(1850, 1, 1)
        with pytest.raises(ValidationError, match="exceeds 120 years"):
            TaxDataValidator.validate_date_of_birth(old_date)


class TestMonetaryValidation:
    """Test monetary amount validation"""

    def test_valid_positive_amount(self):
        """Test valid positive amount"""
        assert TaxDataValidator.validate_monetary_amount(1000.50, "Income") is True

    def test_negative_not_allowed(self):
        """Test negative amount when not allowed"""
        with pytest.raises(ValidationError, match="cannot be negative"):
            TaxDataValidator.validate_monetary_amount(-100, "Wages")

    def test_negative_allowed(self):
        """Test negative amount when allowed"""
        assert (
            TaxDataValidator.validate_monetary_amount(
                -5000, "Business Loss", allow_negative=True
            )
            is True
        )

    def test_non_numeric(self):
        """Test non-numeric amount"""
        with pytest.raises(ValidationError, match="must be a number"):
            TaxDataValidator.validate_monetary_amount("not a number", "Income")

    def test_excessive_amount(self):
        """Test excessively large amount"""
        with pytest.raises(ValidationError, match="exceeds reasonable limits"):
            TaxDataValidator.validate_monetary_amount(2_000_000_000, "Income")


class TestDependentValidation:
    """Test dependent validation"""

    def test_valid_dependent(self):
        """Test valid dependent"""
        dependent = {
            "ssn": "123-45-6789",
            "name": "John Doe",
            "relationship": "child",
            "date_of_birth": date(2010, 1, 1),
        }
        assert TaxDataValidator.validate_dependent(dependent) is True

    def test_missing_required_field(self):
        """Test dependent missing required field"""
        dependent = {
            "ssn": "123-45-6789",
            "name": "John Doe",
            "relationship": "child",
            # Missing date_of_birth
        }
        with pytest.raises(ValidationError, match="missing required field"):
            TaxDataValidator.validate_dependent(dependent)

    def test_invalid_relationship(self):
        """Test invalid dependent relationship"""
        dependent = {
            "ssn": "123-45-6789",
            "name": "John Doe",
            "relationship": "invalid",
            "date_of_birth": date(2010, 1, 1),
        }
        with pytest.raises(ValidationError, match="Invalid dependent relationship"):
            TaxDataValidator.validate_dependent(dependent)

    def test_child_age_limit(self):
        """Test child dependent age limit"""
        dependent = {
            "ssn": "123-45-6789",
            "name": "Adult Child",
            "relationship": "child",
            "date_of_birth": date(2000, 1, 1),  # Too old
            "is_student": False,
        }
        with pytest.raises(ValidationError, match="must be under 17 or a student"):
            TaxDataValidator.validate_dependent(dependent)
