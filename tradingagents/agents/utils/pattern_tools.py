"""
Pattern recognition tools for swing trading analysis.
Identifies chart patterns and breakout opportunities for 1 week - 2 month trades.
"""

from langchain_core.tools import tool
import yfinance as yf
import pandas as pd
import numpy as np


@tool
def get_chart_patterns(symbol: str, lookback_days: int = 60) -> str:
    """
    Detect common chart patterns for swing trading.
    Identifies trends, channels, triangles, head & shoulders, etc.
    
    Args:
        symbol: Stock ticker
        lookback_days: Number of days to analyze
    
    Returns:
        Detected patterns with entry/exit suggestions
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f"{lookback_days}d")
        
        if df.empty or len(df) < 20:
            return f"Insufficient data for pattern analysis on {symbol}"
        
        result = f"Chart Pattern Analysis for {symbol}\n"
        result += "=" * 80 + "\n\n"
        
        current_price = df['Close'].iloc[-1]
        result += f"Current Price: ${current_price:.2f}\n"
        result += f"Analysis Period: {lookback_days} days\n\n"
        
        patterns_found = []
        
        # 1. Trend Analysis (Moving Average Crossovers)
        df['SMA20'] = df['Close'].rolling(window=20).mean()
        df['SMA50'] = df['Close'].rolling(window=50).mean()
        
        if len(df) >= 50:
            sma20_current = df['SMA20'].iloc[-1]
            sma50_current = df['SMA50'].iloc[-1]
            sma20_prev = df['SMA20'].iloc[-2]
            sma50_prev = df['SMA50'].iloc[-2]
            
            # Golden Cross / Death Cross
            if sma20_prev < sma50_prev and sma20_current > sma50_current:
                patterns_found.append({
                    'name': 'Golden Cross',
                    'type': 'Bullish',
                    'confidence': 'High',
                    'description': 'SMA20 crossed above SMA50 - strong bullish signal'
                })
            elif sma20_prev > sma50_prev and sma20_current < sma50_current:
                patterns_found.append({
                    'name': 'Death Cross',
                    'type': 'Bearish',
                    'confidence': 'High',
                    'description': 'SMA20 crossed below SMA50 - strong bearish signal'
                })
            
            # Trend strength
            if current_price > sma20_current > sma50_current:
                patterns_found.append({
                    'name': 'Strong Uptrend',
                    'type': 'Bullish',
                    'confidence': 'Medium',
                    'description': 'Price above both moving averages - continue uptrend'
                })
            elif current_price < sma20_current < sma50_current:
                patterns_found.append({
                    'name': 'Strong Downtrend',
                    'type': 'Bearish',
                    'confidence': 'Medium',
                    'description': 'Price below both moving averages - continue downtrend'
                })
        
        # 2. Bollinger Bands (for breakout detection)
        df['BB_middle'] = df['Close'].rolling(window=20).mean()
        df['BB_std'] = df['Close'].rolling(window=20).std()
        df['BB_upper'] = df['BB_middle'] + (df['BB_std'] * 2)
        df['BB_lower'] = df['BB_middle'] - (df['BB_std'] * 2)
        
        if len(df) >= 20:
            bb_upper = df['BB_upper'].iloc[-1]
            bb_lower = df['BB_lower'].iloc[-1]
            
            # Bollinger Band Squeeze (low volatility before breakout)
            recent_std = df['BB_std'].tail(5).mean()
            earlier_std = df['BB_std'].tail(20).mean()
            
            if recent_std < earlier_std * 0.7:
                patterns_found.append({
                    'name': 'Bollinger Band Squeeze',
                    'type': 'Neutral',
                    'confidence': 'Medium',
                    'description': 'Volatility contraction - expect breakout soon'
                })
            
            # Breakout above/below bands
            if current_price > bb_upper:
                patterns_found.append({
                    'name': 'Upper Band Breakout',
                    'type': 'Bullish',
                    'confidence': 'Medium',
                    'description': f'Price broke above ${bb_upper:.2f} - strong momentum'
                })
            elif current_price < bb_lower:
                patterns_found.append({
                    'name': 'Lower Band Breakdown',
                    'type': 'Bearish',
                    'confidence': 'Medium',
                    'description': f'Price broke below ${bb_lower:.2f} - strong selling'
                })
        
        # 3. Double Top/Bottom Detection
        window = 10
        highs = df['High'].rolling(window=window, center=True).max()
        lows = df['Low'].rolling(window=window, center=True).min()
        
        df['local_high'] = df['High'] == highs
        df['local_low'] = df['Low'] == lows
        
        recent_highs = df[df['local_high']].tail(3)
        recent_lows = df[df['local_low']].tail(3)
        
        if len(recent_highs) >= 2:
            high_values = recent_highs['High'].values
            if len(high_values) >= 2:
                last_high = high_values[-1]
                prev_high = high_values[-2]
                
                # Double top (similar highs with pullback between)
                if abs(last_high - prev_high) / prev_high < 0.02:  # Within 2%
                    patterns_found.append({
                        'name': 'Potential Double Top',
                        'type': 'Bearish',
                        'confidence': 'Low',
                        'description': f'Two peaks near ${last_high:.2f} - watch for breakdown'
                    })
        
        if len(recent_lows) >= 2:
            low_values = recent_lows['Low'].values
            if len(low_values) >= 2:
                last_low = low_values[-1]
                prev_low = low_values[-2]
                
                # Double bottom (similar lows with bounce between)
                if abs(last_low - prev_low) / prev_low < 0.02:  # Within 2%
                    patterns_found.append({
                        'name': 'Potential Double Bottom',
                        'type': 'Bullish',
                        'confidence': 'Low',
                        'description': f'Two bottoms near ${last_low:.2f} - watch for breakout'
                    })
        
        # 4. Consolidation Detection
        recent_range = df['High'].tail(10).max() - df['Low'].tail(10).min()
        earlier_range = df['High'].iloc[-30:-10].max() - df['Low'].iloc[-30:-10].min()
        
        if recent_range < earlier_range * 0.5:
            patterns_found.append({
                'name': 'Price Consolidation',
                'type': 'Neutral',
                'confidence': 'Medium',
                'description': 'Tight range - accumulation or distribution phase'
            })
        
        # Output results
        result += f"📊 Patterns Detected: {len(patterns_found)}\n"
        result += "=" * 80 + "\n\n"
        
        if patterns_found:
            for i, pattern in enumerate(patterns_found, 1):
                emoji = "🟢" if pattern['type'] == 'Bullish' else "🔴" if pattern['type'] == 'Bearish' else "⚪"
                result += f"{i}. {emoji} {pattern['name']} ({pattern['type']})\n"
                result += f"   Confidence: {pattern['confidence']}\n"
                result += f"   → {pattern['description']}\n\n"
        else:
            result += "No clear patterns detected. Market may be choppy or transitioning.\n\n"
        
        # Add current technical levels
        result += "🎯 Key Technical Levels:\n"
        result += "-" * 80 + "\n"
        if 'SMA20' in df.columns and 'SMA50' in df.columns:
            result += f"SMA20: ${df['SMA20'].iloc[-1]:.2f}\n"
            if len(df) >= 50:
                result += f"SMA50: ${df['SMA50'].iloc[-1]:.2f}\n"
        if 'BB_upper' in df.columns:
            result += f"BB Upper: ${df['BB_upper'].iloc[-1]:.2f}\n"
            result += f"BB Lower: ${df['BB_lower'].iloc[-1]:.2f}\n"
        
        return result
        
    except Exception as e:
        return f"Error analyzing chart patterns for {symbol}: {str(e)}"


@tool
def get_breakout_analysis(symbol: str, lookback_days: int = 90) -> str:
    """
    Analyze breakout potential and identify key breakout levels.
    Useful for swing trades anticipating range breakouts.
    
    Args:
        symbol: Stock ticker
        lookback_days: Number of days to analyze
    
    Returns:
        Breakout analysis with probability and targets
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f"{lookback_days}d")
        
        if df.empty or len(df) < 30:
            return f"Insufficient data for breakout analysis on {symbol}"
        
        result = f"Breakout Analysis for {symbol}\n"
        result += "=" * 80 + "\n\n"
        
        current_price = df['Close'].iloc[-1]
        result += f"Current Price: ${current_price:.2f}\n\n"
        
        # 1. Identify trading range
        period_high = df['High'].max()
        period_low = df['Low'].min()
        period_range = period_high - period_low
        
        result += f"📊 Trading Range ({lookback_days} days):\n"
        result += "-" * 80 + "\n"
        result += f"High: ${period_high:.2f}\n"
        result += f"Low: ${period_low:.2f}\n"
        result += f"Range: ${period_range:.2f} ({(period_range/period_low)*100:.1f}%)\n\n"
        
        # 2. Calculate recent consolidation
        recent_30d_high = df['High'].tail(30).max()
        recent_30d_low = df['Low'].tail(30).min()
        recent_range = recent_30d_high - recent_30d_low
        
        result += f"📈 Recent 30-Day Range:\n"
        result += "-" * 80 + "\n"
        result += f"High: ${recent_30d_high:.2f}\n"
        result += f"Low: ${recent_30d_low:.2f}\n"
        result += f"Range: ${recent_range:.2f} ({(recent_range/recent_30d_low)*100:.1f}%)\n\n"
        
        # 3. Consolidation detection
        consolidation_ratio = recent_range / period_range
        
        result += f"🔍 Consolidation Analysis:\n"
        result += "-" * 80 + "\n"
        result += f"Consolidation Ratio: {consolidation_ratio:.2f}\n"
        
        if consolidation_ratio < 0.3:
            result += "Status: TIGHT CONSOLIDATION - High breakout potential\n"
            breakout_potential = "High"
        elif consolidation_ratio < 0.5:
            result += "Status: Moderate consolidation - Watch for breakout\n"
            breakout_potential = "Medium"
        else:
            result += "Status: Wide range - No clear consolidation\n"
            breakout_potential = "Low"
        
        result += f"Breakout Potential: {breakout_potential}\n\n"
        
        # 4. Volume analysis
        recent_volume = df['Volume'].tail(10).mean()
        earlier_volume = df['Volume'].iloc[-30:-10].mean()
        volume_ratio = recent_volume / earlier_volume if earlier_volume > 0 else 1
        
        result += f"📊 Volume Analysis:\n"
        result += "-" * 80 + "\n"
        result += f"Recent Avg Volume: {recent_volume:,.0f}\n"
        result += f"Earlier Avg Volume: {earlier_volume:,.0f}\n"
        result += f"Volume Ratio: {volume_ratio:.2f}x\n"
        
        if volume_ratio > 1.5:
            result += "Status: Volume expanding - Breakout confirmation likely\n"
        elif volume_ratio < 0.7:
            result += "Status: Volume contracting - Accumulation phase\n"
        else:
            result += "Status: Normal volume - No unusual activity\n"
        
        result += "\n"
        
        # 5. Breakout levels and targets
        result += f"🎯 Key Breakout Levels:\n"
        result += "=" * 80 + "\n\n"
        
        # Upside breakout
        upside_breakout = recent_30d_high
        upside_target1 = upside_breakout + (recent_range * 0.5)
        upside_target2 = upside_breakout + recent_range
        
        distance_to_breakout = ((upside_breakout / current_price) - 1) * 100
        
        result += f"🟢 UPSIDE BREAKOUT:\n"
        result += f"   Breakout Level: ${upside_breakout:.2f} ({distance_to_breakout:+.1f}%)\n"
        result += f"   Target 1 (50% extension): ${upside_target1:.2f}\n"
        result += f"   Target 2 (100% extension): ${upside_target2:.2f}\n\n"
        
        # Downside breakdown
        downside_breakdown = recent_30d_low
        downside_target1 = downside_breakdown - (recent_range * 0.5)
        downside_target2 = downside_breakdown - recent_range
        
        distance_to_breakdown = ((downside_breakdown / current_price) - 1) * 100
        
        result += f"🔴 DOWNSIDE BREAKDOWN:\n"
        result += f"   Breakdown Level: ${downside_breakdown:.2f} ({distance_to_breakdown:+.1f}%)\n"
        result += f"   Target 1 (50% extension): ${downside_target1:.2f}\n"
        result += f"   Target 2 (100% extension): ${downside_target2:.2f}\n\n"
        
        # 6. Trading recommendation
        result += f"💡 Swing Trading Setup:\n"
        result += "=" * 80 + "\n"
        
        current_position = (current_price - recent_30d_low) / recent_range
        
        if current_position > 0.7:
            result += f"Position: Near resistance (top {(1-current_position)*100:.0f}% of range)\n"
            result += f"Strategy: Watch for upside breakout above ${upside_breakout:.2f}\n"
            result += f"Entry: On breakout with volume confirmation\n"
            result += f"Stop: Below ${recent_30d_low:.2f}\n"
        elif current_position < 0.3:
            result += f"Position: Near support (bottom {current_position*100:.0f}% of range)\n"
            result += f"Strategy: Watch for downside breakdown below ${downside_breakdown:.2f}\n"
            result += f"Entry: On breakdown with volume OR bounce from support\n"
            result += f"Stop: Above ${recent_30d_high:.2f} (for shorts)\n"
        else:
            result += f"Position: Mid-range ({current_position*100:.0f}% through range)\n"
            result += f"Strategy: Wait for move to range extremes\n"
            result += f"Watch: ${upside_breakout:.2f} (resistance) or ${downside_breakdown:.2f} (support)\n"
        
        return result
        
    except Exception as e:
        return f"Error analyzing breakout potential for {symbol}: {str(e)}"


