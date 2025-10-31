# TradingAgents AI Agent Instructions

## Project Overview
TradingAgents is a multi-agent LLM framework for financial trading analysis that mirrors real-world trading firms. It uses LangGraph to orchestrate specialized agents (analysts, researchers, traders, risk managers) that collaborate through structured workflows to evaluate market conditions and make trading decisions.

**NEW (v2.0):** Multi-timeframe strategy system with Short-Term, Swing, and Long-Term specialized trader agents.

## Architecture & Key Components

### Multi-Agent System Structure
The system decomposes trading tasks into specialized roles coordinated via LangGraph StateGraph:

- **Analyst Team** (`tradingagents/agents/analysts/`): Market, Fundamentals, News, and Social Media analysts
- **Research Team** (`tradingagents/agents/researchers/`): Bull and Bear researchers who debate findings
- **Trading Team (v2.0 Multi-Timeframe)**:
  - **Short-Term Trader** (`traders/short_term_trader.py`): 1-7 day strategies, technical focus
  - **Swing Trader** (`traders/swing_trader.py`): 1 week - 2 month strategies, pattern focus
  - **Long-Term Trader** (`traders/long_term_trader.py`): 3+ month strategies, fundamental focus
  - **Strategy Coordinator** (`traders/strategy_coordinator.py`): Synthesizes all timeframe strategies
  - **Legacy Trader** (`trader/trader.py`): Original single-timeframe trader (kept for reference)
- **Risk Management** (`tradingagents/risk_mgmt/`): Evaluates portfolio risk with Risky/Safe/Neutral debators
- **Managers** (`tradingagents/managers/`): Research Manager and Risk Manager coordinate their respective teams

### Core Workflow (`TradingAgentsGraph`)
The main orchestrator is `TradingAgentsGraph` in `tradingagents/graph/trading_graph.py`:

1. Initialize with config (LLM providers, debate rounds, data vendors)
2. Call `.propagate(ticker, date)` to execute the full agent graph
3. Agents pass state through LangGraph nodes with specialized reports
4. Each agent uses LangChain tools to fetch market data (see Data Layer below)
5. Returns final trading decision (BUY/HOLD/SELL) with reasoning

### State Management
Agent state flows through `AgentState`, `InvestDebateState`, and `RiskDebateState` (defined in `tradingagents/agents/utils/agent_states.py`). Key state fields:
- `messages`: LangChain message history for agent communication
- `company_of_interest`: Target stock ticker
- `trade_date`: Analysis date
- `*_report`: Each analyst generates a report stored in state (e.g., `market_report`, `fundamentals_report`)
- `investment_debate_state`/`risk_debate_state`: Track debate rounds and responses

### Data Layer Architecture
Configurable data vendor system (`tradingagents/default_config.py`):
- **Category-level**: `data_vendors` dict maps categories (core_stock_apis, technical_indicators, fundamental_data, news_data) to providers
- **Tool-level**: `tool_vendors` dict can override specific tools
- **Supported vendors**: yfinance, alpha_vantage, openai, google, local
- **Tool abstraction**: `tradingagents/agents/utils/*_tools.py` define LangChain tools that route to vendor implementations in `tradingagents/dataflows/`

Example: `get_fundamentals()` tool routes to either `alpha_vantage_fundamentals.py` or `openai.py` based on config.

## Developer Workflows

### Running the System
```bash
# CLI with interactive prompts
python -m cli.main

# Programmatic usage (see main.py)
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o-mini"
config["quick_think_llm"] = "gpt-4o-mini"

ta = TradingAgentsGraph(debug=True, config=config)
_, decision = ta.propagate("NVDA", "2024-05-10")
```

### Configuration Pattern
**Always** copy `DEFAULT_CONFIG` before modifying to avoid shared state issues:
```python
config = DEFAULT_CONFIG.copy()
config["max_debate_rounds"] = 2  # Then modify
```

### Adding New Agents
1. Create agent in appropriate subdirectory (e.g., `tradingagents/agents/analysts/new_analyst.py`)
2. Follow the pattern: define `create_*_agent(llm)` function returning a node function
3. Node function receives `state` dict, uses LangChain tools, returns updated state
4. Add node to graph in `tradingagents/graph/setup.py` in `setup_graph()`
5. Export from `tradingagents/agents/__init__.py`

