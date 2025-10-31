"""
Intraday data tools for short-term trading analysis.
Provides high-frequency data for 1-7 day trading strategies.
"""

from langchain_core.tools import tool
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
import numpy as np


@tool
def get_intraday_data(symbol: str, interval: str = "15m", days: int = 5) -> str:
    """
    Get intraday price data for short-term trading.
    
    Args:
        symbol: Stock ticker (e.g., 'NVDA', 'AAPL')
        interval: Time interval - '5m', '15m', '30m', '1h'
        days: Number of days to look back (max 7 for minute data)
    
    Returns:
        CSV format OHLCV data with time, open, high, low, close, volume
    """
    try:
        ticker = yf.Ticker(symbol)
        
        # Fetch intraday data
        df = ticker.history(period=f"{days}d", interval=interval)
        
        if df.empty:
            return f"No intraday data available for {symbol}"
        
        # Format output
        result = f"Intraday data for {symbol} ({interval} intervals, last {days} days)\n"
        result += "=" * 80 + "\n\n"
        
        # Summary statistics
        current_price = df['Close'].iloc[-1]
        day_high = df['High'].max()
        day_low = df['Low'].min()
        avg_volume = df['Volume'].mean()
        
        result += f"Current Price: ${current_price:.2f}\n"
        result += f"Period High: ${day_high:.2f}\n"
        result += f"Period Low: ${day_low:.2f}\n"
        result += f"Average Volume: {avg_volume:,.0f}\n\n"
        
        # Recent data (last 20 bars)
        recent = df.tail(20)
        result += "Recent bars (last 20):\n"
        result += "Time,Open,High,Low,Close,Volume\n"
        
        for idx, row in recent.iterrows():
            time_str = idx.strftime("%Y-%m-%d %H:%M")
            result += f"{time_str},{row['Open']:.2f},{row['High']:.2f},{row['Low']:.2f},{row['Close']:.2f},{int(row['Volume'])}\n"
        
        # Intraday trend analysis
        result += f"\n📈 Intraday Trend Analysis:\n"
        price_change = ((df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1) * 100
        result += f"Period Change: {price_change:+.2f}%\n"
        
        # Volume analysis
        recent_volume = df['Volume'].tail(10).mean()
        earlier_volume = df['Volume'].head(10).mean()
        volume_change = ((recent_volume / earlier_volume) - 1) * 100 if earlier_volume > 0 else 0
        result += f"Recent Volume vs Earlier: {volume_change:+.2f}%\n"
        
        return result
        
    except Exception as e:
        return f"Error fetching intraday data for {symbol}: {str(e)}"


@tool
def get_volume_profile(symbol: str, days: int = 5) -> str:
    """
    Get volume profile analysis to identify key price levels.
    Shows where most trading activity occurred.
    
    Args:
        symbol: Stock ticker
        days: Number of days to analyze
    
    Returns:
        Volume profile showing high-volume price zones
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f"{days}d", interval="15m")
        
        if df.empty:
            return f"No data available for {symbol}"
        
        result = f"Volume Profile for {symbol} (last {days} days)\n"
        result += "=" * 80 + "\n\n"
        
        # Create price bins
        price_min = df['Low'].min()
        price_max = df['High'].max()
        num_bins = 20
        
        bins = np.linspace(price_min, price_max, num_bins)
        df['price_bin'] = pd.cut(df['Close'], bins=bins)
        
        # Calculate volume per price level
        volume_by_price = df.groupby('price_bin')['Volume'].sum().sort_values(ascending=False)
        
        result += "High Volume Price Zones (Top 10):\n"
        result += "-" * 80 + "\n"
        
        for i, (price_range, volume) in enumerate(volume_by_price.head(10).items(), 1):
            price_low = price_range.left
            price_high = price_range.right
            pct_total = (volume / df['Volume'].sum()) * 100
            
            # Visual bar
            bar_length = int(pct_total * 2)
            bar = "█" * bar_length
            
            result += f"{i}. ${price_low:.2f}-${price_high:.2f}: {bar} {pct_total:.1f}%\n"
        
        # Point of Control (POC) - price with highest volume
        poc_price_range = volume_by_price.idxmax()
        poc_price = (poc_price_range.left + poc_price_range.right) / 2
        
        result += f"\n📊 Point of Control (POC): ${poc_price:.2f}\n"
        result += f"   (Price level with highest trading volume)\n\n"
        
        # Value Area (70% of volume)
        total_volume = df['Volume'].sum()
        cumulative_volume = 0
        value_area_high = None
        value_area_low = None
        
        for price_range, volume in volume_by_price.items():
            cumulative_volume += volume
            if cumulative_volume >= total_volume * 0.7:
                value_area_high = price_range.right
                if value_area_low is None:
                    value_area_low = price_range.left
                break
            if value_area_low is None:
                value_area_low = price_range.left
        
        if value_area_high and value_area_low:
            result += f"📈 Value Area (70% volume zone):\n"
            result += f"   High: ${value_area_high:.2f}\n"
            result += f"   Low: ${value_area_low:.2f}\n"
        
        # Current position relative to value area
        current_price = df['Close'].iloc[-1]
        result += f"\n💰 Current Price: ${current_price:.2f}\n"
        
        if value_area_high and value_area_low:
            if current_price > value_area_high:
                result += "   Position: ABOVE value area (bullish)\n"
            elif current_price < value_area_low:
                result += "   Position: BELOW value area (bearish)\n"
            else:
                result += "   Position: WITHIN value area (consolidation)\n"
        
        return result
        
    except Exception as e:
        return f"Error calculating volume profile for {symbol}: {str(e)}"


@tool
def get_support_resistance(symbol: str, lookback_days: int = 30) -> str:
    """
    Identify key support and resistance levels from recent price action.
    Uses pivot points and recent highs/lows.
    
    Args:
        symbol: Stock ticker
        lookback_days: Number of days to analyze
    
    Returns:
        Support and resistance levels with strength indicators
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f"{lookback_days}d")
        
        if df.empty:
            return f"No data available for {symbol}"
        
        result = f"Support & Resistance Levels for {symbol}\n"
        result += "=" * 80 + "\n\n"
        
        current_price = df['Close'].iloc[-1]
        result += f"Current Price: ${current_price:.2f}\n\n"
        
        # Calculate pivot points (standard)
        high = df['High'].iloc[-1]
        low = df['Low'].iloc[-1]
        close = df['Close'].iloc[-1]
        
        pivot = (high + low + close) / 3
        r1 = 2 * pivot - low
        r2 = pivot + (high - low)
        r3 = high + 2 * (pivot - low)
        s1 = 2 * pivot - high
        s2 = pivot - (high - low)
        s3 = low - 2 * (high - pivot)
        
        result += "📊 Pivot Points (Traditional):\n"
        result += "-" * 80 + "\n"
        result += f"R3: ${r3:.2f} (Strong Resistance)\n"
        result += f"R2: ${r2:.2f} (Resistance)\n"
        result += f"R1: ${r1:.2f} (Resistance)\n"
        result += f"PP: ${pivot:.2f} (Pivot Point)\n"
        result += f"S1: ${s1:.2f} (Support)\n"
        result += f"S2: ${s2:.2f} (Support)\n"
        result += f"S3: ${s3:.2f} (Strong Support)\n\n"
        
        # Find swing highs and lows (local maxima/minima)
        window = 5
        df['swing_high'] = df['High'][(df['High'].shift(1) < df['High']) & 
                                        (df['High'].shift(-1) < df['High'])]
        df['swing_low'] = df['Low'][(df['Low'].shift(1) > df['Low']) & 
                                      (df['Low'].shift(-1) > df['Low'])]
        
        swing_highs = df['swing_high'].dropna().tail(5)
        swing_lows = df['swing_low'].dropna().tail(5)
        
        result += "📈 Recent Swing Levels:\n"
        result += "-" * 80 + "\n"
        
        if not swing_highs.empty:
            result += "Resistance (Recent Highs):\n"
            for idx, high in swing_highs.items():
                date = idx.strftime("%Y-%m-%d")
                distance = ((high / current_price) - 1) * 100
                result += f"  ${high:.2f} ({date}) - {distance:+.1f}% from current\n"
        
        result += "\n"
        
        if not swing_lows.empty:
            result += "Support (Recent Lows):\n"
            for idx, low in swing_lows.items():
                date = idx.strftime("%Y-%m-%d")
                distance = ((low / current_price) - 1) * 100
                result += f"  ${low:.2f} ({date}) - {distance:+.1f}% from current\n"
        
        # Nearest levels
        result += f"\n🎯 Nearest Key Levels:\n"
        result += "-" * 80 + "\n"
        
        levels = [r1, r2, r3, s1, s2, s3]
        levels = [l for l in levels if l > 0]
        levels_above = [l for l in levels if l > current_price]
        levels_below = [l for l in levels if l <= current_price]
        
        if levels_above:
            nearest_resistance = min(levels_above)
            result += f"Nearest Resistance: ${nearest_resistance:.2f} "
            result += f"({((nearest_resistance/current_price)-1)*100:+.1f}%)\n"
        
        if levels_below:
            nearest_support = max(levels_below)
            result += f"Nearest Support: ${nearest_support:.2f} "
            result += f"({((nearest_support/current_price)-1)*100:+.1f}%)\n"
        
        return result
        
    except Exception as e:
        return f"Error calculating support/resistance for {symbol}: {str(e)}"


if __name__ == "__main__":
    # Test the tools
    print("Testing Intraday Tools...\n")
    
    # Test 1: Intraday data
    print(get_intraday_data.invoke({"symbol": "NVDA", "interval": "15m", "days": 2}))
    print("\n" + "="*80 + "\n")
    
    # Test 2: Volume profile
    print(get_volume_profile.invoke({"symbol": "NVDA", "days": 5}))
    print("\n" + "="*80 + "\n")
    
    # Test 3: Support/Resistance
    print(get_support_resistance.invoke({"symbol": "NVDA", "lookback_days": 30}))
