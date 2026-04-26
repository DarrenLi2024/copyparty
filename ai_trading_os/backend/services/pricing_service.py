from __future__ import annotations

from statistics import mean

from ai_trading_os.backend.models import InMemoryDB, Inquiry


class PricingService:
    def __init__(self, db: InMemoryDB) -> None:
        self.db = db

    def suggest_price(self, inquiry: Inquiry) -> float:
        same_part_prices = [x.price for x in self.db.offers.values() if x.part_number == inquiry.part_number]
        if not same_part_prices:
            return inquiry.target_price
        market = mean(same_part_prices)
        return round((market * 0.7) + (inquiry.target_price * 0.3), 4)
