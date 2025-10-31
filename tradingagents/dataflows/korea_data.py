"""
Korean Stock Market Data Module
한국 주식 시장 데이터 수집 모듈

Uses FinanceDataReader and pykrx for comprehensive Korean stock data
"""

from typing import Annotated, Optional, Dict, Any
from datetime import datetime, timedelta
import pandas as pd
from functools import lru_cache


# Cache for company names to avoid repeated API calls
_COMPANY_NAME_CACHE = {}


def is_korean_stock(ticker: str) -> bool:
    """Check if ticker is a Korean stock (case-insensitive)"""
    ticker_upper = ticker.upper()
    return ticker_upper.endswith('.KS') or ticker_upper.endswith('.KQ')


def get_korea_stock_code(ticker: str) -> str:
    """
    Extract stock code from ticker (case-insensitive)
    Example: '005930.KS' or '005930.ks' -> '005930'
    """
    ticker_upper = ticker.upper()
    return ticker_upper.replace('.KS', '').replace('.KQ', '')


@lru_cache(maxsize=100)
def _get_company_name_fast(stock_code: str) -> Optional[str]:
    """
    Fast company name lookup with caching.
    Only fetches data once per stock code.
    
    Args:
        stock_code: Korean stock code (e.g., '005930')
    
    Returns:
        Company name or None if not found
    """
    try:
        import FinanceDataReader as fdr
        
        # Get stock listing info (cached by lru_cache)
        krx_list = fdr.StockListing('KRX')
        stock_info = krx_list[krx_list['Code'] == stock_code]
        
        if not stock_info.empty:
            return stock_info.iloc[0]['Name']
    except Exception as e:
        print(f"Warning: Could not fetch company name for {stock_code}: {e}")
    
    return None


