"""Short-term trading strategy agent (1 day - 1 week timeframe)."""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import functools
from tradingagents.agents.utils.agent_utils import get_stock_data, get_indicators
from tradingagents.agents.utils.intraday_tools import (
    get_intraday_data,
    get_volume_profile,
    get_support_resistance,
)


def create_short_term_trader(llm, memory):
    """
    Create a short-term trader agent focused on 1-7 day trading strategies.
    
    Args:
        llm: Language model for decision making
        memory: Memory system for learning from past short-term trades
    
    Returns:
        Short-term trader node function with intraday analysis tools
    """
    
    # Bind specialized intraday tools to the LLM
    tools = [get_intraday_data, get_volume_profile, get_support_resistance]
    llm_with_tools = llm.bind_tools(tools)
    
    def short_term_trader_node(state, name):
        company_name = state["company_of_interest"]
        trade_date = state["trade_date"]
        
        # Get context from analyst reports
        market_report = state.get("market_report", "")
        sentiment_report = state.get("sentiment_report", "")
        news_report = state.get("news_report", "")
        
        # Combine current situation
        curr_situation = f"""
Market Analysis: {market_report}

Sentiment: {sentiment_report}

Recent News: {news_report}
"""
        
        # Retrieve past short-term trading memories
        past_memories = memory.get_memories(curr_situation, n_matches=2)
        past_memory_str = ""
        if past_memories:
            for i, rec in enumerate(past_memories, 1):
                past_memory_str += f"Past Trade {i}: {rec.get('recommendation', '')}\n\n"
        else:
            past_memory_str = "No past short-term trading memories found."
        
        # System prompt for short-term trading with tools
        system_message = f"""You are a SHORT-TERM TRADING SPECIALIST focusing on 1-7 day trading strategies.

**YOUR FOCUS:**
- Timeframe: 1 day to 1 week maximum
- Primary Data: Technical indicators, price action, volume, momentum
- Strategy Types: Day trading, scalping, momentum trading
- Key Metrics: RSI, MACD, support/resistance levels, intraday volatility

**SPECIALIZED TOOLS AVAILABLE:**
1. get_intraday_data: Get 15min/30min/1h candles for detailed entry timing
2. get_volume_profile: Find high-volume price zones and Point of Control
3. get_support_resistance: Identify key support/resistance levels with pivot points

USE THESE TOOLS to enhance your analysis! They provide critical intraday insights.

**YOUR TASK:**
Analyze {company_name} for short-term trading opportunities and provide:

1. **Entry Strategy**: Specific price levels and timing (use intraday data!)
2. **Exit Strategy**: Take profit levels and stop loss (use support/resistance!)
3. **Position Sizing**: Recommended allocation (% of portfolio)
4. **Time Horizon**: Expected hold time (1-7 days)
5. **Risk Management**: Stop loss, risk-reward ratio
6. **Catalysts**: What could drive price in the short term

**OUTPUT FORMAT:**
Structure your analysis as:
- Market Context (current price, short-term trend)
- Intraday Analysis (use tools to get precise levels)
- Strategy Recommendation (BUY/HOLD/SELL for short-term)
- Entry Points (specific prices with reasoning)
- Exit Points (profit targets and stop loss)
- Position Size (% allocation)
- Time Horizon (expected days)
- Risk-Reward Ratio
- Short-term Catalysts

**LESSONS FROM PAST:**
{past_memory_str}

**CRITICAL:** End with clear recommendation: "SHORT-TERM STRATEGY: **BUY/HOLD/SELL**"

Current date: {trade_date}
"""
        
        context = {
            "role": "user",
            "content": f"Provide a detailed short-term trading strategy (1-7 days) for {company_name}. Use the specialized intraday tools to get precise entry/exit levels."
        }
        
        messages = [
            {"role": "system", "content": system_message},
            context,
        ]
        
        result = llm_with_tools.invoke(messages)
        
        return {
            "messages": [result],
            "short_strategy": result.content,
            "sender": name,
        }
    
    return functools.partial(short_term_trader_node, name="Short Trader")
