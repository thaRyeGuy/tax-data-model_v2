# docs/contributing.md

# Contributing to US Tax Calculator

Thank you for your interest in contributing to the US Tax Calculator project! This guide will help you get started.

## Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- Virtual environment tool (venv, virtualenv, or conda)

### Setting Up Development Environment

1. **Fork and Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/us-tax-calculator.git
   cd us-tax-calculator
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -e .  # Install package in development mode
   ```

4. **Run Tests**
   ```bash
   pytest tests/
   ```

## Development Guidelines

### Code Style

We use Black for code formatting and follow PEP 8 guidelines:

```bash
# Format code
black tax_calculator/ tests/

# Check linting
pylint tax_calculator/
```

### Project Structure

```
tax_calculator/
├── __init__.py          # Package initialization
├── constants.py         # Tax rates and limits
├── exceptions.py        # Custom exceptions
├── validators.py        # Input validation
├── models.py           # Data models
├── engine.py           # Main calculation engine
├── calculations/       # Calculation modules
│   ├── income.py
│   ├── deductions.py
│   ├── taxes.py
│   ├── credits.py
│   └── payroll.py
└── utils.py           # Utility functions
```

### Making Changes

1. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Your Changes**
   - Write clean, documented code
   - Add or update tests
   - Update documentation if needed

3. **Test Your Changes**
   ```bash
   # Run all tests
   pytest tests/
   
   # Run specific test file
   pytest tests/test_validators.py
   
   # Run with coverage
   pytest --cov=tax_calculator tests/
   ```

4. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "feat: add new feature description"
   ```

   Follow conventional commit format:
   - `feat:` New feature
   - `fix:` Bug fix
   - `docs:` Documentation changes
   - `test:` Test additions or changes
   - `refactor:` Code refactoring
   - `chore:` Maintenance tasks

## Testing Guidelines

### Writing Tests

1. **Test File Naming**: Use `test_<module_name>.py`

2. **Test Structure**:
   ```python
   class TestFeatureName:
       def test_specific_behavior(self):
           # Arrange
           taxpayer = ValidatedTaxpayer()
           
           # Act
           result = some_function(taxpayer)
           
           # Assert
           assert result == expected_value
   ```

3. **Use Fixtures**: Define reusable test data in `conftest.py`

4. **Test Edge Cases**: Include tests for:
   - Boundary values
   - Invalid inputs
   - Error conditions
   - All filing statuses

### Test Coverage

Aim for at least 90% test coverage:

```bash
pytest --cov=tax_calculator --cov-report=html tests/
# Open htmlcov/index.html to view coverage report
```

## Adding New Features

### 1. Tax Law Updates

When tax laws change:

1. Update constants in `constants.py`
2. Modify calculations if needed
3. Update tests with new values
4. Update documentation

Example:
```python
# constants.py
STANDARD_DEDUCTIONS = {
    'single': 14600,  # Updated for 2025
    # ...
}
```

### 2. New Income Types

To add a new income type:

1. Add to income validation in `models.py`
2. Update `calculate_gross_income()` in `calculations/income.py`
3. Add tests in `test_income.py`
4. Update API documentation

### 3. New Credits or Deductions

1. Add validation rules
2. Implement calculation logic
3. Integrate into main engine
4. Add comprehensive tests
5. Document the feature

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def calculate_credit(taxpayer: ValidatedTaxpayer, agi: float) -> float:
    """Calculate a specific tax credit.
    
    Args:
        taxpayer: ValidatedTaxpayer instance with complete data
        agi: Adjusted gross income
        
    Returns:
        float: Credit amount
        
    Raises:
        ValidationError: If taxpayer data is invalid
    """
```

### Updating Documentation

- **API Changes**: Update `docs/api_reference.md`
- **Calculation Changes**: Update `docs/calculation_guide.md`
- **README**: Update examples if API changes

## Pull Request Process

1. **Before Submitting**:
   - Ensure all tests pass
   - Run code formatting
   - Update documentation
   - Add entry to CHANGELOG

2. **PR Description**:
   - Describe what changes were made
   - Explain why the changes are needed
   - Reference any related issues
   - Include test results

3. **PR Template**:
   ```markdown
   ## Description
   Brief description of changes
   
   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Documentation update
   - [ ] Performance improvement
   
   ## Testing
   - [ ] All tests pass
   - [ ] New tests added
   - [ ] Coverage maintained/improved
   
   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Self-review completed
   - [ ] Documentation updated
   ```

## Common Tasks

### Updating Tax Tables

```python
# 1. Update constants.py with new values
TAX_BRACKETS['single'] = [
    {'min': 0, 'max': 11800, 'rate': 0.10},  # New values
    # ...
]

# 2. Run tests to ensure calculations still work
pytest tests/test_taxes.py

# 3. Update test expected values if needed
```

### Adding Validation Rules

```python
# 1. Add to validators.py
@staticmethod
def validate_new_field(value: Any) -> bool:
    """Validate new field."""
    if not valid_condition:
        raise ValidationError("Error message")
    return True

# 2. Add to model validation
def set_new_data(self, **kwargs):
    if 'new_field' in kwargs:
        TaxDataValidator.validate_new_field(kwargs['new_field'])
        self._data['new_field'] = kwargs['new_field']

# 3. Add tests
def test_validate_new_field():
    # Test valid cases
    assert TaxDataValidator.validate_new_field(valid_value)
    
    # Test invalid cases
    with pytest.raises(ValidationError):
        TaxDataValidator.validate_new_field(invalid_value)
```

## Getting Help

- **Issues**: Check existing issues or create a new one
- **Discussions**: Use GitHub Discussions for questions
- **Email**: [maintainer@example.com]

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive criticism
- Follow the project's coding standards

Thank you for contributing to make tax calculations more accessible!