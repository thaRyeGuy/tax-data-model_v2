"""Custom exceptions for tax calculator"""


class TaxCalculatorError(Exception):
    """Base exception for tax calculator"""

    pass


class ValidationError(TaxCalculatorError):
    """Raised when input validation fails"""

    pass


class CalculationError(TaxCalculatorError):
    """Raised when calculation encounters an error"""

    pass


class MissingDataError(TaxCalculatorError):
    """Raised when required data is missing"""

    pass
