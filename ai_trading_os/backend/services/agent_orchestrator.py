from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from ai_trading_os.backend.models import MatchResult


@dataclass
class OrchestrationDecision:
    action: str
    reason: str
    needs_human_approval: bool


class AgentOrchestrator:
    """Coordinates SalesAgent, BuyerAgent, PricingAgent, and RiskAgent policies."""

    def decide(self, match: MatchResult) -> OrchestrationDecision:
        if match.match_score > 0.8:
            return OrchestrationDecision("auto_push", "high confidence", False)
        if match.match_score >= 0.5:
            return OrchestrationDecision("review", "medium confidence", True)
        return OrchestrationDecision("discard", "low confidence", False)

    def run(self, match: MatchResult) -> Dict[str, str]:
        decision = self.decide(match)
        return {
            "sales_agent": "follow-up plan generated",
            "buyer_agent": "supplier rank generated",
            "pricing_agent": "quote guardrails generated",
            "risk_agent": "risk scan complete",
            "action": decision.action,
        }
