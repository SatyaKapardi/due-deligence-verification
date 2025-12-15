"""
Market Position Verification Tool
Verifies market position claims using Google Trends and competitor analysis.
"""

import requests
from bs4 import BeautifulSoup
from pytrends.request import TrendReq
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time
import re


class MarketPositionVerifier:
    def __init__(self):
        self.pytrends = TrendReq(hl='en-US', tz=360)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.results = {}
        
    def verify(self, company_name: str, competitors: List[str], 
               claimed_position: str, time_period: str = "2022-2024") -> Dict:
        """
        Main verification function.
        
        Args:
            company_name: Name of the target company
            competitors: List of competitor names
            claimed_position: Claimed position (e.g., "fastest-growing", "market leader")
            time_period: Time period for analysis (e.g., "2022-2024")
            
        Returns:
            Dictionary with verification results
        """
        self.company_name = company_name
        self.claimed_position = claimed_position
        self.time_period = time_period
        
        # Auto-detect competitors if not provided
        if not competitors or len(competitors) == 0:
            competitors = self._identify_competitors(company_name)
        
        self.competitors = competitors
        all_brands = [company_name] + competitors
        
        # Get Google Trends data
        trends_data = self._get_google_trends(all_brands, time_period)
        
        # Calculate growth rates
        growth_rates = self._calculate_growth_rates(trends_data, time_period)
        
        # Get traffic data (if available)
        traffic_data = self._get_traffic_data(all_brands)
        
        # Validate claim
        validation = self._validate_claim(claimed_position, growth_rates, traffic_data)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(trends_data, traffic_data)
        
        self.results = {
            "company_name": company_name,
            "competitors": competitors,
            "claimed_position": claimed_position,
            "time_period": time_period,
            "trends_data": trends_data,
            "growth_rates": growth_rates,
            "traffic_data": traffic_data,
            "validation": validation,
            "confidence_score": confidence,
            "timestamp": datetime.now().isoformat()
        }
        
        return self.results
    
    def _identify_competitors(self, company_name: str) -> List[str]:
        """Auto-detect competitors by searching for alternatives."""
        try:
            search_query = f"{company_name} alternatives competitors"
            url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract competitor mentions (simplified)
                # In a real implementation, this would use NLP to identify brand names
                competitors = []
                
                # Look for common patterns
                text = soup.get_text()
                # This is a simplified extraction - real implementation would be more sophisticated
                
                return competitors[:5]  # Return top 5
        except Exception as e:
            print(f"Error identifying competitors: {e}")
        
        return []
    
    def _get_google_trends(self, brands: List[str], time_period: str) -> Dict:
        """Get Google Trends data for all brands."""
        try:
            # Parse time period
            start_year, end_year = self._parse_time_period(time_period)
            
            # Build timeframe string for pytrends
            timeframe = f"{start_year}-01-01 {end_year}-12-31"
            
            # Get trends data
            self.pytrends.build_payload(brands, cat=0, timeframe=timeframe, geo='US')
            trends_df = self.pytrends.interest_over_time()
            
            if trends_df.empty:
                return {
                    "status": "no_data",
                    "data": None
                }
            
            # Calculate summary statistics
            summary = {}
            for brand in brands:
                if brand in trends_df.columns:
                    brand_data = trends_df[brand]
                    summary[brand] = {
                        "start_index": float(brand_data.iloc[0]) if len(brand_data) > 0 else 0,
                        "end_index": float(brand_data.iloc[-1]) if len(brand_data) > 0 else 0,
                        "average_index": float(brand_data.mean()),
                        "max_index": float(brand_data.max()),
                        "min_index": float(brand_data.min()),
                        "data_points": len(brand_data)
                    }
            
            return {
                "status": "success",
                "data": trends_df.to_dict(),
                "summary": summary,
                "timeframe": timeframe
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "data": None
            }
    
    def _parse_time_period(self, time_period: str) -> tuple:
        """Parse time period string to start and end years."""
        match = re.search(r'(\d{4})-(\d{4})', time_period)
        if match:
            return int(match.group(1)), int(match.group(2))
        
        # Default to last 2 years
        current_year = datetime.now().year
        return current_year - 2, current_year
    
    def _calculate_growth_rates(self, trends_data: Dict, time_period: str) -> Dict:
        """Calculate growth rates for each brand."""
        if trends_data.get("status") != "success" or not trends_data.get("summary"):
            return {
                "status": "insufficient_data",
                "growth_rates": {}
            }
        
        start_year, end_year = self._parse_time_period(time_period)
        summary = trends_data["summary"]
        
        growth_rates = {}
        for brand, data in summary.items():
            start_idx = data["start_index"]
            end_idx = data["end_index"]
            
            if start_idx > 0:
                growth_pct = ((end_idx - start_idx) / start_idx) * 100
            else:
                growth_pct = 0 if end_idx == 0 else 100
            
            growth_rates[brand] = {
                "growth_percentage": round(growth_pct, 2),
                "start_index": start_idx,
                "end_index": end_idx,
                "absolute_change": round(end_idx - start_idx, 2)
            }
        
        # Rank by growth
        ranked = sorted(
            growth_rates.items(),
            key=lambda x: x[1]["growth_percentage"],
            reverse=True
        )
        
        return {
            "status": "success",
            "growth_rates": growth_rates,
            "rankings": [{"brand": b, "growth": g["growth_percentage"]} 
                        for b, g in ranked]
        }
    
    def _get_traffic_data(self, brands: List[str]) -> Dict:
        """Get traffic data for brands (placeholder - would use traffic estimation APIs)."""
        # Note: Real implementation would use services like SimilarWeb API, SEMrush, etc.
        return {
            "status": "not_available",
            "note": "Traffic data requires API access to traffic estimation services",
            "data": {}
        }
    
    def _validate_claim(self, claimed_position: str, growth_rates: Dict, 
                       traffic_data: Dict) -> Dict:
        """Validate the claimed position."""
        if growth_rates.get("status") != "success":
            return {
                "status": "insufficient_data",
                "is_valid": None,
                "reason": "Insufficient data for validation"
            }
        
        rankings = growth_rates.get("rankings", [])
        if not rankings:
            return {
                "status": "insufficient_data",
                "is_valid": None
            }
        
        target_company = self.company_name
        
        # Find target company's position
        target_rank = None
        for i, entry in enumerate(rankings):
            if entry["brand"].lower() == target_company.lower():
                target_rank = i + 1
                target_growth = entry["growth"]
                break
        
        if target_rank is None:
            return {
                "status": "error",
                "is_valid": None,
                "reason": "Target company not found in rankings"
            }
        
        # Validate based on claim type
        claim_lower = claimed_position.lower()
        
        if "fastest-growing" in claim_lower or "fastest growing" in claim_lower:
            is_valid = target_rank == 1
            fastest_brand = rankings[0]["brand"] if rankings else None
            
            return {
                "status": "validated",
                "is_valid": is_valid,
                "claim_type": "fastest-growing",
                "target_rank": target_rank,
                "target_growth": target_growth,
                "fastest_growing_brand": fastest_brand,
                "fastest_growth_rate": rankings[0]["growth"] if rankings else None,
                "message": f"Target is {'ranked #1' if is_valid else f'ranked #{target_rank}'} in growth rate"
            }
        
        elif "market leader" in claim_lower or "leader" in claim_lower:
            # For market leader, check multiple metrics
            # Simplified: check if target has highest average index
            # Real implementation would check traffic, revenue, etc.
            return {
                "status": "partial_validation",
                "is_valid": target_rank <= 2,  # Top 2 considered leaders
                "claim_type": "market_leader",
                "target_rank": target_rank,
                "message": f"Target is ranked #{target_rank} in search interest growth"
            }
        
        elif "#1" in claimed_position or "number one" in claim_lower:
            is_valid = target_rank == 1
            return {
                "status": "validated",
                "is_valid": is_valid,
                "claim_type": "#1_position",
                "target_rank": target_rank,
                "message": f"Target is {'#1' if is_valid else f'#{target_rank}'}"
            }
        
        return {
            "status": "unknown_claim_type",
            "is_valid": None,
            "claim_type": claimed_position
        }
    
    def _calculate_confidence(self, trends_data: Dict, traffic_data: Dict) -> Dict:
        """Calculate confidence score."""
        factors = []
        
        # Trends data availability
        if trends_data.get("status") == "success":
            factors.append(0.6)
        else:
            factors.append(0.2)
        
        # Traffic data availability
        if traffic_data.get("status") == "available":
            factors.append(0.4)
        else:
            factors.append(0.1)
        
        confidence_score = sum(factors)
        
        if confidence_score >= 0.8:
            level = "high"
        elif confidence_score >= 0.5:
            level = "medium"
        else:
            level = "low"
        
        return {
            "confidence_score": round(confidence_score, 2),
            "confidence_level": level,
            "factors": {
                "trends_data": trends_data.get("status") == "success",
                "traffic_data": traffic_data.get("status") == "available"
            }
        }
    
    def export_csv(self, filename: str = None) -> str:
        """Export results to CSV."""
        if not self.results:
            raise ValueError("No results to export. Run verify() first.")
        
        if filename is None:
            filename = f"market_position_report_{self.company_name.replace(' ', '_')}.csv"
        
        # Create DataFrame with growth rates
        growth_data = []
        if self.results.get("growth_rates", {}).get("rankings"):
            for entry in self.results["growth_rates"]["rankings"]:
                growth_data.append({
                    "Brand": entry["brand"],
                    "Growth %": entry["growth"],
                    "Rank": self.results["growth_rates"]["rankings"].index(entry) + 1
                })
        
        df = pd.DataFrame(growth_data)
        df.to_csv(filename, index=False)
        return filename
    
    def generate_report_text(self) -> str:
        """Generate text report."""
        if not self.results:
            return "No results available."
        
        r = self.results
        report = f"""
MARKET POSITION VERIFICATION REPORT
===================================

Company: {r['company_name']}
Claimed Position: {r['claimed_position']}
Time Period: {r['time_period']}
Date: {r['timestamp']}

COMPETITORS ANALYZED:
---------------------
{', '.join(r['competitors'])}

GROWTH RATE ANALYSIS:
----------------------
"""
        
        if r.get("growth_rates", {}).get("rankings"):
            for i, entry in enumerate(r["growth_rates"]["rankings"], 1):
                report += f"{i}. {entry['brand']}: {entry['growth']}% growth\n"
        
        report += f"""
VALIDATION RESULTS:
-------------------
Status: {r['validation'].get('status', 'N/A')}
Claim Valid: {r['validation'].get('is_valid', 'N/A')}
Target Rank: {r['validation'].get('target_rank', 'N/A')}
Message: {r['validation'].get('message', 'N/A')}

CONFIDENCE SCORE: {r['confidence_score'].get('confidence_level', 'N/A').upper()} ({r['confidence_score'].get('confidence_score', 0):.1%})
"""
        return report

