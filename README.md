# 🧠 KnowledgeHub
### Intelligent Insurance Claims Assistant | RAG • Multi-Agent AI • Human-in-the-Loop

KnowledgeHub is an AI-powered insurance knowledge and claims assistance system that combines **Retrieval-Augmented Generation (RAG)**, **multi-agent workflows**, and **human-in-the-loop (HITL) decision-making**.

The application enables users to query insurance policy documents, retrieve relevant information, assess claims, and manage approval workflows through an interactive interface.

Built with Python, LangChain, LangGraph, Google Gemini, ChromaDB, FastAPI, and Streamlit.

---

## ✨ Key Features

### 🔍 1. Retrieval-Augmented Generation (RAG)
- Document ingestion, normalization, and chunking
- Semantic search using Gemini embeddings
- Persistent vector storage with ChromaDB
- BM25 keyword retrieval
- Hybrid retrieval using Reciprocal Rank Fusion (RRF)
- Metadata-based document filtering
- Role-based information access
- Source citations for generated answers
- Context-aware question answering
- Query normalization and conversational memory

### 🤖 2. Multi-Agent Architecture
KnowledgeHub organizes specialized components to handle different responsibilities.

| Component | Responsibility |
|-----------|---------------|
| Assessment Coordinator | Coordinates claim assessment activities |
| Policy Specialist | Retrieves and analyzes relevant policy information |
| Evidence Specialist | Processes claim-related evidence |
| Gemini Tool Agent | Supports LLM-powered tool interactions |

The architecture separates policy reasoning, evidence processing, and claim assessment to improve modularity and maintainability.

### 📋 3. Insurance Claim Assessment
- Claim lookup and validation
- Policy-based claim evaluation
- Structured assessment results
- Business-rule validation
- Claim review and decision support

### 👤 4. Human-in-the-Loop (HITL)
- Human review of claim assessments
- Approval and rejection workflows
- LangGraph-based workflow orchestration
- Review status management
- Audit logging of review actions

### 💬 5. Conversational AI
- Multi-turn conversations
- Session-based conversational memory
- Context-aware retrieval
- Follow-up question handling
- Grounded answers with source references

### 📊 6. Interactive Dashboard
Built using Streamlit.

- Chat interface for policy questions
- Claim assessment interface
- Human review and approval controls
- Claim and audit information displayed in tables
- Retrieval results and source citations

---

## 🏗️ System Architecture

```text
                    USER
                      |
                      v
              Streamlit Interface
                      |
                      v
                 FastAPI API
                      |
          +-----------+-----------+
          |                       |
          v                       v
    Knowledge RAG            Claims Workflow
          |                       |
          v                       v
    Query Processing       Assessment Coordinator
          |                       |
          v                +------+------+
    Hybrid Retrieval       |             |
          |                v             v
          |          Policy Specialist  Evidence Specialist
          |                |             |
          v                +------+------+
    ChromaDB + BM25               |
          |                       v
          v                 Claim Assessment
    Retrieved Context             |
          |                       v
          v                 Human Review
      Gemini LLM                  |
          |                       v
          v                 SQLite Audit Log
    Grounded Answer
          |
          v
     User Response
```

---

## 🛠️ Technology Stack

| Category | Technologies |
|----------|-------------|
| Programming Language | Python |
| LLM | Google Gemini |
| AI Framework | LangChain |
| Workflow Orchestration | LangGraph |
| Vector Database | ChromaDB |
| Embeddings | Google Generative AI Embeddings |
| Retrieval | Dense Search, BM25, RRF |
| Backend | FastAPI |
| Frontend | Streamlit |
| Data Validation | Pydantic |
| Audit Storage | SQLite |
| Testing | Pytest |
| Containerization | Docker |

---

## 📁 Project Structure

