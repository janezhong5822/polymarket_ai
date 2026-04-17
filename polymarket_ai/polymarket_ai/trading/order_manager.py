"""Order manager for tracking and managing orders"""

import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class OrderManager:
    """Manage order tracking and history"""
    
    def __init__(self, history_file: str = "order_history.json"):
        """
        Initialize order manager
        
        Args:
            history_file: Path to store order history
        """
        self.history_file = Path(history_file)
        self._load_history()
    
    def _load_history(self):
        """Load order history from file"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r') as f:
                    self.history = json.load(f)
                logger.info(f"Loaded order history from {self.history_file}")
            except Exception as e:
                logger.error(f"Error loading order history: {e}")
                self.history = []
        else:
            self.history = []
    
    def _save_history(self):
        """Save order history to file"""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving order history: {e}")
    
    def add_order(
        self,
        order_id: str,
        token_id: str,
        side: str,
        size: float,
        price: float,
        status: str = "PENDING",
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Add order to history
        
        Args:
            order_id: Order ID
            token_id: Token ID
            side: Order side (BUY/SELL)
            size: Order size
            price: Order price
            status: Order status
            reason: Reason for placing order
        
        Returns:
            Order record dict
        """
        order = {
            "order_id": order_id,
            "token_id": token_id,
            "side": side,
            "size": size,
            "price": price,
            "status": status,
            "reason": reason,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self.history.append(order)
        self._save_history()
        
        logger.info(f"Order {order_id} added to history")
        return order
    
    def update_order_status(
        self,
        order_id: str,
        status: str,
        notes: Optional[str] = None
    ) -> bool:
        """
        Update order status
        
        Args:
            order_id: Order ID
            status: New status
            notes: Optional notes
        
        Returns:
            True if successful, False if order not found
        """
        for order in self.history:
            if order["order_id"] == order_id:
                order["status"] = status
                order["updated_at"] = datetime.now().isoformat()
                if notes:
                    order["notes"] = notes
                self._save_history()
                logger.info(f"Order {order_id} status updated to {status}")
                return True
        
        logger.warning(f"Order {order_id} not found in history")
        return False
    
    def get_open_orders(self) -> List[Dict[str, Any]]:
        """Get all open orders"""
        return [o for o in self.history if o["status"] in ["PENDING", "OPEN"]]
    
    def get_closed_orders(self) -> List[Dict[str, Any]]:
        """Get all closed orders"""
        return [o for o in self.history if o["status"] in ["FILLED", "CANCELLED", "CLOSED"]]
    
    def get_order_by_id(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Get specific order by ID"""
        for order in self.history:
            if order["order_id"] == order_id:
                return order
        return None
    
    def get_orders_by_token(self, token_id: str) -> List[Dict[str, Any]]:
        """Get all orders for a specific token"""
        return [o for o in self.history if o["token_id"] == token_id]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get trading statistics"""
        if not self.history:
            return {"total_orders": 0}
        
        buy_orders = [o for o in self.history if o["side"] == "BUY"]
        sell_orders = [o for o in self.history if o["side"] == "SELL"]
        filled_orders = [o for o in self.history if o["status"] == "FILLED"]
        
        total_buy_amount = sum(o["size"] * o["price"] for o in buy_orders)
        total_sell_amount = sum(o["size"] * o["price"] for o in sell_orders)
        
        return {
            "total_orders": len(self.history),
            "buy_orders": len(buy_orders),
            "sell_orders": len(sell_orders),
            "filled_orders": len(filled_orders),
            "total_buy_amount": round(total_buy_amount, 2),
            "total_sell_amount": round(total_sell_amount, 2),
            "net_position": round(total_buy_amount - total_sell_amount, 2)
        }
    
    def export_csv(self, filename: str = "orders_export.csv") -> bool:
        """Export order history to CSV"""
        try:
            import csv
            
            if not self.history:
                logger.warning("No orders to export")
                return False
            
            with open(filename, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.history[0].keys())
                writer.writeheader()
                writer.writerows(self.history)
            
            logger.info(f"Order history exported to {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting order history: {e}")
            return False
