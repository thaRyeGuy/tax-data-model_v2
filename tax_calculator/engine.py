"""Main tax calculation engine"""

from typing import Dict
from .models import ValidatedTaxpayer
from .calculations.income import calculate_agi
from .calculations.deductions import calculate_total_deductions
from .calculations.taxes import calculate_regular_tax, calculate_amt
from .calculations.credits import apply_credits
from .calculations.payroll import calculate_self_employment_tax
from .exceptions import CalculationError

class TaxCalculatorEngine:
    """Main tax calculation engine that orchestrates all calculations"""
    
    def __init__(self):
        self.tax_year = 2025
    
    def calculate_final_tax(self, taxpayer: ValidatedTaxpayer) -> Dict[str, float]:
        """Perform complete tax calculation"""
        try:
            # Validate complete return
            taxpayer.validate_complete_return()
            
            # Step 1: Calculate AGI
            agi = calculate_agi(taxpayer)
            
            # Step 2: Calculate deductions
            deduction_amount, qbi_deduction = calculate_total_deductions(taxpayer, agi)
            
            # Step 3: Calculate taxable income
            taxable_income = max(0, agi - deduction_amount - qbi_deduction)
            
            # Step 4: Calculate regular tax
            regular_tax = calculate_regular_tax(taxable_income, taxpayer)
            
            # Step 5: Calculate AMT
            amt = calculate_amt(taxpayer)
            
            # Step 6: Take greater of regular tax or AMT
            income_tax = max(regular_tax, amt)
            
            # Step 7: Calculate self-employment tax
            se_tax = calculate_self_employment_tax(taxpayer)
            
            # Step 8: Total tax before credits
            total_tax_before_credits = income_tax + se_tax
            
            # Step 9: Apply credits (only to income tax, not SE tax)
            tax_after_credits = apply_credits(income_tax, taxpayer)
            total_tax = tax_after_credits + se_tax
            
            # Step 10: Calculate payments
            total_payments = 0
            withholdings = taxpayer.withholdings
            total_payments += withholdings.get('federal_income_tax_withheld', 0)
            total_payments += withholdings.get('estimated_tax_payments', 0)
            
            # Step 11: Calculate refund or amount owed
            refund_or_owed = total_payments - total_tax
            
            # Calculate effective tax rate
            effective_rate = (total_tax / agi * 100) if agi > 0 else 0
            
            return {
                'agi': round(agi, 2),
                'deduction_amount': round(deduction_amount, 2),
                'qbi_deduction': round(qbi_deduction, 2),
                'taxable_income': round(taxable_income, 2),
                'regular_tax': round(regular_tax, 2),
                'amt': round(amt, 2),
                'income_tax': round(income_tax, 2),
                'self_employment_tax': round(se_tax, 2),
                'total_tax_before_credits': round(total_tax_before_credits, 2),
                'total_tax': round(total_tax, 2),
                'total_payments': round(total_payments, 2),
                'refund_or_owed': round(refund_or_owed, 2),
                'effective_tax_rate': round(effective_rate, 2)
            }
            
        except Exception as e:
            raise CalculationError(f"Tax calculation failed: {str(e)}")