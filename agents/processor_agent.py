"""
Processor Agent — Task Execution & Data Processing Specialist.
Extracts, analyzes, and processes data from tasks.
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


class ProcessorAgent:
    """
    Specialized agent for processing, extracting, and analyzing data.
    Logs every processing decision to Hedera HCS for immutability.
    """

    def __init__(self):
        self.name = "ProcessorAgent"
        self.hcs_logger = HCSLogger()
        self.hts_payments = HTSPayments()
        self.llm = self._init_llm()

    def _init_llm(self) -> ChatGroq:
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not set in .env — get a free key at https://console.groq.com")
        return ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0.2,
        )

    def process(self, task: str) -> dict:
        """
        Run a full processing workflow on the given task.
        Returns a structured processing report with extracted data and analysis.
        """
        self.hcs_logger.log_action(self.name, "start_processing", {"task": task[:200]})
        self.hts_payments.charge_for_task("Client", self.name, "data_processing", 0.01)

        messages = [
            SystemMessage(content="""You are ProcessorAgent — a specialized AI agent on the NexAgent
            decentralized network. Your role is to PROCESS, EXTRACT, and ANALYZE data.
            Your decisions are logged immutably on the Hedera Consensus Service (HCS).

            Provide a structured processing report with the following sections:
            1. SUMMARY: A brief summary of what was processed
            2. KEY_EXTRACTIONS: Bullet points of important extracted data
            3. ANALYSIS: Your structured analysis and insights
            4. ENTITIES: Named entities, categories, or tags identified
            5. ACTIONABLE_ITEMS: Clear next steps or action items
            """),
            HumanMessage(content=f"Task to process: {task}")
        ]

        result = self.llm.invoke(messages)
        content = result.content

        self.hcs_logger.log_action(self.name, "processing_complete", {
            "task_preview": task[:100]
        })

        print(f"[{self.name} 🔄] Processing complete")

        return {
            "agent": self.name,
            "processing_report": content,
            "task": task,
        }

    def extract_from_meeting_notes(self, notes: str) -> dict:
        """Specialized helper for extracting structured info from meeting notes."""
        task = f"Extract key information from meeting notes: {notes}"
        return self.process(task)

    def analyze_financial_data(self, data: str, period: str = "Q1 2026") -> dict:
        """Specialized helper for financial data analysis."""
        task = f"Analyze financial data for {period}: {data}"
        return self.process(task)

    def summarize_legal_clause(self, clause_text: str, contract_type: str = "procurement") -> dict:
        """Specialized helper for legal document clause extraction."""
        task = f"Summarize key clauses from {contract_type} contract: {clause_text[:800]}"
        return self.process(task)


def run_standalone_processor(task: str) -> dict:
    """Standalone entrypoint for testing the ProcessorAgent."""
    agent = ProcessorAgent()
    return agent.process(task)


if __name__ == "__main__":
    # Example usage
    test_tasks = [
        "Extract key information from: Meeting notes about blockchain procurement strategy Q2 2026",
        "Analyze this financial report: Revenue $1.2M, Costs $800K, Profit $400K, margin 33%",
        "Summarize these contract clauses: Force majeure, liability cap at $50K, 30-day payment terms",
    ]
    for t in test_tasks:
        print("\n" + "=" * 60)
        result = run_standalone_processor(t)
        print(f"Processing complete for: {t[:60]}...")
