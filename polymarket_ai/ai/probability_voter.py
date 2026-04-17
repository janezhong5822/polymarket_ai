"""Probability voter for aggregating multiple AI predictions"""

import logging
from typing import Dict, List, Optional, Any
from statistics import mean, stdev

logger = logging.getLogger(__name__)


class ProbabilityVoter:
    """Aggregate and vote on probabilities from multiple AI models"""
    
    @staticmethod
    def extract_probability(data: Dict[str, Any], key: str = "yes_probability") -> Optional[float]:
        """
        Extract probability value from AI response
        
        Args:
            data: Parsed AI response
            key: Key to extract (yes_probability, no_probability, etc.)
        
        Returns:
            Probability value (0-100) or None if not found
        """
        if not data:
            return None
        
        # Try direct key
        if key in data:
            value = data[key]
            if isinstance(value, (int, float)):
                return float(value)
        
        # Try alternative keys
        alternatives = {
            "yes_probability": ["yes_prob", "probability_yes", "yes_chance"],
            "no_probability": ["no_prob", "probability_no", "no_chance"],
        }
        
        if key in alternatives:
            for alt_key in alternatives[key]:
                if alt_key in data:
                    value = data[alt_key]
                    if isinstance(value, (int, float)):
                        return float(value)
        
        return None
    
    @staticmethod
    def vote_probabilities(predictions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Vote on probabilities from multiple AI models
        
        Args:
            predictions: List of prediction dicts from different AI models
        
        Returns:
            Aggregated probability data with statistics
        """
        yes_probabilities = []
        no_probabilities = []
        
        for pred in predictions:
            if not pred:
                continue
            
            yes_prob = ProbabilityVoter.extract_probability(pred, "yes_probability")
            no_prob = ProbabilityVoter.extract_probability(pred, "no_probability")
            
            if yes_prob is not None:
                yes_probabilities.append(yes_prob)
            if no_prob is not None:
                no_probabilities.append(no_prob)
        
        result = {
            "model_count": len(predictions),
            "valid_predictions": len(yes_probabilities),
        }
        
        if yes_probabilities:
            result["yes_probability"] = {
                "mean": round(mean(yes_probabilities), 2),
                "min": round(min(yes_probabilities), 2),
                "max": round(max(yes_probabilities), 2),
                "std_dev": round(stdev(yes_probabilities), 2) if len(yes_probabilities) > 1 else 0
            }
        
        if no_probabilities:
            result["no_probability"] = {
                "mean": round(mean(no_probabilities), 2),
                "min": round(min(no_probabilities), 2),
                "max": round(max(no_probabilities), 2),
                "std_dev": round(stdev(no_probabilities), 2) if len(no_probabilities) > 1 else 0
            }
        
        logger.info(f"Voting complete. YES mean: {result.get('yes_probability', {}).get('mean', 'N/A')}, "
                    f"NO mean: {result.get('no_probability', {}).get('mean', 'N/A')}")
        
        return result
    
    @staticmethod
    def get_consensus_probability(voting_result: Dict[str, Any]) -> Optional[float]:
        """
        Get consensus YES probability from voting result
        
        Args:
            voting_result: Result from vote_probabilities()
        
        Returns:
            Consensus YES probability or None if no valid data
        """
        if "yes_probability" in voting_result and "mean" in voting_result["yes_probability"]:
            return voting_result["yes_probability"]["mean"]
        
        return None
    
    @staticmethod
    def is_confident_prediction(voting_result: Dict[str, Any], threshold: float = 10.0) -> bool:
        """
        Check if prediction is confident (low standard deviation)
        
        Args:
            voting_result: Result from vote_probabilities()
            threshold: Standard deviation threshold (0-50)
        
        Returns:
            True if confident (low disagreement), False otherwise
        """
        if "yes_probability" not in voting_result:
            return False
        
        yes_prob = voting_result["yes_probability"]
        std_dev = yes_prob.get("std_dev", 50)
        
        return std_dev < threshold
