"""Exception handling and error recovery"""

import logging
from typing import Optional, Callable, Any
import traceback
from datetime import datetime

logger = logging.getLogger(__name__)


class ExceptionHandler:
    """Handle exceptions with logging and recovery options"""
    
    @staticmethod
    def handle_api_error(
        error: Exception,
        api_name: str,
        retry_callback: Optional[Callable] = None,
        max_retries: int = 3,
        retry_delay: int = 2
    ) -> Optional[Any]:
        """
        Handle API errors with retry logic
        
        Args:
            error: The exception
            api_name: Name of API that failed
            retry_callback: Function to retry
            max_retries: Maximum retry attempts
            retry_delay: Delay between retries in seconds
        
        Returns:
            Result from retry or None if all retries failed
        """
        logger.error(f"{api_name} API Error: {str(error)}")
        logger.debug(f"Traceback: {traceback.format_exc()}")
        
        if not retry_callback:
            return None
        
        import time
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Retry attempt {attempt}/{max_retries} for {api_name}")
                time.sleep(retry_delay)
                return retry_callback()
            except Exception as retry_error:
                logger.warning(f"Retry {attempt} failed: {str(retry_error)}")
                if attempt == max_retries:
                    logger.error(f"All {max_retries} retries failed for {api_name}")
                    return None
        
        return None
    
    @staticmethod
    def handle_order_error(
        error: Exception,
        order_id: Optional[str] = None,
        token_id: Optional[str] = None
    ) -> dict:
        """
        Handle order-related errors
        
        Args:
            error: The exception
            order_id: Order ID if available
            token_id: Token ID if available
        
        Returns:
            Error recovery action dict
        """
        error_msg = str(error)
        logger.error(f"Order Error: {error_msg}")
        
        recovery_action = {
            "status": "error",
            "timestamp": datetime.now().isoformat(),
            "order_id": order_id,
            "token_id": token_id,
            "error": error_msg,
            "recovery": None
        }
        
        # Determine recovery strategy based on error type
        if "insufficient" in error_msg.lower() or "balance" in error_msg.lower():
            recovery_action["recovery"] = "INSUFFICIENT_BALANCE"
            logger.warning("Insufficient balance - cannot place order")
        
        elif "network" in error_msg.lower() or "timeout" in error_msg.lower():
            recovery_action["recovery"] = "NETWORK_ERROR"
            logger.warning("Network error - retry later")
        
        elif "invalid" in error_msg.lower() or "parameter" in error_msg.lower():
            recovery_action["recovery"] = "INVALID_PARAMETERS"
            logger.error("Invalid parameters - check order details")
        
        elif "cancelled" in error_msg.lower():
            recovery_action["recovery"] = "ORDER_CANCELLED"
            logger.info("Order was cancelled")
        
        else:
            recovery_action["recovery"] = "UNKNOWN_ERROR"
            logger.error("Unknown error type")
        
        return recovery_action
    
    @staticmethod
    def handle_ai_error(
        error: Exception,
        provider: str,
        fallback_probability: Optional[float] = None
    ) -> dict:
        """
        Handle AI API errors
        
        Args:
            error: The exception
            provider: AI provider name
            fallback_probability: Default probability to use
        
        Returns:
            Error result dict
        """
        error_msg = str(error)
        logger.error(f"{provider} AI Error: {error_msg}")
        
        result = {
            "provider": provider,
            "status": "error",
            "error": error_msg,
            "fallback_used": fallback_probability is not None
        }
        
        if fallback_probability is not None:
            result["yes_probability"] = fallback_probability
            result["no_probability"] = 100 - fallback_probability
            logger.info(f"Using fallback probability: {fallback_probability}%")
        
        # Classify error
        if "authentication" in error_msg.lower() or "unauthorized" in error_msg.lower():
            result["error_type"] = "AUTH_ERROR"
            logger.error(f"{provider} authentication failed - check API key")
        
        elif "rate" in error_msg.lower() or "quota" in error_msg.lower():
            result["error_type"] = "RATE_LIMIT"
            logger.warning(f"{provider} rate limit exceeded - retry later")
        
        elif "model" in error_msg.lower() or "not found" in error_msg.lower():
            result["error_type"] = "MODEL_NOT_FOUND"
            logger.error(f"{provider} model not available")
        
        else:
            result["error_type"] = "UNKNOWN"
        
        return result
    
    @staticmethod
    def log_critical_error(
        error: Exception,
        context: str,
        action_taken: Optional[str] = None
    ):
        """
        Log critical errors with full context
        
        Args:
            error: The exception
            context: What was being done
            action_taken: Recovery action taken
        """
        logger.critical(f"CRITICAL ERROR: {context}")
        logger.critical(f"Exception: {str(error)}")
        logger.critical(f"Traceback: {traceback.format_exc()}")
        
        if action_taken:
            logger.critical(f"Action Taken: {action_taken}")
        
        # Could also send alert/notification here
        # notify_admins(f"Critical error in {context}: {error}")
