"""
Market Detection Utility
Automatically detect stock market from ticker symbol
"""

from enum import Enum
from typing import Dict, Any


class Market(str, Enum):
    """Supported stock markets"""
    US = "US"
    KOREA = "KOREA"
    JAPAN = "JAPAN"
    CHINA = "CHINA"
    HONG_KONG = "HONG_KONG"
    UK = "UK"
    EUROPE = "EUROPE"
    UNKNOWN = "UNKNOWN"


# Market metadata
MARKET_INFO: Dict[Market, Dict[str, Any]] = {
    Market.US: {
        "name": "United States",
        "exchanges": ["NYSE", "NASDAQ"],
        "currency": "USD",
        "trading_hours": "09:30-16:00 EST",
        "price_limit": None,
        "settlement": "T+2",
        "key_indices": ["S&P 500", "Dow Jones", "NASDAQ"],
        "suffixes": [],  # No suffix for US stocks
    },
    Market.KOREA: {
        "name": "South Korea",
        "exchanges": ["KRX (KOSPI/KOSDAQ)"],
        "currency": "KRW",
        "trading_hours": "09:00-15:30 KST",
        "price_limit": "±30%",
        "settlement": "T+2",
        "key_indices": ["KOSPI", "KOSDAQ"],
        "suffixes": [".KS", ".KQ"],
        "key_factors": [
            "Foreign investor net buying (외국인 순매수)",
            "Institutional investor trend (기관 투자자 동향)",
            "USD/KRW exchange rate",
            "China economic impact",
            "Semiconductor/Electronics sector influence"
        ],
    },
    Market.JAPAN: {
        "name": "Japan",
        "exchanges": ["Tokyo Stock Exchange (TSE)"],
        "currency": "JPY",
        "trading_hours": "09:00-11:30, 12:30-15:00 JST",
        "price_limit": "None (circuit breaker)",
        "settlement": "T+2",
        "key_indices": ["Nikkei 225", "TOPIX"],
        "suffixes": [".T"],
        "key_factors": [
            "JPY exchange rate",
            "US interest rates",
            "Bank of Japan (BoJ) policy",
            "Export data"
        ],
    },
    Market.CHINA: {
        "name": "China",
        "exchanges": ["Shanghai (SSE)", "Shenzhen (SZSE)"],
        "currency": "CNY",
        "trading_hours": "09:30-11:30, 13:00-15:00 CST",
        "price_limit": "±10%",
        "settlement": "T+1",
        "key_indices": ["SSE Composite", "CSI 300"],
        "suffixes": [".SS", ".SZ"],
        "key_factors": [
            "Government policy",
            "Northbound capital flow (北向资金)",
            "Real estate market",
            "PMI indicators"
        ],
    },
    Market.HONG_KONG: {
        "name": "Hong Kong",
        "exchanges": ["Hong Kong Stock Exchange (HKEX)"],
        "currency": "HKD",
        "trading_hours": "09:30-12:00, 13:00-16:00 HKT",
        "price_limit": "None",
        "settlement": "T+2",
        "key_indices": ["Hang Seng Index"],
        "suffixes": [".HK"],
    },
    Market.UK: {
        "name": "United Kingdom",
        "exchanges": ["London Stock Exchange (LSE)"],
        "currency": "GBP",
        "trading_hours": "08:00-16:30 GMT",
        "price_limit": "None",
        "settlement": "T+2",
        "key_indices": ["FTSE 100"],
        "suffixes": [".L"],
    },
    Market.EUROPE: {
        "name": "Europe",
        "exchanges": ["Euronext", "Deutsche Börse"],
        "currency": "EUR",
        "trading_hours": "09:00-17:30 CET",
        "price_limit": "Varies",
        "settlement": "T+2",
        "key_indices": ["Euro Stoxx 50", "DAX"],
        "suffixes": [".PA", ".DE", ".AS", ".MI"],
    },
}


def detect_market(ticker: str) -> Market:
    """
    Detect stock market from ticker symbol
    
    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL', '005930.KS', '7203.T')
    
    Returns:
        Market enum
    
    Examples:
        >>> detect_market('AAPL')
        Market.US
        >>> detect_market('005930.KS')
        Market.KOREA
        >>> detect_market('7203.T')
        Market.JAPAN
    """
    ticker = ticker.upper().strip()
    
    # Check for Korean stocks
    if ticker.endswith('.KS') or ticker.endswith('.KQ'):
        return Market.KOREA
    
    # Check for Japanese stocks
    if ticker.endswith('.T'):
        return Market.JAPAN
    
    # Check for Chinese stocks
    if ticker.endswith('.SS') or ticker.endswith('.SZ'):
        return Market.CHINA
    
    # Check for Hong Kong stocks
    if ticker.endswith('.HK'):
        return Market.HONG_KONG
    
    # Check for UK stocks
    if ticker.endswith('.L'):
        return Market.UK
    
    # Check for European stocks
    if any(ticker.endswith(suffix) for suffix in ['.PA', '.DE', '.AS', '.MI']):
        return Market.EUROPE
    
    # Default to US if no suffix
    if '.' not in ticker:
        return Market.US
    
    return Market.UNKNOWN


