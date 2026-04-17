"""Tests for Polymarket API integration"""

import logging
from polymarket import GammaClient, ClobClient

logger = logging.getLogger(__name__)


def test_gamma_api():
    """Test Gamma API client"""
    print("\n=== Testing Gamma API ===")
    
    client = GammaClient()
    
    # Test 1: Get active events
    print("Test 1: Fetching active events...")
    events = client.get_active_events(limit=5)
    if events:
        print(f"✓ Retrieved {len(events)} events")
        for event in events[:2]:
            print(f"  - {event.title} (ID: {event.id})")
    else:
        print("✗ Failed to retrieve events")
    
    # Test 2: Get markets
    print("\nTest 2: Fetching markets...")
    markets = client.get_markets(limit=3)
    if markets:
        print(f"✓ Retrieved {len(markets)} markets")
        for market in markets[:2]:
            print(f"  - {market.question} (ID: {market.id})")
            print(f"    Outcomes: {market.outcomes}")
            print(f"    Prices: {market.outcomePrices}")
    else:
        print("✗ Failed to retrieve markets")


def test_clob_client():
    """Test CLOB API client"""
    print("\n=== Testing CLOB API ===")
    
    try:
        client = ClobClient()
        
        # Test 1: Get market info
        print("Test 1: Get market info (requires valid token ID)")
        # Note: This would need a real token ID to work
        # market = client.get_market("some_token_id")
        # if market:
        #     print(f"✓ Retrieved market info")
        # else:
        #     print("✗ Failed to retrieve market info")
        
        # Test 2: Get order book
        print("Test 2: Get order book (requires valid token ID)")
        # orderbook = client.get_orderbook("some_token_id")
        # if orderbook:
        #     print(f"✓ Retrieved order book")
        # else:
        #     print("✗ Failed to retrieve order book")
        
        print("⚠ CLOB tests require valid token IDs and API credentials")
        
    except Exception as e:
        print(f"✗ CLOB client error: {e}")
        print("  Make sure py-clob-client is installed and API keys are configured")


def test_polymarket():
    """Run all Polymarket tests"""
    print("\n" + "="*50)
    print("POLYMARKET API INTEGRATION TESTS")
    print("="*50)
    
    test_gamma_api()
    test_clob_client()
    
    print("\n" + "="*50)
    print("TESTS COMPLETED")
    print("="*50)


if __name__ == "__main__":
    test_polymarket()
