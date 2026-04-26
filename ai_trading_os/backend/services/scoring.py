from __future__ import annotations

from ai_trading_os.backend.models import Inquiry, Offer


class AIScoringService:
    """Deterministic baseline model; replace with ML model endpoint in production."""

    def score_inquiry(self, inquiry: Inquiry) -> float:
        completeness = 1.0 if all([inquiry.customer_name, inquiry.part_number, inquiry.brand]) else 0.4
        qty_factor = min(1.0, inquiry.quantity / 10000.0)
        inquiry.score = round((0.4 * inquiry.urgency) + (0.3 * completeness) + (0.3 * qty_factor), 4)
        return inquiry.score

    def score_offer(self, offer: Offer) -> float:
        price_factor = 1.0 / max(offer.price, 1.0)
        qty_factor = min(1.0, offer.quantity / 10000.0)
        offer.score = round((0.5 * offer.reliability) + (0.3 * qty_factor) + (0.2 * min(1.0, price_factor * 100)), 4)
        return offer.score
