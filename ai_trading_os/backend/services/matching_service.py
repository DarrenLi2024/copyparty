from __future__ import annotations

from typing import List

from ai_trading_os.backend.events import EventBus
from ai_trading_os.backend.models import InMemoryDB, Inquiry, MatchResult, Offer
from ai_trading_os.backend.services.pricing_service import PricingService


class MatchingService:
    def __init__(self, db: InMemoryDB, bus: EventBus, pricing: PricingService) -> None:
        self.db = db
        self.bus = bus
        self.pricing = pricing

    def _score(self, inquiry: Inquiry, offer: Offer) -> float:
        part_match = 1.0 if inquiry.part_number == offer.part_number else 0.0
        brand_match = 1.0 if inquiry.brand.lower() == offer.brand.lower() else 0.0
        qty_fit = min(1.0, offer.quantity / max(inquiry.quantity, 1))
        price_gap = abs(inquiry.target_price - offer.price)
        price_proximity = max(0.0, 1.0 - (price_gap / max(inquiry.target_price, 1.0)))
        return round((0.35 * part_match) + (0.20 * brand_match) + (0.20 * qty_fit) + (0.25 * price_proximity), 4)

    def find_top_matches(self, inquiry_id: str, limit: int = 5) -> List[MatchResult]:
        inquiry = self.db.inquiries[inquiry_id]
        scored = []
        for offer in self.db.offers.values():
            score = self._score(inquiry, offer)
            if score <= 0:
                continue
            scored.append((score, offer))
        scored.sort(key=lambda x: x[0], reverse=True)
        results = [
            MatchResult(
                inquiry_id=inquiry.id,
                offer_id=offer.id,
                match_score=score,
                suggested_price=self.pricing.suggest_price(inquiry),
            )
            for score, offer in scored[:limit]
        ]
        self.db.matches.extend(results)
        self.bus.publish("Matched", {"inquiry_id": inquiry.id, "matches": len(results)})
        return results
