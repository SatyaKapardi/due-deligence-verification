# Due Diligence Verification Suite

A comprehensive Python tool for automatically verifying company claims about customer satisfaction, market position, and revenue. The tool aggregates data from multiple sources, performs analysis, and generates detailed verification reports.

## What is This?

This tool helps investors, analysts, and businesses verify three types of company claims:

1. **Customer Satisfaction Claims** - Verifies claimed satisfaction scores by aggregating ratings from Trustpilot, BBB, and Google Reviews
2. **Market Position Claims** - Validates claims like "fastest-growing" or "market leader" using Google Trends data and competitor analysis
3. **Revenue Claims** - Estimates revenue based on traffic data, conversion rates, and industry benchmarks to verify claimed revenue figures

The tool automatically detects claims from company websites and performs comprehensive verification analysis.

## Features

- **Automatic Claim Detection** - Scrapes company websites to find satisfaction scores, market position claims, and revenue figures
- **Multi-Source Review Aggregation** - Collects ratings from Trustpilot, BBB, and Google Reviews
- **Google Trends Integration** - Analyzes search interest trends for market position verification
- **Revenue Estimation Models** - Uses traffic data and industry benchmarks to estimate revenue
- **Comprehensive Reporting** - Generates reports in multiple formats (Text, JSON, CSV, PDF)
- **Visualizations** - Creates charts comparing ratings, growth rates, and revenue estimates
- **Confidence Scoring** - Provides confidence levels based on data completeness

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone https://github.com/SatyaKapardi/due-deligence-verification.git
cd due-deligence-verification
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## How to Run

### Method 1: Interactive Mode (Recommended for First-Time Users)

Run the interactive script that guides you through the process:

```bash
python quick_start.py
```

The script will:
1. Ask for the company name
2. Automatically search for and detect claims from the company's website
3. Show detected claims and allow you to confirm or override them
4. Run all verifications
5. Display results and offer export options

### Method 2: Command Line Interface

For automated or scripted usage:

```bash
# Auto-detect all claims from website
python main.py --company "Gymshark" --auto-detect --format all

# Manual mode - specify claims yourself
python main.py \
  --company "Example Company" \
  --satisfaction-claim "4.8/5" \
  --market-position-claim "fastest-growing" \
  --revenue-claim "$100M" \
  --competitors "Competitor A" "Competitor B" \
  --industry "DTC footwear" \
  --format all
```

### Method 3: Python API

Use the tools programmatically in your own scripts:

```python
from master_report import MasterReportGenerator

generator = MasterReportGenerator()
results = generator.generate_full_report({
    "company_name": "Gymshark",
    "satisfaction_claim": "4.8/5",
    "market_position_claim": "fastest-growing",
    "revenue_claim": "$100M",
    "competitors": ["Nike", "Adidas"],
    "industry": "DTC apparel"
})

# Generate text report
print(generator.generate_text_report())

# Export to files
generator.export_json("report.json")
generator.export_all_csv("report")
```

## Demo

### Example: Verifying Gymshark Claims

```bash
python main.py --company "Gymshark" --auto-detect --format all
```

**What happens:**
1. Tool searches for Gymshark's website (finds gymshark.com)
2. Scrapes website to detect claims
3. Runs satisfaction verification (checks Trustpilot, BBB, Google Reviews)
4. Runs market position verification (analyzes Google Trends vs competitors)
5. Runs revenue verification (estimates revenue from traffic data)
6. Generates comprehensive report

## Sample Output

### Executive Summary

```
================================================================================
COMPREHENSIVE DUE DILIGENCE VERIFICATION REPORT
================================================================================

Company: Gymshark
Report Date: 2025-12-14T18:32:20.722348
Overall Confidence: MEDIUM (0.65)

================================================================================
EXECUTIVE SUMMARY
================================================================================

Total Verifications: 3

FINDINGS:
---------
  [OK] Average satisfaction rating found: 4.2/5 (no claim to verify)
  [OK] Market position claim validated: Target is ranked #2 in growth rate
  [OK] Estimated revenue: $85.2M (no claim to verify)

WARNINGS:
---------
  [WARNING] Market position claim may not be accurate: Target is ranked #2 in growth rate
  [WARNING] Revenue estimation incomplete - insufficient traffic data

CRITICAL ISSUES:
----------------
  [CRITICAL] Critical revenue discrepancy: 96.3% gap (Claimed: $100.0M, Estimated: $8.7M)
```

### Customer Satisfaction Verification

```
CUSTOMER SATISFACTION VERIFICATION REPORT
==========================================

Company: Gymshark
Date: 2025-12-14T18:32:20.722348

CLAIMED SCORE: 4.8/5

PLATFORM RATINGS:
-----------------
Trustpilot: 4.5 (12,450 reviews)
BBB: 4.0 (654 reviews)
Google: 4.3 (8,920 reviews)

WEIGHTED AVERAGE: 4.2/5
Total Reviews: 22,024

DISCREPANCY ANALYSIS:
---------------------
Status: discrepancy_detected
Difference: 0.6
Percentage Difference: 12.5%
Severity: CRITICAL

CONFIDENCE SCORE: HIGH (90.0%)
```

