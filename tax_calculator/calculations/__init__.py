"""Tax calculation submodules"""

from .income import calculate_agi
from .deductions import calculate_total_deductions
from .taxes import calculate_regular_tax, calculate_amt
from .credits import apply_credits
from .payroll import calculate_self_employment_tax

__all__ = [
    "calculate_agi",
    "calculate_total_deductions",
    "calculate_regular_tax",
    "calculate_amt",
    "apply_credits",
    "calculate_self_employment_tax",
]
