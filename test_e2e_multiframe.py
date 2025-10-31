#!/usr/bin/env python3
"""
End-to-End Test for Multi-Timeframe Trading System
Tests the full TradingAgentsGraph with all components integrated.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.columns import Columns

console = Console()


def test_full_workflow(ticker="NVDA", analysis_date=None):
    """
    Test the complete workflow with multi-timeframe strategies.
    
    Args:
        ticker: Stock symbol to analyze
        analysis_date: Date for analysis (default: today)
    """
    if analysis_date is None:
        analysis_date = datetime.now().strftime("%Y-%m-%d")
    
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        f"[bold green]End-to-End Multi-Timeframe Trading System Test[/bold green]\n"
        f"Ticker: {ticker}\n"
        f"Date: {analysis_date}",
        border_style="cyan"
    ))
    console.print("="*80 + "\n")
    
    # Create config
    config = DEFAULT_CONFIG.copy()
    config["max_debate_rounds"] = 1  # Reduce for faster testing
    config["max_risk_discuss_rounds"] = 1
    
    console.print("📋 [yellow]Configuration:[/yellow]")
    console.print(f"  - Model: {config['quick_think_llm']}")
    console.print(f"  - Research depth: {config['max_debate_rounds']} rounds")
    console.print(f"  - Selected analysts: Market, News, Fundamentals")
    console.print()
    
    # Initialize graph with selected analysts
    console.print("🔧 [yellow]Initializing TradingAgentsGraph...[/yellow]")
    selected_analysts = ["market", "news", "fundamentals"]
    
    try:
        graph = TradingAgentsGraph(
            selected_analysts=selected_analysts,
            debug=False,  # Set to True to see detailed messages
            config=config
        )
        console.print("✅ [green]Graph initialized successfully![/green]\n")
    except Exception as e:
        console.print(f"❌ [red]Failed to initialize graph: {e}[/red]")
        return False
    
    # Run analysis
    console.print(f"🚀 [yellow]Running analysis for {ticker}...[/yellow]")
    console.print("[dim]This may take 1-2 minutes...[/dim]\n")
    
    try:
        final_state, decision = graph.propagate(ticker, analysis_date)
        console.print("✅ [green]Analysis completed![/green]\n")
    except Exception as e:
        console.print(f"❌ [red]Analysis failed: {e}[/red]")
        import traceback
        traceback.print_exc()
        return False
    
    # Display results
    console.print("="*80)
    console.print("[bold cyan]RESULTS:[/bold cyan]\n")
    
    # 1. Analyst Reports (brief)
    console.print("📊 [yellow]I. Analyst Team Reports:[/yellow]")
    if final_state.get("market_report"):
        console.print(f"  ✅ Market Analyst: {len(final_state['market_report'])} chars")
    if final_state.get("news_report"):
        console.print(f"  ✅ News Analyst: {len(final_state['news_report'])} chars")
    if final_state.get("fundamentals_report"):
        console.print(f"  ✅ Fundamentals Analyst: {len(final_state['fundamentals_report'])} chars")
    console.print()
    
    # 2. Research Team
    console.print("🔍 [yellow]II. Research Team:[/yellow]")
    debate_state = final_state.get("investment_debate_state", {})
    if debate_state.get("judge_decision"):
        console.print(f"  ✅ Research Manager Decision: {len(debate_state['judge_decision'])} chars")
    console.print()
    
    # 3. Multi-Timeframe Strategies (MAIN FOCUS)
    console.print("🎯 [bold yellow]III. Multi-Timeframe Strategy Team:[/bold yellow]\n")
    
    strategy_panels = []
    
    if final_state.get("short_strategy"):
        short_preview = final_state["short_strategy"][:300] + "..." if len(final_state["short_strategy"]) > 300 else final_state["short_strategy"]
        strategy_panels.append(
            Panel(
                Markdown(short_preview),
                title="[bold green]Short-Term (1-7 days)[/bold green]",
                border_style="green",
                padding=(1, 2),
            )
        )
        console.print(f"  ✅ Short-Term Strategy: {len(final_state['short_strategy'])} chars")
    else:
        console.print("  ⚠️  Short-Term Strategy: NOT FOUND")
    
    if final_state.get("swing_strategy"):
        swing_preview = final_state["swing_strategy"][:300] + "..." if len(final_state["swing_strategy"]) > 300 else final_state["swing_strategy"]
        strategy_panels.append(
            Panel(
                Markdown(swing_preview),
                title="[bold yellow]Swing (1 week - 2 months)[/bold yellow]",
                border_style="yellow",
                padding=(1, 2),
            )
        )
        console.print(f"  ✅ Swing Strategy: {len(final_state['swing_strategy'])} chars")
    else:
        console.print("  ⚠️  Swing Strategy: NOT FOUND")
    
    if final_state.get("long_strategy"):
        long_preview = final_state["long_strategy"][:300] + "..." if len(final_state["long_strategy"]) > 300 else final_state["long_strategy"]
        strategy_panels.append(
            Panel(
                Markdown(long_preview),
                title="[bold blue]Long-Term (3+ months)[/bold blue]",
                border_style="blue",
                padding=(1, 2),
            )
        )
        console.print(f"  ✅ Long-Term Strategy: {len(final_state['long_strategy'])} chars")
    else:
        console.print("  ⚠️  Long-Term Strategy: NOT FOUND")
    
    console.print()
    
    if strategy_panels:
        console.print(Panel(
            Columns(strategy_panels, equal=True, expand=True),
            title="Multi-Timeframe Strategies Preview",
            border_style="cyan"
        ))
        console.print()
    
    # 4. Unified Strategy
    if final_state.get("unified_strategy"):
        console.print("🎯 [bold magenta]Unified Strategy Recommendation:[/bold magenta]")
        console.print(f"  ✅ Coordinator: {len(final_state['unified_strategy'])} chars")
        unified_preview = final_state["unified_strategy"][:500] + "..." if len(final_state["unified_strategy"]) > 500 else final_state["unified_strategy"]
        console.print(Panel(
            Markdown(unified_preview),
            title="Strategy Coordinator Output",
            border_style="magenta"
        ))
        console.print()
    else:
        console.print("  ⚠️  Unified Strategy: NOT FOUND\n")
    
    # 5. Original Trader
    console.print("💼 [yellow]IV. Trading Team:[/yellow]")
    if final_state.get("trader_investment_plan"):
        console.print(f"  ✅ Trader Plan: {len(final_state['trader_investment_plan'])} chars")
    console.print()
    
    # 6. Final Decision
    console.print("🏁 [yellow]V. Final Decision:[/yellow]")
    console.print(f"  Decision: [bold]{decision}[/bold]")
    if final_state.get("final_trade_decision"):
        console.print(f"  Full decision: {len(final_state['final_trade_decision'])} chars")
    console.print()
    
    # Validation
    console.print("="*80)
    console.print("📋 [bold yellow]VALIDATION SUMMARY:[/bold yellow]\n")
    
    checks = {
        "Market Report": bool(final_state.get("market_report")),
        "News Report": bool(final_state.get("news_report")),
        "Fundamentals Report": bool(final_state.get("fundamentals_report")),
        "Research Decision": bool(final_state.get("investment_debate_state", {}).get("judge_decision")),
        "Short-Term Strategy": bool(final_state.get("short_strategy")),
        "Swing Strategy": bool(final_state.get("swing_strategy")),
        "Long-Term Strategy": bool(final_state.get("long_strategy")),
        "Unified Strategy": bool(final_state.get("unified_strategy")),
        "Trader Plan": bool(final_state.get("trader_investment_plan")),
        "Final Decision": bool(final_state.get("final_trade_decision")),
    }
    
    passed = sum(checks.values())
    total = len(checks)
    
    for check, result in checks.items():
        icon = "✅" if result else "❌"
        console.print(f"  {icon} {check}")
    
    console.print()
    console.print(f"[bold]Passed: {passed}/{total}[/bold]")
    
    if passed == total:
        console.print("\n🎉 [bold green]ALL CHECKS PASSED![/bold green]")
        console.print("\n💡 [dim]Check the full output in:[/dim]")
        console.print(f"   eval_results/{ticker}/TradingAgentsStrategy_logs/full_states_log_{analysis_date}.json")
        return True
    else:
        console.print("\n⚠️  [bold yellow]Some checks failed. Review the output above.[/bold yellow]")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="E2E test for multi-timeframe trading system")
    parser.add_argument("--ticker", default="NVDA", help="Stock ticker to analyze")
    parser.add_argument("--date", default=None, help="Analysis date (YYYY-MM-DD)")
    
    args = parser.parse_args()
    
    success = test_full_workflow(args.ticker, args.date)
    
    sys.exit(0 if success else 1)
