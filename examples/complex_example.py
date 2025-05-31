# examples/complex_example.py
"""Complex tax scenarios with multiple income sources and deductions"""

from datetime import date
from tax_calculator import ValidatedTaxpayer, TaxCalculatorEngine, ValidationError


def self_employed_example():
    """Example: Self-employed individual with business income"""
    print("=== Self-Employed Individual Example ===\n")

    try:
        taxpayer = ValidatedTaxpayer()

        # Personal info
        taxpayer.set_personal_info(
            ssn="555-44-3333", filing_status="single", date_of_birth=date(1988, 11, 5)
        )

        # Mixed income sources
        taxpayer.set_income(
            wages=25000,  # Part-time W-2 job
            business_income=75000,  # Self-employment income
            interest=800,
            capital_gains={"short_term": 2000, "long_term": 8000},
        )

        # Itemized deductions
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 8500,
                "mortgage_interest": 12000,
                "charitable": 3500,
                "medical": 5000,  # Will be subject to AGI floor
            },
            above_the_line={"ira_contribution": 6000, "hsa_contribution": 3650},
        )

        # Estimated tax payments
        taxpayer.set_withholdings(
            federal_income_tax_withheld=3000,  # From W-2 job
            estimated_tax_payments=18000,  # Quarterly payments
        )

        # Calculate
        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        # Display comprehensive results
        print("INCOME SUMMARY:")
        print(f"  Wages: $25,000.00")
        print(f"  Business Income: $75,000.00")
        print(f"  Investment Income: $10,800.00")
        print(f"  Gross Income: ${results['agi'] + results['deduction_amount']:,.2f}")

        print("\nDEDUCTIONS:")
        print(f"  Above-the-line: $9,650.00")
        print(f"  Itemized: ${results['deduction_amount']:,.2f}")
        print(f"  QBI Deduction: ${results['qbi_deduction']:,.2f}")

        print("\nTAX CALCULATION:")
        print(f"  AGI: ${results['agi']:,.2f}")
        print(f"  Taxable Income: ${results['taxable_income']:,.2f}")
        print(f"  Regular Tax: ${results['regular_tax']:,.2f}")
        print(f"  Self-Employment Tax: ${results['self_employment_tax']:,.2f}")
        print(f"  Total Tax: ${results['total_tax']:,.2f}")

        print("\nPAYMENTS:")
        print(f"  Federal Withholding: $3,000.00")
        print(f"  Estimated Payments: $18,000.00")
        print(f"  Total Payments: ${results['total_payments']:,.2f}")

        if results["refund_or_owed"] > 0:
            print(f"\nRefund: ${results['refund_or_owed']:,.2f}")
        else:
            print(f"\nAmount Owed: ${abs(results['refund_or_owed']):,.2f}")

        print(f"\nEffective Tax Rate: {results['effective_tax_rate']:.2f}%")

    except Exception as e:
        print(f"Error: {e}")


def high_income_amt_example():
    """Example: High-income taxpayer subject to AMT"""
    print("\n=== High Income AMT Example ===\n")

    try:
        taxpayer = ValidatedTaxpayer()

        # Personal info
        taxpayer.set_personal_info(
            ssn="888-99-7777",
            filing_status="married_filing_jointly",
            date_of_birth=date(1975, 4, 12),
        )

        # High income with various sources
        taxpayer.set_income(
            wages=450000,
            interest=15000,
            dividends=25000,
            qualified_dividends=20000,
            capital_gains={"long_term": 150000},
            business_income=100000,
        )

        # Large itemized deductions
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 10000,  # Capped
                "mortgage_interest": 35000,
                "charitable": 75000,
                "medical": 20000,
            },
        )

        # Substantial withholdings
        taxpayer.set_withholdings(
            federal_income_tax_withheld=180000, estimated_tax_payments=50000
        )

        # Calculate
        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        # Display results with AMT analysis
        print("HIGH INCOME TAX ANALYSIS:")
        print(f"  Total Income: ${results['agi']:,.2f}")
        print(f"  Regular Tax: ${results['regular_tax']:,.2f}")
        print(f"  AMT: ${results['amt']:,.2f}")
        print(f"  Tax Before Credits: ${results['income_tax']:,.2f}")

        if results["amt"] > results["regular_tax"]:
            print("  *** Subject to Alternative Minimum Tax ***")

        print(f"\nTotal Tax Liability: ${results['total_tax']:,.2f}")
        print(f"Total Payments: ${results['total_payments']:,.2f}")

        if results["refund_or_owed"] > 0:
            print(f"Refund: ${results['refund_or_owed']:,.2f}")
        else:
            print(f"Amount Owed: ${abs(results['refund_or_owed']):,.2f}")

        print(f"\nEffective Tax Rate: {results['effective_tax_rate']:.2f}%")

    except Exception as e:
        print(f"Error: {e}")


def retirement_income_example():
    """Example: Retiree with Social Security and retirement distributions"""
    print("\n=== Retirement Income Example ===\n")

    try:
        taxpayer = ValidatedTaxpayer()

        # Elderly taxpayer
        taxpayer.set_personal_info(
            ssn="333-44-5555",
            filing_status="married_filing_jointly",
            date_of_birth=date(1958, 8, 30),
            is_elderly=True,  # Over 65
        )

        # Retirement income sources
        taxpayer.set_income(
            wages=15000,  # Part-time work
            interest=3000,
            dividends=8000,
            qualified_dividends=6000,
            retirement_distributions=45000,  # IRA/401k
            social_security=36000,  # Combined SS benefits
            capital_gains={"long_term": 12000},
        )

        # Standard deduction with elderly bonus
        taxpayer.set_deductions(standard_or_itemized="standard")

        # Withholdings from retirement accounts
        taxpayer.set_withholdings(
            federal_income_tax_withheld=8000, estimated_tax_payments=2000
        )

        # Calculate
        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        # Display retirement-specific analysis
        print("RETIREMENT INCOME ANALYSIS:")
        print(f"  Part-time Wages: $15,000.00")
        print(f"  Retirement Distributions: $45,000.00")
        print(f"  Social Security (taxable portion): Calculated based on income")
        print(f"  Investment Income: $23,000.00")

        print(
            f"\nStandard Deduction (with elderly bonus): ${results['deduction_amount']:,.2f}"
        )
        print(f"Taxable Income: ${results['taxable_income']:,.2f}")
        print(f"Federal Tax: ${results['total_tax']:,.2f}")

        if results["refund_or_owed"] > 0:
            print(f"\nExpected Refund: ${results['refund_or_owed']:,.2f}")
        else:
            print(f"\nAmount Owed: ${abs(results['refund_or_owed']):,.2f}")

        print(f"\nEffective Tax Rate: {results['effective_tax_rate']:.2f}%")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    self_employed_example()
    high_income_amt_example()
    retirement_income_example()
