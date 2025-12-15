"""
Master Report Generator
Combines all three verification tools into a comprehensive report.
"""

from satisfaction_verifier import SatisfactionVerifier
from market_position_verifier import MarketPositionVerifier
from revenue_verifier import RevenueVerifier
from datetime import datetime
from typing import Dict, Optional
import json


class MasterReportGenerator:
    def __init__(self):
        self.satisfaction_verifier = SatisfactionVerifier()
        self.market_position_verifier = MarketPositionVerifier()
        self.revenue_verifier = RevenueVerifier()
        self.results = {}
        
    def generate_full_report(self, input_data: Dict) -> Dict:
        """
        Generate comprehensive report combining all three verifications.
        
        Args:
            input_data: Dictionary containing:
                - company_name: str
                - satisfaction_claim: str (optional)
                - market_position_claim: str (optional)
                - revenue_claim: str (optional)
                - competitors: List[str] (optional)
                - industry: str (optional)
                - time_period: str (optional, default: "2022-2024")
                - aov: str (optional)
        
        Returns:
            Dictionary with all verification results
        """
        company_name = input_data.get("company_name")
        if not company_name:
            raise ValueError("company_name is required")
        
        self.company_name = company_name
        
        # Run all verifications
        results = {
            "company_name": company_name,
            "timestamp": datetime.now().isoformat(),
            "verifications": {}
        }
        
        # Satisfaction verification
        if input_data.get("satisfaction_claim"):
            print("Running satisfaction verification...")
            satisfaction_result = self.satisfaction_verifier.verify(
                company_name,
                input_data["satisfaction_claim"]
            )
            results["verifications"]["satisfaction"] = satisfaction_result
        
        # Market position verification
        if input_data.get("market_position_claim"):
            print("Running market position verification...")
            market_result = self.market_position_verifier.verify(
                company_name,
                input_data.get("competitors", []),
                input_data["market_position_claim"],
                input_data.get("time_period", "2022-2024")
            )
            results["verifications"]["market_position"] = market_result
        
        # Revenue verification
        if input_data.get("revenue_claim"):
            print("Running revenue verification...")
            revenue_result = self.revenue_verifier.verify(
                company_name,
                input_data["revenue_claim"],
                input_data.get("aov"),
                input_data.get("industry", "default")
            )
            results["verifications"]["revenue"] = revenue_result
        
        # Generate summary
        results["summary"] = self._generate_summary(results["verifications"])
        
        # Calculate overall confidence
        results["overall_confidence"] = self._calculate_overall_confidence(
            results["verifications"]
        )
        
        self.results = results
        return results
    
    def _generate_summary(self, verifications: Dict) -> Dict:
        """Generate executive summary."""
        summary = {
            "total_verifications": len(verifications),
            "findings": [],
            "warnings": [],
            "critical_issues": []
        }
        
        # Satisfaction summary
        if "satisfaction" in verifications:
            sat = verifications["satisfaction"]
            claimed_score = sat.get("claimed_score", 0)
            weighted_avg = sat.get("weighted_average", {})
            
            # Only process if we have a valid claim
            if claimed_score > 0:
                discrepancy = sat.get("discrepancy", {})
                if discrepancy.get("severity") == "critical":
                    summary["critical_issues"].append(
                        f"Critical discrepancy in satisfaction claim: "
                        f"{discrepancy.get('percentage_difference', 0):.1f}% difference"
                    )
                elif discrepancy.get("severity") == "warning":
                    summary["warnings"].append(
                        f"Warning: Satisfaction claim discrepancy of "
                        f"{discrepancy.get('percentage_difference', 0):.1f}%"
                    )
                elif weighted_avg.get("weighted_average"):
                    summary["findings"].append(
                        f"Satisfaction claim verified: "
                        f"{weighted_avg.get('weighted_average', 'N/A')}/5"
                    )
            else:
                # No claim detected, just report what we found
                if weighted_avg.get("weighted_average"):
                    summary["findings"].append(
                        f"Average satisfaction rating found: "
                        f"{weighted_avg.get('weighted_average', 'N/A')}/5 "
                        f"(no claim to verify)"
                    )
                else:
                    summary["warnings"].append(
                        "No satisfaction ratings found on review platforms"
                    )
        
        # Market position summary
        if "market_position" in verifications:
            mp = verifications["market_position"]
            validation = mp.get("validation", {})
            if validation.get("is_valid") is False:
                summary["warnings"].append(
                    f"Market position claim may not be accurate: "
                    f"{validation.get('message', 'N/A')}"
                )
            elif validation.get("is_valid") is True:
                summary["findings"].append(
                    f"Market position claim validated: "
                    f"{validation.get('message', 'N/A')}"
                )
        
        # Revenue summary
        if "revenue" in verifications:
            rev = verifications["revenue"]
            claimed_revenue = rev.get("claimed_revenue", 0)
            discrepancy = rev.get("discrepancy", {})
            
            # Only process if we have a valid claim
            if claimed_revenue > 0 and discrepancy.get("status") == "analyzed":
                if discrepancy.get("classification") == "critical":
                    summary["critical_issues"].append(
                        f"Critical revenue discrepancy: "
                        f"{discrepancy.get('gap_percentage', 0):.1f}% gap "
                        f"(Claimed: ${claimed_revenue:.1f}M, Estimated: ${discrepancy.get('estimated_revenue_millions', 0):.1f}M)"
                    )
                elif discrepancy.get("classification") == "warning":
                    summary["warnings"].append(
                        f"Revenue claim warning: "
                        f"{discrepancy.get('gap_percentage', 0):.1f}% gap"
                    )
                else:
                    summary["findings"].append(
                        f"Revenue claim appears reasonable: "
                        f"${discrepancy.get('estimated_revenue_millions', 'N/A')}M estimated"
                    )
            elif claimed_revenue == 0:
                # No claim detected
                estimates = rev.get("revenue_estimates", {})
                if estimates.get("average_estimate"):
                    summary["findings"].append(
                        f"Estimated revenue: ${estimates.get('average_estimate', 'N/A')}M "
                        f"(no claim to verify)"
                    )
            else:
                summary["warnings"].append(
                    "Revenue estimation incomplete - insufficient traffic data"
                )
        
        return summary
    
    def _calculate_overall_confidence(self, verifications: Dict) -> Dict:
        """Calculate overall confidence score."""
        confidence_scores = []
        
        for ver_type, ver_data in verifications.items():
            if ver_type == "satisfaction":
                conf = ver_data.get("confidence_score", {}).get("confidence_score", 0)
                confidence_scores.append(conf)
            elif ver_type == "market_position":
                conf = ver_data.get("confidence_score", {}).get("confidence_score", 0)
                confidence_scores.append(conf)
            elif ver_type == "revenue":
                # Revenue confidence based on data availability
                if ver_data.get("traffic_data", {}).get("status") == "estimated":
                    confidence_scores.append(0.6)
                else:
                    confidence_scores.append(0.8)
        
        if not confidence_scores:
            overall_score = 0.0
        else:
            overall_score = sum(confidence_scores) / len(confidence_scores)
        
        if overall_score >= 0.8:
            level = "high"
        elif overall_score >= 0.6:
            level = "medium"
        else:
            level = "low"
        
        return {
            "overall_score": round(overall_score, 2),
            "level": level,
            "factors": {
                "satisfaction_data": "satisfaction" in verifications,
                "market_position_data": "market_position" in verifications,
                "revenue_data": "revenue" in verifications
            }
        }
    
    def generate_text_report(self) -> str:
        """Generate comprehensive text report."""
        if not self.results:
            return "No results available. Run generate_full_report() first."
        
        r = self.results
        report = f"""
{'='*80}
COMPREHENSIVE DUE DILIGENCE VERIFICATION REPORT
{'='*80}

Company: {r['company_name']}
Report Date: {r['timestamp']}
Overall Confidence: {r['overall_confidence']['level'].upper()} ({r['overall_confidence']['overall_score']:.1%})

{'='*80}
EXECUTIVE SUMMARY
{'='*80}

Total Verifications: {r['summary']['total_verifications']}

FINDINGS:
---------
"""
        
        for finding in r['summary']['findings']:
            report += f"  [OK] {finding}\n"
        
        if r['summary']['warnings']:
            report += "\nWARNINGS:\n---------\n"
            for warning in r['summary']['warnings']:
                report += f"  [WARNING] {warning}\n"
        
        if r['summary']['critical_issues']:
            report += "\nCRITICAL ISSUES:\n----------------\n"
            for issue in r['summary']['critical_issues']:
                report += f"  [CRITICAL] {issue}\n"
        
        # Detailed sections
        if "satisfaction" in r['verifications']:
            report += f"\n{'='*80}\n"
            report += "CUSTOMER SATISFACTION VERIFICATION\n"
            report += f"{'='*80}\n"
            report += self.satisfaction_verifier.generate_report_text()
        
        if "market_position" in r['verifications']:
            report += f"\n{'='*80}\n"
            report += "MARKET POSITION VERIFICATION\n"
            report += f"{'='*80}\n"
            report += self.market_position_verifier.generate_report_text()
        
        if "revenue" in r['verifications']:
            report += f"\n{'='*80}\n"
            report += "REVENUE VERIFICATION\n"
            report += f"{'='*80}\n"
            report += self.revenue_verifier.generate_report_text()
        
        report += f"\n{'='*80}\n"
        report += "END OF REPORT\n"
        report += f"{'='*80}\n"
        
        return report
    
    def export_json(self, filename: str = None) -> str:
        """Export results to JSON."""
        if not self.results:
            raise ValueError("No results to export. Run generate_full_report() first.")
        
        if filename is None:
            filename = f"master_report_{self.company_name.replace(' ', '_')}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        return filename
    
    def export_all_csv(self, base_filename: str = None) -> Dict[str, str]:
        """Export all individual reports to CSV."""
        if not self.results:
            raise ValueError("No results to export. Run generate_full_report() first.")
        
        if base_filename is None:
            base_filename = self.company_name.replace(' ', '_')
        
        exported_files = {}
        
        if "satisfaction" in self.results["verifications"]:
            csv_file = self.satisfaction_verifier.export_csv(
                f"{base_filename}_satisfaction.csv"
            )
            exported_files["satisfaction"] = csv_file
        
        if "market_position" in self.results["verifications"]:
            csv_file = self.market_position_verifier.export_csv(
                f"{base_filename}_market_position.csv"
            )
            exported_files["market_position"] = csv_file
        
        if "revenue" in self.results["verifications"]:
            csv_file = self.revenue_verifier.export_csv(
                f"{base_filename}_revenue.csv"
            )
            exported_files["revenue"] = csv_file
        
        return exported_files

