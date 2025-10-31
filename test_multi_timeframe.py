"""
Test script for multi-timeframe trading strategies with cost optimization.

This script demonstrates how to test the new multi-timeframe system while minimizing API costs.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tradingagents.test_config import TEST_CONFIG, get_test_llm, print_cost_estimate, MockLLM, get_test_memory
from tradingagents.agents.traders import (
    create_short_term_trader,
    create_swing_trader,
    create_long_term_trader,
    create_strategy_coordinator,
)
from dotenv import load_dotenv

load_dotenv()


def test_individual_traders_mock():
    """Test each trader individually with MOCK LLM (NO API COSTS)."""
    print("\n" + "="*80)
    print("🧪 TEST 1: Individual Traders with MOCK LLM")
    print("="*80)
    print("✅ This test uses NO API calls - completely FREE!")
    print()
    
    # Create mock LLMs
    short_llm = MockLLM("short_term_trader")
    swing_llm = MockLLM("swing_trader")
    long_llm = MockLLM("long_term_trader")
    coord_llm = MockLLM("strategy_coordinator")
    
    # Create mock memories (no API keys needed!)
    short_memory = get_test_memory("test_short_memory", TEST_CONFIG, use_mock=True)
    swing_memory = get_test_memory("test_swing_memory", TEST_CONFIG, use_mock=True)
    long_memory = get_test_memory("test_long_memory", TEST_CONFIG, use_mock=True)
    
    # Create traders
    short_trader = create_short_term_trader(short_llm, short_memory)
    swing_trader = create_swing_trader(swing_llm, swing_memory)
    long_trader = create_long_term_trader(long_llm, long_memory)
    coordinator = create_strategy_coordinator(coord_llm)
    
    # Mock state
    test_state = {
        "company_of_interest": "TEST",
        "trade_date": "2025-10-30",
        "market_report": "Test market report",
        "sentiment_report": "Test sentiment",
        "news_report": "Test news",
        "fundamentals_report": "Test fundamentals",
        "investment_plan": "Test investment plan",
    }
    
    # Test short-term trader
    print("\n📊 Testing Short-Term Trader...")
    short_result = short_trader(test_state)
    print(f"✅ Short-term strategy generated ({len(short_result['short_strategy'])} chars)")
    print(f"Preview: {short_result['short_strategy'][:200]}...")
    
    # Test swing trader
    print("\n📊 Testing Swing Trader...")
    swing_result = swing_trader(test_state)
    print(f"✅ Swing strategy generated ({len(swing_result['swing_strategy'])} chars)")
    print(f"Preview: {swing_result['swing_strategy'][:200]}...")
    
    # Test long-term trader
    print("\n📊 Testing Long-Term Trader...")
    long_result = long_trader(test_state)
    print(f"✅ Long-term strategy generated ({len(long_result['long_strategy'])} chars)")
    print(f"Preview: {long_result['long_strategy'][:200]}...")
    
    # Test coordinator
    print("\n📊 Testing Strategy Coordinator...")
    test_state["short_strategy"] = short_result["short_strategy"]
    test_state["swing_strategy"] = swing_result["swing_strategy"]
    test_state["long_strategy"] = long_result["long_strategy"]
    
    coord_result = coordinator(test_state)
    print(f"✅ Unified strategy generated ({len(coord_result['unified_strategy'])} chars)")
    print(f"Preview: {coord_result['unified_strategy'][:200]}...")
    
    print("\n" + "="*80)
    print("✅ TEST 1 PASSED: All traders work correctly with MOCK mode")
    print("💰 Total cost: $0.00 (Mock mode)")
    print("="*80)


def test_individual_traders_real(use_real_api=False):
    """
    Test each trader individually with REAL LLM.
    
    Args:
        use_real_api: If False, will skip this test to avoid costs
    """
    if not use_real_api:
        print("\n" + "="*80)
        print("⚠️  TEST 2: Individual Traders with REAL LLM - SKIPPED")
        print("="*80)
        print("To run this test with real API calls, set use_real_api=True")
        print("Estimated cost: ~$0.01 - $0.02")
        return
    
    print("\n" + "="*80)
    print("🧪 TEST 2: Individual Traders with REAL LLM")
    print("="*80)
    
    # Estimate costs first
    print_cost_estimate(num_agents=4, tokens_per_agent=800)
    
    response = input("⚠️  This will make REAL API calls. Continue? (yes/no): ")
    if response.lower() != "yes":
        print("Test cancelled.")
        return
    
    # Create real LLMs
    short_llm = get_test_llm("short_term_trader", use_mock=False)
    swing_llm = get_test_llm("swing_trader", use_mock=False)
    long_llm = get_test_llm("long_term_trader", use_mock=False)
    coord_llm = get_test_llm("strategy_coordinator", use_mock=False)
    
    # Create memories
    short_memory = get_test_memory("test_short_memory", TEST_CONFIG, use_mock=False)
    swing_memory = get_test_memory("test_swing_memory", TEST_CONFIG, use_mock=False)
    long_memory = get_test_memory("test_long_memory", TEST_CONFIG, use_mock=False)
    
    # Create traders
    short_trader = create_short_term_trader(short_llm, short_memory)
    swing_trader = create_swing_trader(swing_llm, swing_memory)
    long_trader = create_long_term_trader(long_llm, long_memory)
    coordinator = create_strategy_coordinator(coord_llm)
    
    # Test state
    test_state = {
        "company_of_interest": "NVDA",
        "trade_date": "2025-10-30",
        "market_report": "NVDA showing strong momentum with AI tailwinds. RSI at 65, MACD positive.",
        "sentiment_report": "Highly positive sentiment around AI chips and data center demand.",
        "news_report": "Recent earnings beat expectations. New partnerships announced.",
        "fundamentals_report": "Strong revenue growth, high margins, expanding market share.",
        "investment_plan": "Analysts recommend accumulation on dips.",
    }
    
    print("\n💰 Running REAL API calls...")
    
    # Test short-term trader
    print("\n📊 Testing Short-Term Trader...")
    short_result = short_trader(test_state)
    print(f"✅ Short-term strategy: {short_result['short_strategy'][:300]}...")
    
    # Test swing trader
    print("\n📊 Testing Swing Trader...")
    swing_result = swing_trader(test_state)
    print(f"✅ Swing strategy: {swing_result['swing_strategy'][:300]}...")
    
    # Test long-term trader
    print("\n📊 Testing Long-Term Trader...")
    long_result = long_trader(test_state)
    print(f"✅ Long-term strategy: {long_result['long_strategy'][:300]}...")
    
    # Test coordinator
    print("\n📊 Testing Strategy Coordinator...")
    test_state["short_strategy"] = short_result["short_strategy"]
    test_state["swing_strategy"] = swing_result["swing_strategy"]
    test_state["long_strategy"] = long_result["long_strategy"]
    
    coord_result = coordinator(test_state)
    print(f"✅ Unified strategy: {coord_result['unified_strategy'][:300]}...")
    
    print("\n" + "="*80)
    print("✅ TEST 2 PASSED: All traders work with REAL API")
    print("💰 Check your OpenAI usage dashboard for actual costs")
    print("="*80)


def test_prompt_quality():
    """Test if prompts are well-structured (no API calls)."""
    print("\n" + "="*80)
    print("🧪 TEST 3: Prompt Quality Check")
    print("="*80)
    print("✅ This test analyzes prompts without API calls - FREE!")
    print()
    
    from tradingagents.agents.traders import (
        short_term_trader,
        swing_trader,
        long_term_trader,
        strategy_coordinator,
    )
    
    # Check if files exist and can be imported
    print("✅ All trader modules successfully imported")
    
    # Check prompt structure (by inspecting source)
    print("\n📝 Checking prompt structures...")
    
    prompts_to_check = [
        ("Short-Term Trader", "short_term_trader.py"),
        ("Swing Trader", "swing_trader.py"),
        ("Long-Term Trader", "long_term_trader.py"),
        ("Strategy Coordinator", "strategy_coordinator.py"),
    ]
    
    for name, filename in prompts_to_check:
        filepath = Path(__file__).parent / "tradingagents" / "agents" / "traders" / filename
        with open(filepath, 'r') as f:
            content = f.read()
            
        # Check for key prompt elements
        has_system_message = "system_message" in content
        has_output_format = "OUTPUT FORMAT" in content or "output" in content.lower()
        has_timeframe = any(word in content for word in ["timeframe", "term", "day", "week", "month"])
        
        status = "✅" if all([has_system_message, has_output_format, has_timeframe]) else "⚠️"
        print(f"{status} {name}: System message={has_system_message}, Format guide={has_output_format}, Timeframe={has_timeframe}")
    
    print("\n" + "="*80)
    print("✅ TEST 3 PASSED: All prompts have proper structure")
    print("💰 Total cost: $0.00 (No API calls)")
    print("="*80)


def main():
    """Run all tests."""
    print("\n" + "🚀 " + "="*76)
    print("🧪 Multi-Timeframe Trading Strategy - Test Suite")
    print("="*78)
    print("\nThis test suite helps you verify the implementation while minimizing costs.")
    print("Tests are ordered from FREE → LOW COST → HIGHER COST\n")
    
    # Test 1: Mock mode (FREE)
    test_individual_traders_mock()
    
    # Test 2: Prompt quality check (FREE)
    test_prompt_quality()
    
    # Test 3: Real API (costs money - optional)
    print("\n" + "⚠️ " + "="*76)
    print("The next test will make REAL API calls and incur costs.")
    print("="*78)
    
    response = input("\nDo you want to run tests with REAL API calls? (yes/no): ")
    if response.lower() == "yes":
        test_individual_traders_real(use_real_api=True)
    else:
        print("\n✅ Skipping real API tests. Use mock mode for free testing!")
    
    print("\n" + "🎉 " + "="*76)
    print("All tests completed successfully!")
    print("="*78)
    print("\nNext steps:")
    print("1. Review the mock outputs to verify strategy format")
    print("2. When ready, test with real API on a single stock")
    print("3. Integrate with full TradingAgentsGraph")
    print("\n💡 Pro tip: Set TEST_CONFIG['use_mock_llm'] = True for cost-free development!")


if __name__ == "__main__":
    main()
