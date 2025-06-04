// static/js/ira_analyzer_2025.js
// Complete IRA Distribution Analyzer for 2025 Tax Year with Dependent Handling

document.addEventListener('DOMContentLoaded', function () {
    console.log('IRA Analyzer JS loaded');

    let scenarioCount = 0;
    let dependentCount = 0;
    let analysisResults = null;

    // Get DOM elements
    const form = document.getElementById('iraAnalysisForm');
    const scenariosContainer = document.getElementById('scenarios_container');
    const addScenarioBtn = document.getElementById('addScenario');
    const saveDataBtn = document.getElementById('saveData');
    const loadDataBtn = document.getElementById('loadSavedData');
    const dobInput = document.getElementById('date_of_birth');
    const ageStatus = document.getElementById('age_status');
    const filingStatusSelect = document.getElementById('filing_status');
    const dependentsSection = document.getElementById('dependents_section');
    const dependentsContainer = document.getElementById('dependents_container');
    const addDependentBtn = document.getElementById('add_dependent');

    // Filing status change handler
    if (filingStatusSelect) {
        filingStatusSelect.addEventListener('change', function () {
            // Show dependents section for Head of Household
            if (this.value === 'head_of_household') {
                dependentsSection.style.display = 'block';
                // Add a dependent if none exist
                if (dependentsContainer.children.length === 0) {
                    addDependent();
                }
            } else {
                dependentsSection.style.display = 'none';
            }
        });
    }

    // Add dependent functionality
    if (addDependentBtn) {
        addDependentBtn.addEventListener('click', function () {
            addDependent();
        });
    }

    function addDependent() {
        dependentCount++;
        const dependentHtml = `
            <div class="dependent-item border rounded p-3 mb-2" data-dependent="${dependentCount}">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <h6 class="mb-0">Dependent ${dependentCount}</h6>
                    <button type="button" class="btn btn-sm btn-danger" onclick="removeDependent(this)">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <div class="row">
                    <div class="col-md-6 mb-2">
                        <label class="form-label">SSN</label>
                        <input type="text" class="form-control dependent-ssn" 
                               placeholder="123-45-6789" required>
                    </div>
                    <div class="col-md-6 mb-2">
                        <label class="form-label">Name</label>
                        <input type="text" class="form-control dependent-name" 
                               placeholder="Full Name" required>
                    </div>
                    <div class="col-md-6 mb-2">
                        <label class="form-label">Relationship</label>
                        <select class="form-select dependent-relationship" required onchange="checkChildAge(this)">
                            <option value="">Select...</option>
                            <option value="child">Child</option>
                            <option value="stepchild">Stepchild</option>
                            <option value="foster_child">Foster Child</option>
                            <option value="sibling">Sibling</option>
                            <option value="parent">Parent</option>
                            <option value="grandparent">Grandparent</option>
                            <option value="other_relative">Other Relative</option>
                            <option value="non_relative">Non-Relative</option>
                        </select>
                    </div>
                    <div class="col-md-6 mb-2">
                        <label class="form-label">Date of Birth</label>
                        <input type="date" class="form-control dependent-dob" 
                               required onchange="checkChildAge(this)">
                    </div>
                    <div class="col-12">
                        <div class="age-status-message text-muted small mb-2"></div>
                        <div class="student-section" style="display: none;">
                            <div class="form-check">
                                <input class="form-check-input dependent-student" type="checkbox" 
                                       id="student_${dependentCount}">
                                <label class="form-check-label" for="student_${dependentCount}">
                                    Full-time student (allows dependent age 17-23)
                                </label>
                            </div>
                        </div>
                        <div class="form-check">
                            <input class="form-check-input dependent-disabled" type="checkbox" 
                                   id="disabled_${dependentCount}">
                            <label class="form-check-label" for="disabled_${dependentCount}">
                                Permanently and totally disabled
                            </label>
                        </div>
                    </div>
                </div>
            </div>
        `;

        dependentsContainer.insertAdjacentHTML('beforeend', dependentHtml);
    }

    // Check child age and show student option
    window.checkChildAge = function (element) {
        const dependentItem = element.closest('.dependent-item');
        const relationship = dependentItem.querySelector('.dependent-relationship').value;
        const dobInput = dependentItem.querySelector('.dependent-dob');
        const studentSection = dependentItem.querySelector('.student-section');
        const ageStatusMsg = dependentItem.querySelector('.age-status-message');

        // Only check for child relationships
        const childRelationships = ['child', 'stepchild', 'foster_child'];
        if (!childRelationships.includes(relationship) || !dobInput.value) {
            studentSection.style.display = 'none';
            ageStatusMsg.innerHTML = '';
            return;
        }

        // Calculate age
        const dob = new Date(dobInput.value);
        const endOf2025 = new Date(2025, 11, 31);
        let age = endOf2025.getFullYear() - dob.getFullYear();
        const monthDiff = endOf2025.getMonth() - dob.getMonth();
        if (monthDiff < 0 || (monthDiff === 0 && endOf2025.getDate() < dob.getDate())) {
            age--;
        }

        // Show appropriate message and options
        if (age < 17) {
            ageStatusMsg.innerHTML = `<i class="fas fa-check-circle text-success"></i> Age ${age} in 2025 - Qualifies as dependent child`;
            studentSection.style.display = 'none';
        } else if (age >= 17 && age < 24) {
            ageStatusMsg.innerHTML = `<i class="fas fa-exclamation-circle text-warning"></i> Age ${age} in 2025 - Must be a full-time student to qualify`;
            studentSection.style.display = 'block';
        } else {
            ageStatusMsg.innerHTML = `<i class="fas fa-times-circle text-danger"></i> Age ${age} in 2025 - Too old to qualify as child dependent (unless disabled)`;
            studentSection.style.display = 'none';
        }
    };

    // Global function to remove dependent
    window.removeDependent = function (button) {
        button.closest('.dependent-item').remove();
        updateDependentNumbers();
    };

    function updateDependentNumbers() {
        const dependents = dependentsContainer.querySelectorAll('.dependent-item');
        dependents.forEach((dependent, index) => {
            const numberSpan = dependent.querySelector('h6');
            if (numberSpan) {
                numberSpan.textContent = `Dependent ${index + 1}`;
            }
        });
        dependentCount = dependents.length;
    }

    // Deduction type toggle
    const deductionTypeInputs = document.querySelectorAll('input[name="deduction_type"]');
    const itemizedSection = document.getElementById('itemized_section');

    if (deductionTypeInputs.length > 0 && itemizedSection) {
        deductionTypeInputs.forEach(input => {
            input.addEventListener('change', function () {
                itemizedSection.style.display = this.value === 'itemized' ? 'block' : 'none';
            });
        });
    }

    // Calculate and display age status
    if (dobInput && ageStatus) {
        dobInput.addEventListener('change', function () {
            updateAgeStatus();
        });
    }

    function updateAgeStatus() {
        if (!dobInput.value) return;

        const dob = new Date(dobInput.value);
        const endOf2025 = new Date(2025, 11, 31);
        let age = endOf2025.getFullYear() - dob.getFullYear();
        const monthDiff = endOf2025.getMonth() - dob.getMonth();
        if (monthDiff < 0 || (monthDiff === 0 && endOf2025.getDate() < dob.getDate())) {
            age--;
        }

        const months = (endOf2025.getFullYear() - dob.getFullYear()) * 12 +
            (endOf2025.getMonth() - dob.getMonth());
        const over59half = months >= 714;

        let statusHtml = `<strong>Age in 2025:</strong> ${age} years old<br>`;

        if (over59half) {
            statusHtml += '<span class="badge bg-success">No early withdrawal penalty - Over 59½</span>';
        } else {
            const turn59halfDate = new Date(dob);
            turn59halfDate.setMonth(turn59halfDate.getMonth() + 714);

            if (turn59halfDate.getFullYear() === 2025) {
                statusHtml += `<span class="badge bg-warning">Turns 59½ on ${turn59halfDate.toLocaleDateString()}</span><br>`;
                statusHtml += '<small class="text-muted">Distributions before this date subject to 10% penalty</small>';
            } else {
                statusHtml += '<span class="badge bg-danger">Subject to 10% early withdrawal penalty</span><br>';
                statusHtml += '<small class="text-muted">Unless an exemption applies</small>';
            }
        }

        ageStatus.innerHTML = statusHtml;

        // Auto-check elderly box if 65 or older
        const elderlyCheckbox = document.getElementById('is_elderly');
        if (elderlyCheckbox) {
            elderlyCheckbox.checked = age >= 65;
        }
    }

    // Add scenario functionality
    addScenarioBtn.addEventListener('click', function () {
        console.log('Add scenario clicked');
        addScenario();
    });

    function addScenario(amount = null) {
        scenarioCount++;
        console.log('Adding scenario', scenarioCount);

        const scenarioHtml = `
            <div class="scenario-item card mb-3" data-scenario="${scenarioCount}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h6 class="mb-0">Scenario ${scenarioCount}</h6>
                        <button type="button" class="btn btn-sm btn-danger remove-scenario" onclick="removeScenario(this)">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    <div class="row">
                        <div class="col-md-4 mb-3">
                            <label class="form-label">Distribution Amount</label>
                            <div class="input-group">
                                <span class="input-group-text">$</span>
                                <input type="number" class="form-control scenario-amount" 
                                       placeholder="0" min="0" step="1000" value="${amount || ''}" required>
                            </div>
                        </div>
                        <div class="col-md-4 mb-3">
                            <label class="form-label">Distribution Date</label>
                            <input type="date" class="form-control scenario-date" 
                                   min="2025-01-01" max="2025-12-31" value="2025-07-01">
                        </div>
                        <div class="col-md-4 mb-3">
                            <label class="form-label">Tax Withholding</label>
                            <select class="form-select scenario-withholding">
                                <option value="0">0% - No withholding</option>
                                <option value="0.10">10%</option>
                                <option value="0.20" selected>20% - Standard</option>
                                <option value="0.25">25%</option>
                                <option value="0.30">30%</option>
                            </select>
                        </div>
                    </div>
                    
                    <div class="penalty-exemptions">
                        <label class="form-label">10% Early Withdrawal Penalty Exemptions:</label>
                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-check">
                                    <input class="form-check-input scenario-exemption" type="checkbox" 
                                           value="first_home" id="first_home_${scenarioCount}">
                                    <label class="form-check-label" for="first_home_${scenarioCount}">
                                        First-time home purchase ($10k max)
                                    </label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input scenario-exemption" type="checkbox" 
                                           value="education" id="education_${scenarioCount}">
                                    <label class="form-check-label" for="education_${scenarioCount}">
                                        Higher education expenses
                                    </label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input scenario-exemption" type="checkbox" 
                                           value="medical" id="medical_${scenarioCount}">
                                    <label class="form-check-label" for="medical_${scenarioCount}">
                                        Medical expenses > 7.5% AGI
                                    </label>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-check">
                                    <input class="form-check-input scenario-exemption" type="checkbox" 
                                           value="disability" id="disability_${scenarioCount}">
                                    <label class="form-check-label" for="disability_${scenarioCount}">
                                        Total and permanent disability
                                    </label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input scenario-exemption" type="checkbox" 
                                           value="unemployed_health_insurance" id="unemployed_health_${scenarioCount}">
                                    <label class="form-check-label" for="unemployed_health_${scenarioCount}">
                                        Health insurance while unemployed
                                    </label>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        scenariosContainer.insertAdjacentHTML('beforeend', scenarioHtml);

        if (!amount) {
            const newScenario = scenariosContainer.lastElementChild;
            const amountInput = newScenario.querySelector('.scenario-amount');
            if (amountInput) amountInput.focus();
        }
    }

    // Global function to remove scenario
    window.removeScenario = function (button) {
        button.closest('.scenario-item').remove();
        updateScenarioNumbers();
    };

    function updateScenarioNumbers() {
        const scenarios = scenariosContainer.querySelectorAll('.scenario-item');
        scenarios.forEach((scenario, index) => {
            const numberSpan = scenario.querySelector('h6');
            if (numberSpan) {
                numberSpan.textContent = `Scenario ${index + 1}`;
            }
        });
        scenarioCount = scenarios.length;
    }

    // Quick scenario buttons
    window.addQuickScenario = function (amount) {
        addScenario(amount);
    };

    // Add initial scenario
    addScenario();

    // Form submission
    if (form) {
        form.addEventListener('submit', async function (e) {
            e.preventDefault();
            console.log('Form submitted');

            // Validate filing status requirements
            const filingStatus = document.getElementById('filing_status').value;
            if (filingStatus === 'head_of_household') {
                const dependents = collectDependents();
                if (dependents.length === 0) {
                    showAlert('Head of Household filing status requires at least one dependent', 'warning');
                    return;
                }
            }

            const scenarios = collectScenarios();
            if (scenarios.length === 0) {
                showAlert('Please add at least one distribution scenario', 'warning');
                return;
            }

            const submitBtn = form.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analyzing...';
            submitBtn.disabled = true;

            try {
                const formData = collectFormData();

                const requestData = {
                    personal_info: formData.personal_info,
                    income_2025: formData.income_2025,
                    deductions_2025: formData.deductions_2025,
                    withholdings_2025: formData.withholdings_2025,
                    distribution_scenarios: scenarios
                };

                console.log('Sending request:', requestData);

                const response = await fetch('/api/analyze-ira', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(requestData)
                });

                const result = await response.json();
                console.log('Received result:', result);

                if (result.success) {
                    analysisResults = result.results;
                    displayResults(result.results);
                } else {
                    showAlert(result.error, 'danger');
                }
            } catch (error) {
                showAlert('An error occurred during analysis. Please try again.', 'danger');
                console.error('Analysis error:', error);
            } finally {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }
        });
    }

    function collectFormData() {
        const personalInfo = {
            ssn: document.getElementById('ssn').value,
            filing_status: document.getElementById('filing_status').value,
            date_of_birth: document.getElementById('date_of_birth').value,
            is_blind: document.getElementById('is_blind').checked,
            is_elderly: document.getElementById('is_elderly').checked
        };

        // Add dependents if Head of Household
        if (personalInfo.filing_status === 'head_of_household') {
            personalInfo.dependents = collectDependents();
        }

        return {
            personal_info: personalInfo,
            income_2025: {
                wages: parseFloat(document.getElementById('wages').value) || 0,
                interest: parseFloat(document.getElementById('interest').value) || 0,
                dividends: parseFloat(document.getElementById('dividends').value) || 0,
                qualified_dividends: parseFloat(document.getElementById('qualified_dividends').value) || 0,
                capital_gains: {
                    short_term: 0,
                    long_term: parseFloat(document.getElementById('capital_gains_long').value) || 0
                },
                business_income: parseFloat(document.getElementById('business_income').value) || 0,
                retirement_distributions: parseFloat(document.getElementById('other_retirement').value) || 0,
                social_security: parseFloat(document.getElementById('social_security').value) || 0
            },
            deductions_2025: {
                standard_or_itemized: document.querySelector('input[name="deduction_type"]:checked').value,
                itemized_amounts: document.getElementById('itemized_deduction') && document.getElementById('itemized_deduction').checked ? {
                    state_local_taxes: parseFloat(document.getElementById('state_local_taxes').value) || 0,
                    mortgage_interest: parseFloat(document.getElementById('mortgage_interest').value) || 0,
                    charitable: parseFloat(document.getElementById('charitable').value) || 0,
                    medical: parseFloat(document.getElementById('medical').value) || 0
                } : {}
            },
            withholdings_2025: {
                federal_income_tax_withheld: parseFloat(document.getElementById('federal_withheld').value) || 0,
                estimated_tax_payments: parseFloat(document.getElementById('estimated_payments').value) || 0
            }
        };
    }

    function collectDependents() {
        const dependents = [];
        const dependentItems = dependentsContainer.querySelectorAll('.dependent-item');

        dependentItems.forEach(item => {
            const ssn = item.querySelector('.dependent-ssn').value;
            const name = item.querySelector('.dependent-name').value;
            const relationship = item.querySelector('.dependent-relationship').value;
            const dob = item.querySelector('.dependent-dob').value;
            const isStudent = item.querySelector('.dependent-student')?.checked || false;
            const isDisabled = item.querySelector('.dependent-disabled')?.checked || false;

            if (ssn && name && relationship && dob) {
                const dependent = {
                    ssn: ssn,
                    name: name,
                    relationship: relationship,
                    date_of_birth: dob
                };

                // Add student flag if checked
                if (isStudent) {
                    dependent.is_student = true;
                }

                // Add disabled flag if checked
                if (isDisabled) {
                    dependent.is_disabled = true;
                }

                dependents.push(dependent);
            }
        });

        return dependents;
    }

    function collectScenarios() {
        const scenarios = [];
        const scenarioItems = scenariosContainer.querySelectorAll('.scenario-item');

        scenarioItems.forEach((item, index) => {
            const amount = parseFloat(item.querySelector('.scenario-amount').value) || 0;
            if (amount > 0) {
                const exemptions = [];
                item.querySelectorAll('.scenario-exemption:checked').forEach(checkbox => {
                    exemptions.push(checkbox.value);
                });

                scenarios.push({
                    amount: amount,
                    description: `Scenario ${index + 1}: $${amount.toLocaleString()}`,
                    withholding_rate: parseFloat(item.querySelector('.scenario-withholding').value),
                    distribution_date: item.querySelector('.scenario-date').value,
                    exemptions: exemptions
                });
            }
        });

        return scenarios;
    }

    function displayResults(results) {
        const resultsSection = document.getElementById('results_section');
        const noResults = document.getElementById('no_results');

        if (!resultsSection) {
            console.error('Results section not found');
            return;
        }

        // Clear previous results
        resultsSection.innerHTML = '';

        // Tax year header
        const header = document.createElement('div');
        header.className = 'alert alert-info mb-3';
        header.innerHTML = `
            <h6 class="alert-heading">2025 Tax Year Analysis</h6>
            <p class="mb-0 small">Filing deadline: April 15, 2026</p>
        `;
        resultsSection.appendChild(header);

        // Base scenario card
        const baseCard = createBaseScenarioCard(results.base_scenario);
        resultsSection.appendChild(baseCard);

        // Best scenario recommendation
        if (results.summary.best_scenario) {
            const recommendation = document.createElement('div');
            recommendation.className = 'alert alert-success mb-3';
            recommendation.innerHTML = `
                <h6 class="alert-heading">Recommended Option</h6>
                <p class="mb-0">${results.summary.best_scenario}</p>
                <small>Lowest effective rate: ${results.summary.lowest_effective_rate.toFixed(2)}%</small>
            `;
            resultsSection.appendChild(recommendation);
        }

        // Scenario comparison
        const comparisonDiv = document.createElement('div');
        comparisonDiv.innerHTML = '<h6 class="mb-3">Distribution Scenarios:</h6>';

        results.distribution_scenarios.forEach(scenario => {
            const scenarioCard = createScenarioResultCard(scenario);
            comparisonDiv.appendChild(scenarioCard);
        });

        resultsSection.appendChild(comparisonDiv);

        // Show results section
        resultsSection.style.display = 'block';
        if (noResults) noResults.style.display = 'none';
        resultsSection.classList.add('fade-in');
    }

    function createBaseScenarioCard(baseScenario) {
        const card = document.createElement('div');
        card.className = 'card mb-3 border-primary';
        card.innerHTML = `
            <div class="card-header bg-primary text-white">
                <h6 class="mb-0">Base Scenario - No IRA Distribution</h6>
            </div>
            <div class="card-body">
                <div class="row">
                    <div class="col-6">
                        <small class="text-muted">2025 AGI</small>
                        <p class="mb-1 fw-bold">$${baseScenario.agi.toLocaleString()}</p>
                    </div>
                    <div class="col-6">
                        <small class="text-muted">Federal Tax</small>
                        <p class="mb-1 fw-bold">$${baseScenario.federal_tax.toLocaleString()}</p>
                    </div>
                </div>
                <hr class="my-2">
                <div class="text-center">
                    <small class="text-muted">April 2026 Result</small>
                    <p class="mb-0 h5">
                        ${baseScenario.refund_or_owed > 0 ?
                `<span class="text-success">Refund: $${baseScenario.refund_or_owed.toLocaleString()}</span>` :
                `<span class="text-danger">Owe: $${Math.abs(baseScenario.refund_or_owed).toLocaleString()}</span>`
            }
                    </p>
                </div>
            </div>
        `;
        return card;
    }

    function createScenarioResultCard(scenario) {
        const card = document.createElement('div');
        card.className = 'card mb-2';

        const netProceedsClass = scenario.net_proceeds_rate > 75 ? 'success' :
            scenario.net_proceeds_rate > 65 ? 'warning' : 'danger';

        card.innerHTML = `
            <div class="card-body">
                <h6 class="card-title">${scenario.description}</h6>
                
                <div class="row small">
                    <div class="col-6">
                        <strong>Tax Impact:</strong>
                        <ul class="mb-1">
                            <li>Additional Tax: $${scenario.additional_federal_tax.toLocaleString()}</li>
                            <li>10% Penalty: $${scenario.early_withdrawal_penalty.toLocaleString()}</li>
                        </ul>
                        ${scenario.penalty_reason ? `<small class="text-muted">${scenario.penalty_reason}</small>` : ''}
                    </div>
                    <div class="col-6">
                        <strong>Cash Flow:</strong>
                        <ul class="mb-1">
                            <li>IRA Withholding: $${scenario.ira_withholding.toLocaleString()}</li>
                            <li>Cash Received: $${scenario.immediate_cash_received.toLocaleString()}</li>
                        </ul>
                    </div>
                </div>
                
                <div class="alert alert-${netProceedsClass} py-2 mb-2">
                    <div class="d-flex justify-content-between align-items-center">
                        <span><strong>Net After All Taxes:</strong> $${scenario.net_proceeds.toLocaleString()}</span>
                        <span class="badge bg-dark">${scenario.net_proceeds_rate.toFixed(1)}% kept</span>
                    </div>
                </div>
                
                <div class="text-center small">
                    <strong>April 2026:</strong> 
                    ${scenario.april_2026_refund > 0 ?
                `<span class="text-success">Refund: $${scenario.april_2026_refund.toLocaleString()}</span>` :
                `<span class="text-danger">Owe: $${scenario.april_2026_payment_due.toLocaleString()}</span>`
            }
                </div>
            </div>
        `;

        return card;
    }

    function showAlert(message, type) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 start-50 translate-middle-x mt-3`;
        alertDiv.style.zIndex = '9999';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(alertDiv);

        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }

    // Save data functionality
    if (saveDataBtn) {
        saveDataBtn.addEventListener('click', async function () {
            const data = collectFormData();

            try {
                const response = await fetch('/api/save-data', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();
                if (result.success) {
                    showAlert('Data saved successfully!', 'success');
                }
            } catch (error) {
                showAlert('Error saving data', 'danger');
                console.error('Save error:', error);
            }
        });
    }

    // Load saved data
    if (loadDataBtn) {
        loadDataBtn.addEventListener('click', async function () {
            try {
                const response = await fetch('/api/load-data');
                const result = await response.json();

                if (result.success && result.data) {
                    populateForm(result.data);
                    showAlert('Data loaded successfully!', 'success');
                }
            } catch (error) {
                showAlert('Error loading data', 'danger');
                console.error('Load error:', error);
            }
        });
    }

    function populateForm(data) {
        if (data.personal_info) {
            document.getElementById('ssn').value = data.personal_info.ssn || '';
            document.getElementById('filing_status').value = data.personal_info.filing_status || '';
            document.getElementById('date_of_birth').value = data.personal_info.date_of_birth || '';
            document.getElementById('is_blind').checked = data.personal_info.is_blind || false;
            document.getElementById('is_elderly').checked = data.personal_info.is_elderly || false;

            // Trigger filing status change
            if (data.personal_info.filing_status) {
                filingStatusSelect.dispatchEvent(new Event('change'));
            }

            // Load dependents if present
            if (data.personal_info.dependents && data.personal_info.dependents.length > 0) {
                dependentsContainer.innerHTML = '';
                data.personal_info.dependents.forEach((dep, index) => {
                    addDependent();
                    const lastDependent = dependentsContainer.lastElementChild;
                    lastDependent.querySelector('.dependent-ssn').value = dep.ssn;
                    lastDependent.querySelector('.dependent-name').value = dep.name;
                    lastDependent.querySelector('.dependent-relationship').value = dep.relationship;
                    lastDependent.querySelector('.dependent-dob').value = dep.date_of_birth;

                    // Trigger age check
                    checkChildAge(lastDependent.querySelector('.dependent-relationship'));

                    // Set student flag if present
                    if (dep.is_student) {
                        const studentCheckbox = lastDependent.querySelector('.dependent-student');
                        if (studentCheckbox) studentCheckbox.checked = true;
                    }

                    // Set disabled flag if present
                    if (dep.is_disabled) {
                        const disabledCheckbox = lastDependent.querySelector('.dependent-disabled');
                        if (disabledCheckbox) disabledCheckbox.checked = true;
                    }
                });
            }

            updateAgeStatus();
        }

        if (data.income_2025) {
            document.getElementById('wages').value = data.income_2025.wages || '';
            document.getElementById('interest').value = data.income_2025.interest || '';
            document.getElementById('dividends').value = data.income_2025.dividends || '';
            document.getElementById('qualified_dividends').value = data.income_2025.qualified_dividends || '';
            document.getElementById('capital_gains_long').value = data.income_2025.capital_gains?.long_term || '';
            document.getElementById('business_income').value = data.income_2025.business_income || '';
            document.getElementById('other_retirement').value = data.income_2025.retirement_distributions || '';
            document.getElementById('social_security').value = data.income_2025.social_security || '';
        }

        if (data.withholdings_2025) {
            document.getElementById('federal_withheld').value = data.withholdings_2025.federal_income_tax_withheld || '';
            document.getElementById('estimated_payments').value = data.withholdings_2025.estimated_tax_payments || '';
        }

        if (data.deductions_2025) {
            // Set deduction type
            if (data.deductions_2025.standard_or_itemized) {
                const deductionRadio = document.querySelector(`input[name="deduction_type"][value="${data.deductions_2025.standard_or_itemized}"]`);
                if (deductionRadio) {
                    deductionRadio.checked = true;
                    deductionRadio.dispatchEvent(new Event('change'));
                }
            }

            // Set itemized amounts if present
            if (data.deductions_2025.itemized_amounts) {
                const itemized = data.deductions_2025.itemized_amounts;
                if (document.getElementById('state_local_taxes')) {
                    document.getElementById('state_local_taxes').value = itemized.state_local_taxes || '';
                }
                if (document.getElementById('mortgage_interest')) {
                    document.getElementById('mortgage_interest').value = itemized.mortgage_interest || '';
                }
                if (document.getElementById('charitable')) {
                    document.getElementById('charitable').value = itemized.charitable || '';
                }
                if (document.getElementById('medical')) {
                    document.getElementById('medical').value = itemized.medical || '';
                }
            }
        }
    }

    // Initialize age status if date of birth is already filled
    if (dobInput && dobInput.value) {
        updateAgeStatus();
    }

    // Export results function
    window.exportResults = async function () {
        if (!analysisResults) {
            showAlert('No results to export', 'warning');
            return;
        }

        try {
            const response = await fetch('/api/export-results', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(analysisResults)
            });

            const result = await response.json();
            if (result.success) {
                // Download JSON file
                const blob = new Blob([JSON.stringify(result.data, null, 2)], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = result.filename;
                a.click();
                URL.revokeObjectURL(url);

                showAlert('Results exported successfully!', 'success');
            }
        } catch (error) {
            showAlert('Error exporting results', 'danger');
        }
    };

    // Show detailed results in modal
    window.showDetailedResults = function (results) {
        if (!results) {
            showAlert('No results to display', 'warning');
            return;
        }

        // Create detailed analysis HTML
        let detailsHtml = `
            <h5>Comprehensive IRA Distribution Analysis - 2025 Tax Year</h5>
            <p class="text-muted">Analysis Date: ${new Date().toLocaleDateString()}</p>
            
            <h6>Summary</h6>
            <table class="table table-sm">
                <thead>
                    <tr>
                        <th>Scenario</th>
                        <th>Distribution</th>
                        <th>Total Cost</th>
                        <th>Net Proceeds</th>
                        <th>Keep Rate</th>
                        <th>April 2026</th>
                    </tr>
                </thead>
                <tbody>
        `;

        // Add base scenario
        detailsHtml += `
            <tr class="table-primary">
                <td>No Distribution</td>
                <td>$0</td>
                <td>$0</td>
                <td>$0</td>
                <td>-</td>
                <td>${results.base_scenario.refund_or_owed > 0 ?
                `<span class="text-success">+${results.base_scenario.refund_or_owed.toLocaleString()}</span>` :
                `<span class="text-danger">-${Math.abs(results.base_scenario.refund_or_owed).toLocaleString()}</span>`
            }</td>
            </tr>
        `;

        // Add distribution scenarios
        results.distribution_scenarios.forEach(scenario => {
            detailsHtml += `
                <tr>
                    <td>${scenario.description}</td>
                    <td>${scenario.distribution_amount.toLocaleString()}</td>
                    <td>${scenario.total_additional_cost.toLocaleString()}</td>
                    <td>${scenario.net_proceeds.toLocaleString()}</td>
                    <td>${scenario.net_proceeds_rate.toFixed(1)}%</td>
                    <td>${scenario.april_2026_refund > 0 ?
                    `<span class="text-success">+${scenario.april_2026_refund.toLocaleString()}</span>` :
                    `<span class="text-danger">-${scenario.april_2026_payment_due.toLocaleString()}</span>`
                }</td>
                </tr>
            `;
        });

        detailsHtml += `
                </tbody>
            </table>
            
            <h6>Tax Breakdown</h6>
            <p>Each distribution incurs:</p>
            <ul>
                <li>Federal income tax at your marginal rate</li>
                <li>10% early withdrawal penalty (if under 59½ and no exemptions apply)</li>
                <li>State income tax (not calculated here)</li>
            </ul>
            
            <div class="alert alert-info">
                <strong>Important:</strong> This analysis covers federal taxes only. 
                Don't forget to account for state income tax on IRA distributions.
            </div>
        `;

        // Show in modal if available, otherwise in alert
        const modalBody = document.getElementById('detailedResults');
        if (modalBody) {
            modalBody.innerHTML = detailsHtml;
            const modal = new bootstrap.Modal(document.getElementById('resultsModal'));
            modal.show();
        } else {
            // Fallback to creating a simple modal
            const modalHtml = `
                <div class="modal fade" id="tempResultsModal" tabindex="-1">
                    <div class="modal-dialog modal-xl">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">Detailed Analysis Results</h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body">
                                ${detailsHtml}
                            </div>
                            <div class="modal-footer">
                                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                                <button type="button" class="btn btn-primary" onclick="exportResults()">
                                    <i class="fas fa-download"></i> Export Results
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `;

            document.body.insertAdjacentHTML('beforeend', modalHtml);
            const tempModal = new bootstrap.Modal(document.getElementById('tempResultsModal'));
            tempModal.show();

            // Clean up after close
            document.getElementById('tempResultsModal').addEventListener('hidden.bs.modal', function () {
                this.remove();
            });
        }
    };

    console.log('IRA Analyzer initialization complete');
});