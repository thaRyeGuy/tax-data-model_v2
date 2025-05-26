"""Taxpayer data model with validation"""

from datetime import date, datetime
from typing import Dict, List, Optional
from .validators import TaxDataValidator
from .exceptions import ValidationError, MissingDataError
from .constants import (
    SALT_DEDUCTION_LIMIT,
    STUDENT_LOAN_INTEREST_LIMIT,
    IRA_CONTRIBUTION_LIMIT,
    IRA_CATCH_UP_AGE,
    IRA_CATCH_UP_AMOUNT,
)


class ValidatedTaxpayer:
    """Taxpayer class with built-in validation"""

    def __init__(self):
        self._personal_info = {}
        self._income = {}
        self._deductions = {}
        self._credits = {}
        self._withholdings = {}

    def set_personal_info(self, **kwargs):
        """Set and validate personal information"""
        if "ssn" in kwargs:
            TaxDataValidator.validate_ssn_or_itin(kwargs["ssn"])
            self._personal_info["ssn"] = kwargs["ssn"]

        if "filing_status" in kwargs:
            TaxDataValidator.validate_filing_status(kwargs["filing_status"])
            self._personal_info["filing_status"] = kwargs["filing_status"]

        if "date_of_birth" in kwargs:
            TaxDataValidator.validate_date_of_birth(kwargs["date_of_birth"])
            self._personal_info["date_of_birth"] = kwargs["date_of_birth"]

        if "dependents" in kwargs:
            for dependent in kwargs["dependents"]:
                TaxDataValidator.validate_dependent(dependent)
            self._personal_info["dependents"] = kwargs["dependents"]

        for flag in ["is_blind", "is_elderly"]:
            if flag in kwargs:
                if not isinstance(kwargs[flag], bool):
                    raise ValidationError(f"{flag} must be a boolean value")
                self._personal_info[flag] = kwargs[flag]

    def set_income(self, **kwargs):
        """Set and validate income information"""
        income_fields = [
            "wages",
            "interest",
            "dividends",
            "business_income",
            "retirement_distributions",
            "social_security",
            "unemployment",
            "alimony_received",
            "rental_income",
            "farm_income",
        ]

        for field in income_fields:
            if field in kwargs:
                TaxDataValidator.validate_monetary_amount(
                    kwargs[field],
                    field,
                    allow_negative=(
                        field in ["business_income", "farm_income", "rental_income"]
                    ),
                )
                self._income[field] = kwargs[field]

        if "capital_gains" in kwargs:
            cg = kwargs["capital_gains"]
            if "short_term" in cg:
                TaxDataValidator.validate_monetary_amount(
                    cg["short_term"], "Short-term capital gains", allow_negative=True
                )
            if "long_term" in cg:
                TaxDataValidator.validate_monetary_amount(
                    cg["long_term"], "Long-term capital gains", allow_negative=True
                )
            self._income["capital_gains"] = cg

    def set_deductions(self, **kwargs):
        """Set and validate deduction information"""
        if "standard_or_itemized" in kwargs:
            if kwargs["standard_or_itemized"] not in ["standard", "itemized"]:
                raise ValidationError(
                    "Must specify 'standard' or 'itemized' deductions"
                )
            self._deductions["standard_or_itemized"] = kwargs["standard_or_itemized"]

        if "itemized_amounts" in kwargs:
            itemized = kwargs["itemized_amounts"]

            # Validate each itemized deduction
            if "state_local_taxes" in itemized:
                TaxDataValidator.validate_monetary_amount(
                    itemized["state_local_taxes"], "SALT"
                )
                if itemized["state_local_taxes"] > SALT_DEDUCTION_LIMIT:
                    raise ValidationError(
                        f"SALT deduction exceeds maximum allowed: ${SALT_DEDUCTION_LIMIT:,}"
                    )

            for field in [
                "medical",
                "mortgage_interest",
                "charitable",
                "casualty_losses",
            ]:
                if field in itemized:
                    TaxDataValidator.validate_monetary_amount(itemized[field], field)

            self._deductions["itemized_amounts"] = itemized

        if "above_the_line" in kwargs:
            above_line = kwargs["above_the_line"]

            if "student_loan_interest" in above_line:
                TaxDataValidator.validate_monetary_amount(
                    above_line["student_loan_interest"], "Student loan interest"
                )
                if above_line["student_loan_interest"] > STUDENT_LOAN_INTEREST_LIMIT:
                    raise ValidationError(
                        f"Student loan interest deduction cannot exceed ${STUDENT_LOAN_INTEREST_LIMIT}"
                    )

            if "ira_contribution" in above_line:
                TaxDataValidator.validate_monetary_amount(
                    above_line["ira_contribution"], "IRA contribution"
                )
                max_contribution = IRA_CONTRIBUTION_LIMIT
                if (
                    hasattr(self, "_personal_info")
                    and "date_of_birth" in self._personal_info
                ):
                    age = (
                        datetime.now().year - self._personal_info["date_of_birth"].year
                    )
                    if age >= IRA_CATCH_UP_AGE:
                        max_contribution += IRA_CATCH_UP_AMOUNT

                if above_line["ira_contribution"] > max_contribution:
                    raise ValidationError(
                        f"IRA contribution exceeds limit of ${max_contribution:,}"
                    )

            self._deductions["above_the_line"] = above_line

    def set_credits(self, **kwargs):
        """Set and validate tax credit information"""
        if "child_tax_credit_eligible_children" in kwargs:
            num_children = kwargs["child_tax_credit_eligible_children"]
            if not isinstance(num_children, int) or num_children < 0:
                raise ValidationError(
                    "Number of eligible children must be a non-negative integer"
                )

            if hasattr(self, "_personal_info") and "dependents" in self._personal_info:
                child_dependents = [
                    d
                    for d in self._personal_info["dependents"]
                    if d["relationship"] in ["child", "stepchild", "foster_child"]
                ]
                if num_children > len(child_dependents):
                    raise ValidationError(
                        "Number of CTC eligible children exceeds number of child dependents"
                    )

            self._credits["child_tax_credit_eligible_children"] = num_children

        if "education_credits" in kwargs:
            TaxDataValidator.validate_monetary_amount(
                kwargs["education_credits"], "Education credits"
            )
            if kwargs["education_credits"] > 10000:
                raise ValidationError("Education credits seem unusually high")
            self._credits["education_credits"] = kwargs["education_credits"]

        if "earned_income_credit" in kwargs:
            TaxDataValidator.validate_monetary_amount(
                kwargs["earned_income_credit"], "EIC"
            )
            if kwargs["earned_income_credit"] > 7830:
                raise ValidationError("EIC exceeds maximum allowed")
            self._credits["earned_income_credit"] = kwargs["earned_income_credit"]

    def set_withholdings(self, **kwargs):
        """Set and validate tax withholding information"""
        withholding_fields = [
            "federal_income_tax_withheld",
            "social_security_withheld",
            "medicare_withheld",
            "estimated_tax_payments",
        ]

        for field in withholding_fields:
            if field in kwargs:
                TaxDataValidator.validate_monetary_amount(kwargs[field], field)
                self._withholdings[field] = kwargs[field]

        # Cross-validate withholdings with income
        if "social_security_withheld" in self._withholdings and "wages" in self._income:
            from .constants import SOCIAL_SECURITY_WAGE_BASE, SOCIAL_SECURITY_RATE

            max_ss_withholding = (
                min(self._income["wages"], SOCIAL_SECURITY_WAGE_BASE)
                * SOCIAL_SECURITY_RATE
            )
            if (
                self._withholdings["social_security_withheld"]
                > max_ss_withholding * 1.1
            ):
                raise ValidationError(
                    "Social Security withholding exceeds expected amount"
                )

    def validate_complete_return(self):
        """Validate that all required information is present for filing"""
        required_personal = ["ssn", "filing_status", "date_of_birth"]
        for field in required_personal:
            if field not in self._personal_info:
                raise MissingDataError(f"Missing required field: {field}")

        if not self._income:
            raise MissingDataError("No income information provided")

        if self._personal_info["filing_status"] == "head_of_household":
            if not self._personal_info.get("dependents"):
                raise ValidationError(
                    "Head of household status requires at least one dependent"
                )

        return True

    @property
    def personal_info(self):
        return self._personal_info.copy()

    @property
    def income(self):
        return self._income.copy()

    @property
    def deductions(self):
        return self._deductions.copy()

    @property
    def credits(self):
        return self._credits.copy()

    @property
    def withholdings(self):
        return self._withholdings.copy()
