# TradingAgents Copilot Instructions

## Project Overview
**TradingAgents** is a multi-agent LLM framework for financial trading analysis that uses LangGraph to orchestrate specialized AI agents (analysts, researchers, traders, risk managers) through structured workflows to make informed trading decisions.

**Core Architecture**: Analyst Team → Research Team → Multi-Timeframe Traders → Strategy Coordinator → Risk Management → Final Decision

**Latest Version (v2.0)**: Multi-timeframe strategy system with Short-Term, Swing, and Long-Term specialized traders running in parallel, synthesized by Strategy Coordinator.

## Essential Patterns & Conventions

### 1. Configuration Management
**Always copy config before modifying** to avoid shared state bugs:
```python
from tradingagents.default_config import DEFAULT_CONFIG
config = DEFAULT_CONFIG.copy()  # CRITICAL - never modify DEFAULT_CONFIG directly
config["deep_think_llm"] = "gpt-4o-mini"
```

Config flows: `TradingAgentsGraph.__init__()` → `set_config()` → `dataflows/config.py` global → tools call `get_config()`

### 2. Data Vendor Routing System
**Two-tier routing** (`tradingagents/dataflows/interface.py`):
- **Category-level**: `data_vendors` dict maps categories (core_stock_apis, technical_indicators, fundamental_data, news_data)
- **Tool-level**: `tool_vendors` overrides specific tools (takes precedence)
- **Fallback chain**: Multiple vendors can be specified (comma-separated) for automatic fallback on rate limits or errors

**Global market support** (`utils/market_detector.py`):
- Auto-detects market from ticker suffix (.KS=Korea, .T=Japan, .HK=Hong Kong, etc.)
- Market-aware aggregators route to appropriate data sources
- Korean stocks: Special handling with pykrx, FinanceDataReader, DART financials, investor trading data

### 3. LangGraph Agent Node Pattern
Every agent follows this structure:
```python
def create_X_agent(llm, memory=None):
    def agent_node(state, name):
        # 1. Extract context from state
        company = state["company_of_interest"]
        
        # 2. Retrieve memories (if agent learns)
        past_memories = memory.get_memories(situation, n_matches=2)
        
        # 3. Build prompt with MessagesPlaceholder
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message),
            MessagesPlaceholder(variable_name="messages")
        ])
        
        # 4. Bind tools and invoke
        agent = prompt | llm.bind_tools([tool1, tool2])
        result = agent.invoke(state)
        
        # 5. Return state update dict (LangGraph merges)
        return {
            "messages": [result],
            "X_report": result.content,  # Store report in state
            "sender": name
        }
    
    return functools.partial(agent_node, name="X Agent")
```

**Critical**: Return dict with state updates, not full state. LangGraph uses `Annotated` reducer to merge.

### 4. Multi-Timeframe Trading System
**Parallel execution** of 3 specialized traders → single coordinator synthesizes:

| Trader | Horizon | Focus | Output Format | Memory Key |
|--------|---------|-------|---------------|------------|
| Short-Term | 1-7 days | Technical (RSI, MACD, volume) | Entry/Stop/Target prices | `short_{ticker}_{date}` |
| Swing | 1wk-2mo | Chart patterns, news catalysts | Entry zone, multiple targets | `swing_{ticker}_{date}` |
| Long-Term | 3+ months | Fundamentals, valuation | Investment thesis, DCA plan | `long_{ticker}_{date}` |

**Strategy Coordinator** synthesizes all 3 into investor profile-specific recommendations (day trader, swing trader, long-term, conservative).

### 5. State Management
Key state fields in `AgentState` (see `agents/utils/agent_states.py`):
- `company_of_interest`, `trade_date`: Context
- `*_report`: Each analyst stores output (market_report, fundamentals_report, etc.)
- `short_strategy`, `swing_strategy`, `long_strategy`, `unified_strategy`: Multi-timeframe outputs
- `investment_debate_state`, `risk_debate_state`: Debate tracking (rounds, history, decisions)
- `messages`: LangChain message history for tool calling

### 6. Memory & Learning System
`FinancialSituationMemory` (ChromaDB-backed) stores past decisions + outcomes for learning:
- Each agent has separate memory: `bull_memory`, `bear_memory`, `trader_memory`, `short_memory`, `swing_memory`, `long_memory`
- Semantic search retrieves similar historical situations
- `Reflector` class enables learning from mistakes (see `reflect_and_remember()` workflow)