def get_market_info(ticker: str) -> Dict[str, Any]:
    """
    Get comprehensive market information for a ticker
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with market metadata
    """
    market = detect_market(ticker)
    
    if market == Market.UNKNOWN:
        return {
            "market": "UNKNOWN",
            "error": f"Unable to detect market for ticker: {ticker}"
        }
    
    info = MARKET_INFO[market].copy()
    info["market"] = market.value
    info["ticker"] = ticker
    
    return info


def get_market_context(ticker: str) -> str:
    """
    Get formatted market context string for analysis
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Formatted string with market context
    """
    market = detect_market(ticker)
    
    if market == Market.UNKNOWN:
        return f"Market: Unknown for ticker {ticker}"
    
    info = MARKET_INFO[market]
    
    context = f"""
Market Context for {ticker}:
- Market: {info['name']} ({market.value})
- Exchange(s): {', '.join(info['exchanges']) if isinstance(info['exchanges'], list) else info['exchanges']}
- Currency: {info['currency']}
- Trading Hours: {info['trading_hours']}
- Price Limit: {info['price_limit'] if info['price_limit'] else 'None'}
- Settlement: {info['settlement']}
- Key Indices: {', '.join(info['key_indices'])}
"""
    
    # Add market-specific key factors if available
    if 'key_factors' in info:
        context += f"\nKey Market Factors:\n"
        for factor in info['key_factors']:
            context += f"  - {factor}\n"
    
    return context.strip()


def is_korean_market(ticker: str) -> bool:
    """Check if ticker is from Korean market"""
    return detect_market(ticker) == Market.KOREA


def is_asian_market(ticker: str) -> bool:
    """Check if ticker is from Asian markets"""
    market = detect_market(ticker)
    return market in [Market.KOREA, Market.JAPAN, Market.CHINA, Market.HONG_KONG]


def get_market_data_source_priority(ticker: str) -> Dict[str, list]:
    """
    Get recommended data source priority for each data type by market
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary mapping data types to prioritized source lists
    """
    market = detect_market(ticker)
    
    priorities = {
        Market.US: {
            "fundamentals": ["yfinance", "alpha_vantage", "financial_modeling_prep"],
            "news": ["alpha_vantage", "google_news", "bing_news"],
            "social": ["reddit", "twitter", "stocktwits"],
        },
        Market.KOREA: {
            "fundamentals": ["FinanceDataReader", "pykrx", "yfinance"],
            "news": ["google_news_kr", "naver_finance", "daum_finance"],
            "social": ["naver_stock_forum", "daum_cafe", "38comm"],
            "investor_data": ["pykrx"],  # Unique to Korean market
        },
        Market.JAPAN: {
            "fundamentals": ["yfinance", "jpx_api"],
            "news": ["google_news_jp", "yahoo_finance_jp", "nikkei"],
            "social": ["yahoo_jp_forum", "2ch", "twitter_jp"],
        },
        Market.CHINA: {
            "fundamentals": ["yfinance", "tushare"],
            "news": ["google_news_cn", "sina_finance", "east_money"],
            "social": ["weibo", "xueqiu", "east_money_forum"],
        },
        Market.HONG_KONG: {
            "fundamentals": ["yfinance", "hkex_api"],
            "news": ["google_news", "bloomberg_hk", "scmp"],
            "social": ["hkex_forum", "aastocks"],
        },
    }
    
    return priorities.get(market, priorities[Market.US])


def format_market_specific_prompt(ticker: str, base_prompt: str) -> str:
    """
    Enhance analyst prompt with market-specific context
    
    Args:
        ticker: Stock ticker symbol
        base_prompt: Base system prompt
    
    Returns:
        Enhanced prompt with market context
    """
    market = detect_market(ticker)
    
    if market == Market.UNKNOWN:
        return base_prompt
    
    market_context = get_market_context(ticker)
    
    enhanced_prompt = f"""{base_prompt}

## Market-Specific Context
{market_context}

Please consider these market-specific factors in your analysis.
"""
    
    return enhanced_prompt
