// Tax Calculator JavaScript

document.addEventListener('DOMContentLoaded', function () {
    // Form elements
    const form = document.getElementById('taxForm');
    const deductionTypeInputs = document.querySelectorAll('input[name="deduction_type"]');
    const itemizedSection = document.getElementById('itemized_section');
    const dobInput = document.getElementById('date_of_birth');
    const elderlyCheckbox = document.getElementById('is_elderly');

    // Toggle itemized deductions section
    deductionTypeInputs.forEach(input => {
        input.addEventListener('change', function () {
            itemizedSection.style.display = this.value === 'itemized' ? 'block' : 'none';
        });
    });

    // Auto-check elderly box based on date of birth
    dobInput.addEventListener('change', function () {
        const dob = new Date(this.value);
        const today = new Date();
        const age = today.getFullYear() - dob.getFullYear();
        const monthDiff = today.getMonth() - dob.getMonth();

        if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
            age--;
        }

        elderlyCheckbox.checked = age >= 65;
    });

    // Form submission
    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        // Show loading state
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Calculating...';
        submitBtn.disabled = true;

        try {
            // Collect form data
            const formData = collectFormData();

            // Send to API
            const response = await fetch('/api/calculate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            const result = await response.json();

            if (result.success) {
                displayResults(result.results);
            } else {
                showError(result.error);
            }
        } catch (error) {
            showError('An error occurred while calculating taxes. Please try again.');
        } finally {
            // Restore button state
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    });

    function collectFormData() {
        const data = {
            personal_info: {
                ssn: document.getElementById('ssn').value,
                filing_status: document.getElementById('filing_status').value,
                date_of_birth: document.getElementById('date_of_birth').value,
                is_blind: document.getElementById('is_blind').checked,
                is_elderly: document.getElementById('is_elderly').checked
            },
            income: {
                wages: parseFloat(document.getElementById('wages').value) || 0,
                interest: parseFloat(document.getElementById('interest').value) || 0,
                dividends: parseFloat(document.getElementById('dividends').value) || 0,
                qualified_dividends: parseFloat(document.getElementById('qualified_dividends').value) || 0,
                capital_gains: {
                    short_term: parseFloat(document.getElementById('short_term_gains').value) || 0,
                    long_term: parseFloat(document.getElementById('long_term_gains').value) || 0
                },
                business_income: parseFloat(document.getElementById('business_income').value) || 0,
                retirement_distributions: parseFloat(document.getElementById('retirement_distributions').value) || 0
            },
            deductions: {
                standard_or_itemized: document.querySelector('input[name="deduction_type"]:checked').value
            },
            withholdings: {
                federal_income_tax_withheld: parseFloat(document.getElementById('federal_withheld').value) || 0,
                estimated_tax_payments: parseFloat(document.getElementById('estimated_payments').value) || 0
            }
        };

        // Add itemized deductions if selected
        if (data.deductions.standard_or_itemized === 'itemized') {
            data.deductions.itemized_amounts = {
                state_local_taxes: parseFloat(document.getElementById('state_local_taxes').value) || 0,
                mortgage_interest: parseFloat(document.getElementById('mortgage_interest').value) || 0,
                charitable: parseFloat(document.getElementById('charitable').value) || 0,
                medical: parseFloat(document.getElementById('medical').value) || 0
            };
        }

        return data;
    }

    function displayResults(results) {
        // Show results section
        document.getElementById('results_section').style.display = 'block';
        document.getElementById('no_results').style.display = 'none';

        // Populate results
        document.getElementById('result_agi').textContent = results.formatted.agi;
        document.getElementById('result_taxable_income').textContent = results.formatted.taxable_income;
        document.getElementById('result_total_tax').textContent = results.formatted.total_tax;
        document.getElementById('result_effective_rate').textContent = results.formatted.effective_tax_rate;
        document.getElementById('result_payments').textContent = `${results.total_payments.toFixed(2)}`;

        // Refund or amount owed
        const refundOwedDiv = document.getElementById('result_refund_owed');
        const amountSpan = document.getElementById('result_amount');
        const labelSpan = document.getElementById('result_label');

        if (results.formatted.is_refund) {
            refundOwedDiv.className = 'alert alert-success';
            labelSpan.textContent = 'Refund';
        } else {
            refundOwedDiv.className = 'alert alert-danger';
            labelSpan.textContent = 'Amount Owed';
        }
        amountSpan.textContent = results.formatted.refund_or_owed;

        // Add fade-in animation
        document.getElementById('results_section').classList.add('fade-in');
    }

    function showError(message) {
        document.getElementById('errorMessage').textContent = message;
        const errorModal = new bootstrap.Modal(document.getElementById('errorModal'));
        errorModal.show();
    }
});