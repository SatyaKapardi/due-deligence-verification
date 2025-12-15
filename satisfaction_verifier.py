"""
Customer Satisfaction Verification Tool
Aggregates reviews from multiple sources and verifies claimed satisfaction scores.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import time
import json


class SatisfactionVerifier:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.results = {}
        
    def verify(self, company_name: str, claimed_score: str) -> Dict:
        """
        Main verification function.
        
        Args:
            company_name: Name of the company
            claimed_score: Claimed satisfaction score (e.g., "4.8/5") or None
            
        Returns:
            Dictionary with verification results
        """
        self.company_name = company_name
        
        # Handle None or empty claims
        if claimed_score is None or not str(claimed_score).strip():
            self.claimed_score = None
        else:
            self.claimed_score = self._parse_score(str(claimed_score))
        
        # Collect reviews from all sources
        trustpilot_data = self._get_trustpilot_rating(company_name)
        bbb_data = self._get_bbb_rating(company_name)
        google_data = self._get_google_rating(company_name)
        
        # Calculate weighted average
        weighted_avg = self._calculate_weighted_average(
            trustpilot_data, bbb_data, google_data
        )
        
        # Detect discrepancies (only if we have a claimed score)
        if self.claimed_score is not None and self.claimed_score > 0:
            discrepancy = self._detect_discrepancy(self.claimed_score, weighted_avg)
        else:
            discrepancy = {
                "status": "no_claim_provided",
                "message": "No satisfaction claim provided to verify"
            }
        
        # Trend analysis
        trends = self._analyze_trends(trustpilot_data, bbb_data, google_data)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(
            trustpilot_data, bbb_data, google_data
        )
        
        self.results = {
            "company_name": company_name,
            "claimed_score": self.claimed_score,
            "platforms": {
                "trustpilot": trustpilot_data,
                "bbb": bbb_data,
                "google": google_data
            },
            "weighted_average": weighted_avg,
            "discrepancy": discrepancy,
            "trends": trends,
            "confidence_score": confidence,
            "timestamp": datetime.now().isoformat()
        }
        
        return self.results
    
    def _parse_score(self, score_str: str) -> float:
        """Parse score string to float (e.g., '4.8/5' -> 4.8)."""
        match = re.search(r'(\d+\.?\d*)', score_str)
        if match:
            return float(match.group(1))
        return 0.0
    
    def _get_trustpilot_rating(self, company_name: str) -> Dict:
        """Get Trustpilot rating and review count."""
        try:
            # First, search Trustpilot for the company
            search_url = f"https://www.trustpilot.com/search?query={company_name.replace(' ', '+')}"
            response = requests.get(search_url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Try multiple methods to find rating
                rating = None
                review_count = None
                
                # Method 1: Look for rating in JSON-LD structured data
                json_scripts = soup.find_all('script', type='application/ld+json')
                for script in json_scripts:
                    try:
                        import json
                        data = json.loads(script.string)
                        if isinstance(data, dict) and 'aggregateRating' in data:
                            agg_rating = data['aggregateRating']
                            if 'ratingValue' in agg_rating:
                                rating = float(agg_rating['ratingValue'])
                            if 'reviewCount' in agg_rating:
                                review_count = int(agg_rating['reviewCount'])
                    except:
                        pass
                
                # Method 2: Look for rating in text patterns
                if not rating:
                    text = soup.get_text()
                    # Look for patterns like "4.5 out of 5" or "4.5/5"
                    rating_patterns = [
                        r'(\d+\.?\d*)\s*(?:out\s*of|/)\s*5',
                        r'rating[:\s]*(\d+\.?\d*)',
                        r'(\d+\.?\d*)\s*★',
                    ]
                    for pattern in rating_patterns:
                        matches = re.findall(pattern, text, re.I)
                        if matches:
                            try:
                                rating = float(matches[0])
                                if 0 <= rating <= 5:
                                    break
                            except:
                                pass
                
                # Method 3: Look for review count
                if not review_count:
                    count_patterns = [
                        r'(\d+(?:,\d+)*)\s*(?:reviews?|ratings?)',
                        r'based\s+on\s+(\d+(?:,\d+)*)',
                    ]
                    for pattern in count_patterns:
                        matches = re.findall(pattern, text, re.I)
                        if matches:
                            try:
                                review_count = int(matches[0].replace(',', ''))
                                break
                            except:
                                pass
                
                # Method 4: Try direct URL if we can construct it
                if not rating:
                    normalized = company_name.replace(' ', '-').lower()
                    direct_url = f"https://www.trustpilot.com/review/{normalized}"
                    direct_response = requests.get(direct_url, headers=self.headers, timeout=10)
                    if direct_response.status_code == 200:
                        direct_soup = BeautifulSoup(direct_response.content, 'html.parser')
                        # Look for rating in page title or meta
                        title = direct_soup.find('title')
                        if title:
                            title_text = title.get_text()
                            match = re.search(r'(\d+\.?\d*)\s*(?:out\s*of|/)\s*5', title_text, re.I)
                            if match:
                                rating = float(match.group(1))
                
                return {
                    "rating": rating,
                    "review_count": review_count,
                    "status": "found" if rating else "not_found",
                    "url": search_url
                }
        except Exception as e:
            return {
                "rating": None,
                "review_count": None,
                "status": "error",
                "error": str(e)
            }
        
        return {
            "rating": None,
            "review_count": None,
            "status": "not_found"
        }
    
    def _get_bbb_rating(self, company_name: str) -> Dict:
        """Get BBB rating and review count."""
        try:
            # BBB search URL
            search_url = "https://www.bbb.org/search"
            params = {"find_text": company_name}
            
            response = requests.get(search_url, params=params, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # BBB ratings are typically A+ through F
                # We'll need to convert letter grades to numeric
                rating = None
                rating_elem = soup.find(string=re.compile(r'[A-F][+-]?', re.I))
                if rating_elem:
                    # Convert BBB grade to numeric (A+ = 5.0, A = 4.5, etc.)
                    grade_map = {'A+': 5.0, 'A': 4.5, 'B+': 4.0, 'B': 3.5, 
                                'C+': 3.0, 'C': 2.5, 'D': 2.0, 'F': 1.0}
                    grade_match = re.search(r'([A-F][+-]?)', rating_elem, re.I)
                    if grade_match:
                        grade = grade_match.group(1).upper()
                        rating = grade_map.get(grade, None)
                
                # Review count
                review_count = None
                count_elem = soup.find(string=re.compile(r'\d+.*complaint', re.I))
                if count_elem:
                    count_match = re.search(r'(\d+)', count_elem)
                    if count_match:
                        review_count = int(count_match.group(1))
                
                return {
                    "rating": rating,
                    "review_count": review_count,
                    "status": "found" if rating else "not_found"
                }
        except Exception as e:
            return {
                "rating": None,
                "review_count": None,
                "status": "error",
                "error": str(e)
            }
        
        return {
            "rating": None,
            "review_count": None,
            "status": "not_found"
        }
    
    def _get_google_rating(self, company_name: str) -> Dict:
        """Get Google Reviews rating and count."""
        try:
            # Google Maps search - use site:google.com/maps for better results
            search_query = f"{company_name} site:google.com/maps reviews"
            url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                rating = None
                review_count = None
                
                # Look for rating in various formats
                text = soup.get_text()
                
                # Pattern 1: "4.5 stars" or "4.5★"
                rating_patterns = [
                    r'(\d+\.?\d*)\s*(?:stars?|★)',
                    r'rating[:\s]*(\d+\.?\d*)',
                    r'(\d+\.?\d*)\s*out\s*of\s*5',
                ]
                
                for pattern in rating_patterns:
                    matches = re.findall(pattern, text, re.I)
                    if matches:
                        try:
                            rating_val = float(matches[0])
                            if 0 <= rating_val <= 5:
                                rating = rating_val
                                break
                        except:
                            pass
                
                # Look for review count
                count_patterns = [
                    r'(\d+(?:,\d+)*)\s*(?:reviews?|ratings?)',
                    r'\((\d+(?:,\d+)*)\s*reviews?\)',
                ]
                
                for pattern in count_patterns:
                    matches = re.findall(pattern, text, re.I)
                    if matches:
                        try:
                            review_count = int(matches[0].replace(',', ''))
                            break
                        except:
                            pass
                
                # Alternative: Try Google Maps direct search
                if not rating:
                    maps_query = f"{company_name} google maps"
                    maps_url = f"https://www.google.com/search?q={maps_query.replace(' ', '+')}"
                    maps_response = requests.get(maps_url, headers=self.headers, timeout=10)
                    if maps_response.status_code == 200:
                        maps_soup = BeautifulSoup(maps_response.content, 'html.parser')
                        maps_text = maps_soup.get_text()
                        
                        # Look for rating in maps results
                        for pattern in rating_patterns:
                            matches = re.findall(pattern, maps_text, re.I)
                            if matches:
                                try:
                                    rating_val = float(matches[0])
                                    if 0 <= rating_val <= 5:
                                        rating = rating_val
                                        break
                                except:
                                    pass
                
                return {
                    "rating": rating,
                    "review_count": review_count,
                    "status": "found" if rating else "not_found"
                }
        except Exception as e:
            return {
                "rating": None,
                "review_count": None,
                "status": "error",
                "error": str(e)
            }
        
        return {
            "rating": None,
            "review_count": None,
            "status": "not_found"
        }
    
    def _calculate_weighted_average(self, trustpilot: Dict, bbb: Dict, google: Dict) -> Dict:
        """Calculate weighted average rating."""
        ratings = []
        weights = []
        
        for platform_data in [trustpilot, bbb, google]:
            if platform_data.get("rating") is not None and platform_data.get("review_count"):
                ratings.append(platform_data["rating"])
                weights.append(platform_data["review_count"])
        
        if not ratings:
            return {
                "weighted_average": None,
                "total_reviews": 0,
                "platforms_used": []
            }
        
        weighted_sum = sum(r * w for r, w in zip(ratings, weights))
        total_weight = sum(weights)
        weighted_avg = weighted_sum / total_weight if total_weight > 0 else 0
        
        return {
            "weighted_average": round(weighted_avg, 2),
            "total_reviews": total_weight,
            "platforms_used": len(ratings),
            "individual_ratings": {
                "trustpilot": trustpilot.get("rating"),
                "bbb": bbb.get("rating"),
                "google": google.get("rating")
            }
        }
    
    def _detect_discrepancy(self, claimed: float, calculated: Dict) -> Dict:
        """Detect discrepancy between claimed and calculated rating."""
        if calculated.get("weighted_average") is None:
            return {
                "status": "insufficient_data",
                "percentage_difference": None,
                "severity": None
            }
        
        calculated_rating = calculated["weighted_average"]
        diff = abs(claimed - calculated_rating)
        percentage_diff = (diff / claimed) * 100 if claimed > 0 else 0
        
        severity = "none"
        if percentage_diff > 10:
            severity = "critical"
        elif percentage_diff > 5:
            severity = "warning"
        
        return {
            "claimed_rating": claimed,
            "calculated_rating": calculated_rating,
            "difference": round(diff, 2),
            "percentage_difference": round(percentage_diff, 2),
            "severity": severity,
            "status": "discrepancy_detected" if severity != "none" else "aligned"
        }
    
    def _analyze_trends(self, trustpilot: Dict, bbb: Dict, google: Dict) -> Dict:
        """Analyze rating trends over time."""
        # Note: Full trend analysis would require historical data
        # This is a simplified version
        return {
            "status": "limited_data",
            "note": "Full trend analysis requires historical data collection over time",
            "current_period": datetime.now().strftime("%Y-%m"),
            "recommendation": "Monitor ratings monthly for trend analysis"
        }
    
    def _calculate_confidence(self, trustpilot: Dict, bbb: Dict, google: Dict) -> Dict:
        """Calculate confidence score based on data completeness."""
        platforms_found = sum([
            1 for d in [trustpilot, bbb, google] 
            if d.get("rating") is not None
        ])
        
        total_reviews = sum([
            d.get("review_count", 0) or 0 
            for d in [trustpilot, bbb, google]
        ])
        
        if platforms_found == 3 and total_reviews > 1000:
            confidence_level = "high"
            score = 0.9
        elif platforms_found >= 2 and total_reviews > 500:
            confidence_level = "medium"
            score = 0.7
        elif platforms_found >= 1 and total_reviews > 100:
            confidence_level = "low"
            score = 0.5
        else:
            confidence_level = "very_low"
            score = 0.3
        
        return {
            "confidence_score": score,
            "confidence_level": confidence_level,
            "platforms_found": platforms_found,
            "total_reviews": total_reviews,
            "factors": {
                "data_completeness": platforms_found / 3,
                "review_volume": min(total_reviews / 1000, 1.0)
            }
        }
    
    def export_csv(self, filename: str = None) -> str:
        """Export results to CSV."""
        if not self.results:
            raise ValueError("No results to export. Run verify() first.")
        
        if filename is None:
            filename = f"satisfaction_report_{self.company_name.replace(' ', '_')}.csv"
        
        data = {
            "Metric": [
                "Company Name",
                "Claimed Score",
                "Trustpilot Rating",
                "Trustpilot Reviews",
                "BBB Rating",
                "BBB Reviews",
                "Google Rating",
                "Google Reviews",
                "Weighted Average",
                "Total Reviews",
                "Discrepancy %",
                "Severity",
                "Confidence Score"
            ],
            "Value": [
                self.results["company_name"],
                self.results["claimed_score"],
                self.results["platforms"]["trustpilot"].get("rating", "N/A"),
                self.results["platforms"]["trustpilot"].get("review_count", "N/A"),
                self.results["platforms"]["bbb"].get("rating", "N/A"),
                self.results["platforms"]["bbb"].get("review_count", "N/A"),
                self.results["platforms"]["google"].get("rating", "N/A"),
                self.results["platforms"]["google"].get("review_count", "N/A"),
                self.results["weighted_average"].get("weighted_average", "N/A"),
                self.results["weighted_average"].get("total_reviews", "N/A"),
                self.results["discrepancy"].get("percentage_difference", "N/A"),
                self.results["discrepancy"].get("severity", "N/A"),
                self.results["confidence_score"].get("confidence_score", "N/A")
            ]
        }
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        return filename
    
    def generate_report_text(self) -> str:
        """Generate text report."""
        if not self.results:
            return "No results available."
        
        r = self.results
        report = f"""
