"""Gamma API client for fetching market data"""

import logging
import time
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any

import requests
from dateutil import parser
from config import Settings
from polymarket.models import Event, Market

logger = logging.getLogger(__name__)


class GammaClient:
    """Client for Gamma API (market data)"""
    
    def __init__(self, base_url: Optional[str] = None, timeout: int = None):
        """
        Initialize Gamma API client
        
        Args:
            base_url: Gamma API base URL
            timeout: Request timeout in seconds
        """
        self.base_url = base_url or Settings.GAMMA_API_URL
        self.timeout = timeout if timeout and timeout > 0 else Settings.REQUEST_TIMEOUT
    
    def get_active_events(
        self, 
        limit: int = 5,
        offset: int = 0,
        closed: bool = False,
        end_date_min: Optional[datetime] = None,
        end_date_max: Optional[datetime] = None
    ) -> List[Event]:
        """
        Get active events
        
        Args:
            limit: Number of events to fetch
            offset: Offset for pagination
            closed: Include closed events
        
        Returns:
            List of Event objects
        """
        url = f"{self.base_url}/events"
        params = {
            'active': 'true',
            'closed': 'true' if closed else 'false',
            'limit': limit,
            'offset': offset
        }

        if end_date_min:
            params['end_date_min'] = self._format_datetime(end_date_min)
        if end_date_max:
            params['end_date_max'] = self._format_datetime(end_date_max)
        
        for attempt in range(1, Settings.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                events_data = response.json()
                events = [Event.from_dict(e) for e in events_data]
                events = self._filter_events_by_end_date(events, end_date_min, end_date_max)
                
                logger.info(f"Fetched {len(events)} active events")
                return events
                
            except requests.RequestException as e:
                if attempt < Settings.MAX_RETRIES:
                    logger.warning(
                        f"Error fetching active events (attempt {attempt}/{Settings.MAX_RETRIES}): {e}"
                    )
                    time.sleep(Settings.RETRY_DELAY)
                    continue
                logger.error(f"Error fetching active events: {e}")
                return []

    def get_events_ending_soon(self, days: int = 2, limit: int = 20) -> List[Event]:
        """Get events ending soon within the next N days."""
        now = datetime.now(timezone.utc)
        end_time = now + timedelta(days=days)

        events = self.get_active_events(
            limit=limit,
            end_date_min=now,
            end_date_max=end_time
        )

        return sorted(
            events,
            key=lambda event: self._extract_event_end_datetime(event) or datetime.max.replace(tzinfo=timezone.utc)
        )

    def _format_datetime(self, value: datetime) -> str:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()

    def _extract_event_end_datetime(self, event: Event) -> Optional[datetime]:
        raw_value = event.end_date or event.close_date
        if raw_value is None:
            return None

        if isinstance(raw_value, (int, float)):
            timestamp = float(raw_value)
            if timestamp > 1e12:
                timestamp /= 1000.0
            return datetime.fromtimestamp(timestamp, tz=timezone.utc)

        if isinstance(raw_value, str):
            try:
                parsed = parser.parse(raw_value)
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return parsed
            except (ValueError, TypeError):
                return None

        return None

    def _filter_events_by_end_date(
        self,
        events: List[Event],
        end_date_min: Optional[datetime],
        end_date_max: Optional[datetime]
    ) -> List[Event]:
        if not end_date_min and not end_date_max:
            return events

        filtered = []
        for event in events:
            end_date = self._extract_event_end_datetime(event)
            if not end_date:
                continue
            if end_date_min and end_date < end_date_min:
                continue
            if end_date_max and end_date > end_date_max:
                continue
            filtered.append(event)
        return filtered


    def get_event_by_slug(self, slug: str) -> Optional[Event]:
        """
        Get event by slug
        
        Args:
            slug: Event slug (e.g., "will-bitcoin-reach-100k-by-2025")
        
        Returns:
            Event object or None if not found
        """
        url = f"{self.base_url}/events"
        params = {'slug': slug}
        
        for attempt in range(1, Settings.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                events_data = response.json()
                if events_data:
                    return Event.from_dict(events_data[0])
                
                return None
                
            except requests.RequestException as e:
                if attempt < Settings.MAX_RETRIES:
                    logger.warning(
                        f"Error fetching event by slug {slug} (attempt {attempt}/{Settings.MAX_RETRIES}): {e}"
                    )
                    time.sleep(Settings.RETRY_DELAY)
                    continue
                logger.error(f"Error fetching event by slug {slug}: {e}")
                return None
    
    def get_markets(self, slug: Optional[str] = None, limit: int = 10) -> List[Market]:
        """
        Get markets
        
        Args:
            slug: Optional market slug filter
            limit: Number of markets to fetch
        
        Returns:
            List of Market objects
        """
        url = f"{self.base_url}/markets"
        params = {'limit': limit}
        
        if slug:
            params['slug'] = slug
        
        for attempt in range(1, Settings.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                markets_data = response.json()
                markets = [Market.from_dict(m) for m in markets_data]
                
                logger.info(f"Fetched {len(markets)} markets")
                return markets
                
            except requests.RequestException as e:
                if attempt < Settings.MAX_RETRIES:
                    logger.warning(
                        f"Error fetching markets (attempt {attempt}/{Settings.MAX_RETRIES}): {e}"
                    )
                    time.sleep(Settings.RETRY_DELAY)
                    continue
                logger.error(f"Error fetching markets: {e}")
                return []
    
    def get_market_by_token_id(self, token_id: str) -> Optional[Market]:
        """
        Get market by token ID
        
        Args:
            token_id: Token ID
        
        Returns:
            Market object or None if not found
        """
        url = f"{self.base_url}/markets"
        params = {'token_id': token_id}
        
        for attempt in range(1, Settings.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                markets_data = response.json()
                if markets_data:
                    return Market.from_dict(markets_data[0])
                
                return None
                
            except requests.RequestException as e:
                if attempt < Settings.MAX_RETRIES:
                    logger.warning(
                        f"Error fetching market by token ID {token_id} (attempt {attempt}/{Settings.MAX_RETRIES}): {e}"
                    )
                    time.sleep(Settings.RETRY_DELAY)
                    continue
                logger.error(f"Error fetching market by token ID {token_id}: {e}")
                return None
    
    def get_price_by_token_id(self, token_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current price for a token
        
        Args:
            token_id: Token ID
        
        Returns:
            Price data dict or None if not found
        """
        url = f"{self.base_url}/prices"
        params = {'token_id': token_id}
        
        for attempt in range(1, Settings.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                price_data = response.json()
                return price_data if price_data else None
                
            except requests.RequestException as e:
                if attempt < Settings.MAX_RETRIES:
                    logger.warning(
                        f"Error fetching price for token {token_id} (attempt {attempt}/{Settings.MAX_RETRIES}): {e}"
                    )
                    time.sleep(Settings.RETRY_DELAY)
                    continue
                logger.error(f"Error fetching price for token {token_id}: {e}")
                return None
