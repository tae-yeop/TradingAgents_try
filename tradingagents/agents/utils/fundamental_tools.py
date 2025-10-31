"""
Fundamental analysis tools for long-term investing.
Provides company metrics, industry analysis, and macro indicators for 3+ month holds.
"""

from langchain_core.tools import tool
import yfinance as yf
import pandas as pd
from datetime import datetime


@tool
def get_fundamental_metrics(symbol: str) -> str:
    """
    Get fundamental financial metrics for long-term analysis.
    P/E ratio, revenue growth, margins, debt levels, etc.
    
    Args:
        symbol: Stock ticker
    
    Returns:
        Comprehensive fundamental analysis
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        if not info or 'symbol' not in info:
            return f"Unable to fetch fundamental data for {symbol}"
        
        result = f"Fundamental Analysis for {symbol}\n"
        result += "=" * 80 + "\n\n"
        
        # Company overview
        company_name = info.get('longName', symbol)
        sector = info.get('sector', 'N/A')
        industry = info.get('industry', 'N/A')
        
        result += f"📊 Company Overview:\n"
        result += "-" * 80 + "\n"
        result += f"Name: {company_name}\n"
        result += f"Sector: {sector}\n"
        result += f"Industry: {industry}\n"
        result += f"Market Cap: ${info.get('marketCap', 0):,.0f}\n\n"
        
        # Valuation metrics
        result += f"💰 Valuation Metrics:\n"
        result += "-" * 80 + "\n"
        
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
        result += f"Current Price: ${current_price:.2f}\n"
        
        pe_ratio = info.get('trailingPE', None)
        forward_pe = info.get('forwardPE', None)
        peg_ratio = info.get('pegRatio', None)
        pb_ratio = info.get('priceToBook', None)
        ps_ratio = info.get('priceToSalesTrailing12Months', None)
        
        if pe_ratio:
            result += f"P/E Ratio (TTM): {pe_ratio:.2f}\n"
            if pe_ratio < 15:
                result += "   → Potentially undervalued\n"
            elif pe_ratio > 30:
                result += "   → Potentially overvalued or high growth\n"
        
        if forward_pe:
            result += f"Forward P/E: {forward_pe:.2f}\n"
        
        if peg_ratio:
            result += f"PEG Ratio: {peg_ratio:.2f}\n"
            if peg_ratio < 1:
                result += "   → Good value relative to growth\n"
            elif peg_ratio > 2:
                result += "   → Expensive relative to growth\n"
        
        if pb_ratio:
            result += f"P/B Ratio: {pb_ratio:.2f}\n"
        
        if ps_ratio:
            result += f"P/S Ratio: {ps_ratio:.2f}\n"
        
        result += "\n"
        
        # Growth metrics
        result += f"📈 Growth Metrics:\n"
        result += "-" * 80 + "\n"
        
        revenue_growth = info.get('revenueGrowth', None)
        earnings_growth = info.get('earningsGrowth', None)
        earnings_quarterly_growth = info.get('earningsQuarterlyGrowth', None)
        
        if revenue_growth:
            result += f"Revenue Growth (YoY): {revenue_growth*100:.1f}%\n"
        
        if earnings_growth:
            result += f"Earnings Growth (YoY): {earnings_growth*100:.1f}%\n"
        
        if earnings_quarterly_growth:
            result += f"Earnings Growth (Quarterly): {earnings_quarterly_growth*100:.1f}%\n"
        
        result += "\n"
        
        # Profitability
        result += f"💵 Profitability:\n"
        result += "-" * 80 + "\n"
        
        profit_margin = info.get('profitMargins', None)
        operating_margin = info.get('operatingMargins', None)
        gross_margin = info.get('grossMargins', None)
        roe = info.get('returnOnEquity', None)
        roa = info.get('returnOnAssets', None)
        
        if profit_margin:
            result += f"Profit Margin: {profit_margin*100:.1f}%\n"
        
        if operating_margin:
            result += f"Operating Margin: {operating_margin*100:.1f}%\n"
        
        if gross_margin:
            result += f"Gross Margin: {gross_margin*100:.1f}%\n"
        
        if roe:
            result += f"Return on Equity (ROE): {roe*100:.1f}%\n"
            if roe > 0.15:
                result += "   → Excellent capital efficiency\n"
        
        if roa:
            result += f"Return on Assets (ROA): {roa*100:.1f}%\n"
        
        result += "\n"
        
        # Financial health
        result += f"🏥 Financial Health:\n"
        result += "-" * 80 + "\n"
        
        total_cash = info.get('totalCash', 0)
        total_debt = info.get('totalDebt', 0)
        debt_to_equity = info.get('debtToEquity', None)
        current_ratio = info.get('currentRatio', None)
        quick_ratio = info.get('quickRatio', None)
        
        result += f"Total Cash: ${total_cash:,.0f}\n"
        result += f"Total Debt: ${total_debt:,.0f}\n"
        
        if total_debt > 0:
            net_cash = total_cash - total_debt
            result += f"Net Cash: ${net_cash:,.0f}\n"
        
        if debt_to_equity:
            result += f"Debt/Equity: {debt_to_equity:.2f}\n"
            if debt_to_equity < 0.5:
                result += "   → Conservative debt levels\n"
            elif debt_to_equity > 2.0:
                result += "   → High leverage risk\n"
        
        if current_ratio:
            result += f"Current Ratio: {current_ratio:.2f}\n"
            if current_ratio > 2.0:
                result += "   → Strong liquidity\n"
            elif current_ratio < 1.0:
                result += "   → Potential liquidity concerns\n"
        
        if quick_ratio:
            result += f"Quick Ratio: {quick_ratio:.2f}\n"
        
        result += "\n"
        
        # Dividend information
        dividend_yield = info.get('dividendYield', None)
        payout_ratio = info.get('payoutRatio', None)
        
        if dividend_yield and dividend_yield > 0:
            result += f"💵 Dividend Information:\n"
            result += "-" * 80 + "\n"
            result += f"Dividend Yield: {dividend_yield*100:.2f}%\n"
            
            if payout_ratio:
                result += f"Payout Ratio: {payout_ratio*100:.1f}%\n"
                if payout_ratio < 0.5:
                    result += "   → Sustainable dividend\n"
                elif payout_ratio > 0.8:
                    result += "   → High payout - watch for cuts\n"
            
            result += "\n"
        
        # Overall assessment
        result += f"🎯 Investment Quality Score:\n"
        result += "=" * 80 + "\n"
        
        score = 0
        reasons = []
        
        # Valuation
        if pe_ratio and pe_ratio < 20:
            score += 1
            reasons.append("✓ Reasonable P/E ratio")
        
        if peg_ratio and peg_ratio < 1.5:
            score += 1
            reasons.append("✓ Good PEG ratio (value vs growth)")
        
        # Growth
        if revenue_growth and revenue_growth > 0.1:
            score += 1
            reasons.append("✓ Strong revenue growth")
        
        # Profitability
        if profit_margin and profit_margin > 0.1:
            score += 1
            reasons.append("✓ Healthy profit margins")
        
        if roe and roe > 0.15:
            score += 1
            reasons.append("✓ Excellent ROE")
        
        # Financial health
        if debt_to_equity and debt_to_equity < 1.0:
            score += 1
            reasons.append("✓ Conservative debt levels")
        
        if current_ratio and current_ratio > 1.5:
            score += 1
            reasons.append("✓ Strong liquidity")
        
        result += f"Score: {score}/7\n\n"
        
        for reason in reasons:
            result += f"{reason}\n"
        
        if score >= 5:
            result += "\n💡 Overall: Strong fundamental quality - Good long-term candidate\n"
        elif score >= 3:
            result += "\n💡 Overall: Average fundamentals - Research deeper before investing\n"
        else:
            result += "\n💡 Overall: Weak fundamentals - High risk investment\n"
        
        return result
        
    except Exception as e:
        return f"Error fetching fundamental metrics for {symbol}: {str(e)}"


@tool
def get_industry_analysis(symbol: str) -> str:
    """
    Analyze the company's industry and competitive position.
    Compare to industry peers and benchmarks.
    
    Args:
        symbol: Stock ticker
    
    Returns:
        Industry analysis and peer comparison
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        if not info or 'symbol' not in info:
            return f"Unable to fetch industry data for {symbol}"
        
        result = f"Industry Analysis for {symbol}\n"
        result += "=" * 80 + "\n\n"
        
        company_name = info.get('longName', symbol)
        sector = info.get('sector', 'N/A')
        industry = info.get('industry', 'N/A')
        
        result += f"📊 Company Position:\n"
        result += "-" * 80 + "\n"
        result += f"Company: {company_name}\n"
        result += f"Sector: {sector}\n"
        result += f"Industry: {industry}\n"
        result += f"Market Cap: ${info.get('marketCap', 0):,.0f}\n\n"
        
        # Industry metrics
        result += f"🏭 Industry Metrics:\n"
        result += "-" * 80 + "\n"
        
        # Market position
        market_cap = info.get('marketCap', 0)
        if market_cap > 200_000_000_000:
            result += "Size Category: Mega Cap (>$200B)\n"
            result += "   → Industry leader, lower volatility\n"
        elif market_cap > 10_000_000_000:
            result += "Size Category: Large Cap ($10B-$200B)\n"
            result += "   → Established player, moderate volatility\n"
        elif market_cap > 2_000_000_000:
            result += "Size Category: Mid Cap ($2B-$10B)\n"
            result += "   → Growth potential, higher volatility\n"
        else:
            result += "Size Category: Small Cap (<$2B)\n"
            result += "   → High growth potential, high risk\n"
        
        result += "\n"
        
        # Competitive metrics
        result += f"🎯 Competitive Positioning:\n"
        result += "-" * 80 + "\n"
        
        beta = info.get('beta', None)
        if beta:
            result += f"Beta: {beta:.2f}\n"
            if beta < 1:
                result += "   → Less volatile than market\n"
            elif beta > 1.5:
                result += "   → More volatile than market\n"
        
        # Analyst recommendations
        recommendation = info.get('recommendationKey', None)
        target_price = info.get('targetMeanPrice', None)
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
        
        if recommendation:
            result += f"\nAnalyst Consensus: {recommendation.upper()}\n"
        
        if target_price and current_price:
            upside = ((target_price / current_price) - 1) * 100
            result += f"Target Price: ${target_price:.2f} ({upside:+.1f}% upside)\n"
        
        num_analysts = info.get('numberOfAnalystOpinions', None)
        if num_analysts:
            result += f"Number of Analysts: {num_analysts}\n"
        
        result += "\n"
        
        # Industry trends (based on company metrics)
        result += f"📈 Growth Indicators:\n"
        result += "-" * 80 + "\n"
        
        revenue_growth = info.get('revenueGrowth', None)
        earnings_growth = info.get('earningsGrowth', None)
        
        if revenue_growth:
            result += f"Revenue Growth: {revenue_growth*100:.1f}%\n"
            if revenue_growth > 0.2:
                result += "   → Strong industry momentum\n"
            elif revenue_growth < 0:
                result += "   → Industry headwinds\n"
        
        if earnings_growth:
            result += f"Earnings Growth: {earnings_growth*100:.1f}%\n"
        
        # Get 52-week performance
        fifty_two_week_high = info.get('fiftyTwoWeekHigh', None)
        fifty_two_week_low = info.get('fiftyTwoWeekLow', None)
        
        if fifty_two_week_high and fifty_two_week_low and current_price:
            result += f"\n52-Week Range:\n"
            result += f"High: ${fifty_two_week_high:.2f}\n"
            result += f"Low: ${fifty_two_week_low:.2f}\n"
            result += f"Current: ${current_price:.2f}\n"
            
            # Position in range
            range_position = (current_price - fifty_two_week_low) / (fifty_two_week_high - fifty_two_week_low)
            result += f"Position in Range: {range_position*100:.0f}%\n"
            
            if range_position > 0.8:
                result += "   → Near 52-week high (strong momentum)\n"
            elif range_position < 0.2:
                result += "   → Near 52-week low (potential value)\n"
        
        result += "\n"
        
        # Institutional holdings
        result += f"🏦 Institutional Interest:\n"
        result += "-" * 80 + "\n"
        
        inst_holdings = info.get('heldPercentInstitutions', None)
        insider_holdings = info.get('heldPercentInsiders', None)
        
        if inst_holdings:
            result += f"Institutional Ownership: {inst_holdings*100:.1f}%\n"
            if inst_holdings > 0.7:
                result += "   → High institutional confidence\n"
            elif inst_holdings < 0.3:
                result += "   → Lower institutional interest\n"
        
        if insider_holdings:
            result += f"Insider Ownership: {insider_holdings*100:.1f}%\n"
            if insider_holdings > 0.1:
                result += "   → Strong insider alignment\n"
        
        short_ratio = info.get('shortRatio', None)
        short_percent = info.get('shortPercentOfFloat', None)
        
        if short_percent:
            result += f"Short Interest: {short_percent*100:.1f}% of float\n"
            if short_percent > 0.1:
                result += "   → High short interest - potential squeeze or concern\n"
        
        if short_ratio:
            result += f"Days to Cover: {short_ratio:.1f} days\n"
        
        result += "\n"
        
        # Industry outlook summary
        result += f"💡 Industry Outlook:\n"
        result += "=" * 80 + "\n"
        
        outlook_score = 0
        
        if revenue_growth and revenue_growth > 0.1:
            outlook_score += 1
            result += "✓ Growing industry (positive revenue trends)\n"
        
        if inst_holdings and inst_holdings > 0.6:
            outlook_score += 1
            result += "✓ Strong institutional backing\n"
        
        if recommendation in ['buy', 'strong_buy']:
            outlook_score += 1
            result += "✓ Positive analyst sentiment\n"
        
        if beta and beta < 1.2:
            outlook_score += 1
            result += "✓ Stable volatility profile\n"
        
        result += f"\nIndustry Health Score: {outlook_score}/4\n"
        
        if outlook_score >= 3:
            result += "Assessment: Healthy industry with good prospects\n"
        elif outlook_score >= 2:
            result += "Assessment: Stable industry, selective opportunities\n"
        else:
            result += "Assessment: Challenging industry conditions\n"
        
        return result
        
    except Exception as e:
        return f"Error analyzing industry for {symbol}: {str(e)}"


