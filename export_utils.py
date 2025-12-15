"""
Export utilities for PDF reports and visualizations.
"""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import seaborn as sns
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from typing import Dict, List, Optional
import os


class ReportExporter:
    def __init__(self):
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)
        
    def create_satisfaction_chart(self, results: Dict, output_path: str) -> str:
        """Create bar chart comparing platform ratings."""
        platforms = []
        ratings = []
        
        platform_data = results.get("platforms", {})
        for platform_name, data in platform_data.items():
            if data.get("rating") is not None:
                platforms.append(platform_name.capitalize())
                ratings.append(data["rating"])
        
        if not platforms:
            return None
        
        plt.figure(figsize=(8, 6))
        bars = plt.bar(platforms, ratings, color=['#3498db', '#e74c3c', '#2ecc71'][:len(platforms)])
        plt.ylim(0, 5)
        plt.ylabel('Rating (out of 5)')
        plt.title(f'Customer Satisfaction Ratings - {results.get("company_name", "Company")}')
        plt.axhline(y=results.get("claimed_score", 0), color='r', linestyle='--', 
                   label=f'Claimed: {results.get("claimed_score", 0)}')
        plt.legend()
        plt.tight_layout()
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return output_path
    
    def create_market_position_chart(self, results: Dict, output_path: str) -> str:
        """Create line chart showing search trends."""
        trends_data = results.get("trends_data", {})
        if trends_data.get("status") != "success":
            return None
        
        # This would require the actual time series data
        # For now, create a growth comparison bar chart
        growth_rates = results.get("growth_rates", {})
        if growth_rates.get("status") != "success":
            return None
        
        brands = []
        growth_values = []
        
        for entry in growth_rates.get("rankings", []):
            brands.append(entry["brand"])
            growth_values.append(entry["growth"])
        
        if not brands:
            return None
        
        plt.figure(figsize=(10, 6))
        colors_list = ['#3498db' if b == results.get("company_name") else '#95a5a6' 
                      for b in brands]
        bars = plt.barh(brands, growth_values, color=colors_list)
        plt.xlabel('Growth Percentage (%)')
        plt.title('Market Position - Growth Rate Comparison')
        plt.tight_layout()
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return output_path
    
    def create_revenue_chart(self, results: Dict, output_path: str) -> str:
        """Create bar chart comparing claimed vs estimated revenue."""
        claimed = results.get("claimed_revenue", 0)
        estimates = results.get("revenue_estimates", {})
        
        if estimates.get("status") != "calculated":
            return None
        
        scenarios = estimates.get("scenarios", {})
        if not scenarios:
            return None
        
        labels = ["Claimed"] + [s.capitalize() for s in scenarios.keys()]
        values = [claimed] + [s["revenue_millions"] for s in scenarios.values()]
        colors_list = ['#e74c3c'] + ['#3498db', '#2ecc71', '#f39c12']
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(labels, values, color=colors_list[:len(labels)])
        plt.ylabel('Revenue (Millions USD)')
        plt.title(f'Revenue Verification - {results.get("company_name", "Company")}')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return output_path
    
    def create_pdf_report(self, master_results: Dict, output_path: str) -> str:
        """Create comprehensive PDF report."""
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        title = Paragraph("Due Diligence Verification Report", title_style)
        story.append(title)
        story.append(Spacer(1, 0.2*inch))
        
        # Company info
        company_name = master_results.get("company_name", "N/A")
        company_para = Paragraph(f"<b>Company:</b> {company_name}", styles['Normal'])
        story.append(company_para)
        
        timestamp = master_results.get("timestamp", "N/A")
        date_para = Paragraph(f"<b>Date:</b> {timestamp}", styles['Normal'])
        story.append(date_para)
        
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        summary_style = ParagraphStyle(
            'SummaryStyle',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12
        )
        
        summary_title = Paragraph("Executive Summary", summary_style)
        story.append(summary_title)
        
        summary = master_results.get("summary", {})
        findings = summary.get("findings", [])
        warnings = summary.get("warnings", [])
        critical = summary.get("critical_issues", [])
        
        if findings:
            story.append(Paragraph("<b>Findings:</b>", styles['Normal']))
            for finding in findings:
                story.append(Paragraph(f"  • {finding}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        if warnings:
            story.append(Paragraph("<b>Warnings:</b>", styles['Normal']))
            for warning in warnings:
                story.append(Paragraph(f"  [WARNING] {warning}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        if critical:
            story.append(Paragraph("<b>Critical Issues:</b>", styles['Normal']))
            for issue in critical:
                story.append(Paragraph(f"  [CRITICAL] {issue}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        story.append(PageBreak())
        
        # Detailed sections
        verifications = master_results.get("verifications", {})
        
        if "satisfaction" in verifications:
            sat = verifications["satisfaction"]
            story.append(Paragraph("Customer Satisfaction Verification", summary_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Create table for satisfaction data
            sat_data = [
                ["Platform", "Rating", "Review Count"],
                ["Trustpilot", 
                 str(sat["platforms"]["trustpilot"].get("rating", "N/A")),
                 str(sat["platforms"]["trustpilot"].get("review_count", "N/A"))],
                ["BBB",
                 str(sat["platforms"]["bbb"].get("rating", "N/A")),
                 str(sat["platforms"]["bbb"].get("review_count", "N/A"))],
                ["Google",
                 str(sat["platforms"]["google"].get("rating", "N/A")),
                 str(sat["platforms"]["google"].get("review_count", "N/A"))],
            ]
            
            sat_table = Table(sat_data)
            sat_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(sat_table)
            story.append(Spacer(1, 0.2*inch))
            
            discrepancy = sat.get("discrepancy", {})
            if discrepancy.get("status") == "analyzed":
                disc_text = f"Discrepancy: {discrepancy.get('percentage_difference', 0):.2f}% "
                disc_text += f"({discrepancy.get('severity', 'N/A')})"
                story.append(Paragraph(disc_text, styles['Normal']))
            
            story.append(PageBreak())
        
        if "revenue" in verifications:
            rev = verifications["revenue"]
            story.append(Paragraph("Revenue Verification", summary_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Revenue estimates table
            rev_data = [["Scenario", "Revenue (Millions)", "Conversion Rate"]]
            estimates = rev.get("revenue_estimates", {})
            if estimates.get("scenarios"):
                for scenario_name, scenario_data in estimates["scenarios"].items():
                    rev_data.append([
                        scenario_name.capitalize(),
                        f"${scenario_data['revenue_millions']:.2f}M",
                        f"{scenario_data['conversion_rate']}%"
                    ])
            
            rev_table = Table(rev_data)
            rev_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(rev_table)
        
        doc.build(story)
        return output_path

