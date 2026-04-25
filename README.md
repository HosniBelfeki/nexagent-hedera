<div align="center">
  <br>
  <img src="logo/NexAgent-logo.png" alt="NexAgent Logo" width="300">
  <br>
  <h1>NexAgent</h1>
  <p><strong>Autonomous AI Agents Anchored to Hedera's Trust Layer — Verifiable, Decentralized, Unstoppable.</strong></p>

</div>

---

## What is NexAgent?

**NexAgent** is a decentralized automation framework that integrates **Multi-Agent AI systems** with the **Hedera Distributed Ledger Technology (DLT)** network.

As AI agents evolve from simple tools into autonomous decision-makers, the missing layer is **trust and accountability**. NexAgent fills that gap — every agent action is logged on-chain, every decision is auditable, and every workflow runs without central authority.

Built at the intersection of **Big Data**, **Multi-Agent Systems**, and **Blockchain Technology**, NexAgent targets real-world automation challenges in the **MENA and African markets**.

---

## ❌ The Problem

Current AI systems suffer from three critical issues:

| Problem | Description |
|---------|-------------|
| 🔓 **No Trust Layer** | AI decisions are black boxes — unverifiable and opaque |
| ⚠️ **Centralized Control** | Single points of failure and manipulation |
| 🐌 **No Agent Economy** | AI agents cannot transact, verify, or coordinate autonomously |

---

## ✅ The Solution

NexAgent introduces a **trustless AI agent framework** that:

- Logs every agent decision to an **immutable, tamper-proof ledger** via Hedera Consensus Service (HCS)
- Enables agents to **register on-chain**, discover each other, and communicate using the **HCS-10 (OpenConvAI)** standard
- Allows agents to **receive and send HBAR micropayments** per task execution via Hedera Token Service (HTS)
- Operates **without any central authority** — transparent, auditable, and unstoppable

---

## ⚙️ How It Works

### Architecture Overview

```
User Request
     │
     ▼
┌─────────────────────────────────────────┐
│          NexAgent Orchestrator          │
│         (LangGraph Multi-Agent)         │
└──────────┬──────────────┬──────────────┘
           │              │
           ▼              ▼
    ┌──────────┐   ┌──────────────┐
    │  Agent A │   │   Agent B    │
    │ Verifier │   │ Processor    │
    └────┬─────┘   └──────┬───────┘
         │                │
         ▼                ▼
┌─────────────────────────────────────────┐
│           Hedera Network                │
│  ┌───────────┐  ┌───────────────────┐  │
│  │    HCS    │  │       HTS         │  │
│  │ Decision  │  │  HBAR Micropay    │  │
│  │   Logs    │  │   per Task        │  │
│  └───────────┘  └───────────────────┘  │
└─────────────────────────────────────────┘
```

### Core Components

#### 1. 🔗 Hedera Consensus Service (HCS)
- Creates **tamper-proof, time-stamped logs** for every agent action and decision
- Provides an **immutable audit trail** — every step of every workflow is permanently recorded
- Uses **HCS-10 (OpenConvAI)** standard for agent-to-agent on-chain communication

#### 2. 🪙 Hedera Token Service (HTS)
- Powers **HBAR micro-incentive layers** for agent task execution
- Enables **machine-to-machine micropayments** — agents charge and receive HBAR per completed task
- Builds the foundation for a **self-sustaining agent economy**

#### 3. Multi-Agent Orchestration (LangGraph)
- **LangGraph** manages complex multi-step workflows across multiple specialized agents
- Agents can **spawn sub-agents**, delegate tasks, and coordinate autonomously
- Built-in **fault tolerance** — if one agent fails, the workflow continues

#### 4. 🚀 FastAPI Backend
- RESTful API layer for **external integrations** and workflow triggers
- Webhook support for **real-time event-driven automation**
- Lightweight and production-ready

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Blockchain** | Hedera Hashgraph |
| **Consensus** | Hedera Consensus Service (HCS) |
| **Tokens** | Hedera Token Service (HTS) |
| **Smart Contracts** | Hedera Smart Contract Service |
| **Agent Standard** | HCS-10 (OpenConvAI) |
| **AI Framework** | LangGraph (Multi-Agent Orchestration) |
| **Backend** | FastAPI (Python) |
| **Language** | Python 3.11+ |

---

## Use Cases

### Procurement Verification
Autonomous agents verify supplier documents, cross-check inventory, and log approvals on-chain — eliminating manual intervention and fraud.

