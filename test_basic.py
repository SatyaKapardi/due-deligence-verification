"""
Basic functionality test script.
Tests the core logic without requiring actual API calls or web scraping.
"""

import sys
from satisfaction_verifier import SatisfactionVerifier
from market_position_verifier import MarketPositionVerifier
from revenue_verifier import RevenueVerifier
from master_report import MasterReportGenerator


def test_satisfaction_verifier():
    """Test satisfaction verifier with mock data."""
    print("Testing Satisfaction Verifier...")
    verifier = SatisfactionVerifier()
    
    # Test score parsing
    assert verifier._parse_score("4.8/5") == 4.8
    assert verifier._parse_score("4.5") == 4.5
    print("  [PASS] Score parsing works")
    
    # Test weighted average calculation
    trustpilot = {"rating": 4.5, "review_count": 1000}
    bbb = {"rating": 4.0, "review_count": 500}
    google = {"rating": 4.8, "review_count": 2000}
    
    weighted = verifier._calculate_weighted_average(trustpilot, bbb, google)
    assert weighted["weighted_average"] is not None
    assert weighted["total_reviews"] == 3500
    print("  [PASS] Weighted average calculation works")
    
    # Test discrepancy detection
    discrepancy = verifier._detect_discrepancy(4.8, weighted)
    assert discrepancy["status"] in ["discrepancy_detected", "aligned"]
    print("  [PASS] Discrepancy detection works")
    
    print("  [PASS] Satisfaction Verifier: PASSED\n")


def test_revenue_verifier():
    """Test revenue verifier with mock data."""
    print("Testing Revenue Verifier...")
    verifier = RevenueVerifier()
    
    # Test revenue parsing
    assert verifier._parse_revenue("$100M") == 100.0
    assert verifier._parse_revenue("$50M") == 50.0
    assert verifier._parse_revenue("$1.5B") == 1500.0
    assert verifier._parse_revenue("$500K") == 0.5
    print("  [PASS] Revenue parsing works")
    
    # Test AOV parsing
    assert verifier._parse_aov("$95") == 95.0
    assert verifier._parse_aov("$150.50") == 150.5
    print("  [PASS] AOV parsing works")
    
    # Test revenue calculation
    traffic_data = {"estimated_monthly_visits": 500000}
    aov = 95.0
    benchmarks = {"low": 1.5, "mid": 2.5, "high": 4.0}
    
    estimates = verifier._calculate_revenue_estimates(traffic_data, aov, benchmarks)
    assert estimates["status"] == "calculated"
    assert "scenarios" in estimates
    print("  [PASS] Revenue calculation works")
    
    # Test discrepancy analysis
    discrepancy = verifier._analyze_discrepancy(100.0, estimates)
    assert discrepancy["status"] == "analyzed"
    print("  [PASS] Discrepancy analysis works")
    
    print("  [PASS] Revenue Verifier: PASSED\n")


def test_market_position_verifier():
    """Test market position verifier."""
    print("Testing Market Position Verifier...")
    verifier = MarketPositionVerifier()
    
    # Test time period parsing
    start, end = verifier._parse_time_period("2022-2024")
    assert start == 2022
    assert end == 2024
    print("  [PASS] Time period parsing works")
    
    # Test growth rate calculation
    trends_data = {
        "status": "success",
        "summary": {
            "Brand A": {"start_index": 50, "end_index": 75},
            "Brand B": {"start_index": 60, "end_index": 90},
            "Brand C": {"start_index": 40, "end_index": 50}
        }
    }
    
    growth_rates = verifier._calculate_growth_rates(trends_data, "2022-2024")
    assert growth_rates["status"] == "success"
    assert "rankings" in growth_rates
    print("  [PASS] Growth rate calculation works")
    
    print("  [PASS] Market Position Verifier: PASSED\n")


def test_master_report():
    """Test master report generator."""
    print("Testing Master Report Generator...")
    generator = MasterReportGenerator()
    
    # Test summary generation
    verifications = {
        "satisfaction": {
            "discrepancy": {"severity": "warning", "percentage_difference": 7.5}
        },
        "revenue": {
            "discrepancy": {"classification": "reasonable"}
        }
    }
    
    summary = generator._generate_summary(verifications)
    assert "findings" in summary
    assert "warnings" in summary
    assert summary["total_verifications"] == 2
    print("  [PASS] Summary generation works")
    
    # Test confidence calculation
    confidence = generator._calculate_overall_confidence(verifications)
    assert "overall_score" in confidence
    assert "level" in confidence
    print("  [PASS] Confidence calculation works")
    
    print("  [PASS] Master Report Generator: PASSED\n")


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("Running Basic Functionality Tests")
    print("=" * 60)
    print()
    
    try:
        test_satisfaction_verifier()
        test_revenue_verifier()
        test_market_position_verifier()
        test_master_report()
        
        print("=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        return 0
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(run_all_tests())

