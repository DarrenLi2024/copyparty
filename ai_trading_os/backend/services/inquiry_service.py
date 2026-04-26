from __future__ import annotations

from ai_trading_os.backend.events import EventBus
from ai_trading_os.backend.models import InMemoryDB, Inquiry
from ai_trading_os.backend.services.scoring import AIScoringService


class InquiryService:
    def __init__(self, db: InMemoryDB, bus: EventBus, scorer: AIScoringService) -> None:
        self.db = db
        self.bus = bus
        self.scorer = scorer

    def create_inquiry(self, inquiry: Inquiry) -> Inquiry:
        self.scorer.score_inquiry(inquiry)
        self.db.inquiries[inquiry.id] = inquiry
        self.bus.publish("InquiryCreated", {"inquiry_id": inquiry.id, "score": inquiry.score})
        return inquiry
