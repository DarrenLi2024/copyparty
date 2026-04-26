from __future__ import annotations

from ai_trading_os.backend.events import EventBus
from ai_trading_os.backend.models import InMemoryDB, Offer
from ai_trading_os.backend.services.scoring import AIScoringService


class OfferService:
    def __init__(self, db: InMemoryDB, bus: EventBus, scorer: AIScoringService) -> None:
        self.db = db
        self.bus = bus
        self.scorer = scorer

    def create_offer(self, offer: Offer) -> Offer:
        self.scorer.score_offer(offer)
        self.db.offers[offer.id] = offer
        self.bus.publish("OfferCreated", {"offer_id": offer.id, "score": offer.score})
        return offer