@tool
def get_momentum_indicators(symbol: str, lookback_days: int = 60) -> str:
    """
    Calculate momentum indicators for swing trading timing.
    RSI, MACD, Stochastic for entry/exit signals.
    
    Args:
        symbol: Stock ticker
        lookback_days: Number of days to analyze
    
    Returns:
        Momentum indicators with buy/sell signals
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f"{lookback_days}d")
        
        if df.empty or len(df) < 30:
            return f"Insufficient data for momentum analysis on {symbol}"
        
        result = f"Momentum Indicators for {symbol}\n"
        result += "=" * 80 + "\n\n"
        
        current_price = df['Close'].iloc[-1]
        result += f"Current Price: ${current_price:.2f}\n\n"
        
        signals = []
        
        # 1. RSI (Relative Strength Index)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        if len(df) >= 14:
            current_rsi = df['RSI'].iloc[-1]
            prev_rsi = df['RSI'].iloc[-2]
            
            result += f"📊 RSI (14-period): {current_rsi:.1f}\n"
            result += "-" * 80 + "\n"
            
            if current_rsi < 30:
                result += "Status: OVERSOLD - Potential buying opportunity\n"
                signals.append(('BUY', 'RSI Oversold', 'Medium'))
            elif current_rsi > 70:
                result += "Status: OVERBOUGHT - Potential selling opportunity\n"
                signals.append(('SELL', 'RSI Overbought', 'Medium'))
            elif 40 < current_rsi < 60:
                result += "Status: Neutral - No extreme conditions\n"
            else:
                result += "Status: Normal range\n"
            
            # RSI divergence
            if prev_rsi < current_rsi and current_rsi > 50:
                result += "Trend: Rising momentum (bullish)\n"
            elif prev_rsi > current_rsi and current_rsi < 50:
                result += "Trend: Falling momentum (bearish)\n"
            
            result += "\n"
        
        # 2. MACD (Moving Average Convergence Divergence)
        exp1 = df['Close'].ewm(span=12, adjust=False).mean()
        exp2 = df['Close'].ewm(span=26, adjust=False).mean()
        df['MACD'] = exp1 - exp2
        df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        df['Histogram'] = df['MACD'] - df['Signal']
        
        if len(df) >= 26:
            current_macd = df['MACD'].iloc[-1]
            current_signal = df['Signal'].iloc[-1]
            current_histogram = df['Histogram'].iloc[-1]
            prev_histogram = df['Histogram'].iloc[-2]
            
            result += f"📈 MACD:\n"
            result += "-" * 80 + "\n"
            result += f"MACD Line: {current_macd:.2f}\n"
            result += f"Signal Line: {current_signal:.2f}\n"
            result += f"Histogram: {current_histogram:.2f}\n"
            
            # MACD crossover
            if prev_histogram < 0 and current_histogram > 0:
                result += "Signal: BULLISH CROSSOVER - MACD crossed above Signal\n"
                signals.append(('BUY', 'MACD Bullish Cross', 'High'))
            elif prev_histogram > 0 and current_histogram < 0:
                result += "Signal: BEARISH CROSSOVER - MACD crossed below Signal\n"
                signals.append(('SELL', 'MACD Bearish Cross', 'High'))
            elif current_histogram > 0:
                result += "Signal: Bullish (MACD above Signal)\n"
            else:
                result += "Signal: Bearish (MACD below Signal)\n"
            
            result += "\n"
        
        # 3. Stochastic Oscillator
        low_14 = df['Low'].rolling(window=14).min()
        high_14 = df['High'].rolling(window=14).max()
        df['%K'] = 100 * ((df['Close'] - low_14) / (high_14 - low_14))
        df['%D'] = df['%K'].rolling(window=3).mean()
        
        if len(df) >= 14:
            current_k = df['%K'].iloc[-1]
            current_d = df['%D'].iloc[-1]
            prev_k = df['%K'].iloc[-2]
            prev_d = df['%D'].iloc[-2]
            
            result += f"📊 Stochastic Oscillator:\n"
            result += "-" * 80 + "\n"
            result += f"%K: {current_k:.1f}\n"
            result += f"%D: {current_d:.1f}\n"
            
            if current_k < 20 and current_d < 20:
                result += "Status: OVERSOLD - Potential reversal up\n"
                signals.append(('BUY', 'Stochastic Oversold', 'Low'))
            elif current_k > 80 and current_d > 80:
                result += "Status: OVERBOUGHT - Potential reversal down\n"
                signals.append(('SELL', 'Stochastic Overbought', 'Low'))
            else:
                result += "Status: Normal range\n"
            
            # Stochastic crossover
            if prev_k < prev_d and current_k > current_d and current_k < 50:
                result += "Signal: Bullish crossover in oversold zone\n"
                signals.append(('BUY', 'Stochastic Bullish Cross', 'Medium'))
            elif prev_k > prev_d and current_k < current_d and current_k > 50:
                result += "Signal: Bearish crossover in overbought zone\n"
                signals.append(('SELL', 'Stochastic Bearish Cross', 'Medium'))
            
            result += "\n"
        
        # 4. Summary of signals
        result += f"🎯 Trading Signals Summary:\n"
        result += "=" * 80 + "\n"
        
        if signals:
            buy_signals = [s for s in signals if s[0] == 'BUY']
            sell_signals = [s for s in signals if s[0] == 'SELL']
            
            result += f"\n🟢 BUY Signals ({len(buy_signals)}):\n"
            for _, reason, confidence in buy_signals:
                result += f"   • {reason} (Confidence: {confidence})\n"
            
            result += f"\n🔴 SELL Signals ({len(sell_signals)}):\n"
            for _, reason, confidence in sell_signals:
                result += f"   • {reason} (Confidence: {confidence})\n"
            
            # Overall recommendation
            result += f"\n💡 Overall Momentum:\n"
            if len(buy_signals) > len(sell_signals):
                result += "   → BULLISH - Multiple buy signals detected\n"
            elif len(sell_signals) > len(buy_signals):
                result += "   → BEARISH - Multiple sell signals detected\n"
            else:
                result += "   → MIXED - Conflicting signals, wait for clarity\n"
        else:
            result += "No strong signals detected. Market in equilibrium.\n"
        
        return result
        
    except Exception as e:
        return f"Error calculating momentum indicators for {symbol}: {str(e)}"


if __name__ == "__main__":
    # Test the tools
    print("Testing Pattern Tools...\n")
    
    # Test 1: Chart patterns
    print(get_chart_patterns.invoke({"symbol": "NVDA", "lookback_days": 60}))
    print("\n" + "="*80 + "\n")
    
    # Test 2: Breakout analysis
    print(get_breakout_analysis.invoke({"symbol": "NVDA", "lookback_days": 90}))
    print("\n" + "="*80 + "\n")
    
    # Test 3: Momentum indicators
    print(get_momentum_indicators.invoke({"symbol": "NVDA", "lookback_days": 60}))
