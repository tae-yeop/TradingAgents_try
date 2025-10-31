"""Test configuration with mock mode to minimize API costs."""

import os
from typing import Dict, Any

# Test-specific configuration
TEST_CONFIG = {
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
    "results_dir": "./test_results",
    "data_cache_dir": "./test_cache",
    
    # LLM settings for testing
    "llm_provider": "openai",
    "deep_think_llm": "gpt-4o-mini",  # Use cheapest model
    "quick_think_llm": "gpt-4o-mini",  # Use cheapest model
    "backend_url": "https://api.openai.com/v1",
    
    # Minimize debate rounds for testing
    "max_debate_rounds": 1,  # Reduced from default
    "max_risk_discuss_rounds": 1,  # Reduced from default
    "max_recur_limit": 50,  # Reduced recursion limit
    
    # Data vendors
    "data_vendors": {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    },
    
    # Test-specific flags
    "use_mock_llm": False,  # Set to True to avoid all API calls
    "cache_llm_responses": True,  # Cache responses for repeated tests
    "verbose_logging": True,
}


class MockLLM:
    """Mock LLM that returns pre-defined responses without API calls."""
    
    def __init__(self, agent_type="generic"):
        self.agent_type = agent_type
        self.call_count = 0
    
    def invoke(self, messages):
        """Return mock response based on agent type."""
        self.call_count += 1
        
        # Mock response object
        class MockResponse:
            def __init__(self, content):
                self.content = content
                self.tool_calls = []
        
        if self.agent_type == "short_term_trader":
            content = """
## Short-Term Trading Strategy for TEST

### Market Context
- Current Price: $100.00
- Intraday Trend: Neutral
- Key Support: $95.00
- Key Resistance: $105.00

### Strategy Recommendation
SHORT-TERM STRATEGY: **HOLD**

#### Entry Strategy
- Primary Entry: $98-$100
- Position Size: 3-5% of portfolio

#### Exit Strategy
- Take Profit: $105 (+5%)
- Stop Loss: $95 (-5%)

#### Time Horizon
- Expected Hold Time: 2-3 trading days
- Max Hold Time: 1 week

SHORT-TERM STRATEGY: **HOLD**
"""
        
        elif self.agent_type == "swing_trader":
            content = """
## Swing Trading Strategy for TEST

### Technical Setup
- Current Pattern: Consolidation
- Trend: Neutral

### Strategy Recommendation
SWING STRATEGY: **HOLD**

#### Entry Zone
- Optimal Entry: $95-$100

#### Target Zones
- Target 1: $110 (+10%)
- Target 2: $120 (+20%)

#### Time Horizon
- Expected Duration: 2-4 weeks

SWING STRATEGY: **HOLD**
"""
        
        elif self.agent_type == "long_term_trader":
            content = """
## Long-Term Investment Strategy for TEST

### Investment Thesis
- Company has solid fundamentals
- Industry tailwinds present

### Strategy Recommendation
LONG-TERM STRATEGY: **HOLD**

#### Entry Strategy
- Phase 1: Buy 50% at current levels
- Phase 2: Buy 50% on dips

#### Long-Term Targets
- 12-Month Target: $120 (+20%)

LONG-TERM STRATEGY: **HOLD**
"""
        
        elif self.agent_type == "strategy_coordinator":
            content = """
## Unified Investment Strategy for TEST

### Multi-Timeframe Overview

| Timeframe | Recommendation | Risk Level |
|-----------|----------------|------------|
| Short | HOLD | Medium |
| Swing | HOLD | Medium |
| Long | HOLD | Medium |

### Strategy Coherence Analysis
All strategies agree on HOLD recommendation.

### Final Recommendation
For all investor types: HOLD position and wait for clearer signals.
"""
        
        else:
            content = f"Mock response from {self.agent_type}. Call count: {self.call_count}"
        
        return MockResponse(content)
    
    def bind_tools(self, tools):
        """Mock bind_tools method."""
        return self


def get_test_llm(agent_type="generic", use_mock=False):
    """
    Get LLM for testing - either mock or real based on config.
    
    Args:
        agent_type: Type of agent (for mock responses)
        use_mock: Force mock mode regardless of config
    
    Returns:
        MockLLM or real LLM instance
    """
    if use_mock or TEST_CONFIG.get("use_mock_llm", False):
        print(f"⚠️  Using MOCK LLM for {agent_type} (NO API COSTS)")
        return MockLLM(agent_type)
    else:
        print(f"💰 Using REAL LLM for {agent_type} (API costs apply)")
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=TEST_CONFIG["quick_think_llm"],
            temperature=0.7
        )


class MockMemory:
    """Mock memory that doesn't require API keys or external services."""
    
    def __init__(self, name, config):
        self.name = name
        self.memories = []
        print(f"⚠️  Using MOCK MEMORY for {name} (NO API COSTS)")
    
    def get_memories(self, query, n_matches=2):
        """Return empty list - no past memories in mock mode."""
        return []
    
    def add_memory(self, situation, decision, outcome, lesson=""):
        """Store memory (in-memory only, not persisted)."""
        self.memories.append({
            "situation": situation,
            "decision": decision,
            "outcome": outcome,
            "lesson": lesson
        })


def get_test_memory(name, config, use_mock=True):
    """
    Get memory for testing - either mock or real.
    
    Args:
        name: Memory instance name
        config: Configuration dict
        use_mock: Force mock mode (default True to avoid API key requirements)
    
    Returns:
        MockMemory or FinancialSituationMemory
    """
    if use_mock or TEST_CONFIG.get("use_mock_llm", False):
        return MockMemory(name, config)
    else:
        from tradingagents.agents.utils.memory import FinancialSituationMemory
        return FinancialSituationMemory(name, config)


def print_cost_estimate(num_agents=3, tokens_per_agent=1000):
    """
    Print estimated API costs.
    
    Args:
        num_agents: Number of agents that will call LLM
        tokens_per_agent: Estimated tokens per agent
    """
    # gpt-4o-mini pricing (as of 2024): $0.150 / 1M input tokens, $0.600 / 1M output tokens
    input_cost_per_1m = 0.150
    output_cost_per_1m = 0.600
    
    total_input_tokens = num_agents * tokens_per_agent
    total_output_tokens = num_agents * tokens_per_agent  # Assume similar
    
    input_cost = (total_input_tokens / 1_000_000) * input_cost_per_1m
    output_cost = (total_output_tokens / 1_000_000) * output_cost_per_1m
    total_cost = input_cost + output_cost
    
    print("\n" + "="*60)
    print("💰 ESTIMATED API COST")
    print("="*60)
    print(f"Model: {TEST_CONFIG['quick_think_llm']}")
    print(f"Agents: {num_agents}")
    print(f"Estimated tokens per agent: {tokens_per_agent}")
    print(f"Total input tokens: ~{total_input_tokens:,}")
    print(f"Total output tokens: ~{total_output_tokens:,}")
    print(f"-" * 60)
    print(f"Estimated cost: ${total_cost:.4f}")
    print(f"  (Input: ${input_cost:.4f}, Output: ${output_cost:.4f})")
    print("="*60)
    print("\n💡 TIP: Set 'use_mock_llm: True' in TEST_CONFIG to avoid ALL costs!")
    print("\n")
