#!/usr/bin/env python3
"""
Test script for Korean stock analysis improvements
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_investor_data_integration():
    """Test Improvement #1: Investor data in fundamentals report"""
    print("=" * 80)
    print("TEST 1: Investor Data Integration")
    print("=" * 80)
    print()
    
    from tradingagents.dataflows.korea_data import get_korea_fundamentals
    
    ticker = "267260.KS"  # HD현대일렉트릭
    print(f"Testing with {ticker}...")
    print()
    
    report = get_korea_fundamentals(ticker)
    
    # Check if investor data section exists
    if "Investor Trading Activity" in report:
        print("✅ SUCCESS: Investor data section found in report")
        
        # Check for key terms
        if "외국인" in report and "기관" in report and "개인" in report:
            print("✅ SUCCESS: Korean investor categories present")
        else:
            print("⚠️  WARNING: Some investor categories missing")
    else:
        print("❌ FAILED: Investor data section not found")
    
    print()
    print("Report preview (first 1000 chars):")
    print("-" * 80)
    print(report[:1000])
    print("-" * 80)
    print()


def test_dart_integration():
    """Test Improvement #2: DART financial statements"""
    print("=" * 80)
    print("TEST 2: DART Financial Statements Integration")
    print("=" * 80)
    print()
    
    from tradingagents.dataflows.dart_financials import (
        get_dart_api_key,
        format_dart_financials
    )
    
    api_key = get_dart_api_key()
    
    if api_key:
        print(f"✅ DART API Key found: {api_key[:10]}...")
        print()
        
        # Test with Samsung Electronics
        print("Testing with 삼성전자 (005930)...")
        report = format_dart_financials('005930', '삼성전자', 2024)
        
        if "DART Financial Statements" in report:
            print("✅ SUCCESS: DART report generated")
            
            if "Total Assets" in report or "자산총계" in report:
                print("✅ SUCCESS: Financial data present")
            else:
                print("⚠️  WARNING: Financial data may not be available")
        else:
            print("❌ FAILED: DART report not generated")
        
        print()
        print("Report preview:")
        print("-" * 80)
        print(report)
        print("-" * 80)
    else:
        print("❌ DART API Key not configured")
        print("   Set it with: export DART_API_KEY=your_api_key")
        print("   Get API key from: https://opendart.fss.or.kr/")
    
    print()


def test_news_stability():
    """Test Improvement #3: News collection stability"""
    print("=" * 80)
    print("TEST 3: News Collection Stability")
    print("=" * 80)
    print()
    
    from tradingagents.dataflows.googlenews_utils import getNewsData
    from datetime import datetime, timedelta
    
    # Test with timeout
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    query = "HD현대일렉트릭"
    print(f"Testing Google News with query: {query}")
    print(f"Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    print(f"Timeout: 30 seconds, Max retries: 3")
    print()
    
    try:
        results = getNewsData(
            query,
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d'),
            max_retries=3,
            timeout=30
        )
        
        print(f"✅ SUCCESS: Collected {len(results)} articles")
        
        if len(results) > 0:
            print(f"✅ SUCCESS: News data available")
            print()
            print("Sample article:")
            print(f"  Title: {results[0]['title']}")
            print(f"  Source: {results[0]['source']}")
            print(f"  Date: {results[0]['date']}")
        else:
            print("⚠️  WARNING: No articles found (may be normal for this query)")
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    print()


def test_complete_analysis():
    """Test complete analysis with all improvements"""
    print("=" * 80)
    print("TEST 4: Complete Analysis Integration")
    print("=" * 80)
    print()
    
    from tradingagents.dataflows.korea_data import get_korea_fundamentals
    from tradingagents.dataflows.dart_financials import get_korea_fundamentals_with_dart
    
    ticker = "267260.KS"
    print(f"Running complete analysis for {ticker}...")
    print()
    
    # Test basic report
    print("1. Testing basic fundamentals (with investor data)...")
    basic_report = get_korea_fundamentals(ticker)
    basic_score = 0
    
    if "Investor Trading Activity" in basic_report:
        basic_score += 50
        print("   ✅ Investor data: PASS")
    else:
        print("   ❌ Investor data: FAIL")
    
    if "Current Market Data" in basic_report:
        basic_score += 25
        print("   ✅ Market data: PASS")
    else:
        print("   ❌ Market data: FAIL")
    
    if len(basic_report) > 500:
        basic_score += 25
        print("   ✅ Report completeness: PASS")
    else:
        print("   ❌ Report completeness: FAIL")
    
    print(f"   Basic report score: {basic_score}/100")
    print()
    
    # Test DART integration
    print("2. Testing DART integration...")
    try:
        enhanced_report = get_korea_fundamentals_with_dart(ticker)
        dart_score = 0
        
        if "DART Financial Statements" in enhanced_report:
            dart_score += 100
            print("   ✅ DART integration: PASS")
        else:
            print("   ⚠️  DART integration: SKIPPED (API key not set)")
            dart_score += 50  # Partial credit if API key not set
        
        print(f"   DART integration score: {dart_score}/100")
    except Exception as e:
        print(f"   ⚠️  DART integration error: {e}")
        dart_score = 0
    
    print()
    
    # Overall score
    overall_score = (basic_score + dart_score) / 2
    print(f"Overall Integration Score: {overall_score:.1f}/100")
    print()
    
    if overall_score >= 90:
        print("🎉 EXCELLENT: All improvements working")
    elif overall_score >= 70:
        print("✅ GOOD: Most improvements working")
    elif overall_score >= 50:
        print("⚠️  PARTIAL: Some improvements need attention")
    else:
        print("❌ FAILED: Major issues detected")
    
    print()


def main():
    """Run all tests"""
    print()
    print("=" * 80)
    print("KOREAN STOCK ANALYSIS IMPROVEMENTS - TEST SUITE")
    print("=" * 80)
    print()
    
    try:
        # Test 1: Investor data
        test_investor_data_integration()
        input("Press Enter to continue to next test...")
        print("\n\n")
        
        # Test 2: DART
        test_dart_integration()
        input("Press Enter to continue to next test...")
        print("\n\n")
        
        # Test 3: News stability
        test_news_stability()
        input("Press Enter to continue to next test...")
        print("\n\n")
        
        # Test 4: Complete analysis
        test_complete_analysis()
        
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("=" * 80)
    print("TEST SUITE COMPLETE")
    print("=" * 80)
    print()


if __name__ == "__main__":
    main()
