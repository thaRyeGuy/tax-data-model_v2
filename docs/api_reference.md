# docs/api_reference.md

# US Tax Calculator API Reference

## Overview

The US Tax Calculator provides a comprehensive API for calculating federal income taxes according to the 2025 tax code. This document details all classes, methods, and functions available in the library.

## Core Classes

### ValidatedTaxpayer

The main data model for storing taxpayer information with built-in validation.

#### Constructor
```python
taxpayer = ValidatedTaxpayer()
```

#### Methods

##### set_personal_info(**kwargs)
Set and validate personal taxpayer information.

**Parameters:**
- `ssn` (str): Social Security Number in format XXX-XX-XXXX
- `filing_status` (str): One of 'single', 'married_filing_jointly', 'married_filing_separately', 'head_of_household'
- `date_of_birth` (date): Taxpayer's date of birth
- `is_blind` (bool, optional): Whether taxpayer qualifies for blind deduction
- `is_elderly` (bool, optional): Whether taxpayer qualifies for elderly deduction
- `dependents` (list, optional): List of dependent dictionaries

**Example:**
```python
taxpayer.set_personal_info(
    ssn='123-45-6789',
    filing_status='single',
    date_of_birth=date(1990, 1, 1)
)
```

##### set_income(**kwargs)
Set and validate income information.

**Parameters:**
- `wages` (float): W-2 wages and salaries
- `interest` (float): Interest income
- `dividends` (float): Ordinary dividends
- `qualified_dividends` (float): Qualified dividends
- `capital_gains` (dict): Dictionary with 'short_term' and 'long_term' keys
- `business_income` (float): Schedule C business income
- `retirement_distributions` (float): IRA/401(k) distributions
- `social_security` (float): Social Security benefits
- `unemployment` (float): Unemployment compensation
- `rental_income` (float): Rental income
- `farm_income` (float): Farm income

**Example:**
```python
taxpayer.set_income(
    wages=75000,
    interest=500,
    capital_gains={'short_term': 1000, 'long_term': 5000}
)
```

##### set_deductions(**kwargs)
Set and validate deduction information.

**Parameters:**
- `standard_or_itemized` (str): Either 'standard' or 'itemized'
- `itemized_amounts` (dict): Dictionary of itemized deductions
  - `medical` (float): Medical expenses
  - `state_local_taxes` (float): State and local taxes (capped at $10,000)
  - `mortgage_interest` (float): Mortgage interest
  - `charitable` (float): Charitable contributions
  - `casualty_losses` (float): Casualty losses
- `above_the_line` (dict): Above-the-line deductions
  - `student_loan_interest` (float): Student loan interest (max $2,500)
  - `ira_contribution` (float): IRA contributions
  - `hsa_contribution` (float): HSA contributions

##### set_credits(**kwargs)
Set and validate tax credit information.

**Parameters:**
- `child_tax_credit_eligible_children` (int): Number of qualifying children
- `education_credits` (float): Education credit amount
- `earned_income_credit` (float): EIC amount
- `dependent_care_credit` (float): Dependent care credit

##### set_withholdings(**kwargs)
Set and validate tax withholding information.

**Parameters:**
- `federal_income_tax_withheld` (float): Federal tax withheld from paychecks
- `social_security_withheld` (float): Social Security tax withheld
- `medicare_withheld` (float): Medicare tax withheld
- `estimated_tax_payments` (float): Quarterly estimated tax payments

##### validate_complete_return()
Validates that all required information is present for tax calculation.

**Returns:** bool

**Raises:** 
- `MissingDataError`: If required fields are missing
- `ValidationError`: If data is inconsistent

### TaxCalculatorEngine

The main calculation engine that performs all tax computations.

#### Constructor
```python
engine = TaxCalculatorEngine()
```

#### Methods

##### calculate_final_tax(taxpayer: ValidatedTaxpayer) -> Dict[str, float]
Performs complete tax calculation for a taxpayer.

**Parameters:**
- `taxpayer`: A ValidatedTaxpayer instance with complete information

