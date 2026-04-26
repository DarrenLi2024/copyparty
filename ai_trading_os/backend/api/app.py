from __future__ import annotations

from ai_trading_os.backend.framework import APIRouter, FastAPI
from ai_trading_os.backend.models import InMemoryDB, Inquiry, Offer
from ai_trading_os.backend.events import EventBus
from ai_trading_os.backend.services.agent_orchestrator import AgentOrchestrator
from ai_trading_os.backend.services.inquiry_service import InquiryService
from ai_trading_os.backend.services.matching_service import MatchingService
from ai_trading_os.backend.services.offer_service import OfferService
from ai_trading_os.backend.services.pricing_service import PricingService
from ai_trading_os.backend.services.scoring import AIScoringService


db = InMemoryDB()
bus = EventBus()
scorer = AIScoringService()
inquiry_service = InquiryService(db, bus, scorer)
offer_service = OfferService(db, bus, scorer)
pricing_service = PricingService(db)
matching_service = MatchingService(db, bus, pricing_service)
orchestrator = AgentOrchestrator()

app = FastAPI(title="Anxinyi AI Trading OS")

inquiry_router = APIRouter(prefix="/inquiry", tags=["Inquiry"])
offer_router = APIRouter(prefix="/offer", tags=["Offer"])
match_router = APIRouter(prefix="/match", tags=["Matching"])
dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@inquiry_router.post("")
def create_inquiry(payload: dict) -> dict:
    item = Inquiry(**payload)
    created = inquiry_service.create_inquiry(item)
    return {"id": created.id, "score": created.score}


@offer_router.post("")
def create_offer(payload: dict) -> dict:
    item = Offer(**payload)
    created = offer_service.create_offer(item)
    return {"id": created.id, "score": created.score}


@match_router.get("/{inquiry_id}")
def get_matches(inquiry_id: str) -> dict:
    matches = matching_service.find_top_matches(inquiry_id)
    workflow = [orchestrator.run(m) for m in matches]
    return {
        "matches": [m.__dict__ for m in matches],
        "agent_actions": workflow,
    }


@dashboard_router.get("/buyer")
def buyer_dashboard() -> dict:
    return {
        "kpi": {
            "total_offers": len(db.offers),
            "total_matches": len(db.matches),
        },
        "top_suppliers": sorted(db.offers.values(), key=lambda x: x.score, reverse=True)[:5],
    }


@dashboard_router.get("/sales")
def sales_dashboard() -> dict:
    return {
        "kpi": {
            "total_inquiries": len(db.inquiries),
            "total_matches": len(db.matches),
        },
        "inquiry_pipeline": sorted(db.inquiries.values(), key=lambda x: x.created_at, reverse=True)[:20],
    }


for router in [inquiry_router, offer_router, match_router, dashboard_router]:
    app.include_router(router)