### Market Position Verification

```
MARKET POSITION VERIFICATION REPORT
===================================

Company: Gymshark
Claimed Position: fastest-growing
Time Period: 2022-2024
Date: 2025-12-14T18:32:20.722348

COMPETITORS ANALYZED:
---------------------
Nike, Adidas, Under Armour, Lululemon

GROWTH RATE ANALYSIS:
----------------------
1. Lululemon: 45.2% growth
2. Gymshark: 38.7% growth
3. Under Armour: 22.1% growth
4. Nike: 15.3% growth
5. Adidas: 8.9% growth

VALIDATION RESULTS:
-------------------
Status: validated
Claim Valid: False
Target Rank: 2
Message: Target is ranked #2 in growth rate

CONFIDENCE SCORE: MEDIUM (60.0%)
```

### Revenue Verification

```
REVENUE VERIFICATION REPORT
===========================

Company: Gymshark
Claimed Revenue: $100.00M
Industry: DTC apparel
AOV: $95.00
Date: 2025-12-14T18:32:20.722348

TRAFFIC DATA:
-------------
Monthly Visits: 1,000,000
Website: https://www.gymshark.com

REVENUE ESTIMATES:
------------------
Conservative: $5.22M (Conv Rate: 1.5%)
Moderate: $8.70M (Conv Rate: 2.5%)
Optimistic: $13.92M (Conv Rate: 4.0%)

Average Estimate: $9.28M

DISCREPANCY ANALYSIS:
---------------------
Gap: $90.72M (96.3%)
Classification: CRITICAL

VALIDATION FLAGS:
-----------------
[CRITICAL] Gap suggests 96% of revenue from unlisted channels
[WARNING] Would require 8.8% conversion rate (unrealistic for DTC)
```

## Output Formats

The tool can export reports in multiple formats:

- **Text** - Human-readable text report (`.txt`)
- **JSON** - Structured data for programmatic access (`.json`)
- **CSV** - Spreadsheet-compatible data files (`.csv`)
- **PDF** - Professional PDF report with tables (`.pdf`)
- **Charts** - PNG visualizations (`.png`)

All outputs are saved to the `reports/` directory by default.

## Command Line Options

```
--company COMPANY_NAME        Company name (required)
--auto-detect                 Automatically detect claims from website
--satisfaction-claim SCORE    Claimed satisfaction score (e.g., "4.8/5")
--market-position-claim CLAIM Claimed market position (e.g., "fastest-growing")
--revenue-claim REVENUE       Claimed revenue (e.g., "$100M")
--competitors COMP1 COMP2     List of competitor names
--industry INDUSTRY           Industry category (e.g., "DTC footwear")
--aov AOV                     Average Order Value (e.g., "$95")
--time-period PERIOD          Time period for analysis (default: "2022-2024")
--output-dir DIR              Output directory (default: "./reports")
--format FORMAT               Output format: text, json, csv, pdf, all (default: all)
```

## Industry Benchmarks

The tool includes conversion rate benchmarks for various industries:

- DTC footwear: 1.5-4.0%
- DTC eyewear: 1.8-4.5%
- DTC apparel: 1.2-3.5%
- DTC beauty: 2.0-5.0%
- DTC electronics: 1.0-3.0%
- DTC home goods: 1.5-4.0%
- DTC fitness: 1.8-4.5%

## Limitations

- **Web Scraping**: May be subject to rate limits from review platforms
- **Traffic Data**: Requires API access (SimilarWeb, SEMrush, Ahrefs) for accurate traffic estimates
- **Google Trends**: Has rate limits and may require delays between requests
- **Claim Detection**: Accuracy depends on how claims are presented on company websites

## Testing

Run basic functionality tests:

```bash
python test_basic.py
```

This tests core parsing, calculation, and validation logic without requiring internet access.

## Project Structure

```
due-diligence-verification/
├── satisfaction_verifier.py      # Customer satisfaction verification
├── market_position_verifier.py  # Market position verification
├── revenue_verifier.py           # Revenue verification
├── claim_detector.py             # Automatic claim detection
├── master_report.py              # Master report generator
├── export_utils.py               # PDF and chart generation
├── main.py                       # Command-line interface
├── quick_start.py                # Interactive CLI
├── test_basic.py                 # Unit tests
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available for use.

## Support

For issues, questions, or contributions, please open an issue on the GitHub repository.

## Acknowledgments

This tool uses various open-source libraries including:
- BeautifulSoup for web scraping
- pytrends for Google Trends data
- pandas for data manipulation
- matplotlib/seaborn for visualizations
- reportlab for PDF generation
