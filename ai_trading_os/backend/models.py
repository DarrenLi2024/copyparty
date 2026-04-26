from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4


@dataclass
class Inquiry:
    customer_name: str
    part_number: str
    brand: str
    quantity: int
    target_price: float
    urgency: float = 0.5
    id: str = field(default_factory=lambda: str(uuid4()))
    score: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Offer:
    supplier_name: str
    part_number: str
    brand: str
    quantity: int
    price: float
    date_code: str
    reliability: float = 0.5
    id: str = field(default_factory=lambda: str(uuid4()))
    score: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MatchResult:
    inquiry_id: str
    offer_id: str
    match_score: float
    suggested_price: float


@dataclass
class DealFeedback:
    match_id: str
    converted: bool
    response_time_s: int
    margin: float


class InMemoryDB:
    """Simple testable repository layer (swappable with PostgreSQL)."""

    def __init__(self) -> None:
        self.inquiries: Dict[str, Inquiry] = {}
        self.offers: Dict[str, Offer] = {}
        self.matches: List[MatchResult] = []
        self.feedback: List[DealFeedback] = []

    def get_offer(self, offer_id: str) -> Optional[Offer]:
        return self.offers.get(offer_id)