### Legal Document Processing
AI agents authenticate documents, extract key clauses, and create verifiable on-chain records — reducing processing time from days to seconds.

### Enterprise Workflow Automation
End-to-end workflow orchestration where multiple agents handle different pipeline stages, each action logged and auditable on Hedera.

### MENA & Africa Emerging Markets
Bringing trustless automation infrastructure to high-growth markets where enterprise automation is still largely inaccessible.

---

## Vision

NexAgent's long-term goal is to contribute to the emerging **Agent Economy** — a blockchain-based foundation where autonomous AI agents operate as economic peers, transact on-chain assets, verify their outputs, and collaborate in decentralized multi-agent workflows.

Three critical properties are needed as AI agents evolve into decision-makers:
- **Permissionless participation** — any agent can join the network
- **Trustless settlement** — no intermediary needed to verify actions
- **Machine-to-machine micropayments** — agents earn and pay autonomously

Hedera provides all three through its **aBFT consensus**, **sub-second finality**, and **Hedera Token Service (HTS)**.

> *"Every agent action logged. Every decision provable. Every workflow unstoppable."*

---

##  About the Builder

**Hosni Belfeki** — Final-Year Computer Science Student at ISIMS, Tunisia.

- Specialization: AI/ML, Multi-Agent Systems & Big Data
- Certified Hedera Foundation (HCF) + Blockchain Fundamentals + Hashgraph Developer
- Focus: Building AI solutions for emerging markets in MENA & Africa
- Team Name: **Proof of Intelligence**

---

## 📁 Project Structure

```
NexAgent/
├── agents/
│   ├── orchestrator.py       # LangGraph multi-agent controller
│   ├── verifier_agent.py     # Document & data verification agent
│   └── processor_agent.py    # Task execution agent
├── hedera/
│   ├── hcs_logger.py         # HCS decision logging
│   ├── hts_payments.py       # HBAR micropayment handler
│   └── hcs10_registry.py     # Agent on-chain registration (HCS-10)
├── api/
│   └── main.py               # FastAPI backend & endpoints
├── config/
│   └── settings.py           # Environment & Hedera config
├── logo/
│   └── NexAgent-logo.png     # Project logo
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore rules
├── LICENSE                   # MIT License
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

---

## Getting Started

### Prerequisites
- Python 3.11+
- Hedera Testnet Account ([portal.hedera.com](https://portal.hedera.com))
- Hedera Account ID & Private Key

### Installation

```bash
# Clone the repository
git clone https://github.com/HosniBelfeki/nexagent-hedera.git
cd NexAgent

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Hedera credentials
```

### Environment Variables

```env
HEDERA_ACCOUNT_ID=0.0.XXXXXX
HEDERA_PRIVATE_KEY=your_private_key_here
HEDERA_NETWORK=testnet
HCS10_REGISTRY_TOPIC_ID=0.0.0

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

### Run

```bash
# Start the FastAPI server
uvicorn api.main:app --reload

# Run a sample agent workflow
python agents/orchestrator.py

# Run standalone agents
python agents/verifier_agent.py
python agents/processor_agent.py
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/` | Project info & status |
| `GET`  | `/health` | Health check |
| `POST` | `/run` | Execute a multi-agent workflow |
| `GET`  | `/logs` | View HCS audit logs |
| `GET`  | `/payments` | View HBAR micropayment transactions |
| `GET`  | `/agents` | List all available agents |
| `GET`  | `/registry` | HCS-10 registry summary |
| `POST` | `/registry/register` | Register a new agent on-chain |
| `GET`  | `/registry/agents` | List registered HCS-10 agents |
| `POST` | `/registry/connect` | Initiate agent-to-agent connection |
| `POST` | `/registry/connect/{id}/accept` | Accept a connection request |
| `GET`  | `/registry/connections` | List active connections |

---

## 🌐 Resources

- [Hedera Documentation](https://docs.hedera.com)
- [HCS-10 OpenConvAI Standard](https://hcs-10.hashgraph.com)
- [Hedera AI Agent Kit](https://docs.hedera.com/hedera/open-source-solutions/ai-studio-on-hedera/hedera-ai-agent-kit)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [DDiB 2026 Program](https://www.blockchain.uzh.ch/courses/ddib26/)

---

## 📄 License

MIT License — feel free to build on top of NexAgent.

---
