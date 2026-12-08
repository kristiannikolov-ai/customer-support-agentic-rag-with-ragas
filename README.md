# 🤖 Customer Support Agentic RAG

**An intelligent customer support system leveraging LangGraph and LangChain for Retrieval-Augmented Generation (RAG) with agent-like behavior to deliver accurate, context-aware responses.**

---

## 🚀 Project Overview

This project implements a **intelligent RAG-based customer support system** that combines the power of **LangGraph for workflow orchestration** and **LangChain for LLM interactions**. The system provides intelligent, context-aware responses to customer queries through a multi-stage validation and retrieval pipeline.

Built with **FastAPI, FAISS, LangGraph, and Ollama**, this system efficiently processes customer support queries while maintaining high accuracy and safety standards through comprehensive validation checks.

---

## ✨ Key Features

✅ **Intelligent Workflow Orchestration** – LangGraph-powered pipeline for sophisticated query processing  
✅ **Advanced Document Retrieval** – FAISS vector store for efficient semantic search  
✅ **Multi-Stage Validation** – Comprehensive quality checks at each step  
✅ **Local LLM Support** – Integration with Ollama for on-premise deployment  
✅ **Content Safety** – LLM Guard implementation for safe responses  
✅ **Efficient Data Processing** – Polars-based data preprocessing  
✅ **API-First Design** – FastAPI backend for scalable deployment  

---

## 🏗️ Tech Stack

| Category | Tools Used |
|----------|------------|
| **Programming** | `Python 3.12` |
| **LLM Integration** | `LangChain`, `Ollama`, `OpenAI API (optional)` |
| **Vector Search** | `FAISS` |
| **Workflow Orchestration** | `LangGraph` |
| **Backend Framework** | `FastAPI` |
| **Data Processing** | `Polars` |
| **Safety & Validation** | `LLM Guard` |
| **Deployment** | `Docker`, `Docker Compose` |

---

## 🔧 System Architecture

The system follows a sophisticated agentic workflow with six main components:

1. **Question Validation**
   - Input safety checks
   - Token limit verification
   - Toxicity detection

2. **Topic Classification**
   - Customer support relevance verification
   - Query categorization

3. **Document Retrieval**
   - FAISS-powered semantic search
   - Context gathering

4. **Document Grading**
   - Relevance scoring
   - Context validation

5. **Answer Generation**
   - Context-aware response generation
   - Local or cloud LLM integration

6. **Answer Validation**
   - Output quality assessment
   - Safety verification

---

## 📁 Project Structure

```
├── data/
│   ├── indexes/          # FAISS index storage
│   └── customer_care_emails.csv
├── src/
│   ├── api/             # FastAPI application
│   ├── graph/           # LangGraph workflow components
│   │   ├── answer_check_node.py
│   │   ├── answer_node.py
│   │   ├── docs_grader_node.py
│   │   ├── graph.py
│   │   ├── question_check_node.py
│   │   ├── retriever_node.py
│   │   ├── state.py
│   │   ├── topic_check_node.py
│   │   └── utils.py
│   ├── static/          # Frontend assets
│   └── indexing/        # Data preprocessing and indexing
├── tests/               # Test cases
├── Dockerfile           # Docker file
└── docker-compose.yml   # Docker configuration
```

---

## ⚙️ Setup & Installation

### 1️⃣ Prerequisites

Before you begin, ensure you have:
- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Docker (optional)
- [Ollama](https://ollama.ai/) installed (for local LLM support)
- OpenAI API key (optional, for cloud LLM)

### 2️⃣ Clone the Repository

```bash
git clone https://github.com/kristiannikolov-ai/customer-support-agentic-rag-with-ragas.git
cd customer-support-agentic-rag-with-ragas
```

### 3️⃣ Environment Setup

Install the locked dependencies and run the local quality checks:
```bash
uv sync --locked
uv run --locked python scripts/quality.py
```

### 4️⃣ Configuration

Copy `.env.example` to `.env` for local Compose configuration. Keep secrets
out of the repository and image. See the [operations runbook](docs/operations/runbook.md)
for host API settings and secret handling.

---

## 🚀 Usage

### Local Development

Set `FAISS_INDEX_PATH` to the approved version directory and provision the
configured model separately. Start the API at `http://localhost:8000`.

```bash
uv run --locked uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

See the [index release guide](docs/operations/index-release.md) for the current
build-to-serve blocker. With no valid index the service reports liveness and
returns HTTP 503 for readiness and answer requests.

### Docker Deployment

Compose starts the API on loopback with the selected artifact mounted
read-only. Provision Ollama separately and set `OLLAMA_HOST` to an address the
container can reach. Set `INDEX_ARTIFACT_DIR` to the selected directory before
starting Compose.

```bash
docker compose config --quiet
docker compose up --build -d
```

To verify container startup with no dependencies (Bash, Docker running):

```bash
docker build -t customer-support-rag:local .
bash scripts/smoke-container.sh customer-support-rag:local
```

The [launch checklist](docs/operations/runbook.md#launch-decision) and
[threat model](docs/security/threat-model.md) describe the evidence and approvals
required before staging promotion and public exposure.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/answer` | Submit question and get response |
| `GET` | `/live` | Check process liveness |
| `GET` | `/ready` | Check workflow initialization (503 when unavailable) |
| `GET` | `/health` | Compatibility alias for `/live` |

Example request:
```json
{
  "question": "How do I return a damaged product?"
}
```

---

## 🔄 Workflow Process

The system follows this process for each query:

1. **Input Processing**
   - Question validation
   - Safety checks
   - Topic classification

2. **Context Retrieval**
   - Document search
   - Relevance scoring
   - Context selection

3. **Response Generation**
   - Answer formulation
   - Quality validation
   - Safety verification



<p align="center">
   <img src="assets\flow.png" width="150"/>
</p>

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Make your changes
4. Commit (`git commit -am 'Add new feature'`)
5. Push (`git push origin feature/improvement`)
6. Create a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [LangChain](https://github.com/hwchase17/langchain) - LLM framework
- [LangGraph](https://github.com/hwchase17/langgraph) - Workflow orchestration
- [FastAPI](https://fastapi.tiangolo.com/) - API framework
- [FAISS](https://github.com/facebookresearch/faiss) - Vector similarity search
- [Ollama](https://ollama.ai/) - Local LLM support

---

## ⭐ Star This Repo!

If you find this project useful, please consider giving it a star! 🌟

---

## 📩 Contact

For questions or feedback, please open an issue in the repository.

---
