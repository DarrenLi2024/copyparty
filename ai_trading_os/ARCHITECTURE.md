# AI Trading OS Architecture (Amazon-scale baseline)

## 1) Backend microservices architecture

- **API Gateway**: authn/authz, tenant routing, rate limiting.
- **Ingestion Service**: email/chat/OCR adapters publish normalized events.
- **Parsing Service**: AI extraction to canonical Inquiry/Offer payloads.
- **Inquiry Service** (FastAPI): persists demand, computes demand score, emits `InquiryCreated`.
- **Offer Service** (FastAPI): persists supply, computes supply score, emits `OfferCreated`.
- **Matching Service** (FastAPI + stream workers): real-time candidate retrieval + ranking, emits `Matched`.
- **Pricing Service** (FastAPI): market-aware suggested prices and confidence interval.
- **Agent Orchestrator**: coordinates Sales/Buyer/Pricing/Risk agents with HITL gates.
- **Notification Service**: WebSocket fanout to dashboards, alerting to Slack/Email.
- **Analytics/Learning Service**: feature store + model retraining + A/B testing.

### Event-driven topology (Kafka)

`InquiryCreated -> InquiryScored -> OfferCreated -> OfferScored -> MatchRequested -> Matched -> QuoteSuggested -> ExecutionDecided -> FeedbackCaptured`

### Scale patterns

- Outbox pattern + idempotency keys for exactly-once business semantics.
- CQRS for query-heavy dashboards.
- Redis for hot-part-number cache and stream state.
- SLOs: p99 matching latency < 250ms, event lag < 2s, API availability 99.95%.

## 2) Database schema (PostgreSQL)

See `ai_trading_os/backend/models.py` for canonical entities and repository abstraction.
Production schema should include partitioned tables:

- `inquiries`
- `offers`
- `matches`
- `deal_feedback`
- `supplier_metrics`
- `customer_metrics`
- `model_versions`

## 3) API design

Implemented in `ai_trading_os/backend/api/app.py`:

- `POST /inquiry`
- `POST /offer`
- `GET /match/{inquiry_id}`
- `GET /dashboard/buyer`
- `GET /dashboard/sales`

## 4) Frontend structure (Next.js)

- `/buyer`: KPI cards, match cards, supplier ranking, price trend chart.
- `/sales`: inquiry pipeline, recommended matches, conversion funnel.
- `/cfo`: revenue/margin/cashflow, ROI panel.
- Shared components: `MatchingCard`, `ScoreBadge`, `PriceTrendChart`, `Heatmap`.
- Real-time transport: WebSocket channel per tenant for incremental updates.

## 5) Agent design

- **SalesAgent**: demand scoring, follow-up strategy.
- **BuyerAgent**: supplier ranking, fulfillment-risk checks.
- **PricingAgent**: quote recommendation + margin guardrails.
- **RiskAgent**: anomaly detection (price spikes, unreliable suppliers, compliance flags).

Policy in `AgentOrchestrator`:

- `match_score > 0.8`: auto push
- `0.5 <= match_score <= 0.8`: human review
- `< 0.5`: discard
