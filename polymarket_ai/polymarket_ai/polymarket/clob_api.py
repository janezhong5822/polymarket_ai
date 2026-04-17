"""CLOB API client for trading operations"""

import logging
from typing import Optional, List, Dict, Any
from config import Settings

logger = logging.getLogger(__name__)


class ClobClient:
    """
    Client for Polymarket CLOB API
    Wrapper for py-clob-client library
    """
    
    def __init__(
        self,
        host: Optional[str] = None,
        private_key: Optional[str] = None,
        chain_id: Optional[int] = None,
        funder: Optional[str] = None
    ):
        """
        Initialize CLOB client
        
        Args:
            host: CLOB API host
            private_key: Private key for signing transactions
            chain_id: Blockchain chain ID (137 for Polygon)
            funder: Wallet address as funder
        """
        self.host = host or Settings.POLYMARKET_HOST
        self.private_key = private_key or Settings.PRIVATE_KEY
        self.chain_id = chain_id or Settings.POLYMARKET_CHAIN_ID
        self.funder = funder or Settings.WALLET_ADDRESS
        
        # Lazy import py-clob-client when needed
        self._client = None
        self._api_creds = None
    
    def _get_client(self):
        """Get or initialize the py-clob-client instance"""
        if self._client is None:
            try:
                from py_clob_client.client import ClobClient as PolyClobClient
                
                self._client = PolyClobClient(
                    host=self.host,
                    key=self.private_key,
                    chain_id=self.chain_id,
                    signature_type=0,  # EOA
                    funder=self.funder
                )
                logger.info("CLOB client initialized successfully")
            except ImportError:
                logger.error("py-clob-client not installed. Install with: pip install py-clob-client")
                raise
            except Exception as e:
                logger.error(f"Error initializing CLOB client: {e}")
                raise
        
        return self._client
    
    def create_or_derive_api_creds(self) -> Dict[str, str]:
        """
        Create or derive API credentials
        
        Returns:
            Dictionary with apiKey, secret, passphrase
        """
        if self._api_creds is None:
            try:
                client = self._get_client()
                self._api_creds = client.create_or_derive_api_creds()
                logger.info("API credentials created/derived successfully")
            except Exception as e:
                logger.error(f"Error creating/deriving API credentials: {e}")
                raise
        
        return self._api_creds
    
    def create_and_post_order(
        self,
        token_id: str,
        price: float,
        size: float,
        side: str,
        tick_size: Optional[str] = None,
        neg_risk: bool = False,
        order_type: str = 'GTC'
    ) -> Dict[str, Any]:
        """
        Create and post an order
        
        Args:
            token_id: Token ID to trade
            price: Price per share
            size: Number of shares
            side: 'BUY' or 'SELL'
            tick_size: Tick size for the market
            neg_risk: Whether this is a negative risk market
            order_type: Order type (GTC = Good-Til-Cancelled)
        
        Returns:
            Order response with orderID and status
        """
        try:
            from py_clob_client.clob_types import OrderArgs, OrderType
            from py_clob_client.order_builder.constants import BUY, SELL
            
            client = self._get_client()
            
            # Ensure API credentials are set up
            if self._api_creds is None:
                self.create_or_derive_api_creds()
                # Reinitialize client with API creds
                self._client = None
                client = self._get_client()
            
            # Map side to constant
            side_constant = BUY if side.upper() == 'BUY' else SELL
            
            # Create order args
            order_args = OrderArgs(
                token_id=token_id,
                price=price,
                size=size,
                side=side_constant
            )
            
            # Map order type
            if order_type == 'GTC':
                order_type_obj = OrderType.GTC
            else:
                order_type_obj = OrderType.GTC
            
            # Create and post order
            response = client.create_and_post_order(
                order_args,
                options={
                    'tick_size': tick_size,
                    'neg_risk': neg_risk
                },
                order_type=order_type_obj
            )
            
            logger.info(f"Order created: {response.get('orderID')} - Status: {response.get('status')}")
            return response
            
        except Exception as e:
            logger.error(f"Error creating order: {e}")
            raise
    
    def get_open_orders(self) -> List[Dict[str, Any]]:
        """
        Get all open orders
        
        Returns:
            List of open orders
        """
        try:
            client = self._get_client()
            orders = client.get_open_orders()
            logger.info(f"Retrieved {len(orders)} open orders")
            return orders
        except Exception as e:
            logger.error(f"Error fetching open orders: {e}")
            return []
    
    def get_trades(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get trade history
        
        Args:
            limit: Number of trades to fetch
        
        Returns:
            List of trades
        """
        try:
            client = self._get_client()
            trades = client.get_trades(limit=limit)
            logger.info(f"Retrieved {len(trades)} trades")
            return trades
        except Exception as e:
            logger.error(f"Error fetching trades: {e}")
            return []
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an order
        
        Args:
            order_id: Order ID to cancel
        
        Returns:
            True if successful, False otherwise
        """
        try:
            client = self._get_client()
            response = client.cancel_order(order_id)
            logger.info(f"Order {order_id} cancellation initiated")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order {order_id}: {e}")
            return False
    
    def get_market(self, token_id: str) -> Optional[Dict[str, Any]]:
        """
        Get market information
        
        Args:
            token_id: Token ID
        
        Returns:
            Market data dict or None if not found
        """
        try:
            client = self._get_client()
            market = client.get_market(token_id)
            return market
        except Exception as e:
            logger.error(f"Error fetching market {token_id}: {e}")
            return None
    
    def get_orderbook(self, token_id: str) -> Optional[Dict[str, Any]]:
        """
        Get order book for a token
        
        Args:
            token_id: Token ID
        
        Returns:
            Order book data or None if not found
        """
        try:
            client = self._get_client()
            orderbook = client.get_orderbook(token_id)
            return orderbook
        except Exception as e:
            logger.error(f"Error fetching orderbook for {token_id}: {e}")
            return None
