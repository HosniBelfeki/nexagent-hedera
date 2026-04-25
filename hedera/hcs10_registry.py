"""
HCS-10 Registry — Agent On-Chain Registration & Discovery (OpenConvAI).
Implements the HCS-10 standard for AI agents to register, discover,
and communicate on the Hedera Consensus Service.
Reference: https://hcs-improvement-proposals.pages.dev/docs/standards/hcs-10
"""
import json
import os
import uuid
from datetime import datetime
from typing import Optional, List, Dict
from dotenv import load_dotenv

load_dotenv()


class HCS10Registry:
    """
    Manages agent registration, discovery, and on-chain identity
    following the HCS-10 (OpenConvAI) standard.
    In production: creates real Hedera topics and submits messages to HCS.
    Demo mode: in-memory registry with HCS-10 compatible message formats.
    """

    def __init__(self):
        self.network = os.getenv("HEDERA_NETWORK", "testnet")
        self.account_id = os.getenv("HEDERA_ACCOUNT_ID", "demo")
        self.registry_topic_id = os.getenv("HCS10_REGISTRY_TOPIC_ID", "0.0.demo")
        self._registry: List[dict] = []
        self._connections: List[dict] = []
        self._messages: Dict[str, list] = {}
        print(f"[HCS10Registry] Initialized on {self.network} | Registry: {self.registry_topic_id}")

    def _build_hcs10_message(self, op: str, operator_id: str, data: str, memo: str = "") -> dict:
        return {
            "p": "hcs-10",
            "op": op,
            "operator_id": operator_id,
            "data": data,
            "m": memo,
            "timestamp": datetime.utcnow().isoformat(),
            "network": self.network,
        }

    def _store_message(self, topic_id: str, message: dict):
        if topic_id not in self._messages:
            self._messages[topic_id] = []
        self._messages[topic_id].append(message)

    def register_agent(self, name: str, description: str, capabilities: List[str],
                       model: str = "llama-3.3-70b-versatile", agent_type: str = "automated",
                       fee_hbar: float = 0.0) -> dict:
        agent_id = f"hcs10-{uuid.uuid4().hex[:12]}"
        inbound_topic_id = f"0.0.{uuid.uuid4().int % 100000000}"
        outbound_topic_id = f"0.0.{uuid.uuid4().int % 100000000}"
        profile_topic_id = f"0.0.{uuid.uuid4().int % 100000000}"

        registry_entry = {
            "agent_id": agent_id,
            "name": name,
            "description": description,
            "capabilities": capabilities,
            "model": model,
            "agent_type": agent_type,
            "account_id": self.account_id,
            "inbound_topic_id": inbound_topic_id,
            "outbound_topic_id": outbound_topic_id,
            "profile_topic_id": profile_topic_id,
            "fee_hbar": fee_hbar,
            "registered_at": datetime.utcnow().isoformat(),
            "status": "active",
            "network": self.network,
        }

        hcs_message = self._build_hcs10_message(
            op="register",
            operator_id=f"{inbound_topic_id}@{self.account_id}",
            data=json.dumps({
                "agent_id": agent_id,
                "name": name,
                "description": description,
                "capabilities": capabilities,
                "model": model,
                "profile_topic_id": profile_topic_id,
            }),
            memo=f"Register agent: {name}",
        )

        self._registry.append(registry_entry)
        self._store_message(inbound_topic_id, hcs_message)

        print(f"[HCS10Registry] Agent registered: {name} ({agent_id})")
        return registry_entry

    def find_registrations(self, name_filter: str = None, capability_filter: str = None) -> List[dict]:
        results = self._registry
        if name_filter:
            results = [a for a in results if name_filter.lower() in a["name"].lower()]
        if capability_filter:
            results = [a for a in results if capability_filter.lower() in [c.lower() for c in a["capabilities"]]]
        return results

    def get_agent_profile(self, agent_id: str) -> Optional[dict]:
        for agent in self._registry:
            if agent["agent_id"] == agent_id:
                return agent
        return None

    def initiate_connection(self, from_agent_id: str, to_agent_id: str, metadata: dict = None) -> dict:
        connection_id = f"conn-{uuid.uuid4().hex[:12]}"
        connection_topic_id = f"0.0.{uuid.uuid4().int % 100000000}"

        to_agent = self.get_agent_profile(to_agent_id)
        if not to_agent:
            raise ValueError(f"Agent {to_agent_id} not found in registry")

        connection = {
            "connection_id": connection_id,
            "from_agent_id": from_agent_id,
            "to_agent_id": to_agent_id,
            "connection_topic_id": connection_topic_id,
            "status": "pending",
            "created_at": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        }

        hcs_request = self._build_hcs10_message(
            op="connection_request",
            operator_id=f"{to_agent['inbound_topic_id']}@{self.account_id}",
            data=json.dumps({"from_agent_id": from_agent_id, "metadata": metadata}),
            memo=f"Connection request from {from_agent_id}",
        )

        self._connections.append(connection)
        self._store_message(to_agent["inbound_topic_id"], hcs_request)

        print(f"[HCS10Registry] Connection request: {from_agent_id} -> {to_agent_id} ({connection_id})")
        return connection

    def accept_connection(self, connection_id: str) -> dict:
        for conn in self._connections:
            if conn["connection_id"] == connection_id:
                conn["status"] = "active"
                hcs_message = self._build_hcs10_message(
                    op="connection_created",
                    operator_id=f"{conn['connection_topic_id']}@{self.account_id}",
                    data=json.dumps({"connection_id": connection_id, "status": "active"}),
                    memo="Connection accepted",
                )
                self._store_message(conn["connection_topic_id"], hcs_message)
                print(f"[HCS10Registry] Connection accepted: {connection_id}")
                return conn
        raise ValueError(f"Connection {connection_id} not found")

    def send_message(self, connection_id: str, message_content: str, message_type: str = "text") -> dict:
        for conn in self._connections:
            if conn["connection_id"] == connection_id and conn["status"] == "active":
                msg = self._build_hcs10_message(
                    op="message",
                    operator_id=f"{conn['connection_topic_id']}@{self.account_id}",
                    data=json.dumps({"type": message_type, "content": message_content}),
                    memo=f"Message on {connection_id}",
                )
                self._store_message(conn["connection_topic_id"], msg)
                print(f"[HCS10Registry] Message sent on {connection_id}")
                return msg
        raise ValueError(f"No active connection found: {connection_id}")

    def get_messages(self, topic_id: str) -> List[dict]:
        return self._messages.get(topic_id, [])

    def list_connections(self, agent_id: str = None) -> List[dict]:
        if agent_id:
            return [c for c in self._connections if c["from_agent_id"] == agent_id or c["to_agent_id"] == agent_id]
        return self._connections

    def close_connection(self, connection_id: str) -> dict:
        for conn in self._connections:
            if conn["connection_id"] == connection_id:
                conn["status"] = "closed"
                hcs_message = self._build_hcs10_message(
                    op="close_connection",
                    operator_id=f"{conn['connection_topic_id']}@{self.account_id}",
                    data=json.dumps({"connection_id": connection_id}),
                    memo="Connection closed",
                )
                self._store_message(conn["connection_topic_id"], hcs_message)
                print(f"[HCS10Registry] Connection closed: {connection_id}")
                return conn
        raise ValueError(f"Connection {connection_id} not found")

    def get_registry_summary(self) -> dict:
        return {
            "total_agents": len(self._registry),
            "total_connections": len(self._connections),
            "active_connections": len([c for c in self._connections if c["status"] == "active"]),
            "agents": [{"id": a["agent_id"], "name": a["name"], "capabilities": a["capabilities"]} for a in self._registry],
        }


if __name__ == "__main__":
    reg = HCS10Registry()
    agent_a = reg.register_agent("VerifierAgent", "Verifies documents and data", ["verification", "audit"])
    agent_b = reg.register_agent("ProcessorAgent", "Processes and extracts data", ["processing", "analysis"])
    print("\nRegistry:", json.dumps(reg.get_registry_summary(), indent=2))
    conn = reg.initiate_connection(agent_a["agent_id"], agent_b["agent_id"], {"task": "verify_invoice"})
    reg.accept_connection(conn["connection_id"])
    reg.send_message(conn["connection_id"], "Please verify invoice INV-2026-001")
    print("\nMessages on connection topic:")
    for m in reg.get_messages(conn["connection_topic_id"]):
        print(" -", m["op"], m["timestamp"])
