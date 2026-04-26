from ai_trading_os.backend.api.app import app, bus, inquiry_service, matching_service, offer_service
from ai_trading_os.backend.models import Inquiry, Offer
from ai_trading_os.backend.services.agent_orchestrator import AgentOrchestrator


def test_routes_registered():
    route_map = app.route_map()
    assert "/inquiry" in route_map["POST"]
    assert "/offer" in route_map["POST"]
    assert "/dashboard/buyer" in route_map["GET"]


def test_create_and_match_flow():
    inq = inquiry_service.create_inquiry(
        Inquiry(customer_name="ACME", part_number="STM32F103", brand="ST", quantity=1000, target_price=2.1)
    )
    offer_service.create_offer(
        Offer(
            supplier_name="VendorA",
            part_number="STM32F103",
            brand="ST",
            quantity=1200,
            price=2.0,
            date_code="2419",
            reliability=0.9,
        )
    )
    results = matching_service.find_top_matches(inq.id)
    assert results
    assert results[0].match_score > 0.8


def test_event_bus_and_orchestration_policy():
    names = [evt.name for evt in bus.history]
    assert "InquiryCreated" in names
    assert "OfferCreated" in names
    assert "Matched" in names

    orch = AgentOrchestrator()
    decision = orch.decide(bus_history_match())
    assert decision.action == "auto_push"


def bus_history_match():
    class _M:
        match_score = 0.95

    return _M()
