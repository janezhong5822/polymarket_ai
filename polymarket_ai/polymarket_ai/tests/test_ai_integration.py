"""Tests for AI integration"""

import logging
from ai import PromptGenerator, ProbabilityVoter
from config import Settings

logger = logging.getLogger(__name__)


def test_prompt_generator():
    """Test prompt generation"""
    print("\n=== Testing Prompt Generator ===")
    
    # Test 1: Basic prediction prompt
    print("Test 1: Generate prediction prompt...")
    prompt = PromptGenerator.generate_prediction_prompt(
        title="Will Bitcoin reach $100k by 2025?",
        description="Bitcoin price prediction for end of 2025"
    )
    if "YES" in prompt and "NO" in prompt and "JSON" in prompt:
        print("✓ Prediction prompt generated successfully")
        print(f"  Prompt length: {len(prompt)} characters")
    else:
        print("✗ Prediction prompt generation failed")
    
    # Test 2: Risk assessment prompt
    print("\nTest 2: Generate risk assessment prompt...")
    prompt = PromptGenerator.generate_risk_assessment_prompt(
        title="Will Bitcoin reach $100k by 2025?",
        current_prices={"Yes": 0.65, "No": 0.35}
    )
    if "risk" in prompt.lower() and "JSON" in prompt:
        print("✓ Risk assessment prompt generated successfully")
    else:
        print("✗ Risk assessment prompt generation failed")


def test_probability_voter():
    """Test probability voting"""
    print("\n=== Testing Probability Voter ===")
    
    # Test 1: Extract probability
    print("Test 1: Extract probability from response...")
    test_data = {
        "analysis": "Bitcoin likely to reach $100k",
        "yes_probability": 75,
        "no_probability": 25
    }
    
    yes_prob = ProbabilityVoter.extract_probability(test_data, "yes_probability")
    if yes_prob == 75:
        print(f"✓ Extracted YES probability: {yes_prob}%")
    else:
        print("✗ Failed to extract probability")
    
    # Test 2: Vote on multiple predictions
    print("\nTest 2: Vote on multiple AI predictions...")
    predictions = [
        {
            "analysis": "Bullish",
            "yes_probability": 80,
            "no_probability": 20
        },
        {
            "analysis": "Bullish",
            "yes_probability": 75,
            "no_probability": 25
        },
        {
            "analysis": "Neutral",
            "yes_probability": 60,
            "no_probability": 40
        }
    ]
    
    voting_result = ProbabilityVoter.vote_probabilities(predictions)
    if "yes_probability" in voting_result:
        yes_stats = voting_result["yes_probability"]
        print(f"✓ Voting completed")
        print(f"  Mean YES probability: {yes_stats['mean']}%")
        print(f"  Range: {yes_stats['min']}% - {yes_stats['max']}%")
        print(f"  Std Dev: {yes_stats['std_dev']}%")
        
        # Test 3: Get consensus
        consensus = ProbabilityVoter.get_consensus_probability(voting_result)
        print(f"  Consensus YES probability: {consensus}%")
        
        # Test 4: Check confidence
        is_confident = ProbabilityVoter.is_confident_prediction(voting_result)
        print(f"  High confidence: {is_confident}")
    else:
        print("✗ Voting failed")


def test_ai_clients():
    """Test AI clients configuration"""
    print("\n=== Testing AI Clients Configuration ===")
    
    providers = Settings.get_ai_providers()
    
    if not providers:
        print("⚠ No AI providers configured")
        print("  Configure API keys in .env file:")
        print("    - DEEPSEEK_API_KEY")
        print("    - OPENAI_API_KEY")
        print("    - GEMINI_API_KEY")
        print("    - GROK_API_KEY")
        return
    
    print(f"✓ Found {len(providers)} configured AI providers:")
    for provider, config in providers.items():
        print(f"  - {provider.upper()}: {config['model']}")


def test_ai():
    """Run all AI integration tests"""
    print("\n" + "="*50)
    print("AI INTEGRATION TESTS")
    print("="*50)
    
    test_prompt_generator()
    test_probability_voter()
    test_ai_clients()
    
    print("\n" + "="*50)
    print("TESTS COMPLETED")
    print("="*50)


if __name__ == "__main__":
    test_ai()