def get_korea_fundamentals(ticker: str, curr_date: Optional[str] = None) -> str:
    """
    Get comprehensive fundamental data for Korean stocks using FinanceDataReader
    
    Args:
        ticker: Korean stock ticker (e.g., '005930.KS')
        curr_date: Optional date for reference (not used, for API compatibility)
    
    Returns:
        Formatted string with fundamental data
    """
    if not is_korean_stock(ticker):
        return "Error: This function only supports Korean stocks (.KS or .KQ)"
    
    try:
        import FinanceDataReader as fdr
        
        stock_code = get_korea_stock_code(ticker)
        
        # Get stock listing info for basic company information
        krx_list = fdr.StockListing('KRX')
        stock_info = krx_list[krx_list['Code'] == stock_code]
        
        if stock_info.empty:
            return f"No data found for Korean stock {ticker}"
        
        # Extract company information
        company_name = stock_info.iloc[0].get('Name', 'N/A')
        market = stock_info.iloc[0].get('Market', 'N/A')
        sector = stock_info.iloc[0].get('Sector', 'N/A')
        industry = stock_info.iloc[0].get('Industry', 'N/A')
        
        # Get recent price data for valuation metrics (use stock code without suffix)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        price_df = fdr.DataReader(stock_code, start_date, end_date)  # Use stock_code not ticker
        
        if not price_df.empty:
            current_price = price_df['Close'].iloc[-1]
            avg_volume = price_df['Volume'].mean()
            price_change_30d = ((price_df['Close'].iloc[-1] / price_df['Close'].iloc[0]) - 1) * 100
        else:
            current_price = 0
            avg_volume = 0
            price_change_30d = 0
        
        # Get investor trading data (외국인/기관 순매수)
        investor_data_section = ""
        try:
            investor_data_result = get_korea_investor_data(ticker)
            if investor_data_result and "Recent 5-Day Trend" in investor_data_result:
                investor_data_section = f"""
## Investor Trading Activity (Recent 5 Days)

{investor_data_result.split('## Recent 5-Day Trend')[1].split('## Korean Market Context')[0].strip()}

**Key Insights:**
- 외국인 (Foreign): Net buying/selling by foreign institutional investors
- 기관 (Institution): Net buying/selling by domestic institutions
- 개인 (Individual): Net buying/selling by retail investors
- Positive values indicate net buying, negative values indicate net selling
"""
        except Exception as e:
            print(f"Warning: Could not fetch investor data: {e}")
            investor_data_section = "\n## Investor Trading Activity\nData not available\n"
        
        # Try to get financial statement data
        # Note: FinanceDataReader may not support financial-statement for all stocks
        try:
            # Try getting financial data - this may not be available for all stocks
            # FinanceDataReader doesn't have a direct financial-statement API
            # We'll note this limitation
            financial_data = """
Note: Detailed financial statement data is not available through FinanceDataReader.
For comprehensive financial data, the system will fallback to yfinance or other sources.

To access Korean financial statements:
- Visit DART (전자공시시스템): https://dart.fss.or.kr/
- Use KRX official data portal: http://data.krx.co.kr/
"""
        
        except Exception as e:
            financial_data = f"Financial statement data not available: {str(e)}"
        
        # Compile comprehensive report
        report = f"""
# Korean Stock Fundamental Analysis: {company_name} ({ticker})

## Company Information
- Company Name: {company_name}
- Stock Code: {stock_code}
- Market: {market} (KOSPI/KOSDAQ)
- Sector: {sector}
- Industry: {industry}

## Current Market Data
- Current Price: {current_price:,.0f} KRW
- Average Daily Volume (30d): {avg_volume:,.0f}
- Price Change (30 days): {price_change_30d:+.2f}%

{investor_data_section}

## Financial Data
{financial_data}

## Data Source
- Source: FinanceDataReader (Korean Stock Data Provider)
- Market: Korea Exchange (KRX)
- Note: All amounts in Korean Won (KRW)

## Korean Market Context
- Trading Hours: 09:00-15:30 KST
- Price Limit: ±30% per day
- Settlement: T+2
- Key Factors: Foreign/Institutional investor net buying, Exchange rate (USD/KRW)
"""
        
        return report.strip()
    
    except ImportError:
        return """
Error: FinanceDataReader is not installed.
Please install it with: pip install finance-datareader

This library is required for Korean stock fundamental data.
Note: Package name is 'finance-datareader' but import as 'FinanceDataReader' (capital letters)
"""
    except Exception as e:
        return f"Error retrieving Korean stock data: {str(e)}"


def get_korea_investor_data(ticker: str) -> str:
    """
    Get foreign and institutional investor trading data (한국 시장 특화)
    Uses pykrx for official KRX data
    
    Args:
        ticker: Korean stock ticker (e.g., '005930.KS')
    
    Returns:
        Formatted string with investor trading data
    """
    if not is_korean_stock(ticker):
        return "Error: This function only supports Korean stocks (.KS or .KQ)"
    
    try:
        from pykrx import stock
        
        stock_code = get_korea_stock_code(ticker)
        
        # Get recent trading data by investor type
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        date_str_end = end_date.strftime('%Y%m%d')
        date_str_start = start_date.strftime('%Y%m%d')
        
        # Get investor trading data
        try:
            investor_df = stock.get_market_trading_value_by_date(
                date_str_start, date_str_end, stock_code
            )
            
            if not investor_df.empty:
                # Calculate net buying by investor type
                columns = investor_df.columns
                
                # Sum over the period
                total_trading = investor_df.sum()
                
                report = f"""
# Investor Trading Analysis: {ticker} (Last 30 Days)

## Net Trading by Investor Type (순매수)

"""
                for col in columns:
                    if '순매수' in col or 'Net' in col:
                        value = total_trading[col]
                        report += f"- {col}: {value:,.0f} KRW\n"
                
                # Recent trend (last 5 days)
                recent = investor_df.tail(5)
                report += f"""

## Recent 5-Day Trend
"""
                report += recent.to_string()
                
                report += """

## Korean Market Context
- 외국인 (Foreign): Foreign institutional investors
- 기관 (Institution): Domestic institutional investors (pension, insurance, etc.)
- 개인 (Individual): Retail investors
- Positive values = Net Buying, Negative = Net Selling

Note: Foreign and institutional net buying is a strong indicator in Korean market.
"""
                return report
            else:
                return "No investor trading data available for this period"
        
        except Exception as e:
            return f"Unable to retrieve investor data: {str(e)}"
    
    except ImportError:
        return """
Error: pykrx is not installed.
Please install it with: pip install pykrx

This library is required for Korean investor trading data.
"""
    except Exception as e:
        return f"Error retrieving investor data: {str(e)}"


