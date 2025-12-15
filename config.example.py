"""
Configuration file template.
Copy this to config.py and add your API keys for enhanced functionality.
"""

# API Keys (optional - for enhanced data accuracy)
# Get these from respective service providers

# SimilarWeb API (for traffic data)
SIMILARWEB_API_KEY = "your_similarweb_api_key_here"

# SEMrush API (alternative for traffic data)
SEMRUSH_API_KEY = "your_semrush_api_key_here"

# Ahrefs API (alternative for traffic data)
AHREFS_API_KEY = "your_ahrefs_api_key_here"

# Google Custom Search API (for enhanced search)
GOOGLE_SEARCH_API_KEY = "your_google_search_api_key_here"
GOOGLE_SEARCH_ENGINE_ID = "your_search_engine_id_here"

# Proxy settings (if needed for web scraping)
PROXY_ENABLED = False
PROXY_URL = "http://proxy.example.com:8080"

# Rate limiting settings
REQUEST_DELAY = 1  # seconds between requests
MAX_RETRIES = 3

# Output settings
DEFAULT_OUTPUT_DIR = "./reports"
DEFAULT_OUTPUT_FORMAT = "all"  # text, json, csv, pdf, all

