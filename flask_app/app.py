# app.py - Fixed Flask application with proper date handling
"""
Flask web application for analyzing IRA distributions for 2025 tax year
"""

from flask import Flask, render_template, request, jsonify, session
from datetime import datetime, date
import json
import os
import sys

# Add the parent directory to Python path to import tax_calculator
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import tax calculator modules
from tax_calculator import ValidatedTaxpayer, TaxCalculatorEngine, ValidationError

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "your-secret-key-here-change-in-production"
)

# Initialize tax engine
tax_engine = TaxCalculatorEngine()


# IRA Distribution Analyzer Class
class IRADistributionAnalyzer:
    """Analyze tax impact of IRA distributions for 2025 tax year"""

    def __init__(self):
        self.engine = TaxCalculatorEngine()
        self.early_withdrawal_penalty_rate = 0.10
        self.tax_year = 2025

    def calculate_age_on_distribution_date(self, date_of_birth, distribution_date=None):
        """Calculate age on distribution date"""
        if distribution_date is None:
            distribution_date = date(2025, 7, 1)
        elif isinstance(distribution_date, str):
            distribution_date = datetime.strptime(distribution_date, "%Y-%m-%d").date()

        age = distribution_date.year - date_of_birth.year
        if (distribution_date.month, distribution_date.day) < (
            date_of_birth.month,
            date_of_birth.day,
        ):
            age -= 1

        # Check if over 59.5
        months_over = (distribution_date.year - date_of_birth.year) * 12 + (
            distribution_date.month - date_of_birth.month
        )

        return age, months_over >= 714  # 59.5 years = 714 months

    def calculate_early_withdrawal_penalty(
        self,
        distribution_amount,
        date_of_birth,
        exemptions=None,
        distribution_date=None,
    ):
        """Calculate 10% early withdrawal penalty with exemptions"""
        age, over_59_half = self.calculate_age_on_distribution_date(
            date_of_birth, distribution_date
        )

        if over_59_half:
            return 0, "No penalty - over age 59½"

        if not exemptions:
            return (
                distribution_amount * self.early_withdrawal_penalty_rate,
                f"10% penalty - age {age}",
            )

        # Process exemptions
        exempt_amount = 0
        exemption_reasons = []

        if "disability" in exemptions:
            return 0, "No penalty - disability exemption"

        if "first_home" in exemptions:
            exempt_amount = min(distribution_amount, 10000)
            exemption_reasons.append("First home purchase (up to $10,000)")

        if "education" in exemptions:
            exempt_amount = distribution_amount
            exemption_reasons.append("Qualified education expenses")

        penalty_amount = (
            max(0, distribution_amount - exempt_amount)
            * self.early_withdrawal_penalty_rate
        )
        reason = (
            f"Partial exemption: {', '.join(exemption_reasons)}"
            if exemption_reasons
            else f"10% penalty - age {age}"
        )

        return penalty_amount, reason

    def analyze_distribution_scenarios(
        self,
        personal_info,
        income_2025,
        deductions_2025,
        withholdings_2025,
        distribution_scenarios,
    ):
        """Analyze multiple IRA distribution scenarios for 2025 tax year"""
        results = {
            "tax_year": 2025,
            "filing_deadline": "April 15, 2026",
            "base_scenario": {},
            "distribution_scenarios": [],
            "summary": {},
        }

        # Calculate base scenario (no IRA distribution)
        base_taxpayer = ValidatedTaxpayer()
        base_taxpayer.set_personal_info(**personal_info)
        base_taxpayer.set_income(**income_2025)
        base_taxpayer.set_deductions(**deductions_2025)
        base_taxpayer.set_withholdings(**withholdings_2025)

        base_results = self.engine.calculate_final_tax(base_taxpayer)

        results["base_scenario"] = {
            "description": "No IRA distribution",
            "agi": base_results["agi"],
            "taxable_income": base_results["taxable_income"],
            "federal_tax": base_results["total_tax"],
            "effective_rate": base_results["effective_tax_rate"],
            "refund_or_owed": base_results["refund_or_owed"],
            "total_payments": base_results["total_payments"],
        }

        # Analyze each distribution scenario
        best_scenario = None
        lowest_effective_rate = float("inf")

        for scenario in distribution_scenarios:
            # Create new taxpayer with IRA distribution
            dist_taxpayer = ValidatedTaxpayer()
            dist_taxpayer.set_personal_info(**personal_info)

            # Add IRA distribution to income
            dist_income = income_2025.copy()
            dist_income["retirement_distributions"] = (
                dist_income.get("retirement_distributions", 0) + scenario["amount"]
            )
            dist_taxpayer.set_income(**dist_income)

            dist_taxpayer.set_deductions(**deductions_2025)

            # Add IRA withholding
            dist_withholdings = withholdings_2025.copy()
            ira_withholding = scenario["amount"] * scenario.get("withholding_rate", 0)
            dist_withholdings["federal_income_tax_withheld"] = (
                dist_withholdings.get("federal_income_tax_withheld", 0)
                + ira_withholding
            )
            dist_taxpayer.set_withholdings(**dist_withholdings)

            # Calculate taxes with distribution
            dist_results = self.engine.calculate_final_tax(dist_taxpayer)

            # Calculate early withdrawal penalty
            penalty_amount, penalty_reason = self.calculate_early_withdrawal_penalty(
                scenario["amount"],
                personal_info["date_of_birth"],
                scenario.get("exemptions", []),
                scenario.get("distribution_date"),
            )

            # Calculate marginal impact
            additional_tax = dist_results["total_tax"] - base_results["total_tax"]
            total_cost = additional_tax + penalty_amount
            effective_rate_on_dist = (
                (total_cost / scenario["amount"] * 100) if scenario["amount"] > 0 else 0
            )

            # Net proceeds analysis
            net_proceeds = scenario["amount"] - total_cost
            immediate_cash = scenario["amount"] - ira_withholding

            # April 2026 tax impact
            april_2026_impact = dist_results["refund_or_owed"] - penalty_amount

            scenario_result = {
                "description": scenario.get(
                    "description", f"${scenario['amount']:,} distribution"
                ),
                "distribution_amount": scenario["amount"],
                "withholding_rate": scenario.get("withholding_rate", 0),
                "ira_withholding": ira_withholding,
                "new_agi": dist_results["agi"],
                "new_federal_tax": dist_results["total_tax"],
                "additional_federal_tax": additional_tax,
                "marginal_tax_rate": (
                    (additional_tax / scenario["amount"] * 100)
                    if scenario["amount"] > 0
                    else 0
                ),
                "early_withdrawal_penalty": penalty_amount,
                "penalty_reason": penalty_reason,
                "total_additional_cost": total_cost,
                "effective_rate_on_distribution": effective_rate_on_dist,
                "net_proceeds": net_proceeds,
                "net_proceeds_rate": (
                    (net_proceeds / scenario["amount"] * 100)
                    if scenario["amount"] > 0
                    else 0
                ),
                "immediate_cash_received": immediate_cash,
                "new_refund_or_owed": dist_results["refund_or_owed"],
                "april_2026_payment_due": (
                    -april_2026_impact if april_2026_impact < 0 else 0
                ),
                "april_2026_refund": april_2026_impact if april_2026_impact > 0 else 0,
            }

            results["distribution_scenarios"].append(scenario_result)

            if effective_rate_on_dist < lowest_effective_rate:
                lowest_effective_rate = effective_rate_on_dist
                best_scenario = scenario_result

        results["summary"] = {
            "base_refund_or_owed": base_results["refund_or_owed"],
            "best_scenario": best_scenario["description"] if best_scenario else None,
            "lowest_effective_rate": lowest_effective_rate,
        }

        return results


