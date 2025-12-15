"""
Revenue Verification Tool
Verifies revenue claims using traffic data, conversion rates, and industry benchmarks.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import re


class RevenueVerifier:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Industry benchmark conversion rates (as percentages)
        self.industry_benchmarks = {
            "DTC footwear": {"low": 1.5, "mid": 2.5, "high": 4.0},
            "DTC eyewear": {"low": 1.8, "mid": 2.8, "high": 4.5},
            "DTC apparel": {"low": 1.2, "mid": 2.0, "high": 3.5},
            "DTC beauty": {"low": 2.0, "mid": 3.0, "high": 5.0},
            "DTC electronics": {"low": 1.0, "mid": 1.8, "high": 3.0},
            "DTC home goods": {"low": 1.5, "mid": 2.5, "high": 4.0},
            "DTC fitness": {"low": 1.8, "mid": 2.8, "high": 4.5},
            "default": {"low": 1.5, "mid": 2.5, "high": 4.0}
        }
        
        self.results = {}
        
    def verify(self, company_name: str, claimed_revenue: str, 
               aov: Optional[str] = None, industry: str = "default") -> Dict:
        """
        Main verification function.
        
        Args:
            company_name: Name of the company
            claimed_revenue: Claimed revenue (e.g., "$100M", "$50M in 2024")
            aov: Average Order Value (e.g., "$95")
            industry: Industry category for benchmarks
            
        Returns:
            Dictionary with verification results
        """
        self.company_name = company_name
        self.claimed_revenue = self._parse_revenue(claimed_revenue)
        self.industry = industry
        
        # Get traffic data
        traffic_data = self._get_traffic_data(company_name)
        
        # Estimate AOV if not provided
        if aov is None:
            aov = self._estimate_aov(company_name)
        else:
            aov = self._parse_aov(aov)
        
        # Get conversion rate benchmarks
        benchmarks = self.industry_benchmarks.get(industry, self.industry_benchmarks["default"])
        
        # Calculate revenue estimates
        revenue_estimates = self._calculate_revenue_estimates(
            traffic_data, aov, benchmarks
        )
        
        # Discrepancy analysis
        discrepancy = self._analyze_discrepancy(self.claimed_revenue, revenue_estimates)
        
        # Alternative revenue sources
        alt_sources = self._detect_alternative_sources(company_name)
        
        # Sensitivity analysis
        sensitivity = self._sensitivity_analysis(traffic_data, aov, benchmarks)
        
        # Validation flags
        flags = self._generate_validation_flags(
            traffic_data, self.claimed_revenue, revenue_estimates, aov, benchmarks
        )
        
        self.results = {
            "company_name": company_name,
            "claimed_revenue": self.claimed_revenue,
            "industry": industry,
            "traffic_data": traffic_data,
            "aov": aov,
            "benchmarks": benchmarks,
            "revenue_estimates": revenue_estimates,
            "discrepancy": discrepancy,
            "alternative_sources": alt_sources,
            "sensitivity_analysis": sensitivity,
            "validation_flags": flags,
            "timestamp": datetime.now().isoformat()
        }
        
        return self.results
    
    def _parse_revenue(self, revenue_str: str) -> float:
        """Parse revenue string to float in millions."""
        # Remove common prefixes/suffixes
        revenue_str = revenue_str.replace("$", "").replace(",", "").strip()
        
        # Extract number and multiplier
        match = re.search(r'(\d+\.?\d*)\s*([MKmk]?)', revenue_str)
        if match:
            number = float(match.group(1))
            multiplier = match.group(2).upper()
            
            if multiplier == 'K':
                return number / 1000  # Convert to millions
            elif multiplier == 'M' or multiplier == '':
                return number
            elif multiplier == 'B':
                return number * 1000  # Convert billions to millions
        
        return 0.0
    
    def _parse_aov(self, aov_str: str) -> float:
        """Parse AOV string to float."""
        aov_str = aov_str.replace("$", "").replace(",", "").strip()
        match = re.search(r'(\d+\.?\d*)', aov_str)
        if match:
            return float(match.group(1))
        return 0.0
    
    def _get_traffic_data(self, company_name: str) -> Dict:
        """Get traffic data (placeholder - would use traffic estimation APIs)."""
        # Note: Real implementation would use SimilarWeb, SEMrush, Ahrefs APIs
        # For now, try to estimate based on company indicators
        
        # Try to get website URL
        website_url = self._get_website_url(company_name)
        
        # Try to estimate traffic based on website indicators
        estimated_visits = None
        if website_url:
            try:
                response = requests.get(website_url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    text = soup.get_text().lower()
                    
                    # Look for indicators of company size
                    # Large companies often mention customer counts, orders, etc.
                    indicators = {
                        'million': 5_000_000,  # If mentions "millions of customers"
                        'thousand': 500_000,    # If mentions "thousands"
                        'global': 2_000_000,    # Global presence
                        'worldwide': 2_000_000,
                        'international': 1_500_000,
                    }
                    
                    for indicator, base_visits in indicators.items():
                        if indicator in text:
                            estimated_visits = base_visits
                            break
                    
                    # Check for social media follower counts mentioned
                    follower_patterns = [
                        r'(\d+(?:\.\d+)?)\s*(?:million|m)\s*(?:followers?|subscribers?)',
                        r'(\d+(?:,\d+)*)\s*(?:thousand|k)\s*(?:followers?|subscribers?)',
                    ]
                    for pattern in follower_patterns:
                        matches = re.findall(pattern, text, re.I)
                        if matches:
                            try:
                                count = float(matches[0].replace(',', ''))
                                if 'million' in pattern or 'm' in pattern:
                                    # Social followers often correlate with web traffic
                                    estimated_visits = int(count * 1_000_000 * 0.5)  # Rough estimate
                                elif 'thousand' in pattern or 'k' in pattern:
                                    estimated_visits = int(count * 1000 * 2)  # Rough estimate
                                break
                            except:
                                pass
            except:
                pass
        
        # Default to a reasonable estimate if nothing found
        # For well-known brands, use higher default
        if estimated_visits is None:
            # Check if it's a known large brand (you could expand this list)
            known_large_brands = ['gymshark', 'nike', 'adidas', 'apple', 'amazon']
            if any(brand in company_name.lower() for brand in known_large_brands):
                estimated_visits = 10_000_000  # 10M monthly visits for large brands
            else:
                estimated_visits = 1_000_000  # 1M default for unknown brands
        
        return {
            "status": "estimated",
            "website_url": website_url,
            "monthly_visits": None,  # Would be populated from API
            "traffic_trend": "unknown",
            "traffic_sources": {
                "direct": None,
                "organic": None,
                "paid": None,
                "social": None
            },
            "note": "Traffic data estimated from website indicators. For accurate data, use SimilarWeb/SEMrush APIs.",
            "estimated_monthly_visits": estimated_visits
        }
    
    def _get_website_url(self, company_name: str) -> Optional[str]:
        """Get company website URL."""
        try:
            search_query = f"{company_name} official website"
            url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for website links
                links = soup.find_all('a', href=True)
                for link in links:
                    href = link.get('href', '')
                    if href.startswith('http') and 'google.com' not in href:
                        return href
        except Exception as e:
            pass
        
        return None
    
    def _estimate_aov(self, company_name: str) -> float:
        """Estimate AOV by scraping product pages."""
        website_url = self._get_website_url(company_name)
        if not website_url:
            return 0.0
        
        try:
            # Try to find product pages and prices
            # This is simplified - real implementation would be more sophisticated
            response = requests.get(website_url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for price patterns
                prices = []
                price_patterns = [
                    r'\$(\d+\.?\d*)',
                    r'(\d+\.?\d*)\s*USD',
                    r'price["\']?\s*:\s*["\']?\$?(\d+\.?\d*)'
                ]
                
                text = soup.get_text()
                for pattern in price_patterns:
                    matches = re.findall(pattern, text, re.I)
                    for match in matches:
                        try:
                            price = float(match)
                            if 10 < price < 10000:  # Reasonable price range
                                prices.append(price)
                        except:
                            pass
                
                if prices:
                    return np.median(prices)
        except Exception as e:
            pass
        
        # Default AOV if can't estimate
        return 95.0
    
    def _calculate_revenue_estimates(self, traffic_data: Dict, aov: float, 
                                    benchmarks: Dict) -> Dict:
        """Calculate revenue estimates using different conversion rate scenarios."""
        monthly_visits = traffic_data.get("estimated_monthly_visits", 0)
        
        if monthly_visits == 0:
            return {
                "status": "insufficient_data",
                "scenarios": {}
            }
        
        annual_visits = monthly_visits * 12
        
        scenarios = {}
        for scenario_name, conversion_rate in [
            ("conservative", benchmarks["low"]),
            ("moderate", benchmarks["mid"]),
            ("optimistic", benchmarks["high"])
        ]:
            conversions = annual_visits * (conversion_rate / 100)
            revenue = conversions * aov
            revenue_millions = revenue / 1_000_000
            
            scenarios[scenario_name] = {
                "conversion_rate": conversion_rate,
                "annual_visits": annual_visits,
                "conversions": conversions,
                "aov": aov,
                "revenue": revenue,
                "revenue_millions": round(revenue_millions, 2)
            }
        
        # Calculate average
        avg_revenue = np.mean([s["revenue_millions"] for s in scenarios.values()])
        
        return {
            "status": "calculated",
            "scenarios": scenarios,
            "average_estimate": round(avg_revenue, 2),
            "monthly_visits": monthly_visits
        }
    
    def _analyze_discrepancy(self, claimed: float, estimates: Dict) -> Dict:
        """Analyze discrepancy between claimed and estimated revenue."""
        if estimates.get("status") != "calculated":
            return {
                "status": "insufficient_data",
                "gap": None
            }
        
        avg_estimate = estimates.get("average_estimate", 0)
        
        if avg_estimate == 0:
            return {
                "status": "insufficient_data",
                "gap": None
            }
        
        gap = claimed - avg_estimate
        gap_percentage = (gap / claimed) * 100 if claimed > 0 else 0
        
        classification = "reasonable"
        if abs(gap_percentage) > 50:
            classification = "critical"
        elif abs(gap_percentage) > 20:
            classification = "warning"
        
        return {
            "status": "analyzed",
            "claimed_revenue_millions": claimed,
            "estimated_revenue_millions": avg_estimate,
            "gap_millions": round(gap, 2),
            "gap_percentage": round(gap_percentage, 2),
            "classification": classification
        }
    
    def _detect_alternative_sources(self, company_name: str) -> Dict:
        """Detect alternative revenue sources."""
        website_url = self._get_website_url(company_name)
        sources = {
            "physical_stores": False,
            "wholesale_b2b": False,
            "amazon_marketplace": False,
            "other_marketplaces": False
        }
        
        if website_url:
            try:
                response = requests.get(website_url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    text = soup.get_text().lower()
                    
                    # Check for physical stores
                    if any(term in text for term in ["store locator", "find a store", "visit us"]):
                        sources["physical_stores"] = True
                    
                    # Check for wholesale/B2B
                    if any(term in text for term in ["wholesale", "b2b", "bulk orders", "business"]):
                        sources["wholesale_b2b"] = True
                    
                    # Check for Amazon
                    if "amazon" in text or "amzn" in text:
                        sources["amazon_marketplace"] = True
            except:
                pass
        
        return sources
    
    def _sensitivity_analysis(self, traffic_data: Dict, aov: float, 
                             benchmarks: Dict) -> Dict:
        """Perform sensitivity analysis."""
        monthly_visits = traffic_data.get("estimated_monthly_visits", 0)
        if monthly_visits == 0:
            return {"status": "insufficient_data"}
        
        annual_visits = monthly_visits * 12
        
        # Vary conversion rate
        conversion_scenarios = []
        for rate in [1.0, 2.0, 3.0, 4.0, 5.0]:
            conversions = annual_visits * (rate / 100)
            revenue = conversions * aov / 1_000_000
            conversion_scenarios.append({
                "conversion_rate": rate,
                "revenue_millions": round(revenue, 2)
            })
        
        # Vary AOV
        aov_scenarios = []
        base_aov = aov
        for multiplier in [0.7, 0.85, 1.0, 1.15, 1.3]:
            test_aov = base_aov * multiplier
            conversions = annual_visits * (benchmarks["mid"] / 100)
            revenue = conversions * test_aov / 1_000_000
            aov_scenarios.append({
                "aov": round(test_aov, 2),
                "revenue_millions": round(revenue, 2)
            })
        
        return {
            "status": "calculated",
            "conversion_rate_sensitivity": conversion_scenarios,
            "aov_sensitivity": aov_scenarios
        }
    
    def _generate_validation_flags(self, traffic_data: Dict, claimed: float,
                                  estimates: Dict, aov: float, benchmarks: Dict) -> List[str]:
        """Generate validation flags."""
        flags = []
        
        if estimates.get("status") != "calculated":
            flags.append("[WARNING] Insufficient traffic data for revenue estimation")
            return flags
        
        monthly_visits = traffic_data.get("estimated_monthly_visits", 0)
        avg_estimate = estimates.get("average_estimate", 0)
        
        if monthly_visits == 0:
            flags.append("[CRITICAL] No traffic data available")
            return flags
        
        # Check if traffic is too low
        if monthly_visits < 10000:
            flags.append("[CRITICAL] Traffic too low to support claimed revenue")
        
        # Calculate required conversion rate for claimed revenue
        annual_visits = monthly_visits * 12
        required_conversions = (claimed * 1_000_000) / aov
        required_conversion_rate = (required_conversions / annual_visits) * 100
        
        if required_conversion_rate > 8:
            flags.append(f"[CRITICAL] Would require {required_conversion_rate:.1f}% conversion rate (unrealistic for DTC)")
        
        # Check gap
        gap = claimed - avg_estimate
        gap_percentage = abs(gap / claimed * 100) if claimed > 0 else 0
        
        if gap_percentage > 50:
            flags.append(f"[CRITICAL] Gap suggests {gap_percentage:.0f}% of revenue from unlisted channels")
        elif gap_percentage < 20:
            flags.append("[OK] Revenue claim aligns with traffic data")
        
        return flags
    
    def export_csv(self, filename: str = None) -> str:
        """Export results to CSV."""
        if not self.results:
            raise ValueError("No results to export. Run verify() first.")
        
        if filename is None:
            filename = f"revenue_report_{self.company_name.replace(' ', '_')}.csv"
        
        data = []
        r = self.results
        
        data.append({
            "Metric": "Company Name",
            "Value": r["company_name"]
        })
        data.append({
            "Metric": "Claimed Revenue (Millions)",
            "Value": r["claimed_revenue"]
        })
        data.append({
            "Metric": "Industry",
            "Value": r["industry"]
        })
        data.append({
            "Metric": "AOV",
            "Value": r["aov"]
        })
        
        if r.get("revenue_estimates", {}).get("scenarios"):
            for scenario_name, scenario_data in r["revenue_estimates"]["scenarios"].items():
                data.append({
                    "Metric": f"{scenario_name.capitalize()} Estimate (Millions)",
                    "Value": scenario_data["revenue_millions"]
                })
        
        if r.get("discrepancy", {}).get("status") == "analyzed":
            disc = r["discrepancy"]
            data.append({
                "Metric": "Gap (Millions)",
                "Value": disc["gap_millions"]
            })
            data.append({
                "Metric": "Gap Percentage",
                "Value": disc["gap_percentage"]
            })
            data.append({
                "Metric": "Classification",
                "Value": disc["classification"]
            })
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        return filename
    
    def generate_report_text(self) -> str:
        """Generate text report."""
        if not self.results:
            return "No results available."
        
        r = self.results
        report = f"""
