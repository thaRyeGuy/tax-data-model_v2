"""Tax tables, rates, and constants for 2025 US Tax Code"""

TAX_YEAR = 2025

# Tax brackets by filing status
TAX_BRACKETS = {
    'single': [
        {'min': 0, 'max': 11600, 'rate': 0.10},
        {'min': 11600, 'max': 47150, 'rate': 0.12},
        {'min': 47150, 'max': 100525, 'rate': 0.22},
        {'min': 100525, 'max': 191950, 'rate': 0.24},
        {'min': 191950, 'max': 243725, 'rate': 0.32},
        {'min': 243725, 'max': 609350, 'rate': 0.35},
        {'min': 609350, 'max': float('inf'), 'rate': 0.37}
    ],
    'married_filing_jointly': [
        {'min': 0, 'max': 23200, 'rate': 0.10},
        {'min': 23200, 'max': 94300, 'rate': 0.12},
        {'min': 94300, 'max': 201050, 'rate': 0.22},
        {'min': 201050, 'max': 383900, 'rate': 0.24},
        {'min': 383900, 'max': 487450, 'rate': 0.32},
        {'min': 487450, 'max': 731200, 'rate': 0.35},
        {'min': 731200, 'max': float('inf'), 'rate': 0.37}
    ],
    'married_filing_separately': [
        {'min': 0, 'max': 11600, 'rate': 0.10},
        {'min': 11600, 'max': 47150, 'rate': 0.12},
        {'min': 47150, 'max': 100525, 'rate': 0.22},
        {'min': 100525, 'max': 191950, 'rate': 0.24},
        {'min': 191950, 'max': 243725, 'rate': 0.32},
        {'min': 243725, 'max': 365600, 'rate': 0.35},
        {'min': 365600, 'max': float('inf'), 'rate': 0.37}
    ],
    'head_of_household': [
        {'min': 0, 'max': 16550, 'rate': 0.10},
        {'min': 16550, 'max': 63100, 'rate': 0.12},
        {'min': 63100, 'max': 100500, 'rate': 0.22},
        {'min': 100500, 'max': 191950, 'rate': 0.24},
        {'min': 191950, 'max': 243700, 'rate': 0.32},
        {'min': 243700, 'max': 609350, 'rate': 0.35},
        {'min': 609350, 'max': float('inf'), 'rate': 0.37}
    ]
}

# Standard deductions
STANDARD_DEDUCTIONS = {
    'single': 14600,
    'married_filing_jointly': 29200,
    'married_filing_separately': 14600,
    'head_of_household': 21900,
    'qualifying_widow': 29200
}

# Additional standard deduction for elderly/blind
ADDITIONAL_STANDARD_DEDUCTION = {
    'single': 1950,
    'married': 1550
}

# Capital gains tax rates
CAPITAL_GAINS_RATES = {
    'single': [
        {'min': 0, 'max': 47025, 'rate': 0.0},
        {'min': 47025, 'max': 518900, 'rate': 0.15},
        {'min': 518900, 'max': float('inf'), 'rate': 0.20}
    ],
    'married_filing_jointly': [
        {'min': 0, 'max': 94050, 'rate': 0.0},
        {'min': 94050, 'max': 583750, 'rate': 0.15},
        {'min': 583750, 'max': float('inf'), 'rate': 0.20}
    ],
    'married_filing_separately': [
        {'min': 0, 'max': 47025, 'rate': 0.0},
        {'min': 47025, 'max': 291850, 'rate': 0.15},
        {'min': 291850, 'max': float('inf'), 'rate': 0.20}
    ],
    'head_of_household': [
        {'min': 0, 'max': 63000, 'rate': 0.0},
        {'min': 63000, 'max': 551350, 'rate': 0.15},
        {'min': 551350, 'max': float('inf'), 'rate': 0.20}
    ]
}

# AMT exemptions and phase-outs
AMT_EXEMPTIONS = {
    'single': 85700,
    'married_filing_jointly': 133300,
    'married_filing_separately': 66650,
    'head_of_household': 85700
}

AMT_PHASE_OUT = {
    'single': 609350,
    'married_filing_jointly': 1218700,
    'married_filing_separately': 609350,
    'head_of_household': 609350
}

# AMT rates
AMT_RATES = [
    {'threshold': 0, 'rate': 0.26},
    {'threshold': 220700, 'rate': 0.28}
]

# Social Security wage base and rates
SOCIAL_SECURITY_WAGE_BASE = 168600
SOCIAL_SECURITY_RATE = 0.062
MEDICARE_RATE = 0.0145
ADDITIONAL_MEDICARE_RATE = 0.009
SELF_EMPLOYMENT_FACTOR = 0.9235

# Medicare surtax thresholds
MEDICARE_SURTAX_THRESHOLDS = {
    'single': 200000,
    'married_filing_jointly': 250000,
    'married_filing_separately': 125000,
    'head_of_household': 200000
}

# NIIT thresholds
NIIT_THRESHOLDS = {
    'single': 200000,
    'married_filing_jointly': 250000,
    'married_filing_separately': 125000,
    'head_of_household': 200000
}
NIIT_RATE = 0.038

# Child tax credit
CHILD_TAX_CREDIT = {
    'amount': 2000,
    'refundable': 1700,
    'phase_out': {
        'single': 200000,
        'married_filing_jointly': 400000
    }
}

# Deduction limits
SALT_DEDUCTION_LIMIT = 10000
STUDENT_LOAN_INTEREST_LIMIT = 2500
MORTGAGE_INTEREST_LIMIT = 750000
CHARITABLE_AGI_LIMIT = 0.60
MEDICAL_AGI_FLOOR = 0.075

# IRA contribution limits
IRA_CONTRIBUTION_LIMIT = 7000
IRA_CATCH_UP_AGE = 50
IRA_CATCH_UP_AMOUNT = 1000

# QBI deduction
QBI_RATE = 0.20
QBI_PHASE_OUT = {
    'single': 191950,
    'married_filing_jointly': 383900
}