### Adding Data Vendors
1. Implement data fetching in `tradingagents/dataflows/<vendor>_*.py`
2. Add tool wrapper in `tradingagents/agents/utils/*_tools.py` with vendor routing logic
3. Update `DEFAULT_CONFIG["data_vendors"]` with new vendor option
4. Tools must return strings (LLMs consume text output)

## Project-Specific Conventions

### Memory System
Agents use `FinancialSituationMemory` (in `tradingagents/agents/utils/memory.py`) with ChromaDB for:
- Storing past trading decisions and outcomes
- Retrieving similar historical situations via semantic search
- Learning from mistakes through reflection (see `Reflector` class)

Memory instances: `bull_memory`, `bear_memory`, `trader_memory`, `invest_judge_memory`, `risk_manager_memory`

### Tool Naming Pattern
LangChain tools follow strict naming:
- `get_stock_data`: Core price/volume data
- `get_indicators`: Technical indicators (MACD, RSI, etc.)
- `get_fundamentals`: Company overview and key metrics
- `get_balance_sheet`, `get_cashflow`, `get_income_statement`: Financial statements
- `get_news`, `get_global_news`: News articles
- `get_insider_sentiment`, `get_insider_transactions`: Insider trading data

Tools are defined as LangChain @tool decorators with clear docstrings (LLM reads these).

### LangGraph Node Pattern
Each agent node must:
- Accept `state` dict as single parameter
- Return dict with updated state fields (LangGraph merges with existing state)
- Use `MessagesPlaceholder` in prompts for message history
- Call LLM with `.bind_tools()` to enable tool calling
- Check `result.tool_calls` to see if LLM requested tools or provided final answer

### Date Handling
- Dates are strings in "YYYY-MM-DD" format
- Use `tradingagents/dataflows/utils.py` helpers: `get_current_date()`, `get_next_weekday()`
- Data APIs may return data before the specified date; handle caching carefully

### CLI Integration
CLI (`cli/main.py`) uses Rich library for formatted output:
- `MessageBuffer` class tracks agent status and reports for display
- CLI calls `TradingAgentsGraph.propagate()` and renders streaming results
- Entry point is Typer app exported as `tradingagents` console script in `setup.py`

## Testing & Debugging

### Cost-Optimized Testing (NEW v2.0)
Use `test_multi_timeframe.py` for development without API costs:
```bash
# Run tests with MOCK LLM (completely free)
python test_multi_timeframe.py
```

**Mock Mode Benefits:**
- **Zero API costs**: `MockLLM` returns pre-defined responses
- **Fast iteration**: Test logic without waiting for API
- **Deterministic**: Same inputs = same outputs
- **Full coverage**: Tests all traders individually and integrated

**Testing Strategy:**
1. Start with mock mode (`TEST_CONFIG['use_mock_llm'] = True`)
2. Verify agent logic and prompts work correctly
3. Test with real API on single stock (estimated $0.01-0.02)
4. Scale to full system testing

**Cost Estimates (gpt-4o-mini):**
- Short-term trader alone: ~$0.002 per run
- All 3 traders + coordinator: ~$0.008 per run
- Full graph (analysts + traders + risk): ~$0.02-0.03 per run

### Debug Mode
Set `debug=True` when initializing `TradingAgentsGraph` to enable verbose logging of:
- Agent transitions
- Tool calls and responses
- State updates

### Tool Testing
Test individual tools directly (see `test.py` example):
```python
from tradingagents.dataflows.y_finance import get_stock_stats_indicators_window
result = get_stock_stats_indicators_window("AAPL", "macd", "2024-11-01", 30)
```

### Common Issues
- **Tool call failures**: Check API keys (OPENAI_API_KEY, ALPHA_VANTAGE_API_KEY) in `.env`
- **State merge errors**: Ensure node functions return dicts with valid state keys
- **Recursion limits**: Increase `max_recur_limit` in config if graph hits limit
- **Memory errors**: ChromaDB storage in `dataflows/data_cache/` may need clearing

## External Dependencies

### Required APIs
- **OpenAI**: For LLM inference (deep_think_llm, quick_think_llm)
- **Alpha Vantage**: Default for fundamental and news data (free tier: 60 req/min for TradingAgents users)
- **yfinance**: Default for stock prices and technical indicators (no API key needed)

### Key Libraries
- **LangGraph**: Multi-agent orchestration with StateGraph
- **LangChain**: Tool abstractions and prompt templates
- **ChromaDB**: Vector storage for agent memories
- **Rich/Typer**: CLI interface
- **yfinance/stockstats**: Financial data and indicators

