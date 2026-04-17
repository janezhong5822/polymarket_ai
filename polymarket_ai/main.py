"""Main application module"""

import logging
import os
from typing import List

import yaml

from config import Settings
from utils import setup_logger, ExceptionHandler
from polymarket import GammaClient
from trading import TradingEngine, OrderManager
from ai import PromptGenerator
from ui.event_list_manager import EventListManager

# Setup logging
setup_logger()
logger = logging.getLogger(__name__)


def _select_event_and_token(gamma_client: GammaClient, limit: int = 5):
    """Select an event and token from active events."""
    events = gamma_client.get_events_ending_soon(
        days=Settings.EVENT_ENDING_SOON_DAYS,
        limit=limit
    )
    if not events:
        print("⚠ No ending-soon events found")
        return None, None, None, None

    print(f"\n✓ Found {len(events)} ending-soon events:\n")
    for i, event in enumerate(events, 1):
        print(f"{i}. {event.title}")

    try:
        choice = input("Select event number (default 1): ").strip()
        index = int(choice) if choice else 1
        event = events[index - 1]
    except (ValueError, IndexError):
        print("Invalid selection, defaulting to 1")
        event = events[0]

    if not event.markets:
        print("⚠ Selected event has no markets")
        return event, None, None, None

    print("\nMarkets:")
    for i, market in enumerate(event.markets, 1):
        print(f"{i}. {market.question}")
        print(f"   Outcomes: {market.outcomes}")
        print(f"   Prices: {market.outcomePrices}")

    try:
        market_choice = input("Select market number (default 1): ").strip()
        market_index = int(market_choice) if market_choice else 1
        market = event.markets[market_index - 1]
    except (ValueError, IndexError):
        print("Invalid selection, defaulting to 1")
        market = event.markets[0]

    if not market.clobTokenIds:
        print("⚠ Selected market has no token IDs")
        return event, None, market, None

    outcome_label = None
    token_id = None
    if market.outcomes and len(market.outcomes) == len(market.clobTokenIds):
        print("\nOutcomes:")
        for i, outcome in enumerate(market.outcomes, 1):
            print(f"{i}. {outcome}")
        try:
            outcome_choice = input("Select outcome number (default 1): ").strip()
            outcome_index = int(outcome_choice) if outcome_choice else 1
            token_id = market.clobTokenIds[outcome_index - 1]
            outcome_label = market.outcomes[outcome_index - 1]
        except (ValueError, IndexError):
            print("Invalid selection, defaulting to 1")
            token_id = market.clobTokenIds[0]
            outcome_label = market.outcomes[0]
    else:
        token_id = market.clobTokenIds[0]

    return event, token_id, market, outcome_label


def run_prediction_analysis(
    trading_engine: TradingEngine,
    event_title: str,
    description: str = ""
):
    """
    Run prediction analysis without placing an order
    
    Args:
        event_title: Event title/question
        token_id: Token ID to trade
        description: Event description
    """
    print(f"\n{'='*60}")
    print(f"ANALYSIS: {event_title}")
    print(f"{'='*60}")
    
    try:
        predictions = trading_engine.get_ai_predictions(event_title, description)
        if not predictions:
            print("\n⚠ No predictions received from any AI model")
            return

        voting_result = trading_engine.vote_on_predictions(predictions)

        print("\nAI Predictions:")
        for provider, result in predictions.items():
            yes_prob = result.get("yes_probability")
            no_prob = result.get("no_probability")
            print(f"- {provider}: YES={yes_prob} NO={no_prob}")

        yes_stats = voting_result.get("yes_probability", {})
        no_stats = voting_result.get("no_probability", {})
        print("\nVoting Summary:")
        print(f"  YES mean: {yes_stats.get('mean')} (std: {yes_stats.get('std_dev')})")
        print(f"  NO mean: {no_stats.get('mean')} (std: {no_stats.get('std_dev')})")
    
    except Exception as e:
        logger.error(f"Error during prediction analysis: {e}")
        ExceptionHandler.handle_api_error(e, "Prediction Analysis")


