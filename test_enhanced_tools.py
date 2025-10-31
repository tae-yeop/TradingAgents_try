"""
Test the enhanced specialized tools for each trader type.
Tests all 9 new tools individually.
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table


console = Console()


def test_intraday_tools():
    """Test short-term intraday tools."""
    console.print("\n[bold cyan]Testing Intraday Tools (Short-Term)[/bold cyan]")
    console.print("=" * 80)
    
    from tradingagents.agents.utils.intraday_tools import (
        get_intraday_data,
        get_volume_profile,
        get_support_resistance,
    )
    
    symbol = "NVDA"
    
    # Test 1: Intraday data
    console.print(f"\n[yellow]1. Testing get_intraday_data({symbol})[/yellow]")
    try:
        result = get_intraday_data.invoke({"symbol": symbol, "interval": "15m", "days": 2})
        console.print(Panel(result[:500] + "...", title="Intraday Data Sample", border_style="green"))
        console.print("✅ get_intraday_data working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    
    # Test 2: Volume profile
    console.print(f"\n[yellow]2. Testing get_volume_profile({symbol})[/yellow]")
    try:
        result = get_volume_profile.invoke({"symbol": symbol, "days": 5})
        console.print(Panel(result[:500] + "...", title="Volume Profile Sample", border_style="green"))
        console.print("✅ get_volume_profile working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    
    # Test 3: Support/Resistance
    console.print(f"\n[yellow]3. Testing get_support_resistance({symbol})[/yellow]")
    try:
        result = get_support_resistance.invoke({"symbol": symbol, "lookback_days": 30})
        console.print(Panel(result[:500] + "...", title="Support/Resistance Sample", border_style="green"))
        console.print("✅ get_support_resistance working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")


def test_pattern_tools():
    """Test swing trading pattern tools."""
    console.print("\n\n[bold cyan]Testing Pattern Tools (Swing)[/bold cyan]")
    console.print("=" * 80)
    
    from tradingagents.agents.utils.pattern_tools import (
        get_chart_patterns,
        get_breakout_analysis,
        get_momentum_indicators,
    )
    
    symbol = "NVDA"
    
    # Test 1: Chart patterns
    console.print(f"\n[yellow]1. Testing get_chart_patterns({symbol})[/yellow]")
    try:
        result = get_chart_patterns.invoke({"symbol": symbol, "lookback_days": 60})
        console.print(Panel(result[:500] + "...", title="Chart Patterns Sample", border_style="green"))
        console.print("✅ get_chart_patterns working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    
    # Test 2: Breakout analysis
    console.print(f"\n[yellow]2. Testing get_breakout_analysis({symbol})[/yellow]")
    try:
        result = get_breakout_analysis.invoke({"symbol": symbol, "lookback_days": 90})
        console.print(Panel(result[:500] + "...", title="Breakout Analysis Sample", border_style="green"))
        console.print("✅ get_breakout_analysis working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    
    # Test 3: Momentum indicators
    console.print(f"\n[yellow]3. Testing get_momentum_indicators({symbol})[/yellow]")
    try:
        result = get_momentum_indicators.invoke({"symbol": symbol, "lookback_days": 60})
        console.print(Panel(result[:500] + "...", title="Momentum Indicators Sample", border_style="green"))
        console.print("✅ get_momentum_indicators working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")


def test_fundamental_tools():
    """Test long-term fundamental tools."""
    console.print("\n\n[bold cyan]Testing Fundamental Tools (Long-Term)[/bold cyan]")
    console.print("=" * 80)
    
    from tradingagents.agents.utils.fundamental_tools import (
        get_fundamental_metrics,
        get_industry_analysis,
        get_macro_indicators,
    )
    
    symbol = "NVDA"
    
    # Test 1: Fundamental metrics
    console.print(f"\n[yellow]1. Testing get_fundamental_metrics({symbol})[/yellow]")
    try:
        result = get_fundamental_metrics.invoke({"symbol": symbol})
        console.print(Panel(result[:500] + "...", title="Fundamental Metrics Sample", border_style="green"))
        console.print("✅ get_fundamental_metrics working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    
    # Test 2: Industry analysis
    console.print(f"\n[yellow]2. Testing get_industry_analysis({symbol})[/yellow]")
    try:
        result = get_industry_analysis.invoke({"symbol": symbol})
        console.print(Panel(result[:500] + "...", title="Industry Analysis Sample", border_style="green"))
        console.print("✅ get_industry_analysis working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    
    # Test 3: Macro indicators
    console.print(f"\n[yellow]3. Testing get_macro_indicators()[/yellow]")
    try:
        result = get_macro_indicators.invoke({})
        console.print(Panel(result[:500] + "...", title="Macro Indicators Sample", border_style="green"))
        console.print("✅ get_macro_indicators working")
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")


def display_summary():
    """Display tool summary."""
    console.print("\n\n[bold green]🎯 Enhanced Tools Summary[/bold green]")
    console.print("=" * 80)
    
    table = Table(title="Tool Specialization by Trader", show_header=True)
    table.add_column("Trader Type", style="cyan", width=20)
    table.add_column("Tools", style="green", width=40)
    table.add_column("Purpose", style="yellow", width=30)
    
    table.add_row(
        "Short-Term",
        "• get_intraday_data\n• get_volume_profile\n• get_support_resistance",
        "Precise entry/exit timing\nHigh-volume price zones\nKey support/resistance"
    )
    
    table.add_row(
        "Swing",
        "• get_chart_patterns\n• get_breakout_analysis\n• get_momentum_indicators",
        "Pattern recognition\nBreakout detection\nEntry/exit signals"
    )
    
    table.add_row(
        "Long-Term",
        "• get_fundamental_metrics\n• get_industry_analysis\n• get_macro_indicators",
        "Valuation analysis\nCompetitive position\nEconomic environment"
    )
    
    console.print(table)
    
    console.print("\n[bold]Benefits:[/bold]")
    console.print("  ✓ Each trader gets timeframe-specific data")
    console.print("  ✓ More precise entry/exit recommendations")
    console.print("  ✓ Better quality strategies")
    console.print("  ✓ Tools called automatically by LLM when needed")


if __name__ == "__main__":
    console.print("[bold magenta]Enhanced Tools Test Suite[/bold magenta]")
    console.print("[dim]Testing all 9 specialized tools across 3 timeframes[/dim]\n")
    
    try:
        # Test each category
        test_intraday_tools()
        test_pattern_tools()
        test_fundamental_tools()
        
        # Summary
        display_summary()
        
        console.print("\n[bold green]✅ All tool tests completed![/bold green]")
        console.print("\n[bold cyan]Next Step:[/bold cyan] Run real analysis to see traders use these tools:")
        console.print("[dim]  python3 cli/main.py analyze[/dim]")
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Test failed: {e}[/bold red]")
        raise
