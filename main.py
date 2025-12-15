"""
Main entry point for the Due Diligence Verification Suite.
"""

import argparse
import json
from master_report import MasterReportGenerator
from export_utils import ReportExporter
from claim_detector import ClaimDetector
import os


def main():
    parser = argparse.ArgumentParser(
        description='Due Diligence Verification Suite'
    )
    
    parser.add_argument(
        '--company',
        type=str,
        required=True,
        help='Company name'
    )
    
    parser.add_argument(
        '--auto-detect',
        action='store_true',
        help='Automatically detect claims from company website'
    )
    
    parser.add_argument(
        '--satisfaction-claim',
        type=str,
        help='Claimed satisfaction score (e.g., "4.8/5")'
    )
    
    parser.add_argument(
        '--market-position-claim',
        type=str,
        help='Claimed market position (e.g., "fastest-growing")'
    )
    
    parser.add_argument(
        '--revenue-claim',
        type=str,
        help='Claimed revenue (e.g., "$100M")'
    )
    
    parser.add_argument(
        '--competitors',
        type=str,
        nargs='+',
        help='List of competitor names'
    )
    
    parser.add_argument(
        '--industry',
        type=str,
        default='default',
        help='Industry category (e.g., "DTC footwear")'
    )
    
    parser.add_argument(
        '--aov',
        type=str,
        help='Average Order Value (e.g., "$95")'
    )
    
    parser.add_argument(
        '--time-period',
        type=str,
        default='2022-2024',
        help='Time period for market position analysis'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./reports',
        help='Output directory for reports'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['text', 'json', 'csv', 'pdf', 'all'],
        default='all',
        help='Output format'
    )
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Auto-detect claims if requested
    detected_claims = {}
    if args.auto_detect:
        print(f"Auto-detecting claims for {args.company}...")
        detector = ClaimDetector()
        detected_claims = detector.detect_all_claims(args.company)
        print(f"Website: {detected_claims.get('website_url', 'Not found')}")
        if detected_claims.get('satisfaction_claim'):
            print(f"  [OK] Satisfaction: {detected_claims['satisfaction_claim']}")
        if detected_claims.get('market_position_claim'):
            print(f"  [OK] Market Position: {detected_claims['market_position_claim'][:60]}...")
        if detected_claims.get('revenue_claim'):
            print(f"  [OK] Revenue: {detected_claims['revenue_claim']}")
        print()
    
    # Prepare input data
    input_data = {
        "company_name": args.company,
    }
    
    # Use detected claims if not explicitly provided
    satisfaction_claim = args.satisfaction_claim or detected_claims.get("satisfaction_claim")
    if satisfaction_claim:
        input_data["satisfaction_claim"] = satisfaction_claim
    
    market_position_claim = args.market_position_claim or detected_claims.get("market_position_claim")
    if market_position_claim:
        input_data["market_position_claim"] = market_position_claim
        if args.competitors:
            input_data["competitors"] = args.competitors
        input_data["time_period"] = args.time_period
    
    revenue_claim = args.revenue_claim or detected_claims.get("revenue_claim")
    if revenue_claim:
        input_data["revenue_claim"] = revenue_claim
        input_data["industry"] = args.industry
        if args.aov:
            input_data["aov"] = args.aov
    
    # Generate report
    print(f"Generating verification report for {args.company}...")
    generator = MasterReportGenerator()
    results = generator.generate_full_report(input_data)
    
    # Export based on format
    base_filename = args.company.replace(' ', '_')
    base_path = os.path.join(args.output_dir, base_filename)
    
    if args.format in ['text', 'all']:
        text_report = generator.generate_text_report()
        text_file = f"{base_path}_report.txt"
        with open(text_file, 'w') as f:
            f.write(text_report)
        print(f"Text report saved to: {text_file}")
    
    if args.format in ['json', 'all']:
        json_file = generator.export_json(f"{base_path}_report.json")
        print(f"JSON report saved to: {json_file}")
    
    if args.format in ['csv', 'all']:
        csv_files = generator.export_all_csv(base_path)
        for report_type, csv_file in csv_files.items():
            print(f"CSV report saved to: {csv_file}")
    
    if args.format in ['pdf', 'all']:
        exporter = ReportExporter()
        pdf_file = f"{base_path}_report.pdf"
        exporter.create_pdf_report(results, pdf_file)
        print(f"PDF report saved to: {pdf_file}")
        
        # Create visualizations
        if "satisfaction" in results["verifications"]:
            chart_file = f"{base_path}_satisfaction_chart.png"
            exporter.create_satisfaction_chart(
                results["verifications"]["satisfaction"],
                chart_file
            )
            print(f"Satisfaction chart saved to: {chart_file}")
        
        if "market_position" in results["verifications"]:
            chart_file = f"{base_path}_market_position_chart.png"
            exporter.create_market_position_chart(
                results["verifications"]["market_position"],
                chart_file
            )
            print(f"Market position chart saved to: {chart_file}")
        
        if "revenue" in results["verifications"]:
            chart_file = f"{base_path}_revenue_chart.png"
            exporter.create_revenue_chart(
                results["verifications"]["revenue"],
                chart_file
            )
            print(f"Revenue chart saved to: {chart_file}")
    
    print("\nVerification complete!")
    print(f"Overall Confidence: {results['overall_confidence']['level'].upper()}")


if __name__ == "__main__":
    main()