def view_trading_status(trading_engine: TradingEngine, order_manager: OrderManager):
    """View current trading status"""
    print(f"\n{'='*60}")
    print("TRADING STATUS")
    print(f"{'='*60}")
    
    try:
        # Get open orders
        open_orders = trading_engine.get_open_orders()
        print(f"\nOpen Orders: {len(open_orders)}")
        for order in open_orders[:5]:
            print(f"  - {order.get('orderId')}: {order.get('side')} {order.get('size')} @ {order.get('price')}")
        
        # Get statistics
        stats = order_manager.get_statistics()
        print(f"\nTrading Statistics:")
        print(f"  Total Orders: {stats['total_orders']}")
        print(f"  Buy Orders: {stats['buy_orders']}")
        print(f"  Sell Orders: {stats['sell_orders']}")
        print(f"  Filled Orders: {stats['filled_orders']}")
        print(f"  Net Position: ${stats['net_position']}")
    
    except Exception as e:
        logger.error(f"Error viewing trading status: {e}")


def handle_event_list(trading_engine: TradingEngine, gamma_client: GammaClient):
    """Display event list and allow AI analysis for selected events."""
    manager = EventListManager(trading_engine=trading_engine, gamma_client=gamma_client)
    events = manager.refresh_display(limit=10)

    if not events:
        print("⚠ No ending-soon events found")
        return

    while True:
        choice = input("Select event number to view/analyze (R=refresh, Enter=back): ").strip().lower()
        if not choice:
            return
        if choice == "r":
            events = manager.refresh_display(limit=10)
            continue
        if not choice.isdigit():
            print("Invalid option")
            continue

        index = int(choice)
        if index < 1 or index > len(events):
            print("Invalid event index")
            continue

        event = events[index - 1]
        analysis = manager.storage.get_analysis(event.id)
        if analysis:
            manager.show_analysis(analysis)
            rerun = input("Re-run AI analysis? (y/N): ").strip().lower()
            if rerun == "y":
                analysis = manager.trigger_ai_analysis(event)
                if analysis:
                    manager.show_analysis(analysis)
                else:
                    print("⚠ AI analysis failed")
        else:
            run_now = input("Run AI analysis now? (y/N): ").strip().lower()
            if run_now == "y":
                analysis = manager.trigger_ai_analysis(event)
                if analysis:
                    manager.show_analysis(analysis)
                else:
                    print("⚠ AI analysis failed")


def edit_prompt_templates():
    """Edit or reload AI prompt templates."""
    prompt_path = Settings._resolve_path(Settings.PROMPT_CONFIG_FILE)
    templates = Settings.load_prompt_templates()
    keys = list(templates.keys())

    print(f"Prompt config file: {prompt_path}")
    print("1. Reload templates from file")
    print("2. Edit a template in console")
    print("3. Back")
    choice = input("Select an option (1-3): ").strip()

    if choice == "1":
        PromptGenerator.reload_templates()
        print("✓ Templates reloaded")
        return

    if choice != "2":
        return

    if not keys:
        print("⚠ No templates found to edit")
        return

    print("Available templates:")
    for idx, key in enumerate(keys, 1):
        print(f"{idx}. {key}")

    selection = input("Select template number: ").strip()
    if not selection.isdigit():
        print("Invalid selection")
        return

    selected_idx = int(selection)
    if selected_idx < 1 or selected_idx > len(keys):
        print("Invalid selection")
        return

    key = keys[selected_idx - 1]
    print("Enter new template content. End with a single line: END")
    lines: List[str] = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    templates[key] = "\n".join(lines)
    with open(prompt_path, 'w', encoding='utf-8') as handle:
        yaml.safe_dump(templates, handle, allow_unicode=True, sort_keys=False)
    PromptGenerator.reload_templates()
    print("✓ Template updated")


def run_ai_code_review(trading_engine: TradingEngine):
    """Run AI code review using configured prompts and clients."""
    file_paths = [
        "main.py",
        os.path.join("config", "settings.py"),
        os.path.join("polymarket", "gamma_api.py"),
        os.path.join("polymarket", "models.py"),
        os.path.join("trading", "trading_engine.py"),
        os.path.join("ai", "ai_clients.py"),
        os.path.join("ai", "prompt_generator.py")
    ]
    code_excerpt = build_code_excerpt(file_paths, max_chars=12000)
    prompt = PromptGenerator.generate_code_review_prompt(code_excerpt)
    responses = trading_engine.get_ai_responses(prompt)

    if not responses:
        print("⚠ No AI responses received")
        return

    for provider, result in responses.items():
        print(f"\n[{provider}] Code Review")
        print(f"Summary: {result.get('summary', '-')}")
        improvements = result.get("improvements", [])
        if isinstance(improvements, list) and improvements:
            for item in improvements[:5]:
                area = item.get("area", "-") if isinstance(item, dict) else "-"
                issue = item.get("issue", "-") if isinstance(item, dict) else "-"
                fix = item.get("fix", "-") if isinstance(item, dict) else "-"
                print(f"- {area}: {issue} -> {fix}")