CUSTOMER SATISFACTION VERIFICATION REPORT
==========================================

Company: {r['company_name']}
Date: {r['timestamp']}

CLAIMED SCORE: {r['claimed_score']}/5

PLATFORM RATINGS:
-----------------
Trustpilot: {r['platforms']['trustpilot'].get('rating', 'N/A')} ({r['platforms']['trustpilot'].get('review_count', 'N/A')} reviews)
BBB: {r['platforms']['bbb'].get('rating', 'N/A')} ({r['platforms']['bbb'].get('review_count', 'N/A')} reviews)
Google: {r['platforms']['google'].get('rating', 'N/A')} ({r['platforms']['google'].get('review_count', 'N/A')} reviews)

WEIGHTED AVERAGE: {r['weighted_average'].get('weighted_average', 'N/A')}/5
Total Reviews: {r['weighted_average'].get('total_reviews', 'N/A')}

DISCREPANCY ANALYSIS:
---------------------
Status: {r['discrepancy'].get('status', 'N/A')}
Difference: {r['discrepancy'].get('difference', 'N/A')}
Percentage Difference: {r['discrepancy'].get('percentage_difference', 'N/A')}%
Severity: {r['discrepancy'].get('severity', 'N/A').upper()}

CONFIDENCE SCORE: {r['confidence_score'].get('confidence_level', 'N/A').upper()} ({r['confidence_score'].get('confidence_score', 0):.1%})
"""
        return report

