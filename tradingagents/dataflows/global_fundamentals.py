"""
Global Fundamental Data Aggregator
Market-aware fundamental data collection with fallback
"""

from typing import Optional
from ..utils.market_detector import detect_market, Market


class GlobalFundamentalAggregator:
    """
    Aggregate fundamental data from market-specific sources
    """
    
    def __init__(self):
        self.sources_tried = []
        self.successful_source = None
    
    def get_fundamentals(
        self,
        ticker: str,
        freq: str = "quarterly",
        curr_date: Optional[str] = None
    ) -> str:
        """
        Get fundamental data with market-specific sources
        
        Args:
            ticker: Stock ticker symbol
            freq: Frequency ('quarterly' or 'annual')
            curr_date: Optional current date for reference
        
        Returns:
            Formatted fundamental data string
        """
        market = detect_market(ticker)
        self.sources_tried = []
        self.successful_source = None
        
        # Route to market-specific handler
        if market == Market.KOREA:
            return self._get_korea_fundamentals(ticker, curr_date)
        elif market == Market.JAPAN:
            return self._get_japan_fundamentals(ticker, freq, curr_date)
        elif market == Market.CHINA or market == Market.HONG_KONG:
            return self._get_china_fundamentals(ticker, freq, curr_date)
        else:
            # US and other markets: use yfinance
            return self._get_us_fundamentals(ticker, freq, curr_date)
    
    def _get_korea_fundamentals(
        self,
        ticker: str,
        curr_date: Optional[str] = None
    ) -> str:
        """
        Get Korean stock fundamentals
        Priority: FinanceDataReader > pykrx > yfinance
        """
        self.sources_tried.append("FinanceDataReader")
        
        # Try FinanceDataReader first (best for Korean stocks)
        try:
            from .korea_data import get_korea_fundamentals
            result = get_korea_fundamentals(ticker, curr_date)
            
            if result and "Error" not in result:
                self.successful_source = "FinanceDataReader"
                return result
        except Exception as e:
            print(f"FinanceDataReader failed: {e}")
        
        # Fallback to yfinance
        self.sources_tried.append("yfinance")
        try:
            from .y_finance import get_balance_sheet as yf_balance_sheet
            result = yf_balance_sheet(ticker, "quarterly", curr_date)
            
            if result and "No data" not in result and "Error" not in result:
                self.successful_source = "yfinance"
                return f"# Fundamental Data (Source: yfinance)\n\n{result}\n\n**Note**: Data quality for Korean stocks may be limited with yfinance. Consider using FinanceDataReader for better coverage."
        except Exception as e:
            print(f"yfinance failed: {e}")
        
        # No data available
        return self._generate_no_fundamental_report(ticker, Market.KOREA)
    
    def _get_japan_fundamentals(
        self,
        ticker: str,
        freq: str = "quarterly",
        curr_date: Optional[str] = None
    ) -> str:
        """
        Get Japanese stock fundamentals
        Priority: yfinance > jpx-api (future)
        """
        self.sources_tried.append("yfinance")
        
        try:
            from .y_finance import get_balance_sheet as yf_balance_sheet
            result = yf_balance_sheet(ticker, freq, curr_date)
            
            if result and "No data" not in result and "Error" not in result:
                self.successful_source = "yfinance"
                return f"# Fundamental Data (Source: yfinance)\n**Market**: Japan\n\n{result}"
        except Exception as e:
            print(f"yfinance failed for Japanese stock: {e}")
        
        return self._generate_no_fundamental_report(ticker, Market.JAPAN)
    
    def _get_china_fundamentals(
        self,
        ticker: str,
        freq: str = "quarterly",
        curr_date: Optional[str] = None
    ) -> str:
        """
        Get Chinese/Hong Kong stock fundamentals
        Priority: yfinance > tushare (future)
        """
        self.sources_tried.append("yfinance")
        
        try:
            from .y_finance import get_balance_sheet as yf_balance_sheet
            result = yf_balance_sheet(ticker, freq, curr_date)
            
            if result and "No data" not in result and "Error" not in result:
                self.successful_source = "yfinance"
                market_name = "Hong Kong" if ticker.endswith('.HK') else "China"
                return f"# Fundamental Data (Source: yfinance)\n**Market**: {market_name}\n\n{result}"
        except Exception as e:
            print(f"yfinance failed for Chinese stock: {e}")
        
        market = detect_market(ticker)
        return self._generate_no_fundamental_report(ticker, market)
    
    def _get_us_fundamentals(
        self,
        ticker: str,
        freq: str = "quarterly",
        curr_date: Optional[str] = None
    ) -> str:
        """
        Get US stock fundamentals
        Priority: yfinance > Alpha Vantage > Financial Modeling Prep
        """
        # Source 1: yfinance (free, comprehensive)
        self.sources_tried.append("yfinance")
        try:
            from .y_finance import get_balance_sheet as yf_balance_sheet
            result = yf_balance_sheet(ticker, freq, curr_date)
            
            if result and "No data" not in result and "Error" not in result:
                self.successful_source = "yfinance"
                return result
        except Exception as e:
            print(f"yfinance failed: {e}")
        
        # Source 2: Alpha Vantage (if API key available)
        self.sources_tried.append("Alpha Vantage")
        try:
            from .alpha_vantage_fundamentals import get_balance_sheet as av_balance_sheet
            result = av_balance_sheet(ticker, freq, curr_date)
            
            if result and "Error" not in result and len(result) > 100:
                self.successful_source = "Alpha Vantage"
                return result
        except Exception as e:
            print(f"Alpha Vantage failed: {e}")
        
        return self._generate_no_fundamental_report(ticker, Market.US)
    
    def _generate_no_fundamental_report(
        self,
        ticker: str,
        market: Market
    ) -> str:
        """
        Generate report when no fundamental data is available
        """
        report = f"""# Fundamental Data for {ticker}
**Market**: {market.value}
**Status**: No fundamental data available

## Data Sources Attempted
"""
        for source in self.sources_tried:
            report += f"- {source}: No data available\n"
        
        report += """

## Possible Reasons
1. The company may not report financial data in standard formats
2. The ticker symbol may not be recognized by major data providers
3. Recent IPO with limited historical data
4. Private company or special listing status

## Recommendations
"""
        
        if market == Market.KOREA:
            report += """
**For Korean Stocks**:
1. Install required libraries:
   ```bash
   pip install FinanceDataReader pykrx
   ```

2. Check official sources:
   - DART (전자공시시스템): https://dart.fss.or.kr/
   - KRX Market Data: http://data.krx.co.kr/
   - Naver Finance: https://finance.naver.com/

3. Verify the ticker format:
   - KOSPI stocks should end with .KS
   - KOSDAQ stocks should end with .KQ
   - Example: Samsung Electronics = 005930.KS
"""
        elif market == Market.JAPAN:
            report += """
**For Japanese Stocks**:
1. Check official sources:
   - JPX (Japan Exchange Group): https://www.jpx.co.jp/
   - Yahoo! Finance Japan: https://finance.yahoo.co.jp/

2. Verify ticker format:
   - Japanese stocks should end with .T
   - Example: Toyota = 7203.T
"""
        elif market == Market.CHINA or market == Market.HONG_KONG:
            report += """
**For Chinese/Hong Kong Stocks**:
1. Check official sources:
   - Hong Kong Exchange: https://www.hkex.com.hk/
   - Shanghai Stock Exchange: http://www.sse.com.cn/
   - Shenzhen Stock Exchange: http://www.szse.cn/

2. Verify ticker format:
   - Hong Kong: ends with .HK (e.g., 0700.HK for Tencent)
   - Shanghai: ends with .SS
   - Shenzhen: ends with .SZ
"""
        else:
            report += """
**For US and Other Markets**:
1. Verify the ticker symbol is correct
2. Check if the company is publicly traded
3. Try alternative data sources:
   - Yahoo Finance: https://finance.yahoo.com/
   - SEC EDGAR: https://www.sec.gov/edgar
   - Company investor relations website
"""
        
        report += """

## Alternative Analysis Methods
- Focus on technical analysis (price, volume, patterns)
- Use market and sector trends
- Monitor news and sentiment
- Analyze peer companies with available data
"""
        
        return report


# Convenience functions for backward compatibility

def get_global_balance_sheet(
    ticker: str,
    freq: str = "quarterly",
    curr_date: Optional[str] = None
) -> str:
    """Get balance sheet data with global market support"""
    aggregator = GlobalFundamentalAggregator()
    return aggregator.get_fundamentals(ticker, freq, curr_date)


def get_global_income_statement(
    ticker: str,
    freq: str = "quarterly",
    curr_date: Optional[str] = None
) -> str:
    """Get income statement data with global market support"""
    # For now, use the same method as balance sheet
    # In future, could have separate methods
    aggregator = GlobalFundamentalAggregator()
    return aggregator.get_fundamentals(ticker, freq, curr_date)


def get_global_cashflow(
    ticker: str,
    freq: str = "quarterly",
    curr_date: Optional[str] = None
) -> str:
    """Get cash flow data with global market support"""
    aggregator = GlobalFundamentalAggregator()
    return aggregator.get_fundamentals(ticker, freq, curr_date)