```text
KnowledgeHub/
│
├── data/                   # Knowledge and claim datasets
├── notebooks/              # Experiments and development notebooks
├── scripts/                # Utility and execution scripts
├── src/
│   └── knowledgehub/
│       ├── agents/         # Specialized AI agents
│       ├── retrieval/      # Retrieval and search components
│       ├── schemas/        # Data validation schemas
│       ├── services/       # Business services
│       ├── tools/          # Agent and application tools
│       └── workflows/      # LangGraph workflows
│
├── storage/                # Local persistence
├── tests/
│   ├── evaluation/         # Retrieval and answer evaluation
│   ├── integration/        # Integration tests
│   └── unit/               # Unit tests
│
├── streamlit_app.py        # Streamlit application
├── Dockerfile              # Container configuration
├── requirements.txt        # Python dependencies
├── pyproject.toml          # Project configuration
├── .env.example            # Environment variable template
└── README.md               # Project documentation
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.11 or later
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/KnowledgeHub.git
cd KnowledgeHub
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file.

**Linux/macOS:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required values.

For example, if your application uses the following variable:

```env
GOOGLE_API_KEY=your_google_gemini_api_key
```

Use the actual variable names documented in `.env.example`.

**Security:** Never commit `.env` or real API credentials to GitHub.

---

## 🚀 Running the Application

### Start the Streamlit Interface

```bash
streamlit run streamlit_app.py
```

The application is typically available at:

http://localhost:8501

### Run the Backend

Start the FastAPI backend using the application import path configured in your project.

For example:

```bash
uvicorn knowledgehub.api.main:app --reload
```

> Note: Verify the FastAPI module path before running this command.

---

## 🔄 Application Workflow

### Workflow 1: Policy Question Answering

1. A user submits a policy-related question.
2. The application processes and normalizes the query.
3. The retrieval system searches relevant policy documents.
4. Dense retrieval and BM25 identify candidate passages.
5. Reciprocal Rank Fusion combines retrieval results.
6. Relevant context is provided to Gemini.
7. Gemini generates a grounded response.
8. The application displays the answer with citations.

### Workflow 2: Claim Assessment

1. A user provides a claim identifier or claim details.
2. The application retrieves the claim record.
3. Specialized components examine policy and evidence information.
4. Business rules support the claim assessment.
5. The system generates a structured assessment.
6. Claims requiring human review enter the HITL workflow.
7. A reviewer approves or rejects the assessment.
8. The review decision is recorded in the audit log.

---

## 🧪 Testing

KnowledgeHub includes unit, integration, and evaluation tests.

### Run All Tests

```bash
pytest -v
```

### Run Unit Tests

```bash
pytest tests/unit -v
```

### Run Integration Tests

```bash
pytest tests/integration -v
```

### Run Retrieval Evaluation

```bash
python tests/evaluation/evaluate_retrieval.py
```

### Run Answer Evaluation

```bash
python tests/evaluation/evaluate_answers.py
```

The evaluation scripts help assess retrieval quality and answer generation behavior.

---

## 🔐 Security and Reliability

The project incorporates several safeguards:

- Environment-based API key configuration
- Git-ignored local secrets
- Role-based document filtering
- Metadata-aware retrieval
- Grounded response generation
- Human approval for review workflows
- SQLite-backed audit logging
- Automated unit and integration testing

**Disclaimer:** KnowledgeHub is a learning and demonstration project. AI-generated assessments should not be treated as final insurance coverage or claim decisions without appropriate human verification.

---

## 🎯 Learning Objectives

This project demonstrates practical experience with:

- Building end-to-end RAG applications
- Integrating Google Gemini with LangChain
- Implementing hybrid search
- Designing modular AI-agent workflows
- Using LangGraph for workflow orchestration
- Implementing human-in-the-loop review
- Managing conversational memory
- Developing APIs with FastAPI
- Building interactive applications with Streamlit
- Writing automated tests
- Implementing audit trails

---

## 🔮 Future Enhancements

- Automated retrieval quality monitoring
- Improved agent observability and tracing
- Advanced query rewriting and routing
- Document versioning and reindexing
- Enhanced duplicate-document detection
- Deployment to cloud infrastructure
- Expanded claim assessment evaluation

---

## 👩‍💻 Author

**Smrutymayee Rout**

Computer Science Engineer | AI/ML & Generative AI Enthusiast

Interested in building practical AI applications using RAG, LLMs, AI agents, and intelligent workflow automation.

---

## 📌 Project Status

**Active Development / Learning Project**

KnowledgeHub demonstrates the integration of retrieval systems, generative AI, workflow orchestration, and human review in an insurance claims use case.

---

⭐ If you find this project interesting, consider starring the repository!
