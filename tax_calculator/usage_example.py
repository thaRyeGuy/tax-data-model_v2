# main.py - Example usage
from datetime import date
from tax_calculator import ValidatedTaxpayer, TaxCalculatorEngine, ValidationError


def main():
    try:
        # Create taxpayer
        taxpayer = ValidatedTaxpayer()

        # Set personal info
        taxpayer.set_personal_info(
            ssn="123-45-6789",
            filing_status="married_filing_jointly",
            date_of_birth=date(1985, 6, 15),
        )

        # Set income
        taxpayer.set_income(
            wages=120000,
            interest=2500,
            dividends=3000,
            capital_gains={"long_term": 10000},
        )

        # Set deductions
        taxpayer.set_deductions(
            standard_or_itemized="itemized",
            itemized_amounts={
                "state_local_taxes": 10000,
                "mortgage_interest": 12000,
                "charitable": 5000,
            },
        )

        # Set withholdings
        taxpayer.set_withholdings(federal_income_tax_withheld=18000)

        # Calculate taxes
        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)

        # Display results
        print("\nTax Calculation Results:")
        print(f"AGI: ${results['agi']:,.2f}")
        print(f"Taxable Income: ${results['taxable_income']:,.2f}")
        print(f"Federal Income Tax: ${results['income_tax']:,.2f}")
        print(f"Total Tax: ${results['total_tax']:,.2f}")
        print(f"Total Payments: ${results['total_payments']:,.2f}")
        print(
            f"Refund: ${results['refund_or_owed']:,.2f}"
            if results["refund_or_owed"] > 0
            else f"Amount Owed: ${abs(results['refund_or_owed']):,.2f}"
        )
        print(f"Effective Tax Rate: {results['effective_tax_rate']:.2f}%")

    except ValidationError as e:
        print(f"Validation Error: {e}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
