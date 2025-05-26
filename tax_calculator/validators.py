"""Validation rules for tax calculator data integrity"""

import re
from datetime import date, datetime
from typing import Dict, List, Optional, Union
from .exceptions import ValidationError
from .constants import (
    STANDARD_DEDUCTIONS,
    SALT_DEDUCTION_LIMIT,
    STUDENT_LOAN_INTEREST_LIMIT,
)


class TaxDataValidator:
    """Validation rules for tax calculator data integrity"""

    VALID_FILING_STATUSES = list(STANDARD_DEDUCTIONS.keys())
    SSN_PATTERN = re.compile(r"^\d{3}-\d{2}-\d{4}$")
    ITIN_PATTERN = re.compile(r"^9\d{2}-\d{2}-\d{4}$")
    MAX_REASONABLE_INCOME = 1_000_000_000  # $1 billion

    @staticmethod
    def validate_ssn_or_itin(ssn: str) -> bool:
        """Validate SSN or ITIN format"""
        if not ssn:
            raise ValidationError("SSN/ITIN is required")

        if not (
            TaxDataValidator.SSN_PATTERN.match(ssn)
            or TaxDataValidator.ITIN_PATTERN.match(ssn)
        ):
            raise ValidationError(f"Invalid SSN/ITIN format: {ssn}")

        digits = ssn.replace("-", "")
        if (
            digits == "000000000"
            or digits[:3] == "000"
            or digits[3:5] == "00"
            or digits[5:] == "0000"
        ):
            raise ValidationError(f"Invalid SSN: {ssn}")

        return True

    @staticmethod
    def validate_filing_status(status: str) -> bool:
        """Validate filing status"""
        if status not in TaxDataValidator.VALID_FILING_STATUSES:
            raise ValidationError(
                f"Invalid filing status: {status}. "
                f"Must be one of: {', '.join(TaxDataValidator.VALID_FILING_STATUSES)}"
            )
        return True

    @staticmethod
    def validate_date_of_birth(dob: date) -> bool:
        """Validate date of birth"""
        if not isinstance(dob, date):
            raise ValidationError("Date of birth must be a date object")

        current_year = datetime.now().year
        age = current_year - dob.year

        if age < 0:
            raise ValidationError("Date of birth cannot be in the future")
        if age > 120:
            raise ValidationError("Invalid date of birth (age exceeds 120 years)")

        return True

    @staticmethod
    def validate_monetary_amount(
        amount: float, field_name: str, allow_negative: bool = False
    ) -> bool:
        """Validate monetary amounts"""
        if not isinstance(amount, (int, float)):
            raise ValidationError(f"{field_name} must be a number")

        if not allow_negative and amount < 0:
            raise ValidationError(f"{field_name} cannot be negative")

        if abs(amount) > TaxDataValidator.MAX_REASONABLE_INCOME:
            raise ValidationError(f"{field_name} exceeds reasonable limits")

        return True

    @staticmethod
    def validate_percentage(value: float, field_name: str) -> bool:
        """Validate percentage values"""
        if not isinstance(value, (int, float)):
            raise ValidationError(f"{field_name} must be a number")

        if value < 0 or value > 1:
            raise ValidationError(f"{field_name} must be between 0 and 1")

        return True

    @staticmethod
    def validate_dependent(dependent: Dict) -> bool:
        """Validate dependent information"""
        required_fields = ["ssn", "name", "relationship", "date_of_birth"]

        for field in required_fields:
            if field not in dependent:
                raise ValidationError(f"Dependent missing required field: {field}")

        TaxDataValidator.validate_ssn_or_itin(dependent["ssn"])
        TaxDataValidator.validate_date_of_birth(dependent["date_of_birth"])

        valid_relationships = [
            "child",
            "stepchild",
            "foster_child",
            "sibling",
            "parent",
            "grandparent",
            "other_relative",
            "non_relative",
        ]

        if dependent["relationship"] not in valid_relationships:
            raise ValidationError(
                f"Invalid dependent relationship: {dependent['relationship']}"
            )

        # Validate qualifying child age limits
        if dependent["relationship"] in ["child", "stepchild", "foster_child"]:
            age = datetime.now().year - dependent["date_of_birth"].year
            if age >= 17 and not dependent.get("is_student", False):
                raise ValidationError(f"Child dependent must be under 17 or a student")
            if age >= 24 and dependent.get("is_student", False):
                raise ValidationError(f"Student dependent must be under 24")

        return True
