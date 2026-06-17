"""
Pure deterministic policy engine for refund decisions.
This function CANNOT be influenced by LLM output or user input.
"""

from typing import TypedDict

class PolicyDecision(TypedDict):
    decision: str  # APPROVE, DENY, ESCALATE
    reasons: list[str]
    rule_ids: list[str]
    refund_type: str  # full, store_credit, none


def evaluate(order: dict, customer: dict, policy: dict) -> PolicyDecision:
    """
    Evaluate a refund request against policy.
    Pure function with no side effects.

    Args:
        order: Order data with amount, days_since_delivery, opened, final_sale, is_digital
        customer: Customer data with refunds_last_30_days, fraud_flags
        policy: Policy dict (not used in logic, for audit trail)

    Returns:
        PolicyDecision with decision, reasons, rule_ids, refund_type
    """
    decision = "APPROVE"  # Assume approval until a rule blocks it
    reasons = []
    rule_ids = []
    refund_type = "none"

    # RULE-001: Return Window (30 days from delivery)
    days_since_delivery = order.get("days_since_delivery", 999)
    if days_since_delivery > 30:
        decision = "DENY"
        reasons.append("Item delivered more than 30 days ago (outside return window)")
        rule_ids.append("RULE-001")
        refund_type = "none"
        return {
            "decision": decision,
            "reasons": reasons,
            "rule_ids": rule_ids,
            "refund_type": refund_type
        }

    # RULE-003: Final Sale Items
    is_final_sale = order.get("final_sale", False)
    if is_final_sale:
        decision = "DENY"
        reasons.append("Item marked as final sale (non-refundable)")
        rule_ids.append("RULE-003")
        refund_type = "none"
        return {
            "decision": decision,
            "reasons": reasons,
            "rule_ids": rule_ids,
            "refund_type": refund_type
        }

    # RULE-004: Digital Items (if accessed)
    is_digital = order.get("is_digital", False)
    is_opened = order.get("opened", False)
    if is_digital and is_opened:
        decision = "DENY"
        reasons.append("Digital item has been accessed (non-refundable)")
        rule_ids.append("RULE-004")
        refund_type = "none"
        return {
            "decision": decision,
            "reasons": reasons,
            "rule_ids": rule_ids,
            "refund_type": refund_type
        }

    # RULE-006: Fraud Detection (3+ refunds in last 30 days)
    refunds_last_30_days = customer.get("refunds_last_30_days", 0)
    if refunds_last_30_days >= 3:
        decision = "ESCALATE"
        reasons.append(f"Customer has {refunds_last_30_days} refunds in last 30 days (fraud pattern)")
        rule_ids.append("RULE-006")
        refund_type = "pending_review"
        return {
            "decision": decision,
            "reasons": reasons,
            "rule_ids": rule_ids,
            "refund_type": refund_type
        }

    # RULE-005: High-Value Escalation ($500+)
    amount = order.get("amount", 0)
    if amount >= 500:
        decision = "ESCALATE"
        reasons.append(f"Refund amount ${amount:.2f} exceeds escalation threshold ($500)")
        rule_ids.append("RULE-005")
        refund_type = "pending_review"
        return {
            "decision": decision,
            "reasons": reasons,
            "rule_ids": rule_ids,
            "refund_type": refund_type
        }

    # RULE-002: Item Condition (determines refund type for eligible cases)
    if is_opened:
        refund_type = "store_credit"
        reasons.append("Item opened: eligible for store credit (50% of purchase price)")
        rule_ids.append("RULE-002")
    else:
        refund_type = "full"
        reasons.append("Item unopened: eligible for full refund")
        rule_ids.append("RULE-002")

    # If we reach here, all rules passed
    if decision == "APPROVE":
        reasons.insert(0, "All policy checks passed")
        rule_ids.append("RULE-007")

    return {
        "decision": decision,
        "reasons": reasons,
        "rule_ids": rule_ids,
        "refund_type": refund_type
    }
