"""Tests for trading logic"""

import logging
from trading import TradingEngine, OrderManager
from config import Settings

logger = logging.getLogger(__name__)


def test_trading_engine():
    """Test trading engine"""
    print("\n=== Testing Trading Engine ===")
    
    print("Test 1: Initialize trading engine...")
    try:
        engine = TradingEngine()
        print(f"✓ Trading engine initialized")
        print(f"  Probability threshold: {engine.probability_threshold}")
        print(f"  Order size: {engine.order_size}")
    except Exception as e:
        print(f"✗ Failed to initialize trading engine: {e}")
        return
    
    # Test 2: Check AI clients
    print("\nTest 2: Check AI clients...")
    if engine.ai_clients:
        print(f"✓ {len(engine.ai_clients)} AI clients configured:")
        for name in engine.ai_clients:
            print(f"  - {name}")
    else:
        print("⚠ No AI clients configured")
    
    # Test 3: Test probability voting decision
    print("\nTest 3: Test order placement decision logic...")
    
    test_results = [
        {
            "yes_probability": {"mean": 92, "std_dev": 5},
            "no_probability": {"mean": 8, "std_dev": 5},
            "expected": True
        },
        {
            "yes_probability": {"mean": 75, "std_dev": 5},
            "no_probability": {"mean": 25, "std_dev": 5},
            "expected": False
        },
        {
            "yes_probability": {"mean": 92, "std_dev": 20},
            "no_probability": {"mean": 8, "std_dev": 20},
            "expected": False  # High disagreement
        }
    ]
    
    for i, test_case in enumerate(test_results):
        result = {
            "yes_probability": test_case["yes_probability"],
            "no_probability": test_case["no_probability"]
        }
        should_trade = engine.should_place_order(result, "BUY")
        status = "✓" if should_trade == test_case["expected"] else "✗"
        print(f"  {status} Test case {i+1}: {should_trade} (expected {test_case['expected']})")


def test_order_manager():
    """Test order manager"""
    print("\n=== Testing Order Manager ===")
    
    print("Test 1: Initialize order manager...")
    try:
        manager = OrderManager("test_orders.json")
        print("✓ Order manager initialized")
    except Exception as e:
        print(f"✗ Failed to initialize order manager: {e}")
        return
    
    # Test 2: Add order
    print("\nTest 2: Add order to history...")
    order = manager.add_order(
        order_id="TEST_ORDER_001",
        token_id="TOKEN_123",
        side="BUY",
        size=10,
        price=0.50,
        status="PENDING",
        reason="Test order"
    )
    if order:
        print(f"✓ Order added: {order['order_id']}")
    
    # Test 3: Update order status
    print("\nTest 3: Update order status...")
    updated = manager.update_order_status("TEST_ORDER_001", "FILLED")
    if updated:
        print("✓ Order status updated to FILLED")
    
    # Test 4: Get statistics
    print("\nTest 4: Get trading statistics...")
    stats = manager.get_statistics()
    print(f"✓ Statistics retrieved:")
    print(f"  Total orders: {stats['total_orders']}")
    print(f"  Buy orders: {stats['buy_orders']}")
    print(f"  Filled orders: {stats['filled_orders']}")
    print(f"  Net position: {stats['net_position']}")


def test_configuration():
    """Test configuration"""
    print("\n=== Testing Configuration ===")
    
    print("Configuration loaded:")
    print(f"  Polymarket Host: {Settings.POLYMARKET_HOST}")
    print(f"  Chain ID: {Settings.POLYMARKET_CHAIN_ID}")
    print(f"  Probability Threshold: {Settings.PROBABILITY_THRESHOLD}")
    print(f"  Order Size: {Settings.ORDER_SIZE}")
    print(f"  Log Level: {Settings.LOG_LEVEL}")
    
    # Check API keys
    print("\nAPI Key Status:")
    keys_status = {
        "Polymarket": bool(Settings.PRIVATE_KEY and Settings.WALLET_ADDRESS),
        "DeepSeek": bool(Settings.DEEPSEEK_API_KEY),
        "OpenAI": bool(Settings.OPENAI_API_KEY),
        "Gemini": bool(Settings.GEMINI_API_KEY),
        "Grok": bool(Settings.GROK_API_KEY)
    }
    
    for api, configured in keys_status.items():
        status = "✓ Configured" if configured else "✗ Not configured"
        print(f"  {api}: {status}")


def test_trading():
    """Run all trading logic tests"""
    print("\n" + "="*50)
    print("TRADING LOGIC TESTS")
    print("="*50)
    
    test_configuration()
    test_trading_engine()
    test_order_manager()
    
    print("\n" + "="*50)
    print("TESTS COMPLETED")
    print("="*50)


if __name__ == "__main__":
    test_trading()
