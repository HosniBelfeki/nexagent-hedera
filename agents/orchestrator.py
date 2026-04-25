"""
NexAgent Orchestrator — LangGraph Multi-Agent Supervisor.
Coordinates specialized agents and logs all decisions to Hedera HCS.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import TypedDict, List, Annotated
import operator
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from config.settings import settings
from hedera.hcs_logger import HCSLogger
from hedera.hts_payments import HTSPayments


# ── Shared State ─────────────────────────────────────────────────────────────
class AgentState(TypedDict):
    messages: Annotated[List, operator.add]
    task: str
    task_type: str
    verifier_result: str
    processor_result: str
    final_output: str
    hbar_charged: float


# ── LLM Setup (Groq — Free) ──────────────────────────────────────────────────
def get_llm():
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in .env — get a free key at https://console.groq.com")
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0.1,
    )


# ── Hedera Services ──────────────────────────────────────────────────────────
hcs_logger = HCSLogger()
hts_payments = HTSPayments()


# ── Agent Nodes ──────────────────────────────────────────────────────────────

def router_node(state: AgentState) -> AgentState:
    """Routes the task to the correct specialized agent."""
    task = state["task"]
    hcs_logger.log_action("RouterAgent", "route_task", {"task": task[:100]})

    task_lower = task.lower()
    if any(kw in task_lower for kw in ["verify", "check", "validate", "authenticate"]):
        task_type = "verification"
    elif any(kw in task_lower for kw in ["process", "extract", "analyze", "summarize"]):
        task_type = "processing"
    else:
        task_type = "general"

    print(f"[RouterAgent 🧭] Task type detected: {task_type}")
    return {**state, "task_type": task_type}


def verifier_agent_node(state: AgentState) -> AgentState:
    """Verifies documents, data integrity, and authenticity."""
    hcs_logger.log_action("VerifierAgent", "start_verification", {"task": state["task"][:100]})
    hts_payments.charge_for_task("Orchestrator", "VerifierAgent", "document_verification", 0.01)

    llm = get_llm()
    messages = [
        SystemMessage(content="""You are VerifierAgent — a specialized AI agent on the NexAgent 
        decentralized network. Your role is to VERIFY documents, data integrity, and authenticity.
        Your decisions are logged immutably on the Hedera Consensus Service (HCS).
        Be precise, structured, and always provide a verification status: VERIFIED / FAILED / PENDING."""),
        HumanMessage(content=f"Task to verify: {state['task']}")
    ]

    result = llm.invoke(messages)
    hcs_logger.log_action("VerifierAgent", "verification_complete", {"status": "done"})

    print(f"[VerifierAgent ✅] Verification complete")
    return {**state, "verifier_result": result.content}


def processor_agent_node(state: AgentState) -> AgentState:
    """Processes, extracts, and analyzes data from tasks."""
    hcs_logger.log_action("ProcessorAgent", "start_processing", {"task": state["task"][:100]})
    hts_payments.charge_for_task("Orchestrator", "ProcessorAgent", "data_processing", 0.01)

    llm = get_llm()
    messages = [
        SystemMessage(content="""You are ProcessorAgent — a specialized AI agent on the NexAgent 
        decentralized network. Your role is to PROCESS, EXTRACT, and ANALYZE data.
        Your decisions are logged immutably on the Hedera Consensus Service (HCS).
        Be structured, extract key information, and present results clearly."""),
        HumanMessage(content=f"Task to process: {state['task']}")
    ]

    result = llm.invoke(messages)
    hcs_logger.log_action("ProcessorAgent", "processing_complete", {"status": "done"})

    print(f"[ProcessorAgent 🔄] Processing complete")
    return {**state, "processor_result": result.content}


def general_agent_node(state: AgentState) -> AgentState:
    """Handles general tasks and questions."""
    hcs_logger.log_action("GeneralAgent", "start_task", {"task": state["task"][:100]})
    hts_payments.charge_for_task("Orchestrator", "GeneralAgent", "general_task", 0.005)

    llm = get_llm()
    messages = [
        SystemMessage(content="""You are GeneralAgent — a versatile AI agent on the NexAgent 
        decentralized network. Handle any task not covered by specialized agents.
        Your decisions are logged immutably on the Hedera Consensus Service."""),
        HumanMessage(content=f"Task: {state['task']}")
    ]

    result = llm.invoke(messages)
    hcs_logger.log_action("GeneralAgent", "task_complete", {"status": "done"})

    # Put result in appropriate field
    return {**state, "processor_result": result.content}


def finalizer_node(state: AgentState) -> AgentState:
    """Combines results and creates the final output."""
    hcs_logger.log_action("FinalizerAgent", "compile_results", {})

    results = []
    if state.get("verifier_result"):
        results.append(f"🔍 VERIFICATION RESULT:\n{state['verifier_result']}")
    if state.get("processor_result"):
        results.append(f"⚙️ PROCESSING RESULT:\n{state['processor_result']}")

    balance = hts_payments.get_balance_summary()
    audit = hcs_logger.get_audit_trail()

    final = "\n\n".join(results)
    final += f"\n\n📊 ON-CHAIN AUDIT TRAIL (Hedera HCS):\n{audit}"

    hcs_logger.log_action("FinalizerAgent", "workflow_complete", {"success": True})
    total_charged = sum(tx["amount_hbar"] for tx in hts_payments.get_transactions())

    print(f"[FinalizerAgent 🏁] Workflow complete. Total HBAR charged: {total_charged}")
    return {**state, "final_output": final, "hbar_charged": total_charged}


# ── Routing Logic ─────────────────────────────────────────────────────────────
def route_to_agent(state: AgentState) -> str:
    task_type = state.get("task_type", "general")
    if task_type == "verification":
        return "verifier"
    elif task_type == "processing":
        return "processor"
    else:
        return "general"


# ── Build Graph ───────────────────────────────────────────────────────────────
def build_nexagent_graph():
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("router", router_node)
    graph.add_node("verifier", verifier_agent_node)
    graph.add_node("processor", processor_agent_node)
    graph.add_node("general", general_agent_node)
    graph.add_node("finalizer", finalizer_node)

    # Entry point
    graph.set_entry_point("router")

    # Conditional routing
    graph.add_conditional_edges(
        "router",
        route_to_agent,
        {
            "verifier": "verifier",
            "processor": "processor",
            "general": "general",
        }
    )

    # All agents → finalizer → END
    graph.add_edge("verifier", "finalizer")
    graph.add_edge("processor", "finalizer")
    graph.add_edge("general", "finalizer")
    graph.add_edge("finalizer", END)

    return graph.compile()


# ── Main Runner ───────────────────────────────────────────────────────────────
def run_nexagent(task: str) -> dict:
    """Run the NexAgent pipeline for a given task."""
    print(f"\n{'='*60}")
    print(f"🤖 NexAgent — Powered by Hedera DLT")
    print(f"{'='*60}")
    print(f"📋 Task: {task}\n")

    app = build_nexagent_graph()
    initial_state: AgentState = {
        "messages": [],
        "task": task,
        "task_type": "",
        "verifier_result": "",
        "processor_result": "",
        "final_output": "",
        "hbar_charged": 0.0,
    }

    result = app.invoke(initial_state)

    print(f"\n{'='*60}")
    print(f"✅ FINAL OUTPUT:\n{result['final_output']}")
    print(f"{'='*60}\n")

    return result


if __name__ == "__main__":
    # Example tasks
    tasks = [
        "Verify this supplier invoice: INV-2026-001, Amount: $5,000, Vendor: TechCorp",
        "Extract key information from: Meeting notes about blockchain procurement strategy Q2 2026",
        "What are the main benefits of using Hedera HCS for AI agent logging?",
    ]
    run_nexagent(tasks[0])
