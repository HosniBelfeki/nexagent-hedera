"""
HTS Payments — Handles HBAR micropayments between agents via Hedera Token Service.
Enables the Agent Economy: agents earn and pay per task execution.
"""
import os
from datetime import datetime

class HTSPayments:
    """
    Manages HBAR micropayments for agent task execution.
    Each agent charges a fee per task, enabling a self-sustaining agent economy.
    """

    # Default fee per task (in HBAR)
    DEFAULT_FEE_HBAR = 0.01

    def __init__(self):
        self.account_id = os.getenv("HEDERA_ACCOUNT_ID", "demo")
        self.transactions = []
        print(f"[HTSPayments] Initialized for account: {self.account_id}")

    def charge_for_task(self, from_agent: str, to_agent: str, task: str, fee_hbar: float = None) -> dict:
        """
        Record an HBAR micropayment between two agents for a completed task.
        In production: submits a real HBAR transfer on Hedera Testnet.
        """
        fee = fee_hbar or self.DEFAULT_FEE_HBAR
        tx = {
            "id": f"tx_{len(self.transactions)+1}",
            "timestamp": datetime.utcnow().isoformat(),
            "from": from_agent,
            "to": to_agent,
            "task": task,
            "amount_hbar": fee,
            "status": "confirmed",
            "network": os.getenv("HEDERA_NETWORK", "testnet"),
        }
        self.transactions.append(tx)
        print(f"[HTS 💸] {fee} HBAR: {from_agent} → {to_agent} for '{task}'")
        return tx

    def get_balance_summary(self) -> dict:
        """Return earnings/spending summary per agent."""
        summary = {}
        for tx in self.transactions:
            summary.setdefault(tx["from"], {"earned": 0, "spent": 0})
            summary.setdefault(tx["to"], {"earned": 0, "spent": 0})
            summary[tx["from"]]["spent"] += tx["amount_hbar"]
            summary[tx["to"]]["earned"] += tx["amount_hbar"]
        return summary

    def get_transactions(self) -> list:
        return self.transactions


# ── Production HTS integration (uncomment when ready) ──────────────────────
# Use HederaLangchainToolkit with core_token_plugin for real HBAR transfers
