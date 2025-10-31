import os

DEFAULT_CONFIG = {
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
    "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", "./results"),
    "data_dir": "/Users/yluo/Documents/Code/ScAI/FR1-data",
    "data_cache_dir": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
        "dataflows/data_cache",
    ),
    # Memory storage (persistent learning)
    "memory_path": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
        "data/chromadb",
    ),
    # LLM settings
    "llm_provider": "openai",
    "deep_think_llm": "o4-mini",
    "quick_think_llm": "gpt-4o-mini",
    "backend_url": "https://api.openai.com/v1",
    # Debate and discussion settings
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
    # Data vendor configuration
    # Category-level configuration (default for all tools in category)
    "data_vendors": {
        "core_stock_apis": "yfinance",       # Options: yfinance, alpha_vantage, local
        "technical_indicators": "yfinance",  # Options: yfinance, alpha_vantage, local
        "fundamental_data": "global",        # Options: global (market-aware), alpha_vantage, yfinance, local
        "news_data": "global",               # Options: global (market-aware), alpha_vantage, google, openai, local
    },
    # Tool-level configuration (takes precedence over category-level)
    "tool_vendors": {
        # Global aggregators with market-aware fallback (recommended)
        "get_balance_sheet": "global",     # Auto-detects market and uses best source
        "get_cashflow": "global",          # Auto-detects market and uses best source
        "get_income_statement": "global",  # Auto-detects market and uses best source
        "get_news": "global",              # Auto-detects market and uses best source
        # Example overrides:
        # "get_stock_data": "alpha_vantage",  # Override to specific vendor
        # "get_news": "openai",               # Override global aggregator
    },
}
