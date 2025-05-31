 examples/basic_example.py
"""Basic example of using the tax calculator"""

from datetime import date
from tax_calculator import ValidatedTaxpayer, TaxCalculatorEngine, ValidationError

def basic_single_filer_example():
    """Example: Single filer with standard deduction"""
    print("=== Basic Single Filer Example ===\n")
    
    try:
        # Create taxpayer
        taxpayer = ValidatedTaxpayer()
        
        # Set personal information
        taxpayer.set_personal_info(
            ssn='123-45-6789',
            filing_status='single',
            date_of_birth=date(1990, 5, 15),
            is_blind=False,
            is_elderly=False
        )
        
        # Set income
        taxpayer.set_income(
            wages=65000,
            interest=500,
            dividends=1200
        )
        
        # Use standard deduction
        taxpayer.set_deductions(standard_or_itemized='standard')
        
        # Set withholdings
        taxpayer.set_withholdings(
            federal_income_tax_withheld=8500,
            social_security_withheld=4030,
            medicare_withheld=942.50
        )
        
        # Calculate taxes
        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)
        
        # Display results
        print(f"Gross Income: ${results['agi']:,.2f}")
        print(f"Standard Deduction: ${results['deduction_amount']:,.2f}")
        print(f"Taxable Income: ${results['taxable_income']:,.2f}")
        print(f"Federal Income Tax: ${results['income_tax']:,.2f}")
        print(f"Total Tax: ${results['total_tax']:,.2f}")
        print(f"Total Payments: ${results['total_payments']:,.2f}")
        
        if results['refund_or_owed'] > 0:
            print(f"Refund: ${results['refund_or_owed']:,.2f}")
        else:
            print(f"Amount Owed: ${abs(results['refund_or_owed']):,.2f}")
        
        print(f"Effective Tax Rate: {results['effective_tax_rate']:.2f}%")
        
    except ValidationError as e:
        print(f"Validation Error: {e}")
    except Exception as e:
        print(f"Error: {e}")

def basic_married_couple_example():
    """Example: Married couple filing jointly"""
    print("\n=== Married Filing Jointly Example ===\n")
    
    try:
        # Create taxpayer
        taxpayer = ValidatedTaxpayer()
        
        # Set personal information
        taxpayer.set_personal_info(
            ssn='987-65-4321',
            filing_status='married_filing_jointly',
            date_of_birth=date(1985, 3, 20),
            dependents=[
                {
                    'ssn': '111-22-3333',
                    'name': 'Emma Johnson',
                    'relationship': 'child',
                    'date_of_birth': date(2018, 7, 10)
                }
            ]
        )
        
        # Set combined income
        taxpayer.set_income(
            wages=95000,  # Combined wages
            interest=1500,
            dividends=2500,
            capital_gains={'long_term': 5000}
        )
        
        # Use standard deduction
        taxpayer.set_deductions(standard_or_itemized='standard')
        
        # Set child tax credit
        taxpayer.set_credits(child_tax_credit_eligible_children=1)
        
        # Set withholdings
        taxpayer.set_withholdings(
            federal_income_tax_withheld=12000,
            social_security_withheld=5890,
            medicare_withheld=1377.50
        )
        
        # Calculate taxes
        engine = TaxCalculatorEngine()
        results = engine.calculate_final_tax(taxpayer)
        
        # Display results
        print(f"Adjusted Gross Income: ${results['agi']:,.2f}")
        print(f"Standard Deduction: ${results['deduction_amount']:,.2f}")
        print(f"Taxable Income: ${results['taxable_income']:,.2f}")
        print(f"Federal Income Tax: ${results['income_tax']:,.2f}")
        print(f"Child Tax Credit Applied")
        print(f"Total Tax: ${results['total_tax']:,.2f}")
        print(f"Total Payments: ${results['total_payments']:,.2f}")
        
        if results['refund_or_owed'] > 0:
            print(f"Refund: ${results['refund_or_owed']:,.2f}")
        else:
            print(f"Amount Owed: ${abs(results['refund_or_owed']):,.2f}")
        
        print(f"Effective Tax Rate: {results['effective_tax_rate']:.2f}%")
        
    except ValidationError as e:
        print(f"Validation Error: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    basic_single_filer_example()
    basic_married_couple_example()

