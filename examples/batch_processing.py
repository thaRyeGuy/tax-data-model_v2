# examples/batch_processing.py
"""Batch processing multiple taxpayers from CSV or data structures"""

import csv
from datetime import date, datetime
from typing import List, Dict
from tax_calculator import ValidatedTaxpayer, TaxCalculatorEngine, ValidationError


def process_taxpayer_batch(taxpayers_data: List[Dict]) -> List[Dict]:
    """Process a batch of taxpayers and return results"""
    results = []
    engine = TaxCalculatorEngine()

    for idx, data in enumerate(taxpayers_data):
        print(f"\nProcessing taxpayer {idx + 1}/{len(taxpayers_data)}...")

        try:
            # Create taxpayer
            taxpayer = ValidatedTaxpayer()

            # Set personal info
            taxpayer.set_personal_info(
                ssn=data["ssn"],
                filing_status=data["filing_status"],
                date_of_birth=datetime.strptime(
                    data["date_of_birth"], "%Y-%m-%d"
                ).date(),
            )

            # Set income
            income_data = {}
            if "wages" in data:
                income_data["wages"] = float(data["wages"])
            if "interest" in data:
                income_data["interest"] = float(data["interest"])
            if "business_income" in data:
                income_data["business_income"] = float(data["business_income"])

            taxpayer.set_income(**income_data)

            # Set deductions
            taxpayer.set_deductions(
                standard_or_itemized=data.get("deduction_type", "standard")
            )

            # Set withholdings
            if "federal_withheld" in data:
                taxpayer.set_withholdings(
                    federal_income_tax_withheld=float(data["federal_withheld"])
                )

            # Calculate taxes
            result = engine.calculate_final_tax(taxpayer)

            # Add identifying info to results
            result["ssn"] = data["ssn"]
            result["name"] = data.get("name", "Unknown")
            results.append(result)

            print(
                f"  ✓ {data.get('name', 'Taxpayer')} - Tax: ${result['total_tax']:,.2f}"
            )

        except ValidationError as e:
            print(f"  ✗ Error for {data.get('name', 'Unknown')}: {e}")
            results.append(
                {
                    "ssn": data["ssn"],
                    "name": data.get("name", "Unknown"),
                    "error": str(e),
                }
            )
        except Exception as e:
            print(f"  ✗ Unexpected error for {data.get('name', 'Unknown')}: {e}")
            results.append(
                {
                    "ssn": data["ssn"],
                    "name": data.get("name", "Unknown"),
                    "error": f"Calculation error: {str(e)}",
                }
            )

    return results


def save_results_to_csv(results: List[Dict], filename: str):
    """Save batch processing results to CSV"""
    with open(filename, "w", newline="") as csvfile:
        fieldnames = [
            "ssn",
            "name",
            "agi",
            "taxable_income",
            "total_tax",
            "total_payments",
            "refund_or_owed",
            "effective_tax_rate",
            "error",
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for result in results:
            # Extract only the fields we want
            row = {field: result.get(field, "") for field in fieldnames}
            writer.writerow(row)

    print(f"\nResults saved to {filename}")


def generate_summary_report(results: List[Dict]):
    """Generate summary statistics from batch results"""
    print("\n" + "=" * 50)
    print("BATCH PROCESSING SUMMARY")
    print("=" * 50)

    # Filter out errors
    successful_results = [r for r in results if "error" not in r]
    error_results = [r for r in results if "error" in r]

    print(f"\nTotal Taxpayers Processed: {len(results)}")
    print(f"Successful Calculations: {len(successful_results)}")
    print(f"Errors: {len(error_results)}")

    if successful_results:
        # Calculate statistics
        total_tax = sum(r["total_tax"] for r in successful_results)
        total_refunds = sum(
            r["refund_or_owed"] for r in successful_results if r["refund_or_owed"] > 0
        )
        total_owed = sum(
            abs(r["refund_or_owed"])
            for r in successful_results
            if r["refund_or_owed"] < 0
        )
        avg_tax = total_tax / len(successful_results)
        avg_rate = sum(r["effective_tax_rate"] for r in successful_results) / len(
            successful_results
        )

        print(f"\nTax Statistics:")
        print(f"  Total Tax Collected: ${total_tax:,.2f}")
        print(f"  Average Tax per Taxpayer: ${avg_tax:,.2f}")
        print(f"  Average Effective Tax Rate: {avg_rate:.2f}%")
        print(f"  Total Refunds Due: ${total_refunds:,.2f}")
        print(f"  Total Amount Owed: ${total_owed:,.2f}")

        # Income distribution
        income_ranges = {
            "Under $50k": 0,
            "$50k-$100k": 0,
            "$100k-$200k": 0,
            "Over $200k": 0,
        }

        for r in successful_results:
            agi = r["agi"]
            if agi < 50000:
                income_ranges["Under $50k"] += 1
            elif agi < 100000:
                income_ranges["$50k-$100k"] += 1
            elif agi < 200000:
                income_ranges["$100k-$200k"] += 1
            else:
                income_ranges["Over $200k"] += 1

        print("\nIncome Distribution:")
        for range_name, count in income_ranges.items():
            percentage = (count / len(successful_results)) * 100
            print(f"  {range_name}: {count} ({percentage:.1f}%)")

    if error_results:
        print("\nErrors Encountered:")
        for r in error_results[:5]:  # Show first 5 errors
            print(f"  - {r['name']}: {r['error']}")
        if len(error_results) > 5:
            print(f"  ... and {len(error_results) - 5} more errors")


# Example usage
if __name__ == "__main__":
    # Sample data - in practice, this could be loaded from a CSV file
    sample_taxpayers = [
        {
            "ssn": "111-11-1111",
            "name": "John Smith",
            "filing_status": "single",
            "date_of_birth": "1990-05-15",
            "wages": "55000",
            "interest": "500",
            "deduction_type": "standard",
            "federal_withheld": "6500",
        },
        {
            "ssn": "222-22-2222",
            "name": "Jane Doe",
            "filing_status": "married_filing_jointly",
            "date_of_birth": "1985-08-20",
            "wages": "85000",
            "interest": "1200",
            "business_income": "25000",
            "deduction_type": "standard",
            "federal_withheld": "12000",
        },
        {
            "ssn": "333-33-3333",
            "name": "Bob Johnson",
            "filing_status": "single",
            "date_of_birth": "1988-03-10",
            "wages": "120000",
            "interest": "3000",
            "deduction_type": "itemized",
            "federal_withheld": "22000",
        },
        {
            "ssn": "444-44-4444",
            "name": "Alice Williams",
            "filing_status": "head_of_household",
            "date_of_birth": "1992-11-25",
            "wages": "45000",
            "deduction_type": "standard",
            "federal_withheld": "4000",
        },
        {
            "ssn": "555-55-5555",
            "name": "Charlie Brown",
            "filing_status": "single",
            "date_of_birth": "1995-07-05",
            "business_income": "60000",
            "deduction_type": "standard",
            "federal_withheld": "8000",
        },
    ]

    print("TAX CALCULATOR BATCH PROCESSING")
    print("================================")

    # Process the batch
    results = process_taxpayer_batch(sample_taxpayers)

    # Generate summary report
    generate_summary_report(results)

    # Save results to CSV
    save_results_to_csv(results, "tax_results.csv")

    # Demonstrate loading from CSV
    print("\n\nExample: Loading taxpayers from CSV file")
    print("-" * 40)
    print(
        """
    To load taxpayers from a CSV file, use:
    
    with open('taxpayers.csv', 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        taxpayers_data = list(reader)
    
    results = process_taxpayer_batch(taxpayers_data)
    """
    )
