"""
Example usage of the Due Diligence Verification Suite.
"""

from master_report import MasterReportGenerator
from export_utils import ReportExporter
import os

# Create reports directory
os.makedirs('reports', exist_ok=True)

# Example 1: Full verification
print("Example 1: Full Verification")
print("=" * 50)

generator = MasterReportGenerator()

input_data = {
    "company_name": "Example Company",
    "satisfaction_claim": "4.8/5",
    "market_position_claim": "fastest-growing",
    "revenue_claim": "$100M",
    "competitors": ["Competitor A", "Competitor B", "Competitor C"],
    "industry": "DTC footwear",
    "aov": "$95",
    "time_period": "2022-2024"
}

results = generator.generate_full_report(input_data)

# Generate text report
text_report = generator.generate_text_report()
print(text_report)

# Export to JSON
json_file = generator.export_json("reports/example_full_report.json")
print(f"\nJSON exported to: {json_file}")

# Export to CSV
csv_files = generator.export_all_csv("reports/example_full")
for report_type, csv_file in csv_files.items():
    print(f"CSV exported to: {csv_file}")

# Export to PDF with charts
exporter = ReportExporter()
pdf_file = exporter.create_pdf_report(results, "reports/example_full_report.pdf")
print(f"PDF exported to: {pdf_file}")

# Example 2: Individual tool usage
print("\n\nExample 2: Individual Tool Usage")
print("=" * 50)

from satisfaction_verifier import SatisfactionVerifier
from market_position_verifier import MarketPositionVerifier
from revenue_verifier import RevenueVerifier

# Satisfaction only
print("\n--- Satisfaction Verification ---")
satisfaction = SatisfactionVerifier()
sat_results = satisfaction.verify("Example Company", "4.8/5")
print(satisfaction.generate_report_text())

# Market Position only
print("\n--- Market Position Verification ---")
market = MarketPositionVerifier()
mp_results = market.verify(
    "Example Company",
    ["Competitor A", "Competitor B"],
    "fastest-growing",
    "2022-2024"
)
print(market.generate_report_text())

# Revenue only
print("\n--- Revenue Verification ---")
revenue = RevenueVerifier()
rev_results = revenue.verify(
    "Example Company",
    "$100M",
    "$95",
    "DTC footwear"
)
print(revenue.generate_report_text())

print("\n\nAll examples completed!")

