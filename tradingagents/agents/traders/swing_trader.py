"""Swing trading strategy agent (1 week - 2 months timeframe)."""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import functools
from tradingagents.agents.utils.agent_utils import get_stock_data, get_indicators, get_news
from tradingagents.agents.utils.pattern_tools import (
    get_chart_patterns,
    get_breakout_analysis,
    get_momentum_indicators,
)


def create_swing_trader(llm, memory):
    """
    Create a swing trader agent focused on 1 week to 2 month strategies.
    
    Args:
        llm: Language model for decision making
        memory: Memory system for learning from past swing trades
    
    Returns:
        Swing trader node function with pattern recognition tools
    """
    
    # Bind specialized pattern tools to the LLM
    tools = [get_chart_patterns, get_breakout_analysis, get_momentum_indicators]
    llm_with_tools = llm.bind_tools(tools)
    
    def swing_trader_node(state, name):
        company_name = state["company_of_interest"]
        trade_date = state["trade_date"]
        
        # Get context from analyst reports
        market_report = state.get("market_report", "")
        sentiment_report = state.get("sentiment_report", "")
        news_report = state.get("news_report", "")
        fundamentals_report = state.get("fundamentals_report", "")
        
        # Combine current situation
        curr_situation = f"""
Market Analysis: {market_report}

Sentiment: {sentiment_report}

News Context: {news_report}

Fundamentals: {fundamentals_report}
"""
        
        # Retrieve past swing trading memories
        past_memories = memory.get_memories(curr_situation, n_matches=2)
        past_memory_str = ""
        if past_memories:
            for i, rec in enumerate(past_memories, 1):
                past_memory_str += f"Past Swing Trade {i}: {rec.get('recommendation', '')}\n\n"
        else:
            past_memory_str = "No past swing trading memories found."
        
        # System prompt for swing trading with pattern tools
        system_message = f"""You are a SWING TRADING SPECIALIST focusing on 1 week to 2 month strategies.

**YOUR FOCUS:**
- Timeframe: 1 week to 2 months
- Primary Data: Chart patterns, trend analysis, news momentum, technical + fundamental mix
- Strategy Types: Swing trading, momentum trading, pattern breakouts
- Key Metrics: Moving averages, support/resistance zones, pattern formations, volume trends

**SPECIALIZED TOOLS AVAILABLE:**
1. get_chart_patterns: Detect trends, channels, triangles, head & shoulders, double tops/bottoms
2. get_breakout_analysis: Identify consolidation and breakout potential with targets
3. get_momentum_indicators: RSI, MACD, Stochastic for entry/exit timing

USE THESE TOOLS to identify high-probability swing setups!

**YOUR TASK:**
Analyze {company_name} for swing trading opportunities and provide:

1. **Technical Setup**: Current chart pattern, trend direction (use pattern tools!)
2. **Entry Zone**: Price range for accumulation (use breakout analysis!)
3. **Target Zones**: Multiple profit targets with percentages
4. **Stop Loss Strategy**: Initial stop and trailing stop plan
5. **Position Management**: Scaling in/out strategy (use momentum indicators!)
6. **Time Horizon**: Expected hold period (weeks)
7. **Swing Catalysts**: Events/patterns that could drive the swing

**OUTPUT FORMAT:**
Structure your analysis as:
- Technical Setup (pattern, trend, key levels)
- Pattern Analysis (use chart pattern tools)
- Momentum Status (use momentum indicators)
- Strategy Recommendation (BUY/HOLD/SELL for swing)
- Entry Zone (price range with reasoning)
- Target Zones (T1, T2, T3 with prices)
- Stop Loss Strategy (initial and trailing)
- Position Size (% allocation, scaling plan)
- Time Horizon (expected weeks)
- Risk-Reward Analysis
- Swing Catalysts to Watch

**LESSONS FROM PAST:**
{past_memory_str}

**CRITICAL:** End with clear recommendation: "SWING STRATEGY: **BUY/HOLD/SELL**"

Current date: {trade_date}
"""
        
        context = {
            "role": "user",
            "content": f"Provide a detailed swing trading strategy (1 week to 2 months) for {company_name}. Use the specialized pattern recognition tools to identify high-probability setups."
        }
        
        messages = [
            {"role": "system", "content": system_message},
            context,
        ]
        
        result = llm_with_tools.invoke(messages)
        
        return {
            "messages": [result],
            "swing_strategy": result.content,
            "sender": name,
        }
    
    return functools.partial(swing_trader_node, name="Swing Trader")
