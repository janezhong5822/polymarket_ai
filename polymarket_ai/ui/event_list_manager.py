"""Event list manager for CLI display and AI analysis"""

from datetime import datetime, timezone
from typing import List, Optional

from dateutil import parser

from config import Settings
from polymarket import GammaClient
from polymarket.models import Event, Market
from storage.analysis_storage import AnalysisStorage
from trading import TradingEngine


class EventListManager:
    """Fetch, display, and analyze events ending soon"""

    def __init__(
        self,
        trading_engine: TradingEngine,
        gamma_client: Optional[GammaClient] = None,
        storage: Optional[AnalysisStorage] = None
    ):
        self.trading_engine = trading_engine
        self.gamma_client = gamma_client or GammaClient()
        self.storage = storage or AnalysisStorage()

    def fetch_events(self, limit: int = 10, days: Optional[int] = None) -> List[Event]:
        days = days if days is not None else Settings.EVENT_ENDING_SOON_DAYS
        return self.gamma_client.get_events_ending_soon(days=days, limit=limit)

    def display_event_list(self, events: List[Event]) -> None:
        print("\n事件名称｜当前报价｜交割结算日｜当前交易量｜参与人数｜AI分析")
        print("-" * 102)

        for index, event in enumerate(events, 1):
            price_label = self._format_price(event.markets or [])
            end_date_label = self._format_event_date(event)
            volume_label = self._format_volume(event)
            participants_label = str(event.participant_count or "-")
            analysis_tag = "[查看分析]" if self.storage.get_analysis(event.id) else "[AI分析]"

            print(
                f"{index}. {event.title}｜{price_label}｜{end_date_label}｜"
                f"{volume_label}｜{participants_label}｜{analysis_tag}"
            )

    def trigger_ai_analysis(self, event: Event) -> Optional[dict]:
        analysis = self.trading_engine.analyze_event_with_details(event)
        if not analysis:
            return None
        self.storage.save_analysis(event.id, analysis)
        return analysis

    def show_analysis(self, analysis: dict) -> None:
        print("\n投票:")
        predictions = analysis.get("predictions", {})
        for idx, (provider, result) in enumerate(predictions.items(), 1):
            yes_prob = result.get("yes_probability")
            no_prob = result.get("no_probability")
            reasoning = result.get("reasoning") or "-"
            print(f"{idx}. {provider}｜YES/NO概率数值 {yes_prob}/{no_prob}｜分析依据 {reasoning}")

        conclusion = analysis.get("conclusion", {})
        decision = conclusion.get("decision", "UNKNOWN")
        print(f"结论（统计算法）: {decision}")

    def refresh_display(self, limit: int = 10, days: Optional[int] = None) -> List[Event]:
        events = self.fetch_events(limit=limit, days=days)
        self.display_event_list(events)
        return events

    def _format_price(self, markets: List[Market]) -> str:
        if not markets:
            return "-"

        market = markets[0]
        prices = market.outcomePrices or []
        if len(prices) >= 2:
            try:
                yes_price = float(prices[0])
                no_price = float(prices[1])
                return f"YES {yes_price:.2f}/NO {no_price:.2f}"
            except (TypeError, ValueError):
                return "-"
        if prices:
            try:
                return f"{float(prices[0]):.2f}"
            except (TypeError, ValueError):
                return "-"
        return "-"

    def _format_event_date(self, event: Event) -> str:
        raw_value = event.end_date or event.close_date
        if raw_value is None:
            return "-"
        if isinstance(raw_value, (int, float)):
            timestamp = float(raw_value)
            if timestamp > 1e12:
                timestamp /= 1000.0
            date_value = datetime.fromtimestamp(timestamp, tz=timezone.utc)
            return date_value.strftime("%Y-%m-%d %H:%M")
        if isinstance(raw_value, str):
            try:
                parsed = parser.parse(raw_value)
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return parsed.strftime("%Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                return "-"
        return "-"

    def _format_volume(self, event: Event) -> str:
        volume = event.volume if event.volume is not None else event.volume_24hr
        if volume is None:
            return "-"
        return f"{volume:.2f}"
