"""
Test Korean Stock Data Collection
한국 주식 데이터 수집 테스트
"""

import sys
sys.path.insert(0, '/home/tyk/TradingAgents_try')

from tradingagents.dataflows.korea_data import get_korea_fundamentals, get_korea_investor_data
from tradingagents.utils.market_detector import detect_market, get_market_context
from tradingagents.dataflows.global_news import get_global_news
from tradingagents.dataflows.global_fundamentals import GlobalFundamentalAggregator

print("=" * 80)
print("한국 주식 데이터 수집 테스트")
print("=" * 80)

# Test 1: Market Detection
print("\n[TEST 1] Market Detection")
print("-" * 80)
ticker = "005930.KS"
market = detect_market(ticker)
print(f"Ticker: {ticker}")
print(f"Detected Market: {market}")
print(f"\nMarket Context:\n{get_market_context(ticker)}")

# Test 2: Korean Fundamentals (Direct)
print("\n" + "=" * 80)
print("[TEST 2] Korean Fundamentals (Direct FinanceDataReader)")
print("-" * 80)
try:
    fundamentals = get_korea_fundamentals(ticker)
    print(fundamentals[:1000] + "...\n[Truncated for display]")
    print(f"✅ Success: Got {len(fundamentals)} characters of fundamental data")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Korean Investor Data
print("\n" + "=" * 80)
print("[TEST 3] Korean Investor Data (Foreign/Institutional Trading)")
print("-" * 80)
try:
    investor_data = get_korea_investor_data(ticker)
    print(investor_data[:800] + "...\n[Truncated for display]")
    print(f"✅ Success: Got investor trading data")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: Global Aggregator (should route to Korean data)
print("\n" + "=" * 80)
print("[TEST 4] Global Fundamental Aggregator (Auto-routing)")
print("-" * 80)
try:
    aggregator = GlobalFundamentalAggregator()
    global_fundamentals = aggregator.get_fundamentals(ticker)
    print(f"Successful Source: {aggregator.successful_source}")
    print(f"Sources Tried: {aggregator.sources_tried}")
    print(global_fundamentals[:800] + "...\n[Truncated for display]")
    print(f"✅ Success: Global aggregator worked")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Global News Aggregator
print("\n" + "=" * 80)
print("[TEST 5] Global News Aggregator (Korean news)")
print("-" * 80)
try:
    from datetime import datetime, timedelta
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    
    news = get_global_news(ticker, "삼성전자", start_date, end_date)
    print(news[:800] + "...\n[Truncated for display]")
    print(f"✅ Success: Got news data")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 80)
print("테스트 완료!")
print("=" * 80)
print("\n다음 단계: python3 -m cli.main 으로 전체 시스템 테스트")
print("티커 입력 시: 005930.KS (삼성전자)")