## Developer Workflows

### Running & Testing
```bash
# Interactive CLI
python -m cli.main

# Programmatic (main.py pattern)
ta = TradingAgentsGraph(debug=True, config=TEST_CONFIG.copy())
_, decision = ta.propagate("NVDA", "2024-05-10")
```

**Cost-optimized testing** (`test_multi_timeframe.py`):
1. **Mock mode first** (zero cost): `TEST_CONFIG["use_mock_llm"] = True`
2. Single trader test (~$0.002): Test one trader with real API
3. Full integration (~$0.02-0.03): All analysts + traders + risk

**Debug mode** (`debug=True`) prints agent transitions, tool calls, state updates.

### Adding New Agents
1. Create in `tradingagents/agents/<category>/new_agent.py`
2. Follow node pattern above (extract state → retrieve memories → prompt → invoke → return update dict)
3. Add to graph in `graph/setup.py`: `workflow.add_node("New Agent", node)`
4. Export from `agents/__init__.py`

### Adding Data Vendors
1. Implement in `dataflows/<vendor>_*.py` (must return strings for LLM consumption)
2. Add tool wrapper in `agents/utils/*_tools.py` with routing logic
3. Register in `dataflows/interface.py` VENDOR_METHODS dict
4. Update `DEFAULT_CONFIG["data_vendors"]` with new option

### Tool Development
- Use `@tool` decorator from LangChain with clear docstrings (LLM reads these)
- Naming convention: `get_stock_data`, `get_indicators`, `get_fundamentals`, `get_balance_sheet`, `get_news`, etc.
- Tools defined in `agents/utils/*_tools.py`, implementations in `dataflows/`
- `route_to_vendor()` handles fallback chain (see Alpha Vantage rate limit handling)

## Korean Stock Support
**Special considerations** (see `KOREAN_STOCK_IMPROVEMENTS.md`):
- Investor trading data (외국인/기관/개인 net buying/selling) via pykrx - integrated into fundamentals report
- DART financials (전자공시시스템) for official financial statements - requires `DART_API_KEY`
- News stability improvements with timeout handling for Google News
- Market detector auto-routes Korean tickers (.KS, .KQ) to appropriate sources

**Required for Korean stocks**:
```bash
export DART_API_KEY=your_key  # Get from https://opendart.fss.or.kr/
pip install opendartreader pykrx FinanceDataReader
```

## Critical Debugging Tips

**Common Issues**:
- **"State merge errors"**: Node function returned wrong structure - must be dict with valid state keys
- **"Tool call failures"**: Check `.env` for OPENAI_API_KEY, ALPHA_VANTAGE_API_KEY
- **"Recursion limit"**: Increase `config["max_recur_limit"]` or reduce debate rounds
- **"Memory errors"**: Clear `data/chromadb/` if corrupted

**Tool debugging**: Test directly without graph
```python
from tradingagents.dataflows.y_finance import get_stock_stats_indicators_window
result = get_stock_stats_indicators_window("AAPL", "macd", "2024-11-01", 30)
```

**Date handling**: Always "YYYY-MM-DD" strings, use `dataflows/utils.py` helpers (`get_current_date()`, `get_next_weekday()`)

## External Dependencies
- **OpenAI/Anthropic/Google**: LLM inference (configurable via `llm_provider`)
- **Alpha Vantage**: Fundamentals + news (60 req/min free tier for TradingAgents users - partnered)
- **yfinance**: Stock prices + technical indicators (no API key)
- **LangGraph/LangChain**: Agent orchestration + tool abstractions
- **ChromaDB**: Vector storage for memories
- **Rich/Typer**: CLI interface

## Key Files Reference
- `tradingagents/graph/trading_graph.py`: Main orchestrator (`TradingAgentsGraph`)
- `tradingagents/default_config.py`: Configuration defaults
- `tradingagents/agents/utils/agent_states.py`: State definitions
- `tradingagents/dataflows/interface.py`: Vendor routing + fallback logic
- `tradingagents/utils/market_detector.py`: Market detection + context
- `test_multi_timeframe.py`: Cost-optimized testing with Mock LLM
- `KOREAN_STOCK_IMPROVEMENTS.md`: Korean market enhancements
