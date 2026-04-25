"""
NexAgent FastAPI Backend — REST API for the NexAgent system.
Exposes endpoints to run agent workflows, view HCS logs, and check payments.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from config.settings import settings
from hedera.hcs_logger import HCSLogger
from hedera.hts_payments import HTSPayments
from hedera.hcs10_registry import HCS10Registry

app = FastAPI(
    title="NexAgent API",
    description="Autonomous AI Agents powered by Hedera DLT — NexAgent by Proof of Intelligence",
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared instances
hcs_logger = HCSLogger()
hts_payments = HTSPayments()
hcs10_registry = HCS10Registry()


# ── Request/Response Models ───────────────────────────────────────────────────
class TaskRequest(BaseModel):
    task: str
    agent_hint: Optional[str] = None  # "verifier", "processor", "general"

class TaskResponse(BaseModel):
    task: str
    task_type: str
    final_output: str
    hbar_charged: float
    audit_trail: list


# ── Endpoints ─────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "name": "NexAgent",
        "version": settings.APP_VERSION,
        "tagline": "Autonomous AI Agents anchored to Hedera's trust layer",
        "team": "Proof of Intelligence — Hosni Belfeki",
        "hackathon": "DDiB 2026 — Deep Dive into Blockchain",
        "network": settings.HEDERA_NETWORK,
        "status": "running ✅",
    }

@app.get("/health")
def health():
    return {"status": "ok", "hedera_network": settings.HEDERA_NETWORK}

@app.post("/run", response_model=TaskResponse)
def run_task(request: TaskRequest):
    """Run the NexAgent multi-agent pipeline on a task."""
    try:
        from agents.orchestrator import run_nexagent
        result = run_nexagent(request.task)
        return TaskResponse(
            task=request.task,
            task_type=result.get("task_type", "unknown"),
            final_output=result.get("final_output", ""),
            hbar_charged=result.get("hbar_charged", 0.0),
            audit_trail=hcs_logger.get_logs(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs")
def get_hcs_logs():
    """Get all on-chain HCS audit logs."""
    return {
        "total": len(hcs_logger.get_logs()),
        "logs": hcs_logger.get_logs(),
        "source": "Hedera Consensus Service (HCS)",
    }

@app.get("/payments")
def get_payments():
    """Get all HBAR micropayment transactions between agents."""
    return {
        "total_transactions": len(hts_payments.get_transactions()),
        "transactions": hts_payments.get_transactions(),
        "balance_summary": hts_payments.get_balance_summary(),
        "currency": "HBAR",
    }

@app.get("/agents")
def get_agents():
    """List all available agents and their roles."""
    return {
        "agents": [
            {"name": "RouterAgent", "role": "Routes tasks to the right specialized agent"},
            {"name": "VerifierAgent", "role": "Verifies documents, data integrity, and authenticity"},
            {"name": "ProcessorAgent", "role": "Processes, extracts, and analyzes data"},
            {"name": "GeneralAgent", "role": "Handles general tasks and questions"},
            {"name": "FinalizerAgent", "role": "Compiles results and logs final audit trail to HCS"},
        ]
    }


# ── HCS-10 Registry Endpoints ─────────────────────────────────────────────────
@app.get("/registry")
def get_registry_summary():
    """Get HCS-10 agent registry summary."""
    return hcs10_registry.get_registry_summary()


@app.post("/registry/register")
def register_agent(name: str, description: str, capabilities: str, fee_hbar: float = 0.0):
    """Register a new AI agent on the HCS-10 network."""
    try:
        caps = [c.strip() for c in capabilities.split(",")]
        agent = hcs10_registry.register_agent(name, description, caps, fee_hbar=fee_hbar)
        return {"status": "registered", "agent": agent}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/registry/agents")
def list_registered_agents(name_filter: Optional[str] = None):
    """List agents registered on the HCS-10 network."""
    return {"agents": hcs10_registry.find_registrations(name_filter=name_filter)}


@app.post("/registry/connect")
def create_connection(from_agent_id: str, to_agent_id: str):
    """Initiate an HCS-10 agent-to-agent connection."""
    try:
        conn = hcs10_registry.initiate_connection(from_agent_id, to_agent_id)
        return {"status": "pending", "connection": conn}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/registry/connect/{connection_id}/accept")
def accept_connection(connection_id: str):
    """Accept a pending HCS-10 connection."""
    try:
        conn = hcs10_registry.accept_connection(connection_id)
        return {"status": "active", "connection": conn}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/registry/connections")
def list_connections(agent_id: Optional[str] = None):
    """List HCS-10 agent connections."""
    return {"connections": hcs10_registry.list_connections(agent_id=agent_id)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
