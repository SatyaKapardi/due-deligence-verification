"""
Automatic Claim Detection Module
Extracts company claims from their website and public sources.
"""

import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, Optional, List
from urllib.parse import urljoin, urlparse


class ClaimDetector:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def detect_all_claims(self, company_name: str) -> Dict:
        """
        Automatically detect all claims from company's website.
        
        Returns:
            Dictionary with detected claims:
            - satisfaction_claim: str or None
            - market_position_claim: str or None
            - revenue_claim: str or None
            - website_url: str or None
        """
        print(f"Searching for {company_name} website and claims...")
        
        # Get company website
        website_url = self._get_website_url(company_name)
        
        if not website_url:
            print("Could not find company website.")
            return {
                "satisfaction_claim": None,
                "market_position_claim": None,
                "revenue_claim": None,
                "website_url": None
            }
        
        print(f"Found website: {website_url}")
        print("Extracting claims from website...")
        
        # Get website content
        website_content = self._fetch_website_content(website_url)
        
        # Detect claims
        satisfaction_claim = self._detect_satisfaction_claim(website_content, website_url)
        market_position_claim = self._detect_market_position_claim(website_content)
        revenue_claim = self._detect_revenue_claim(website_content)
        
        return {
            "satisfaction_claim": satisfaction_claim,
            "market_position_claim": market_position_claim,
            "revenue_claim": revenue_claim,
            "website_url": website_url
        }
    
    def _get_website_url(self, company_name: str) -> Optional[str]:
        """Get company's main website URL."""
        try:
            # First, try direct domain construction for common patterns
            company_lower = company_name.lower().replace(' ', '')
            direct_domains = [
                f"https://www.{company_lower}.com",
                f"https://{company_lower}.com",
                f"https://www.{company_lower}.co.uk",  # UK companies
            ]
            
            for domain in direct_domains:
                try:
                    response = requests.head(domain, headers=self.headers, timeout=5, allow_redirects=True)
                    if response.status_code == 200:
                        return domain
                except:
                    pass
            
            # Try multiple search queries
            search_queries = [
                f"{company_name} official website",
                f"{company_name}.com",
                f'"{company_name}" website',
            ]
            
            for search_query in search_queries:
                url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Look for website links in search results - improved parsing
                    # Check all links
                    links = soup.find_all('a', href=True)
                    found_urls = []
                    
                    for link in links:
                        href = link.get('href', '')
                        actual_url = None
                        
                        # Extract URL from Google search result format
                        if href.startswith('/url?q='):
                            actual_url = href.split('/url?q=')[1].split('&')[0]
                        elif href.startswith('http') and 'google.com' not in href:
                            actual_url = href
                        
                        if actual_url and self._is_valid_company_url(actual_url, company_name):
                            found_urls.append(actual_url)
                    
                    if found_urls:
                        # Return the first valid URL
                        return found_urls[0]
                    
                    # Also check page text for domain mentions
                    text = soup.get_text()
                    # Look for .com domains in text
                    domain_pattern = rf'\b({company_lower}\.com)\b'
                    match = re.search(domain_pattern, text, re.I)
                    if match:
                        potential_url = f"https://www.{match.group(1)}"
                        if self._is_valid_company_url(potential_url, company_name):
                            return potential_url
        except Exception as e:
            print(f"Error finding website: {e}")
        
        return None
    
    def _is_valid_company_url(self, url: str, company_name: str) -> bool:
        """Check if URL looks like a company website."""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower().replace('www.', '')
            company_words = [w.lower() for w in company_name.split() if len(w) > 2]
            company_lower = company_name.lower().replace(' ', '')
            
            # Check if domain contains company name words or exact match
            if company_lower in domain or domain in company_lower:
                return True
            
            for word in company_words:
                if len(word) > 3 and word in domain:
                    return True
            
            # Exclude common non-company sites
            excluded = ['facebook', 'twitter', 'linkedin', 'instagram', 'youtube', 
                       'wikipedia', 'crunchbase', 'bloomberg', 'reuters', 'pinterest',
                       'tiktok', 'reddit', 'amazon', 'ebay']
            if any(ex in domain for ex in excluded):
                return False
            
            # Prefer .com, .co.uk, .io domains
            preferred_tlds = ['.com', '.co.uk', '.io', '.net', '.org']
            if any(domain.endswith(tld) for tld in preferred_tlds):
                return True
            
            return False
        except:
            return False
    
    def _fetch_website_content(self, url: str) -> Dict:
        """Fetch and parse website content."""
        content = {
            "text": "",
            "html": None,
            "urls": []
        }
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Get main text content
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                content["text"] = soup.get_text(separator=' ', strip=True)
                content["html"] = soup
                
                # Get links to other pages (for deeper search)
                links = soup.find_all('a', href=True)
                base_url = url
                for link in links[:20]:  # Limit to first 20 links
                    href = link.get('href', '')
                    full_url = urljoin(base_url, href)
                    if self._is_same_domain(full_url, base_url):
                        content["urls"].append(full_url)
        except Exception as e:
            print(f"Error fetching website content: {e}")
        
        return content
    
    def _is_same_domain(self, url1: str, url2: str) -> bool:
        """Check if two URLs are from the same domain."""
        try:
            domain1 = urlparse(url1).netloc
            domain2 = urlparse(url2).netloc
            return domain1 == domain2
        except:
            return False
    
    def _detect_satisfaction_claim(self, content: Dict, base_url: str) -> Optional[str]:
        """Detect satisfaction/rating claims from website."""
        text = content["text"].lower()
        
        # Patterns for satisfaction claims
        patterns = [
            r'(\d+\.?\d*)\s*/\s*5\s*(?:star|rating|review)',
            r'(\d+\.?\d*)\s*out\s*of\s*5',
            r'rated\s*(\d+\.?\d*)\s*/?\s*5',
            r'(\d+\.?\d*)\s*★',
            r'satisfaction\s*(?:rate|score|rating)[:\s]*(\d+\.?\d*)',
            r'customer\s*satisfaction[:\s]*(\d+\.?\d*)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.I)
            if matches:
                score = matches[0]
                try:
                    score_float = float(score)
                    if 0 <= score_float <= 5:
                        return f"{score}/5"
                except:
                    pass
        
        # Also check for review sections
        if content.get("html"):
            review_sections = content["html"].find_all(
                string=re.compile(r'\d+\.?\d*\s*/\s*5', re.I)
            )
            if review_sections:
                match = re.search(r'(\d+\.?\d*)\s*/\s*5', review_sections[0], re.I)
                if match:
                    return f"{match.group(1)}/5"
        
        return None
    
    def _detect_market_position_claim(self, content: Dict) -> Optional[str]:
        """Detect market position claims."""
        text = content["text"]
        text_lower = text.lower()
        
        # Common market position claims - prioritize specific ones
        position_keywords = [
            "fastest-growing",
            "fastest growing",
            "market leader",
            "leading",
            "#1",
            "number one",
            "number 1",
            "best-selling",
            "most popular",
            "industry leader",
            "market leader in",
        ]
        
        detected_claims = []
        
        # Look for sentences containing position keywords
        # Split by sentences, but also check paragraphs
        sentences = re.split(r'[.!?]\s+', text)
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            sentence_clean = sentence.strip()
            
            # Skip very short sentences (likely navigation/menu items)
            if len(sentence_clean) < 20:
                continue
            
            # Skip sentences that look like navigation (contain common nav words)
            nav_words = ['menu', 'cart', 'account', 'search', 'skip', 'expand', 'women', 'men', 'accessories']
            if any(nav in sentence_lower for nav in nav_words) and len(sentence_clean) < 50:
                continue
            
            for keyword in position_keywords:
                if keyword in sentence_lower:
                    # Extract the claim (limit to reasonable length)
                    claim = sentence_clean[:150]
                    # Make sure it's a meaningful claim, not just a keyword match
                    if len(claim) > 30 and claim not in detected_claims:
                        detected_claims.append(claim)
        
        # Return the first significant claim found
        if detected_claims:
            # Prefer shorter, more specific claims
            for claim in detected_claims:
                claim_lower = claim.lower()
                if any(kw in claim_lower for kw in ["fastest-growing", "market leader", "#1", "number one", "leading"]):
                    # Make sure it's not just navigation text
                    if not any(nav in claim_lower for nav in ['menu', 'cart', 'skip']):
                        return claim[:100]  # Limit length
            
            # Return first claim if no specific match
            return detected_claims[0][:100] if detected_claims else None
        
        return None
    
    def _detect_revenue_claim(self, content: Dict) -> Optional[str]:
        """Detect revenue claims."""
        text = content["text"]
        
        # Patterns for revenue claims - be more specific to avoid false positives
        patterns = [
            r'revenue\s*(?:of|is|was|reached|exceeded|generated)[:\s]*\$(\d+(?:\.\d+)?)\s*([MKmkBb])',
            r'\$(\d+(?:\.\d+)?)\s*([MKmkBb])\s*(?:in\s*)?(?:annual\s*)?revenue',
            r'annual\s*revenue[:\s]*\$(\d+(?:\.\d+)?)\s*([MKmkBb])',
            r'(\d+(?:\.\d+)?)\s*([MKmkBb])\s*(?:in\s*)?(?:annual\s*)?(?:revenue|sales)',
            r'\$(\d+(?:\.\d+)?)\s*([MKmkBb])\s*(?:in\s*)?(\d{4})\s*(?:revenue|sales)',  # With year
        ]
        
        found_revenues = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.I)
            if matches:
                for match in matches:
                    amount = match[0] if isinstance(match, tuple) else match
                    multiplier = match[1].upper() if isinstance(match, tuple) and len(match) > 1 else 'M'
                    
                    # Validate reasonable revenue amounts (avoid small numbers that might be prices)
                    try:
                        amount_float = float(amount)
                        # Only accept if it's likely revenue (>= 1M or >= 100K for smaller companies)
                        if amount_float >= 1.0 or (multiplier.upper() == 'M' and amount_float >= 0.1):
                            revenue_str = f"${amount}{multiplier}"
                            if revenue_str not in found_revenues:
                                found_revenues.append(revenue_str)
                    except:
                        pass
        
        # Return the largest revenue found (most likely to be accurate)
        if found_revenues:
            # Sort by value (simplified - just return first for now)
            return found_revenues[0]
        
        # Also check for "about" or "company" pages which often have revenue info
        if content.get("html"):
            # Look for specific sections
            about_sections = content["html"].find_all(
                ['h1', 'h2', 'h3', 'p'],
                string=re.compile(r'about|company|revenue|financial|sales', re.I)
            )
            for section in about_sections:
                section_text = section.get_text()
                # Look in the section and nearby text
                match = re.search(r'revenue[:\s]*\$(\d+(?:\.\d+)?)\s*([MKmkBb])', section_text, re.I)
                if match:
                    amount = float(match.group(1))
                    multiplier = match.group(2).upper()
                    if amount >= 1.0 or (multiplier == 'M' and amount >= 0.1):
                        return f"${match.group(1)}{multiplier}"
        
        return None
    
    def search_press_releases(self, company_name: str) -> Dict:
        """Search for press releases that might contain claims."""
        # This could be enhanced with press release APIs
        # For now, search Google for press releases
        try:
            search_query = f"{company_name} press release revenue OR satisfaction OR fastest-growing"
            url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                # Extract relevant information from search results
                # This is a simplified version
                pass
        except:
            pass
        
        return {}

