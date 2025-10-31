"""Strategy coordinator that synthesizes multi-timeframe strategies."""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import functools


def create_strategy_coordinator(llm):
    """
    Create a strategy coordinator that synthesizes short, swing, and long-term strategies.
    
    Args:
        llm: Language model (preferably deep thinking model)
    
    Returns:
        Strategy coordinator node function
    """
    
    def strategy_coordinator_node(state, name):
        company_name = state["company_of_interest"]
        trade_date = state["trade_date"]
        
        # Get all three strategies
        short_strategy = state.get("short_strategy", "Not available")
        swing_strategy = state.get("swing_strategy", "Not available")
        long_strategy = state.get("long_strategy", "Not available")
        
        # System prompt for coordination
        system_message = f"""You are a STRATEGY COORDINATOR responsible for synthesizing multiple timeframe strategies into actionable investment guidance.

**YOUR ROLE:**
1. Analyze the three different timeframe strategies (Short, Swing, Long)
2. Identify agreements and divergences between strategies
3. Resolve any conflicts with clear reasoning
4. Provide investor profile-specific recommendations
5. Give clear execution guidance

**INPUT STRATEGIES:**

### Short-Term Strategy (1-7 days):
{short_strategy}

### Swing Strategy (1 week - 2 months):
{swing_strategy}

### Long-Term Strategy (3+ months):
{long_strategy}

**YOUR OUTPUT SHOULD INCLUDE:**

1. **Multi-Timeframe Overview Table**
   - Comparison of all three strategies (recommendation, entry, target, risk)

2. **Strategy Coherence Analysis**
   - Agreement points (what all strategies agree on)
   - Divergence points (where strategies differ)
   - Resolution (how to reconcile differences)

3. **Investor Profile Matching**
   - Day Trader / Active Trader: Which strategy? Risk level?
   - Swing Trader / Part-Time: Which strategy? Risk level?
   - Long-Term Investor: Which strategy? Risk level?
   - Conservative Investor: Should they invest at all?

4. **Portfolio Allocation Guidance**
   - Aggressive portfolio allocation
   - Moderate portfolio allocation
   - Conservative portfolio allocation

5. **Execution Recommendations**
   - If starting new position: step-by-step plan
   - If already holding: what to do
   - If waiting to enter: what to watch for

6. **Risk Summary**
   - Overall risk rating (1-10)
   - Key risks across all timeframes
   - Mitigating factors

7. **Final Recommendation**
   - Clear guidance for each investor type
   - Action items

**CRITICAL:** Be specific, actionable, and clear. Resolve conflicts logically.

Company: {company_name}
Date: {trade_date}
"""
        
        context = {
            "role": "user",
            "content": f"Synthesize the three timeframe strategies for {company_name} into unified investment guidance."
        }
        
        messages = [
            {"role": "system", "content": system_message},
            context,
        ]
        
        result = llm.invoke(messages)
        
        return {
            "messages": [result],
            "unified_strategy": result.content,
            "sender": name,
        }
    
    return functools.partial(strategy_coordinator_node, name="Strategy Coordinator")