REVENUE VERIFICATION REPORT
===========================

Company: {r['company_name']}
Claimed Revenue: ${r['claimed_revenue']:.2f}M
Industry: {r['industry']}
AOV: ${r['aov']:.2f}
Date: {r['timestamp']}

TRAFFIC DATA:
-------------
Monthly Visits: {r['traffic_data'].get('estimated_monthly_visits', 'N/A')}
Website: {r['traffic_data'].get('website_url', 'N/A')}

REVENUE ESTIMATES:
------------------
"""
        
        if r.get("revenue_estimates", {}).get("scenarios"):
            for scenario_name, scenario_data in r["revenue_estimates"]["scenarios"].items():
                report += f"{scenario_name.capitalize()}: ${scenario_data['revenue_millions']:.2f}M "
                report += f"(Conv Rate: {scenario_data['conversion_rate']}%)\n"
        
        report += f"\nAverage Estimate: ${r['revenue_estimates'].get('average_estimate', 'N/A')}M\n"
        
        if r.get("discrepancy", {}).get("status") == "analyzed":
            disc = r["discrepancy"]
            report += f"""
DISCREPANCY ANALYSIS:
---------------------
Gap: ${disc['gap_millions']:.2f}M ({disc['gap_percentage']:.2f}%)
Classification: {disc['classification'].upper()}

VALIDATION FLAGS:
-----------------
"""
            for flag in r.get("validation_flags", []):
                report += f"{flag}\n"
        
        return report

