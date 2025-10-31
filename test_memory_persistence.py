#!/usr/bin/env python3
"""
Test script to verify memory persistence functionality.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from tradingagents.agents.utils.memory import FinancialSituationMemory
from tradingagents.default_config import DEFAULT_CONFIG
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def test_memory_persistence():
    """Test that memories persist across sessions"""
    
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold cyan]Memory Persistence Test[/bold cyan]\n"
        "Testing that memories are saved to disk and persist across sessions",
        border_style="cyan"
    ))
    console.print("="*80 + "\n")
    
    config = DEFAULT_CONFIG.copy()
    memory_path = config["memory_path"]
    
    console.print(f"📂 [yellow]Memory storage path:[/yellow] {memory_path}")
    console.print()
    
    # Test 1: Create memory and add data
    console.print("🧪 [bold]Test 1: Creating memory and adding test data[/bold]")
    console.print("-" * 80)
    
    test_memory = FinancialSituationMemory("test_persistence_memory", config)
    
    # Add some test situations
    test_situations = [
        (
            "NVDA at $450 in AI boom, strong momentum, PE ratio 50, high volume",
            "Strong BUY - Momentum continues, entry $450, target $500, stop $430"
        ),
        (
            "AAPL at $180, iPhone sales declining, Services growing, PE ratio 28",
            "HOLD - Wait for better entry, watch Services revenue, support at $175"
        ),
        (
            "TSLA at $250, delivery miss, margin pressure, competition increasing",
            "Reduce position - Fundamentals weakening, exit $250, re-evaluate at $200"
        ),
    ]
    
    console.print(f"Adding {len(test_situations)} test situations...")
    test_memory.add_situations(test_situations)
    
    stats = test_memory.get_memory_stats()
    console.print(f"✅ [green]Added successfully![/green]")
    console.print(f"   Total memories: {stats['total_memories']}")
    console.print(f"   Storage type: {stats['storage_type']}")
    console.print()
    
    # Test 2: Query the memory
    console.print("🧪 [bold]Test 2: Querying similar situations[/bold]")
    console.print("-" * 80)
    
    query = "NVDA at $460, AI sector still strong, considering entry"
    console.print(f"Query: [cyan]{query}[/cyan]")
    console.print()
    
    results = test_memory.get_memories(query, n_matches=2)
    
    for i, result in enumerate(results, 1):
        console.print(f"[bold yellow]Match {i}:[/bold yellow]")
        console.print(f"  Similarity: [green]{result['similarity_score']:.1%}[/green]")
        console.print(f"  Situation: [dim]{result['matched_situation'][:80]}...[/dim]")
        console.print(f"  Recommendation: [cyan]{result['recommendation'][:80]}...[/cyan]")
        console.print()
    
    # Test 3: Check persistence - simulate new session
    console.print("🧪 [bold]Test 3: Simulating new session (persistence check)[/bold]")
    console.print("-" * 80)
    console.print("Creating new memory instance (simulating app restart)...")
    
    # Create new instance - should load existing data
    new_memory = FinancialSituationMemory("test_persistence_memory", config)
    
    new_stats = new_memory.get_memory_stats()
    console.print(f"✅ [green]Loaded successfully![/green]")
    console.print(f"   Total memories: {new_stats['total_memories']}")
    
    if new_stats['total_memories'] == stats['total_memories']:
        console.print("\n✅ [bold green]PERSISTENCE TEST PASSED![/bold green]")
        console.print("   Memories persisted across sessions correctly.")
    else:
        console.print("\n❌ [bold red]PERSISTENCE TEST FAILED![/bold red]")
        console.print(f"   Expected {stats['total_memories']}, got {new_stats['total_memories']}")
    
    console.print()
    
    # Test 4: Display all memory collections
    console.print("🧪 [bold]Test 4: Listing all memory collections[/bold]")
    console.print("-" * 80)
    
    import chromadb
    client = chromadb.PersistentClient(path=memory_path)
    collections = client.list_collections()
    
    if collections:
        table = Table(title="Memory Collections", show_header=True)
        table.add_column("Collection Name", style="cyan")
        table.add_column("Count", style="green", justify="right")
        
        for collection in collections:
            table.add_row(collection.name, str(collection.count()))
        
        console.print(table)
    else:
        console.print("   No collections found")
    
    console.print()
    
    # Cleanup option
    console.print("🧹 [bold]Cleanup Options[/bold]")
    console.print("-" * 80)
    console.print("To clear test memory:")
    console.print(f"   test_memory.clear_memory()")
    console.print()
    console.print("To delete all memories:")
    console.print(f"   rm -rf {memory_path}")
    console.print()
    
    return True


def test_multi_timeframe_memories():
    """Test creating separate memories for each timeframe"""
    
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold cyan]Multi-Timeframe Memory Test[/bold cyan]\n"
        "Creating separate memory collections for Short/Swing/Long traders",
        border_style="cyan"
    ))
    console.print("="*80 + "\n")
    
    config = DEFAULT_CONFIG.copy()
    
    # Create memories for each timeframe
    timeframes = {
        "short_term_trader_memory": "Short-Term (1-7 days)",
        "swing_trader_memory": "Swing (1 week - 2 months)",
        "long_term_trader_memory": "Long-Term (3+ months)",
    }
    
    console.print("Creating timeframe-specific memories...")
    console.print()
    
    memories = {}
    for name, description in timeframes.items():
        console.print(f"📝 Creating: [cyan]{name}[/cyan] - {description}")
        memory = FinancialSituationMemory(name, config)
        stats = memory.get_memory_stats()
        console.print(f"   Status: {stats['total_memories']} memories")
        memories[name] = memory
        console.print()
    
    console.print("✅ [green]All timeframe memories created successfully![/green]")
    console.print()
    
    # Display summary
    table = Table(title="Timeframe Memory Summary", show_header=True)
    table.add_column("Timeframe", style="cyan")
    table.add_column("Memory Name", style="green")
    table.add_column("Count", style="yellow", justify="right")
    
    for name, description in timeframes.items():
        stats = memories[name].get_memory_stats()
        table.add_row(description, name, str(stats['total_memories']))
    
    console.print(table)
    console.print()
    
    return True


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test memory persistence")
    parser.add_argument("--test", choices=["basic", "timeframe", "all"], default="all",
                       help="Which test to run")
    
    args = parser.parse_args()
    
    try:
        if args.test in ["basic", "all"]:
            test_memory_persistence()
        
        if args.test in ["timeframe", "all"]:
            test_multi_timeframe_memories()
        
        console.print("\n" + "="*80)
        console.print("🎉 [bold green]All tests completed![/bold green]")
        console.print("="*80 + "\n")
        
    except Exception as e:
        console.print(f"\n❌ [bold red]Test failed:[/bold red] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
