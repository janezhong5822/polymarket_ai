"""Trading engine for automated trading logic"""

import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from config import Settings
from polymarket import ClobClient, GammaClient
from ai import PromptGenerator, ProbabilityVoter, DeepSeekClient, OpenAIClient, GeminiClient, GrokClient

logger = logging.getLogger(__name__)


class TradingEngine:
    """Main trading engine coordinating AI predictions and order execution"""
    
    def __init__(self):
        """Initialize trading engine with clients"""
        self.clob_client = ClobClient()
        self.gamma_client = GammaClient()
        self.probability_threshold = Settings.PROBABILITY_THRESHOLD
        if self.probability_threshold <= 1:
            self.probability_threshold *= 100
        self.order_size = Settings.ORDER_SIZE
        
        # Initialize AI clients based on configuration
        self.ai_clients = {}
        self._initialize_ai_clients()
    
    def _initialize_ai_clients(self):
        """Initialize available AI clients"""
        try:
            if Settings.DEEPSEEK_API_KEY:
                self.ai_clients['deepseek'] = DeepSeekClient(
                    api_key=Settings.DEEPSEEK_API_KEY,
                    model=Settings.DEEPSEEK_MODEL
                )
                logger.info("DeepSeek client configured")
        except Exception as e:
            logger.warning(f"Failed to configure DeepSeek: {e}")
        
        try:
            if Settings.OPENAI_API_KEY:
                self.ai_clients['openai'] = OpenAIClient(
                    api_key=Settings.OPENAI_API_KEY,
                    model=Settings.OPENAI_MODEL
                )
                logger.info("OpenAI client configured")
        except Exception as e:
            logger.warning(f"Failed to configure OpenAI: {e}")
        
        try:
            if Settings.GEMINI_API_KEY:
                self.ai_clients['gemini'] = GeminiClient(
                    api_key=Settings.GEMINI_API_KEY,
                    model=Settings.GEMINI_MODEL
                )
                logger.info("Gemini client configured")
        except Exception as e:
            logger.warning(f"Failed to configure Gemini: {e}")
        
        try:
            if Settings.GROK_API_KEY:
                self.ai_clients['grok'] = GrokClient(
                    api_key=Settings.GROK_API_KEY,
                    model=Settings.GROK_MODEL
                )
                logger.info("Grok client configured")
        except Exception as e:
            logger.warning(f"Failed to configure Grok: {e}")
        
        if not self.ai_clients:
            logger.warning("No AI clients configured. Configure API keys in .env")
    
    def get_ai_predictions(self, event_title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """
        Get predictions from all configured AI models
        
        Args:
            event_title: Event title/question
            description: Event description
        
        Returns:
            Dictionary with predictions from each AI model
        """
        prompt = PromptGenerator.generate_prediction_prompt(event_title, description)
        predictions = {}
        
        for provider_name, client in self.ai_clients.items():
            try:
                logger.info(f"Requesting prediction from {provider_name}")
                result = client.predict(prompt)
                if result:
                    predictions[provider_name] = result
                    logger.info(f"Received prediction from {provider_name}")
            except Exception as e:
                logger.error(f"Error getting prediction from {provider_name}: {e}")
        
        return predictions

    def get_ai_responses(self, prompt: str) -> Dict[str, Any]:
        """Run a custom prompt across all configured AI clients."""
        responses = {}
        for provider_name, client in self.ai_clients.items():
            try:
                logger.info(f"Requesting response from {provider_name}")
                result = client.predict(prompt)
                if result:
                    responses[provider_name] = result
            except Exception as e:
                logger.error(f"Error getting response from {provider_name}: {e}")
        return responses
    
    def vote_on_predictions(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Vote on predictions from multiple AI models
        
        Args:
            predictions: Dict of predictions from different AI providers
        
        Returns:
            Voting result with aggregated probabilities
        """
        prediction_list = list(predictions.values())
        voting_result = ProbabilityVoter.vote_probabilities(prediction_list)
        
        # Add individual predictions to result
        voting_result['individual_predictions'] = predictions
        
        return voting_result
    
    def should_place_order(self, voting_result: Dict[str, Any], side: str = "BUY") -> bool:
        """
        Determine if order should be placed based on voting result
        
        Args:
            voting_result: Result from voting process
            side: Order side (BUY or SELL)
        
        Returns:
            True if order should be placed, False otherwise
        """
        if "yes_probability" not in voting_result:
            logger.warning("No valid probability data in voting result")
            return False
        
        consensus_prob = ProbabilityVoter.get_consensus_probability(voting_result)
        is_confident = ProbabilityVoter.is_confident_prediction(voting_result)
        yes_prob = voting_result.get("yes_probability", {}).get("mean", consensus_prob)
        no_prob = voting_result.get("no_probability", {}).get("mean", 100 - consensus_prob)
        trigger_threshold = self.probability_threshold
        
        if not is_confident:
            logger.warning(f"Low confidence in prediction (high disagreement between models)")
            return False
        
        if side.upper() == "BUY":
            # Buy YES if YES probability is high
            if yes_prob > trigger_threshold:
                logger.info(f"YES probability {yes_prob}% > {trigger_threshold}% - BUY YES signal")
                return True
        elif side.upper() == "SELL":
            # Sell YES (i.e., buy NO) if NO probability is high
            if no_prob > trigger_threshold:
                logger.info(f"NO probability {no_prob}% > {trigger_threshold}% - BUY NO signal")
                return True

        logger.info(
            f"YES {yes_prob}% / NO {no_prob}% not above {trigger_threshold}% - No order"
        )
        return False
    
    def place_order(
        self,
        token_id: str,
        side: str,
        size: Optional[int] = None
    ) -> Optional[str]:
        """
        Place an order on Polymarket
        
        Args:
            token_id: Token ID to trade
            side: Order side (BUY or SELL)
            size: Order size (defaults to configured order size)
        
        Returns:
            Order ID if successful, None otherwise
        """
        try:
            size = size or self.order_size
            
            # Get market info for price and tick size
            market = self.clob_client.get_market(token_id)
            if not market:
                logger.error(f"Could not fetch market info for {token_id}")
                return None
            
            # Determine price (mid-market for market orders)
            price = 0.50  # Default mid-market price
            
            # Place order
            logger.info(f"Placing {side} order: {size} shares at ${price} for token {token_id}")
            
            response = self.clob_client.create_and_post_order(
                token_id=token_id,
                price=price,
                size=size,
                side=side,
                tick_size=market.get('tickSize'),
                neg_risk=market.get('negRisk', False),
                order_type='GTC'
            )
            
            if response and 'orderID' in response:
                order_id = response['orderID']
                logger.info(f"Order placed successfully: {order_id}")
                return order_id
            else:
                logger.error(f"Order placement returned invalid response: {response}")
                return None
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an open order
        
        Args:
            order_id: Order ID to cancel
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Cancelling order: {order_id}")
            return self.clob_client.cancel_order(order_id)
        except Exception as e:
            logger.error(f"Error cancelling order {order_id}: {e}")
            return False
    
    def get_open_orders(self) -> List[Dict[str, Any]]:
        """Get all open orders"""
        return self.clob_client.get_open_orders()
    
    def get_trade_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get trade history"""
        return self.clob_client.get_trades(limit=limit)
    
    def analyze_and_trade(
        self,
        event_title: str,
        token_id: str,
        description: Optional[str] = None,
        side: str = "BUY"
    ) -> Optional[str]:
        """
        Full workflow: analyze event with AI, vote, and place order if threshold met
        
        Args:
            event_title: Event title/question
            token_id: Token ID to trade
            description: Event description
            side: Order side (BUY or SELL)
        
        Returns:
            Order ID if placed, None otherwise
        """
        logger.info(f"Starting analysis for: {event_title}")
        
        # Get AI predictions
        predictions = self.get_ai_predictions(event_title, description)
        if not predictions:
            logger.error("No predictions received from any AI model")
            return None
        
        # Vote on predictions
        voting_result = self.vote_on_predictions(predictions)
        
        if not Settings.ENABLE_AUTO_TRADING:
            logger.info("Auto trading disabled - skipping order placement")
            return None

        # Check if order should be placed
        if not self.should_place_order(voting_result, side):
            logger.info("Order placement not triggered")
            return None
        
        # Place order
        order_id = self.place_order(token_id, side)
        
        return order_id

    def analyze_event_with_details(self, event: Any) -> Optional[Dict[str, Any]]:
        """Analyze an event and return detailed prediction data."""
        if not event:
            return None

        predictions = self.get_ai_predictions(event.title, event.description or "")
        if not predictions:
            return None

        voting_result = self.vote_on_predictions(predictions)
        yes_stats = voting_result.get("yes_probability", {})
        no_stats = voting_result.get("no_probability", {})
        consensus_yes = yes_stats.get("mean")
        consensus_no = no_stats.get("mean")

        if consensus_yes is None and consensus_no is not None:
            consensus_yes = 100 - consensus_no
        if consensus_no is None and consensus_yes is not None:
            consensus_no = 100 - consensus_yes

        decision = "UNKNOWN"
        if consensus_yes is not None and consensus_no is not None:
            decision = "YES" if consensus_yes >= consensus_no else "NO"

        detailed_predictions = {}
        for provider, result in predictions.items():
            key_factors = result.get("key_factors") or []
            if isinstance(key_factors, list):
                key_factors_text = "; ".join([str(item) for item in key_factors if item])
            else:
                key_factors_text = str(key_factors)

            reasoning = result.get("analysis") or key_factors_text or "-"
            detailed_predictions[provider] = {
                "yes_probability": result.get("yes_probability"),
                "no_probability": result.get("no_probability"),
                "reasoning": reasoning
            }

        return {
            "event_id": event.id,
            "event_name": event.title,
            "analyzed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            "predictions": detailed_predictions,
            "conclusion": {
                "decision": decision,
                "confidence": "HIGH" if ProbabilityVoter.is_confident_prediction(voting_result) else "LOW",
                "mean_yes": consensus_yes,
                "mean_no": consensus_no,
                "std_dev": yes_stats.get("std_dev")
            }
        }