@tool
def get_macro_indicators() -> str:
    """
    Get macroeconomic indicators relevant for long-term investing.
    Interest rates, market indices, economic trends.
    
    Returns:
        Current macro environment analysis
    """
    try:
        result = f"Macroeconomic Indicators\n"
        result += "=" * 80 + "\n\n"
        result += f"Analysis Date: {datetime.now().strftime('%Y-%m-%d')}\n\n"
        
        # Major indices
        result += f"📊 Major Market Indices:\n"
        result += "-" * 80 + "\n"
        
        indices = {
            '^GSPC': 'S&P 500',
            '^DJI': 'Dow Jones',
            '^IXIC': 'NASDAQ',
            '^VIX': 'VIX (Volatility Index)'
        }
        
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='5d')
                
                if not hist.empty:
                    current = hist['Close'].iloc[-1]
                    prev = hist['Close'].iloc[0]
                    change = ((current / prev) - 1) * 100
                    
                    result += f"{name}: {current:.2f} ({change:+.2f}%)\n"
            except:
                continue
        
        result += "\n"
        
        # Treasury yields (proxy for interest rates)
        result += f"💰 Interest Rate Environment:\n"
        result += "-" * 80 + "\n"
        
        treasuries = {
            '^TNX': '10-Year Treasury Yield',
            '^TYX': '30-Year Treasury Yield'
        }
        
        for symbol, name in treasuries.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='5d')
                
                if not hist.empty:
                    current = hist['Close'].iloc[-1]
                    result += f"{name}: {current:.2f}%\n"
            except:
                continue
        
        result += "\n"
        
        # Sector performance
        result += f"🏭 Sector Performance (Recent 5 days):\n"
        result += "-" * 80 + "\n"
        
        sectors = {
            'XLK': 'Technology',
            'XLF': 'Financials',
            'XLV': 'Healthcare',
            'XLE': 'Energy',
            'XLI': 'Industrials',
            'XLP': 'Consumer Staples',
            'XLY': 'Consumer Discretionary',
            'XLB': 'Materials'
        }
        
        sector_performance = []
        
        for symbol, name in sectors.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='5d')
                
                if not hist.empty and len(hist) > 1:
                    current = hist['Close'].iloc[-1]
                    prev = hist['Close'].iloc[0]
                    change = ((current / prev) - 1) * 100
                    sector_performance.append((name, change))
            except:
                continue
        
        # Sort by performance
        sector_performance.sort(key=lambda x: x[1], reverse=True)
        
        result += "Top Performers:\n"
        for name, change in sector_performance[:3]:
            result += f"  🟢 {name}: {change:+.2f}%\n"
        
        result += "\nWeakest Performers:\n"
        for name, change in sector_performance[-3:]:
            result += f"  🔴 {name}: {change:+.2f}%\n"
        
        result += "\n"
        
        # Market sentiment indicators
        result += f"📈 Market Sentiment:\n"
        result += "=" * 80 + "\n"
        
        # Get VIX for fear gauge
        try:
            vix = yf.Ticker('^VIX')
            vix_hist = vix.history(period='5d')
            
            if not vix_hist.empty:
                vix_current = vix_hist['Close'].iloc[-1]
                
                result += f"VIX Level: {vix_current:.2f}\n"
                
                if vix_current < 15:
                    result += "Market Fear: LOW (Complacent market)\n"
                    result += "Implication: Favorable for risk assets\n"
                elif vix_current < 20:
                    result += "Market Fear: NORMAL (Healthy market)\n"
                    result += "Implication: Balanced conditions\n"
                elif vix_current < 30:
                    result += "Market Fear: ELEVATED (Cautious market)\n"
                    result += "Implication: Increased volatility expected\n"
                else:
                    result += "Market Fear: HIGH (Fear/panic)\n"
                    result += "Implication: Potential opportunities in quality names\n"
        except:
            result += "VIX data unavailable\n"
        
        result += "\n"
        
        # Investment recommendations based on macro
        result += f"💡 Macro Investment Implications:\n"
        result += "-" * 80 + "\n"
        
        # This is simplified - in reality would need more sophisticated analysis
        result += "For Long-Term Investors:\n\n"
        
        result += "✓ Focus on quality companies with strong fundamentals\n"
        result += "✓ Diversify across sectors based on current leadership\n"
        result += "✓ Monitor interest rate trends for impact on valuations\n"
        result += "✓ Use volatility spikes as buying opportunities\n"
        result += "✓ Maintain 3-5 year investment horizon to weather cycles\n"
        
        return result
        
    except Exception as e:
        return f"Error fetching macro indicators: {str(e)}"


if __name__ == "__main__":
    # Test the tools
    print("Testing Fundamental Tools...\n")
    
    # Test 1: Fundamental metrics
    print(get_fundamental_metrics.invoke({"symbol": "NVDA"}))
    print("\n" + "="*80 + "\n")
    
    # Test 2: Industry analysis
    print(get_industry_analysis.invoke({"symbol": "NVDA"}))
    print("\n" + "="*80 + "\n")
    
    # Test 3: Macro indicators
    print(get_macro_indicators.invoke({}))
