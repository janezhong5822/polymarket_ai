"""Data models for Polymarket API responses"""

import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass


def _safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _safe_int(value: Any) -> Optional[int]:
    try:
        if value is None:
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


@dataclass
class Tag:
    """Market tag"""
    id: str
    label: str
    slug: str
    forceShow: Optional[bool] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Tag':
        """Create Tag from dictionary, ignoring unknown fields."""
        return cls(
            id=data.get('id', ''),
            label=data.get('label', ''),
            slug=data.get('slug', ''),
            forceShow=data.get('forceShow')
        )


@dataclass
class Market:
    """Market information"""
    id: str
    question: str
    clobTokenIds: List[str]
    outcomes: List[str]
    outcomePrices: List[str]
    tickSize: Optional[str] = None
    negRisk: Optional[bool] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Market':
        """Create Market from dictionary"""
        outcomes_value = data.get('outcomes', [])
        if isinstance(outcomes_value, str):
            try:
                outcomes_value = json.loads(outcomes_value)
            except json.JSONDecodeError:
                outcomes_value = []

        prices_value = data.get('outcomePrices', [])
        if isinstance(prices_value, str):
            try:
                prices_value = json.loads(prices_value)
            except json.JSONDecodeError:
                prices_value = []

        return cls(
            id=data.get('id', ''),
            question=data.get('question', ''),
            clobTokenIds=data.get('clobTokenIds', []),
            outcomes=outcomes_value if isinstance(outcomes_value, list) else [],
            outcomePrices=prices_value if isinstance(prices_value, list) else [],
            tickSize=data.get('tickSize'),
            negRisk=data.get('negRisk')
        )


@dataclass
class Event:
    """Event information"""
    id: str
    slug: str
    title: str
    description: Optional[str] = None
    active: bool = True
    closed: bool = False
    tags: Optional[List[Tag]] = None
    markets: Optional[List[Market]] = None
    end_date: Optional[str] = None
    close_date: Optional[str] = None
    volume: Optional[float] = None
    volume_24hr: Optional[float] = None
    participant_count: Optional[int] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Event':
        """Create Event from dictionary"""
        tags = []
        if 'tags' in data:
            tags = [Tag.from_dict(tag) for tag in data['tags']]
        
        markets = []
        if 'markets' in data:
            markets = [Market.from_dict(m) for m in data['markets']]
        
        return cls(
            id=data.get('id', ''),
            slug=data.get('slug', ''),
            title=data.get('title', ''),
            description=data.get('description'),
            active=data.get('active', True),
            closed=data.get('closed', False),
            tags=tags,
            markets=markets,
            end_date=data.get('endDate') or data.get('end_date') or data.get('end_time'),
            close_date=data.get('closeDate') or data.get('close_date') or data.get('closeTime'),
            volume=_safe_float(data.get('volume')),
            volume_24hr=_safe_float(data.get('volume24hr') or data.get('volume_24hr')),
            participant_count=_safe_int(
                data.get('participantCount')
                or data.get('participant_count')
                or data.get('traderCount')
            )
        )


@dataclass
class Order:
    """Order information"""
    orderId: str
    tokenId: str
    side: str  # BUY or SELL
    price: float
    size: float
    status: str
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Order':
        """Create Order from dictionary"""
        return cls(
            orderId=data.get('orderID', data.get('orderId', '')),
            tokenId=data.get('tokenId', ''),
            side=data.get('side', ''),
            price=float(data.get('price', 0)),
            size=float(data.get('size', 0)),
            status=data.get('status', ''),
            createdAt=data.get('createdAt'),
            updatedAt=data.get('updatedAt')
        )


@dataclass
class Trade:
    """Trade history information"""
    id: str
    orderId: str
    tokenId: str
    side: str
    price: float
    size: float
    executedAt: str
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Trade':
        """Create Trade from dictionary"""
        return cls(
            id=data.get('id', ''),
            orderId=data.get('orderId', ''),
            tokenId=data.get('tokenId', ''),
            side=data.get('side', ''),
            price=float(data.get('price', 0)),
            size=float(data.get('size', 0)),
            executedAt=data.get('executedAt', '')
        )