def get_korea_market_cap_rank(ticker: str) -> str:
    """
    Get market capitalization ranking and peer comparison
    
    Args:
        ticker: Korean stock ticker
    
    Returns:
        Market cap ranking and peer information
    """
    if not is_korean_stock(ticker):
        return "Error: This function only supports Korean stocks"
    
    try:
        import FinanceDataReader as fdr
        
        stock_code = get_korea_stock_code(ticker)
        
        # Get all KRX stocks
        krx_list = fdr.StockListing('KRX')
        
        # Get target stock info
        target_stock = krx_list[krx_list['Code'] == stock_code]
        if target_stock.empty:
            return "Stock not found in KRX listing"
        
        target_name = target_stock.iloc[0]['Name']
        target_market = target_stock.iloc[0]['Market']
        target_sector = target_stock.iloc[0].get('Sector', 'N/A')
        
        # Get market cap if available
        if 'MarketCap' in krx_list.columns:
            target_cap = target_stock.iloc[0].get('MarketCap', 0)
            
            # Rank by market cap
            krx_sorted = krx_list.sort_values('MarketCap', ascending=False)
            rank = (krx_sorted['Code'] == stock_code).idxmax() + 1
            
            # Get sector peers
            sector_stocks = krx_list[krx_list['Sector'] == target_sector].sort_values(
                'MarketCap', ascending=False
            ).head(5)
            
            report = f"""
# Market Capitalization Analysis: {target_name} ({ticker})

## Overall Ranking
- Market: {target_market}
- Market Cap Rank: #{rank} in KRX
- Market Cap: {target_cap:,.0f} KRW

## Top 5 Peers in {target_sector} Sector
"""
            for idx, row in sector_stocks.iterrows():
                report += f"- {row['Name']} ({row['Code']}): {row.get('MarketCap', 0):,.0f} KRW\n"
            
            return report
        else:
            return f"Market cap data not available. Company: {target_name}, Market: {target_market}, Sector: {target_sector}"
    
    except Exception as e:
        return f"Error retrieving market cap ranking: {str(e)}"


# Wrapper function for compatibility with existing interface
def get_balance_sheet(ticker: str, freq: str = "quarterly", curr_date: Optional[str] = None) -> str:
    """Wrapper for Korean stocks to use FinanceDataReader"""
    if is_korean_stock(ticker):
        return get_korea_fundamentals(ticker, curr_date)
    else:
        # Fallback to yfinance for non-Korean stocks
        from .y_finance import get_balance_sheet as yf_get_balance_sheet
        return yf_get_balance_sheet(ticker, freq, curr_date)


def get_income_statement(ticker: str, freq: str = "quarterly", curr_date: Optional[str] = None) -> str:
    """Wrapper for Korean stocks to use FinanceDataReader"""
    if is_korean_stock(ticker):
        return get_korea_fundamentals(ticker, curr_date)
    else:
        from .y_finance import get_income_statement as yf_get_income_statement
        return yf_get_income_statement(ticker, freq, curr_date)


def get_cashflow(ticker: str, freq: str = "quarterly", curr_date: Optional[str] = None) -> str:
    """Wrapper for Korean stocks to use FinanceDataReader"""
    if is_korean_stock(ticker):
        return get_korea_fundamentals(ticker, curr_date)
    else:
        from .y_finance import get_cashflow as yf_get_cashflow
        return yf_get_cashflow(ticker, freq, curr_date)
