"""
Verifier Agent — Document & Data Verification Specialist.
Validates authenticity, integrity, and correctness of documents and data.
Can be used standalone or via the NexAgent Orchestrator.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import settings
from hedera.hcs_logger import HCSLogger
from hedera.hts_payments import HTSPayments


class VerifierAgent:
    """
    Specialized agent for verifying documents, data integrity, and authenticity.
    Logs every verification decision to Hedera HCS for immutability.
    """

    def __init__(self):
        self.name = "VerifierAgent"
        self.hcs_logger = HCSLogger()
        self.hts_payments = HTSPayments()
        self.llm = self._init_llm()

    def _init_llm(self) -> ChatGroq:
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not set in .env — get a free key at https://console.groq.com")
        return ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0.1,
        )

    def verify(self, task: str) -> dict:
        """
        Run a full verification workflow on the given task.
        Returns a structured verification report.
        """
        self.hcs_logger.log_action(self.name, "start_verification", {"task": task[:200]})
        self.hts_payments.charge_for_task("Client", self.name, "document_verification", 0.01)

        messages = [
            SystemMessage(content="""You are VerifierAgent — a specialized AI agent on the NexAgent
            decentralized network. Your role is to VERIFY documents, data integrity, and authenticity.
            Your decisions are logged immutably on the Hedera Consensus Service (HCS).

            Provide a structured verification report with the following sections:
            1. VERIFICATION_STATUS: VERIFIED / FAILED / PENDING
            2. CONFIDENCE_SCORE: 0-100
            3. ISSUES_FOUND: List any problems or anomalies
            4. RECOMMENDATIONS: Suggested next steps
            5. SIGNATURE_HASH: A unique hash for this verification (simulate with a random string)
            """),
            HumanMessage(content=f"Task to verify: {task}")
        ]

        result = self.llm.invoke(messages)
        content = result.content

        # Extract status
        status = "PENDING"
        if "VERIFIED" in content:
            status = "VERIFIED"
        elif "FAILED" in content:
            status = "FAILED"

        self.hcs_logger.log_action(self.name, "verification_complete", {
            "status": status,
            "task_preview": task[:100]
        })

        print(f"[{self.name} ✅] Verification complete — Status: {status}")

        return {
            "agent": self.name,
            "status": status,
            "verification_report": content,
            "task": task,
        }

    def verify_supplier_invoice(self, invoice_id: str, amount: float, vendor: str) -> dict:
        """Specialized helper for procurement verification use case."""
        task = f"Verify supplier invoice {invoice_id} from vendor '{vendor}' for amount ${amount:,.2f}"
        return self.verify(task)

    def verify_legal_document(self, document_text: str, document_type: str = "contract") -> dict:
        """Specialized helper for legal document processing use case."""
        task = f"Verify {document_type} document: {document_text[:500]}"
        return self.verify(task)


def run_standalone_verifier(task: str) -> dict:
    """Standalone entrypoint for testing the VerifierAgent."""
    agent = VerifierAgent()
    return agent.verify(task)


if __name__ == "__main__":
    # Example usage
    test_tasks = [
        "Verify this supplier invoice: INV-2026-001, Amount: $5,000, Vendor: TechCorp",
        "Validate authenticity of digital signature on contract ID 0xabc123",
        "Check data integrity: hash mismatch detected in inventory database row #8821",
    ]
    for t in test_tasks:
        print("\n" + "=" * 60)
        result = run_standalone_verifier(t)
        print(f"Result status: {result['status']}")
