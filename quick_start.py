"""
Quick start script - Interactive interface for running verifications.
"""

from master_report import MasterReportGenerator
from export_utils import ReportExporter
from claim_detector import ClaimDetector
import os


def interactive_verification():
    """Interactive CLI for running verifications."""
    print("=" * 60)
    print("Due Diligence Verification Suite - Quick Start")
    print("=" * 60)
    print()
    
    # Get company name
    company_name = input("Enter company name: ").strip()
    if not company_name:
        print("Company name is required!")
        return
    
    # Auto-detect claims from internet
    print("\n" + "=" * 60)
    print("AUTO-DETECTING CLAIMS FROM INTERNET")
    print("=" * 60)
    
    detector = ClaimDetector()
    detected_claims = detector.detect_all_claims(company_name)
    
    input_data = {"company_name": company_name}
    
    # Display detected claims and allow override
    print("\n--- Detected Claims ---")
    
        # Satisfaction claim
        satisfaction_claim = detected_claims.get("satisfaction_claim")
        if satisfaction_claim:
            print(f"[OK] Detected satisfaction claim: {satisfaction_claim}")
            override = input("  Use this claim? (Y/n) or enter different value: ").strip()
            if override.lower() == 'n':
                satisfaction_claim = None
            elif override and override.lower() != 'y':
                satisfaction_claim = override
        else:
            print("[NOT FOUND] No satisfaction claim detected")
            satisfaction_claim = input("  Enter claimed satisfaction score (e.g., '4.8/5') or press Enter to skip: ").strip() or None
    
    if satisfaction_claim:
        input_data["satisfaction_claim"] = satisfaction_claim
    
        # Market position claim
        market_claim = detected_claims.get("market_position_claim")
        if market_claim:
            print(f"[OK] Detected market position claim: {market_claim[:80]}...")
            override = input("  Use this claim? (Y/n) or enter different value: ").strip()
            if override.lower() == 'n':
                market_claim = None
            elif override and override.lower() != 'y':
                market_claim = override
        else:
            print("[NOT FOUND] No market position claim detected")
            market_claim = input("  Enter claimed market position (e.g., 'fastest-growing') or press Enter to skip: ").strip() or None
    
    if market_claim:
        input_data["market_position_claim"] = market_claim
        competitors_input = input("  Enter competitor names (comma-separated) or press Enter for auto-detection: ").strip()
        if competitors_input:
            input_data["competitors"] = [c.strip() for c in competitors_input.split(",")]
        time_period = input("  Enter time period (default: '2022-2024'): ").strip()
        if time_period:
            input_data["time_period"] = time_period
        else:
            input_data["time_period"] = "2022-2024"
    
        # Revenue claim
        revenue_claim = detected_claims.get("revenue_claim")
        if revenue_claim:
            print(f"[OK] Detected revenue claim: {revenue_claim}")
            override = input("  Use this claim? (Y/n) or enter different value: ").strip()
            if override.lower() == 'n':
                revenue_claim = None
            elif override and override.lower() != 'y':
                revenue_claim = override
        else:
            print("[NOT FOUND] No revenue claim detected")
            revenue_claim = input("  Enter claimed revenue (e.g., '$100M') or press Enter to skip: ").strip() or None
    
    if revenue_claim:
        input_data["revenue_claim"] = revenue_claim
        industry = input("  Enter industry category (e.g., 'DTC footwear', default: 'default'): ").strip()
        if industry:
            input_data["industry"] = industry
        else:
            input_data["industry"] = "default"
        aov = input("  Enter Average Order Value (e.g., '$95') or press Enter to estimate: ").strip()
        if aov:
            input_data["aov"] = aov
    
    # Generate report
    print("\n" + "=" * 60)
    print("Generating verification report...")
    print("=" * 60)
    
    generator = MasterReportGenerator()
    results = generator.generate_full_report(input_data)
    
    # Display summary
    print("\n" + "=" * 60)
    print("EXECUTIVE SUMMARY")
    print("=" * 60)
    
    summary = results.get("summary", {})
    print(f"\nTotal Verifications: {summary.get('total_verifications', 0)}")
    
    findings = summary.get("findings", [])
    if findings:
        print("\n[OK] Findings:")
        for finding in findings:
            print(f"  • {finding}")
    
    warnings = summary.get("warnings", [])
    if warnings:
        print("\n[WARNING] Warnings:")
        for warning in warnings:
            print(f"  • {warning}")
    
    critical = summary.get("critical_issues", [])
    if critical:
        print("\n[CRITICAL] Critical Issues:")
        for issue in critical:
            print(f"  • {issue}")
    
    confidence = results.get("overall_confidence", {})
    print(f"\nOverall Confidence: {confidence.get('level', 'N/A').upper()} "
          f"({confidence.get('overall_score', 0):.1%})")
    
    # Export options
    print("\n" + "=" * 60)
    print("Export Options")
    print("=" * 60)
    
    export_choice = input("\nExport report? (text/json/csv/pdf/all/n): ").strip().lower()
    
    if export_choice and export_choice != 'n':
        os.makedirs('reports', exist_ok=True)
        base_filename = company_name.replace(' ', '_')
        base_path = f"reports/{base_filename}"
        
        if export_choice in ['text', 'all']:
            text_report = generator.generate_text_report()
            text_file = f"{base_path}_report.txt"
            with open(text_file, 'w') as f:
                f.write(text_report)
            print(f"[OK] Text report saved to: {text_file}")
        
        if export_choice in ['json', 'all']:
            json_file = generator.export_json(f"{base_path}_report.json")
            print(f"[OK] JSON report saved to: {json_file}")
        
        if export_choice in ['csv', 'all']:
            csv_files = generator.export_all_csv(base_path)
            for report_type, csv_file in csv_files.items():
                print(f"[OK] CSV report saved to: {csv_file}")
        
        if export_choice in ['pdf', 'all']:
            exporter = ReportExporter()
            pdf_file = f"{base_path}_report.pdf"
            exporter.create_pdf_report(results, pdf_file)
            print(f"[OK] PDF report saved to: {pdf_file}")
            
            # Create charts
            if "satisfaction" in results["verifications"]:
                chart_file = f"{base_path}_satisfaction_chart.png"
                exporter.create_satisfaction_chart(
                    results["verifications"]["satisfaction"],
                    chart_file
                )
                print(f"[OK] Satisfaction chart saved to: {chart_file}")
            
            if "market_position" in results["verifications"]:
                chart_file = f"{base_path}_market_position_chart.png"
                exporter.create_market_position_chart(
                    results["verifications"]["market_position"],
                    chart_file
                )
                print(f"[OK] Market position chart saved to: {chart_file}")
            
            if "revenue" in results["verifications"]:
                chart_file = f"{base_path}_revenue_chart.png"
                exporter.create_revenue_chart(
                    results["verifications"]["revenue"],
                    chart_file
                )
                print(f"[OK] Revenue chart saved to: {chart_file}")
    
    print("\n" + "=" * 60)
    print("Verification complete!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        interactive_verification()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()

