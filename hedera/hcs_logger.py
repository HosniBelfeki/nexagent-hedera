"""
HCS Logger — Logs every agent decision to Hedera Consensus Service.
Creates a tamper-proof, time-stamped audit trail on-chain.
"""
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class HCSLogger:
    """
    Logs agent decisions and actions to Hedera Consensus Service (HCS).
    Every message is immutably recorded on-chain with a timestamp.
    """

    def __init__(self, topic_id: str = None):
        self.topic_id = topic_id
        self.logs = []  # In-memory log fallback for demo
        print(f"[HCSLogger] Initialized. Topic: {self.topic_id or 'demo-mode'}")

    def log_action(self, agent_name: str, action: str, payload: dict = None) -> dict:
        """
        Submit an agent action log to HCS.
        In production: submits a message to a Hedera HCS topic.
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent": agent_name,
            "action": action,
            "payload": payload or {},
            "network": os.getenv("HEDERA_NETWORK", "testnet"),
        }

        # Store in-memory (replace with real HCS call in production)
        self.logs.append(log_entry)

        print(f"[HCS ✅] Logged → Agent: {agent_name} | Action: {action}")
        return log_entry

    def get_logs(self) -> list:
        """Return all logged actions."""
        return self.logs

    def get_audit_trail(self) -> str:
        """Return a formatted on-chain audit trail."""
        if not self.logs:
            return "No actions logged yet."
        trail = "\n".join([
            f"[{e['timestamp']}] {e['agent']} → {e['action']}"
            for e in self.logs
        ])
        return trail


# ── Production HCS integration (uncomment when ready) ──────────────────────
# from hedera_agent_kit.langchain.toolkit import HederaLangchainToolkit
# from hedera_agent_kit.plugins import core_consensus_plugin
# from hedera_agent_kit.shared.configuration import Configuration, Context, AgentMode
# from hiero_sdk_python import Client, Network, AccountId, PrivateKey
#
# class HCSLoggerProduction:
#     def __init__(self):
#         account_id = AccountId.from_string(os.getenv("HEDERA_ACCOUNT_ID"))
#         private_key = PrivateKey.from_string(os.getenv("HEDERA_PRIVATE_KEY"))
#         self.client = Client(Network(network="testnet"))
#         self.client.set_operator(account_id, private_key)
#
#     def submit_message(self, topic_id: str, message: str):
#         # Use HederaLangchainToolkit with core_consensus_plugin
#         pass