**Returns:** Dictionary containing:
- `agi`: Adjusted Gross Income
- `deduction_amount`: Total deductions (standard or itemized)
- `qbi_deduction`: Qualified Business Income deduction
- `taxable_income`: Taxable income after all deductions
- `regular_tax`: Regular income tax before AMT
- `amt`: Alternative Minimum Tax
- `income_tax`: Greater of regular tax or AMT
- `self_employment_tax`: Self-employment tax if applicable
- `total_tax_before_credits`: Total tax before credits
- `total_tax`: Final tax after all credits
- `total_payments`: Total withholdings and payments
- `refund_or_owed`: Positive for refund, negative for amount owed
- `effective_tax_rate`: Effective tax rate as percentage

**Example:**
```python
results = engine.calculate_final_tax(taxpayer)
print(f"Total Tax: ${results['total_tax']:,.2f}")
```

## Calculation Functions

### Income Calculations (calculations.income)

#### calculate_agi(taxpayer: ValidatedTaxpayer) -> float
Calculates Adjusted Gross Income.

#### calculate_gross_income(taxpayer: ValidatedTaxpayer) -> float
Calculates total gross income from all sources.

#### calculate_taxable_social_security(provisional_income: float, ss_income: float, taxpayer: ValidatedTaxpayer) -> float
Calculates the taxable portion of Social Security benefits.

### Deduction Calculations (calculations.deductions)

#### calculate_standard_deduction(taxpayer: ValidatedTaxpayer) -> float
Calculates standard deduction including additional amounts for elderly/blind.

#### calculate_itemized_deductions(taxpayer: ValidatedTaxpayer, agi: float) -> float
Calculates total itemized deductions with appropriate limits.

#### calculate_qbi_deduction(taxpayer: ValidatedTaxpayer, agi: float, taxable_income_before_qbi: float) -> float
Calculates Qualified Business Income deduction.

### Tax Calculations (calculations.taxes)

#### calculate_regular_tax(taxable_income: float, taxpayer: ValidatedTaxpayer) -> float
Calculates regular income tax including capital gains tax and NIIT.

#### calculate_amt(taxpayer: ValidatedTaxpayer) -> float
Calculates Alternative Minimum Tax.

### Credit Calculations (calculations.credits)

#### calculate_child_tax_credit(taxpayer: ValidatedTaxpayer, agi: float) -> Tuple[float, float]
Calculates Child Tax Credit and refundable portion.

#### apply_credits(tax_before_credits: float, taxpayer: ValidatedTaxpayer) -> float
Applies all tax credits and returns final tax.

### Payroll Tax Calculations (calculations.payroll)

#### calculate_self_employment_tax(taxpayer: ValidatedTaxpayer) -> float
Calculates self-employment tax including additional Medicare tax.

## Exceptions

### ValidationError
Raised when input data fails validation rules.

```python
try:
    taxpayer.set_income(wages=-1000)
except ValidationError as e:
    print(f"Invalid input: {e}")
```

### MissingDataError
Raised when required data is missing.

### CalculationError
Raised when calculation encounters an error.

## Constants

The library uses constants defined in `constants.py` for all tax rates and limits:

- `TAX_BRACKETS`: Tax rate brackets by filing status
- `STANDARD_DEDUCTIONS`: Standard deduction amounts
- `CAPITAL_GAINS_RATES`: Long-term capital gains rates
- `AMT_EXEMPTIONS`: AMT exemption amounts
- `CHILD_TAX_CREDIT`: Child tax credit parameters
- Various deduction limits (SALT, student loan interest, etc.)

## Validators

### TaxDataValidator

Static methods for validating tax data:

- `validate_ssn_or_itin(ssn: str) -> bool`
- `validate_filing_status(status: str) -> bool`
- `validate_date_of_birth(dob: date) -> bool`
- `validate_monetary_amount(amount: float, field_name: str, allow_negative: bool = False) -> bool`
- `validate_dependent(dependent: Dict) -> bool`

---