def build_code_excerpt(file_paths: List[str], max_chars: int = 8000) -> str:
    """Build a bounded code excerpt for AI review."""
    base_dir = os.path.abspath(os.path.dirname(__file__))
    chunks: List[str] = []
    total = 0

    for rel_path in file_paths:
        full_path = os.path.join(base_dir, rel_path)
        if not os.path.exists(full_path):
            continue
        try:
            with open(full_path, 'r', encoding='utf-8') as handle:
                content = handle.read()
        except OSError:
            continue

        header = f"\nFILE: {rel_path}\n"
        chunk = header + content
        if total + len(chunk) > max_chars:
            remaining = max_chars - total
            if remaining <= 0:
                break
            chunk = chunk[:remaining]
        chunks.append(chunk)
        total += len(chunk)
        if total >= max_chars:
            break

    return "\n".join(chunks)


def run_full_workflow(
    trading_engine: TradingEngine,
    order_manager: OrderManager,
    event_title: str,
    token_id: str,
    description: str = "",
    side: str = "BUY"
):
    """
    Run full workflow: AI analysis, voting, and optional order placement.
    """
    print(f"\n{'='*60}")
    print(f"WORKFLOW: {event_title}")
    print(f"{'='*60}")

    try:
        order_id = trading_engine.analyze_and_trade(
            event_title=event_title,
            token_id=token_id,
            description=description,
            side=side
        )

        if order_id:
            print("\n✓ Order placed successfully!")
            print(f"  Order ID: {order_id}")
            order_manager.add_order(
                order_id=order_id,
                token_id=token_id,
                side=side,
                size=trading_engine.order_size,
                price=0.50,
                reason="AI prediction"
            )
        else:
            print("\n⚠ No order placed (probability below threshold)")
    except Exception as e:
        logger.error(f"Error during full workflow: {e}")
        ExceptionHandler.handle_api_error(e, "Full Workflow")


def main():
    """Main application entry point"""
    print("\n" + "="*60)
    print("POLYMARKET AI AUTOMATED TRADING BOT")
    print("="*60)
    
    # Validate configuration
    if not Settings.validate():
        print("\n❌ Configuration validation failed!")
        print("Please configure your .env file with required settings.")
        return
    
    print("\n✓ Configuration validated")
    
    # Initialize components
    print("\nInitializing components...")
    try:
        trading_engine = TradingEngine()
        order_manager = OrderManager()
        gamma_client = GammaClient()
        print("✓ Components initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        ExceptionHandler.log_critical_error(e, "Component initialization")
        return

    while True:
        print("\n" + "-"*60)
        print("Main Menu")
        print("-"*60)
        auto_trade_status = "ENABLED" if Settings.ENABLE_AUTO_TRADING else "DISABLED"
        print(f"Auto Trading: {auto_trade_status}")
        print("1. Event list (ending soon)")
        print("2. AI prediction analysis")
        print("3. Full workflow (analyze + trade)")
        print("4. View trading status")
        print("5. Toggle auto trading")
        print("6. Edit AI prompt templates")
        print("7. AI code review")
        print("8. Exit")

        choice = input("Select an option (1-8): ").strip()

        if choice == "1":
            handle_event_list(trading_engine, gamma_client)
        elif choice == "2":
            event, _, _, _ = _select_event_and_token(gamma_client)
            if not event:
                continue
            run_prediction_analysis(
                trading_engine=trading_engine,
                event_title=event.title,
                description=event.description or ""
            )
        elif choice == "3":
            event, token_id, _, outcome_label = _select_event_and_token(gamma_client)
            if not event or not token_id:
                continue
            print(f"\nSelected outcome: {outcome_label or 'default'}")
            run_full_workflow(
                trading_engine=trading_engine,
                order_manager=order_manager,
                event_title=event.title,
                token_id=token_id,
                description=event.description or "",
                side="BUY"
            )
        elif choice == "4":
            view_trading_status(trading_engine, order_manager)
        elif choice == "5":
            Settings.ENABLE_AUTO_TRADING = not Settings.ENABLE_AUTO_TRADING
            status = "ENABLED" if Settings.ENABLE_AUTO_TRADING else "DISABLED"
            print(f"Auto trading set to {status}")
        elif choice == "6":
            edit_prompt_templates()
        elif choice == "7":
            run_ai_code_review(trading_engine)
        elif choice == "8":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please select 1-8.")


if __name__ == "__main__":
    main()
