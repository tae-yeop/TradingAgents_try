"""
Global News Aggregator
Multi-source news collection with fallback mechanism
"""

from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

from .alpha_vantage_news import get_news as get_alpha_vantage_news
from .googlenews_utils import getNewsData
from ..utils.market_detector import detect_market, Market


class GlobalNewsAggregator:
    """
    Aggregate news from multiple sources with intelligent fallback
    """
    
    def __init__(self):
        self.sources_tried = []
        self.successful_source = None
    
    def get_news(
        self,
        ticker: str,
        company_name: str,
        start_date: str,
        end_date: str
    ) -> str:
        """
        Get news from multiple sources with fallback
        
        Priority order:
        1. Alpha Vantage (for US stocks with API key)
        2. Google News (all markets, free)
        3. Market-specific sources (future enhancement)
        
        Args:
            ticker: Stock ticker symbol
            company_name: Company name for search queries
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
        
        Returns:
            Formatted news report string
        """
        market = detect_market(ticker)
        self.sources_tried = []
        self.successful_source = None
        
        # Source 1: Alpha Vantage (primarily for US stocks)
        if market == Market.US:
            news_data = self._try_alpha_vantage(ticker, start_date, end_date)
            if news_data:
                return news_data
        
        # Source 2: Google News (universal fallback)
        news_data = self._try_google_news(ticker, company_name, market, start_date, end_date)
        if news_data:
            return news_data
        
        # Source 3: Market-specific sources (future)
        if market == Market.KOREA:
            news_data = self._try_korea_news(ticker, company_name, start_date, end_date)
            if news_data:
                return news_data
        
        # No data available
        return self._generate_no_news_report(ticker, company_name, market)
    
    def _try_alpha_vantage(
        self,
        ticker: str,
        start_date: str,
        end_date: str
    ) -> Optional[str]:
        """
        Try Alpha Vantage news API
        
        Returns:
            Formatted news string or None if failed
        """
        self.sources_tried.append("Alpha Vantage")
        
        try:
            result = get_alpha_vantage_news(ticker, start_date, end_date)
            
            # Check if result is valid
            if result and isinstance(result, (dict, str)):
                # If it's a dict, convert to string
                if isinstance(result, dict):
                    if 'feed' in result and len(result['feed']) > 0:
                        self.successful_source = "Alpha Vantage"
                        return self._format_alpha_vantage_news(result)
                elif "error" not in result.lower() and len(result) > 100:
                    self.successful_source = "Alpha Vantage"
                    return result
            
            return None
        
        except Exception as e:
            print(f"Alpha Vantage news failed: {e}")
            return None
    
    def _try_google_news(
        self,
        ticker: str,
        company_name: str,
        market: Market,
        start_date: str,
        end_date: str
    ) -> Optional[str]:
        """
        Try Google News search
        
        Returns:
            Formatted news string or None if failed
        """
        self.sources_tried.append("Google News")
        
        try:
            # Build market-specific search query
            query = self._build_search_query(ticker, company_name, market)
            
            # Get news data
            news_results = getNewsData(query, start_date, end_date)
            
            if news_results and len(news_results) > 0:
                self.successful_source = "Google News"
                return self._format_google_news(news_results, ticker, company_name, market)
            
            return None
        
        except Exception as e:
            print(f"Google News failed: {e}")
            return None
    
    def _try_korea_news(
        self,
        ticker: str,
        company_name: str,
        start_date: str,
        end_date: str
    ) -> Optional[str]:
        """
        Try Korea-specific news sources (placeholder for future implementation)
        
        Future sources:
        - Naver Finance
        - Daum Finance
        - Korean news RSS feeds
        """
        self.sources_tried.append("Korea-specific sources")
        
        # Placeholder: This would be implemented in future enhancement
        # For now, Google News with Korean query should be sufficient
        
        return None
    
    def _build_search_query(
        self,
        ticker: str,
        company_name: str,
        market: Market
    ) -> str:
        """
        Build market-specific search query
        
        Args:
            ticker: Stock ticker
            company_name: Company name
            market: Detected market
        
        Returns:
            Optimized search query string
        """
        # Clean ticker (remove market suffix)
        clean_ticker = ticker.split('.')[0]
        
        if market == Market.KOREA:
            # Korean stocks: Use Korean keywords
            # Include both ticker and company name with Korean keywords
            query = f"{company_name} OR {clean_ticker} 주식 OR 실적 OR 전망 OR 뉴스"
        
        elif market == Market.JAPAN:
            # Japanese stocks
            query = f"{company_name} OR {clean_ticker} 株価 OR ニュース"
        
        elif market == Market.CHINA:
            # Chinese stocks
            query = f"{company_name} OR {clean_ticker} 股票 OR 新闻"
        
        else:
            # US and other markets: English
            query = f"{company_name} OR {ticker} stock OR earnings OR forecast OR news"
        
        return query
    
    def _format_alpha_vantage_news(self, result: dict) -> str:
        """Format Alpha Vantage news response"""
        try:
            if isinstance(result, str):
                return result
            
            if 'feed' not in result:
                return str(result)
            
            news_items = result['feed']
            
            if not news_items:
                return "No news articles found from Alpha Vantage"
            
            formatted = "# News Analysis (Source: Alpha Vantage)\n\n"
            
            for i, item in enumerate(news_items[:10], 1):  # Limit to top 10
                title = item.get('title', 'No title')
                summary = item.get('summary', 'No summary')
                source = item.get('source', 'Unknown')
                published = item.get('time_published', 'Unknown')
                url = item.get('url', '')
                
                # Sentiment if available
                sentiment = item.get('overall_sentiment_label', 'Neutral')
                sentiment_score = item.get('overall_sentiment_score', 0)
                
                formatted += f"""
## {i}. {title}
- **Source**: {source}
- **Published**: {published}
- **Sentiment**: {sentiment} (Score: {sentiment_score:.2f})
- **Summary**: {summary}
- **URL**: {url}

"""
            
            return formatted
        
        except Exception as e:
            return f"Error formatting Alpha Vantage news: {e}\n\nRaw data: {result}"
    
    def _format_google_news(
        self,
        news_results: List[dict],
        ticker: str,
        company_name: str,
        market: Market
    ) -> str:
        """
        Format Google News search results
        
        Args:
            news_results: List of news items from Google News
            ticker: Stock ticker
            company_name: Company name
            market: Detected market
        
        Returns:
            Formatted news report
        """
        if not news_results:
            return "No news articles found from Google News"
        
        market_name = market.value if market != Market.UNKNOWN else "Unknown"
        
        formatted = f"""# News Analysis for {company_name} ({ticker})
**Market**: {market_name}
**Source**: Google News
**Articles Found**: {len(news_results)}

"""
        
        for i, item in enumerate(news_results[:15], 1):  # Limit to top 15
            title = item.get('title', 'No title')
            snippet = item.get('snippet', 'No snippet')
            source = item.get('source', 'Unknown')
            date = item.get('date', 'Unknown')
            link = item.get('link', '')
            
            formatted += f"""
## {i}. {title}
- **Source**: {source}
- **Date**: {date}
- **Summary**: {snippet}
- **Link**: {link}

"""
        
        # Add market-specific interpretation note
        if market == Market.KOREA:
            formatted += """
---
**Korean Market Note**: For Korean stocks, pay special attention to:
- Foreign investor net buying trends (외국인 순매수)
- Institutional investor movements (기관 동향)
- Regulatory announcements from FSS/FSC
- Chaebol-related news if applicable
"""
        
        return formatted
    
    def _generate_no_news_report(
        self,
        ticker: str,
        company_name: str,
        market: Market
    ) -> str:
        """
        Generate report when no news is available
        
        Args:
            ticker: Stock ticker
            company_name: Company name
            market: Detected market
        
        Returns:
            Report explaining lack of news data
        """
        report = f"""# News Analysis for {company_name} ({ticker})
**Market**: {market.value}
**Status**: No recent news articles found

## Data Sources Attempted
"""
        for source in self.sources_tried:
            report += f"- {source}: No data available\n"
        
        report += """

## Possible Reasons
1. The company may have limited media coverage
2. No significant news in the specified date range
3. Market-specific news sources may require additional configuration
4. The ticker symbol may not be widely recognized in news databases

## Recommendation
- Focus on technical and fundamental analysis
- Monitor company's official announcements and filings
- Check market-specific news portals manually:
"""
        
        if market == Market.KOREA:
            report += """  * Naver Finance: https://finance.naver.com/
  * Daum Finance: https://finance.daum.net/
  * Korea Exchange (KRX): http://www.krx.co.kr/
"""
        elif market == Market.JAPAN:
            report += """  * Yahoo! Finance Japan: https://finance.yahoo.co.jp/
  * Nikkei: https://www.nikkei.com/
"""
        elif market == Market.CHINA:
            report += """  * Sina Finance: https://finance.sina.com.cn/
  * East Money: http://www.eastmoney.com/
"""
        else:
            report += """  * Yahoo Finance: https://finance.yahoo.com/
  * Google Finance: https://www.google.com/finance/
  * Bloomberg: https://www.bloomberg.com/
"""
        
        return report


# Convenience function for backward compatibility
def get_global_news(
    ticker: str,
    company_name: str,
    start_date: str,
    end_date: str
) -> str:
    """
    Convenience wrapper for GlobalNewsAggregator
    
    Args:
        ticker: Stock ticker symbol
        company_name: Company name for searches
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
    
    Returns:
        Formatted news report
    """
    aggregator = GlobalNewsAggregator()
    return aggregator.get_news(ticker, company_name, start_date, end_date)
