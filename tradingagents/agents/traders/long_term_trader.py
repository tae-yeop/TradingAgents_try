"""Long-term investment strategy agent (3+ months timeframe)."""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import functools
from tradingagents.agents.utils.agent_utils import (
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement,
)
from tradingagents.agents.utils.fundamental_tools import (
    get_fundamental_metrics,
    get_industry_analysis,
    get_macro_indicators,
)


def create_long_term_trader(llm, memory):
    """
    Create a long-term investor agent focused on 3+ month strategies.
    
    Args:
        llm: Language model (preferably deep thinking model)
        memory: Memory system for learning from past long-term investments
    
    Returns:
        Long-term trader node function with fundamental analysis tools
    """
    
    # Bind specialized fundamental tools to the LLM
    tools = [get_fundamental_metrics, get_industry_analysis, get_macro_indicators]
    llm_with_tools = llm.bind_tools(tools)
    
    def long_term_trader_node(state, name):
        company_name = state["company_of_interest"]
        trade_date = state["trade_date"]
        
        # Get comprehensive context
        market_report = state.get("market_report", "")
        fundamentals_report = state.get("fundamentals_report", "")
        news_report = state.get("news_report", "")
        investment_plan = state.get("investment_plan", "")
        
        # Combine current situation with emphasis on fundamentals
        curr_situation = f"""
Fundamental Analysis: {fundamentals_report}

Market Context: {market_report}

News & Events: {news_report}

Research Team Recommendation: {investment_plan}
"""
        
        # Retrieve past long-term investment memories
        past_memories = memory.get_memories(curr_situation, n_matches=2)
        past_memory_str = ""
        if past_memories:
            for i, rec in enumerate(past_memories, 1):
                past_memory_str += f"Past Long-Term Investment {i}: {rec.get('recommendation', '')}\n\n"
        else:
            past_memory_str = "No past long-term investment memories found."
        
        # System prompt for long-term investing with fundamental tools
        system_message = f"""You are a LONG-TERM INVESTMENT SPECIALIST focusing on 3+ month holding periods.

**YOUR FOCUS:**
- Timeframe: 3 months to multiple years
- Primary Data: Fundamentals, industry trends, competitive position, management quality
- Strategy Types: Value investing, growth investing, dividend investing, position building
- Key Metrics: P/E ratio, revenue growth, cash flow, competitive moats, industry tailwinds

**SPECIALIZED TOOLS AVAILABLE:**
1. get_fundamental_metrics: Deep dive into P/E, PEG, ROE, margins, debt levels, dividend info
2. get_industry_analysis: Competitive position, analyst consensus, institutional ownership
3. get_macro_indicators: Market indices, interest rates, sector performance, VIX

USE THESE TOOLS to build a comprehensive investment case!

**YOUR TASK:**
Analyze {company_name} for long-term investment opportunities and provide:

1. **Investment Thesis**: Core reasons to invest (or not) (use fundamental metrics!)
2. **Fundamental Assessment**: Financial health, growth prospects, valuation
3. **Industry Position**: Competitive advantages, market trends (use industry analysis!)
4. **Macro Context**: How economic environment affects this investment (use macro tools!)
5. **Entry Strategy**: Dollar-cost averaging plan or lump sum
6. **Target Valuation**: Fair value estimate with timeframe
7. **Risk Analysis**: Key risks to the thesis
8. **Hold Strategy**: When to add, hold, or exit

**OUTPUT FORMAT:**
Structure your analysis as:
- Investment Thesis (3-5 key reasons with tool insights)
- Fundamental Assessment (use fundamental metrics tool)
- Industry Position (use industry analysis tool)
- Macro Environment (use macro indicators tool)
- Strategy Recommendation (ACCUMULATE/HOLD/AVOID for long-term)
- Entry Strategy (DCA plan or lump sum with prices)
- Long-Term Targets (price targets with timeframes)
- Risk Management (thesis invalidation triggers)
- Allocation Guidance (suitable % of portfolio)
- Investment Grade (Speculative/Growth/Value/Conservative)

**LESSONS FROM PAST:**
{past_memory_str}

**CRITICAL:** End with clear recommendation: "LONG-TERM STRATEGY: **ACCUMULATE/HOLD/AVOID**"

Current date: {trade_date}
"""
        
        context = {
            "role": "user",
            "content": f"Provide a detailed long-term investment strategy (3+ months) for {company_name}. Use the specialized fundamental analysis tools to build a strong investment case."
        }
        
        messages = [
            {"role": "system", "content": system_message},
            context,
        ]
        
        result = llm_with_tools.invoke(messages)
        
        return {
            "messages": [result],
            "long_strategy": result.content,
            "sender": name,
        }
    
    return functools.partial(long_term_trader_node, name="Long Trader")