## Important Patterns

### Config Propagation
Config flows through the system via:
1. `DEFAULT_CONFIG` or custom config passed to `TradingAgentsGraph.__init__()`
2. `set_config(config)` called to update `tradingagents/dataflows/config.py` global
3. Tools call `get_config()` to access current config for vendor routing

### Report Aggregation
Each analyst generates a report stored in state. Later agents (researchers, trader) access via:
```python
market_info = state["market_report"]
fundamentals = state["fundamentals_report"]
```

### Debate Mechanism
Research and Risk teams use debate states to iterate:
- Bull/Bear researchers propose opposing views
- Manager aggregates and decides if more debate rounds are needed
- Controlled by `max_debate_rounds` and `max_risk_discuss_rounds` in config

### Tool Result Handling
When LLM calls tools:
1. Check `len(result.tool_calls) > 0` - if true, tools were called
2. LangGraph will automatically invoke `ToolNode` to execute tools
3. Next invocation receives tool results in message history
4. If no tool calls, `result.content` contains final text response

This pattern appears throughout `tradingagents/agents/*/` - agents may require multiple LLM calls to gather all needed data before producing a final report.

## Multi-Timeframe Strategy System (v2.0)

### New Agent Pattern
Each timeframe trader follows consistent structure:
```python
def create_X_trader(llm, memory):
    def trader_node(state, name):
        # 1. Extract relevant context from state
        company = state["company_of_interest"]
        reports = state.get("market_report", "")
        
        # 2. Retrieve past memories for this timeframe
        past_memories = memory.get_memories(curr_situation, n_matches=2)
        
        # 3. Craft timeframe-specific system prompt
        system_message = f"""You are a {TIMEFRAME} SPECIALIST...
        Focus: {PRIMARY_DATA_SOURCES}
        Output: {SPECIFIC_FORMAT}
        """
        
        # 4. Invoke LLM
        result = llm.invoke(messages)
        
        # 5. Return with appropriate state key
        return {
            "messages": [result],
            f"{timeframe}_strategy": result.content,
            "sender": name
        }
    
    return functools.partial(trader_node, name=f"{Timeframe} Trader")
```

### Key Differences by Timeframe

**Short-Term (1-7 days):**
- Focus: Technical indicators, momentum, volume
- Data: Intraday price, RSI, MACD, support/resistance
- Output: Entry price, stop loss, take profit, days to hold
- Memory key: "short_{ticker}_{date}"

**Swing (1 week - 2 months):**
- Focus: Chart patterns, trend analysis, news catalysts
- Data: Daily charts, pattern recognition, weekly news
- Output: Entry zone (range), multiple targets, trailing stop
- Memory key: "swing_{ticker}_{date}"

**Long-Term (3+ months):**
- Focus: Fundamentals, industry trends, valuation
- Data: Financial statements, industry analysis, macro trends
- Output: Investment thesis, DCA plan, fair value estimate
- Memory key: "long_{ticker}_{date}"

### Strategy Coordinator Integration
The coordinator receives all three strategies and:
1. Compares recommendations (table format)
2. Identifies agreements/divergences
3. Resolves conflicts with reasoning
4. Matches to investor profiles (day trader, swing, long-term, conservative)
5. Provides allocation guidance per risk tolerance

### State Flow Changes
```
Analysts → Research Team → [NEW] Multi-Timeframe Traders (parallel)
                                    ↓
                            Strategy Coordinator
                                    ↓
                            Risk Management → Final Decision
```

### Adding New Traders
To add a new timeframe (e.g., Ultra-Short for scalping):
1. Create `tradingagents/agents/traders/ultra_short_trader.py`
2. Follow the pattern in existing traders
3. Add to `tradingagents/agents/traders/__init__.py`
4. Update `AgentState` with `ultra_short_strategy` field
5. Add node in graph setup (can run parallel with others)
6. Update Strategy Coordinator to handle 4 strategies

### Memory Separation
Each timeframe has separate memory for learning:
- `short_memory = FinancialSituationMemory("short_term_memory", config)`
- `swing_memory = FinancialSituationMemory("swing_term_memory", config)`
- `long_memory = FinancialSituationMemory("long_term_memory", config)`

This allows each trader to learn from outcomes relevant to its timeframe (e.g., short-term learns from 1-week returns, long-term from 6-month returns).
