#!/usr/bin/env python3
"""
Test the fixed news collection for Korean stocks
"""

from tradingagents.agents.utils.agent_utils import get_news

# Test the agent's tool directly
print("=" * 80)
print("Testing get_news tool (as agent would call it)")
print("=" * 80)

ticker = "267260.ks"
start_date = "2025-10-24"
end_date = "2025-10-31"

print(f"\nTicker: {ticker}")
print(f"Date Range: {start_date} to {end_date}\n")

try:
    result = get_news.invoke({
        "ticker": ticker,
        "start_date": start_date,
        "end_date": end_date
    })
    
    print("✅ SUCCESS! News collection working!")
    print("\n" + "=" * 80)
    print("First 1500 characters of result:")
    print("=" * 80)
    print(result[:1500])
    print("\n...")
    print(f"\nTotal length: {len(result)} characters")
    
    # Check if it contains Korean company name
    if "HD현대일렉트릭" in result:
        print("✅ Company name resolved correctly!")
    
    # Check if it has news articles
    if "Articles Found:" in result:
        import re
        match = re.search(r"Articles Found:\*\* (\d+)", result)
        if match:
            count = match.group(1)
            print(f"✅ Found {count} news articles!")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
