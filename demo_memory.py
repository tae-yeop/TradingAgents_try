#!/usr/bin/env python3
"""
Quick demo of memory usage in TradingAgents
"""

from tradingagents.agents.utils.memory import FinancialSituationMemory
from tradingagents.default_config import DEFAULT_CONFIG
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

def demo_memory_usage():
    """Demonstrate how memory is used in practice"""
    
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold cyan]TradingAgents Memory Demo[/bold cyan]\n"
        "Showing how memory works in real trading scenarios",
        border_style="cyan"
    ))
    console.print("="*80 + "\n")
    
    config = DEFAULT_CONFIG.copy()
    
    # Simulate Short-Term Trader memory
    console.print("📊 [bold yellow]Scenario 1: Short-Term Trader Learning[/bold yellow]")
    console.print("-" * 80)
    
    short_memory = FinancialSituationMemory("short_term_trader_memory", config)
    
    # Add some realistic short-term trading experiences
    short_experiences = [
        (
            "NVDA breakout at $455 with 2x volume, RSI 68, MACD bullish cross",
            "Quick entry $455, target $465 (2 days), stop $450. Result: +$10 (+2.2%)"
        ),
        (
            "AAPL resistance at $180, volume declining, RSI 75 overbought",
            "Avoid entry, wait for pullback to $175. Saved from -3% drop"
        ),
        (
            "TSLA support bounce at $240, high volume, hammer candle",
            "Entry $242, target $250 (3 days), stop $238. Result: +$8 (+3.3%)"
        ),
    ]
    
    console.print(f"Adding {len(short_experiences)} short-term experiences...")
    short_memory.add_situations(short_experiences)
    
    stats = short_memory.get_memory_stats()
    console.print(f"✅ Total short-term memories: [green]{stats['total_memories']}[/green]")
    console.print()
    
    # Query similar situation
    console.print("🔍 [bold]Current Situation:[/bold]")
    current = "NVDA breaking out at $460 with strong volume, RSI 70"
    console.print(f"   {current}")
    console.print()
    
    console.print("💡 [bold]Searching past similar situations...[/bold]")
    results = short_memory.get_memories(current, n_matches=2)
    
    for i, result in enumerate(results, 1):
        console.print(f"\n[yellow]Past Experience {i}:[/yellow]")
        console.print(f"  📈 Similarity: [green]{result['similarity_score']:.1%}[/green]")
        console.print(f"  📝 Past situation: [dim]{result['matched_situation']}[/dim]")
        console.print(f"  💰 Past outcome: [cyan]{result['recommendation']}[/cyan]")
    
    console.print("\n" + "-" * 80)
    console.print("✨ [bold green]LLM receives these past experiences as context[/bold green]")
    console.print("   This helps make better decisions based on similar past scenarios!")
    console.print()
    
    # Show all timeframe memories
    console.print("\n📊 [bold yellow]All Timeframe Memory Status[/bold yellow]")
    console.print("-" * 80)
    
    timeframes = {
        "short_term_trader_memory": "Short-Term (1-7 days)",
        "swing_trader_memory": "Swing (1w-2m)",
        "long_term_trader_memory": "Long-Term (3+m)",
    }
    
    table = Table(show_header=True, title="Memory Collections")
    table.add_column("Timeframe", style="cyan")
    table.add_column("Collection", style="green")
    table.add_column("Memories", style="yellow", justify="right")
    
    for name, desc in timeframes.items():
        mem = FinancialSituationMemory(name, config)
        stats = mem.get_memory_stats()
        table.add_row(desc, name, str(stats['total_memories']))
    
    console.print(table)
    console.print()
    
    # Storage info
    import os
    storage_size = 0
    if os.path.exists("./data/chromadb"):
        for dirpath, dirnames, filenames in os.walk("./data/chromadb"):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                storage_size += os.path.getsize(fp)
    
    console.print(f"💾 Storage used: [cyan]{storage_size / 1024:.1f} KB[/cyan]")
    console.print(f"📂 Location: [dim]{config['memory_path']}[/dim]")
    console.print()
    
    # Usage tips
    console.print("💡 [bold yellow]How Memory Improves Trading:[/bold yellow]")
    console.print("-" * 80)
    tips = [
        "✅ Remembers successful entry/exit strategies",
        "✅ Avoids repeating past mistakes",
        "✅ Learns timeframe-specific patterns",
        "✅ Provides context to LLM for better decisions",
        "✅ Accumulates expertise over time",
    ]
    for tip in tips:
        console.print(f"   {tip}")
    
    console.print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    demo_memory_usage()