# Helper function to convert date strings to date objects
def parse_date_string(date_string):
    """Convert date string to date object"""
    if isinstance(date_string, str):
        return datetime.strptime(date_string, "%Y-%m-%d").date()
    return date_string


# Routes
@app.route("/")
def index():
    """Home page"""
    return render_template("index.html")


@app.route("/calculator")
def calculator():
    """Basic tax calculator page (if you want to add this later)"""
    return render_template("calculator.html")


@app.route("/ira-analyzer")
def ira_analyzer():
    """IRA distribution analyzer page"""
    saved_data = session.get("saved_taxpayer_data", {})
    return render_template("ira_analyzer.html", saved_data=saved_data)


@app.route("/api/analyze-ira", methods=["POST"])
def analyze_ira_api():
    """API endpoint for IRA distribution analysis"""
    try:
        data = request.get_json()

        # Parse personal info and convert date strings to date objects
        personal_info = data["personal_info"]
        personal_info["date_of_birth"] = parse_date_string(
            personal_info["date_of_birth"]
        )

        # Convert dependent dates of birth if present
        if "dependents" in personal_info:
            for dependent in personal_info["dependents"]:
                dependent["date_of_birth"] = parse_date_string(
                    dependent["date_of_birth"]
                )

        # Save to session (convert dates back to strings for JSON serialization)
        session_data = {
            "personal_info": data["personal_info"].copy(),
            "income_2025": data["income_2025"],
            "deductions_2025": data["deductions_2025"],
            "withholdings_2025": data["withholdings_2025"],
        }
        session["saved_taxpayer_data"] = session_data
        session.modified = True

        # Create analyzer
        analyzer = IRADistributionAnalyzer()

        # Run analysis
        results = analyzer.analyze_distribution_scenarios(
            personal_info=personal_info,
            income_2025=data["income_2025"],
            deductions_2025=data["deductions_2025"],
            withholdings_2025=data["withholdings_2025"],
            distribution_scenarios=data["distribution_scenarios"],
        )

        return jsonify({"success": True, "results": results})

    except ValidationError as e:
        return jsonify({"success": False, "error": f"Validation error: {str(e)}"}), 400
    except Exception as e:
        app.logger.error(f"Analysis error: {str(e)}")
        return jsonify({"success": False, "error": f"Analysis error: {str(e)}"}), 500


@app.route("/api/save-data", methods=["POST"])
def save_data():
    """Save taxpayer data to session"""
    try:
        data = request.get_json()
        session["saved_taxpayer_data"] = data
        session.modified = True
        return jsonify({"success": True, "message": "Data saved successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/load-data", methods=["GET"])
def load_data():
    """Load saved taxpayer data"""
    saved_data = session.get("saved_taxpayer_data", {})
    return jsonify({"success": True, "data": saved_data})


@app.route("/api/export-results", methods=["POST"])
def export_results():
    """Export analysis results"""
    try:
        results = request.get_json()
        export_data = {
            "export_date": datetime.now().isoformat(),
            "tax_year": 2025,
            "filing_year": 2026,
            "results": results,
        }

        return jsonify(
            {
                "success": True,
                "filename": f'ira_analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json',
                "data": export_data,
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs("templates", exist_ok=True)
    os.makedirs("static/css", exist_ok=True)
    os.makedirs("static/js", exist_ok=True)

    print("\n" + "=" * 50)
    print("IRA Distribution Tax Analyzer")
    print("=" * 50)
    print("\nStarting Flask application...")
    print("Navigate to: http://localhost:5000")
    print("\nAvailable routes:")
    print("  - Home: http://localhost:5000/")
    print("  - IRA Analyzer: http://localhost:5000/ira-analyzer")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50 + "\n")

    app.run(debug=True, port=5000)
