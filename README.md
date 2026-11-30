# SovereignAI – On-Premise Agentic AI Workbench

### Private AI. Local Intelligence. Zero Data Leakage.

SovereignAI is an on-premise Agentic AI Workbench designed to help organizations securely process confidential industrial documents, retrieve information, automate tasks, and generate content using locally hosted open-weight Large Language Models (LLMs).

The platform combines agentic AI, Retrieval-Augmented Generation (RAG), document intelligence, and local model inference to provide an AI environment where sensitive company information can remain within the organization's infrastructure.

---

## 🚀 Project Overview

**Project:** SovereignAI – On-Premise Agentic AI Workbench using Open-Weight Multimodal LLMs for Confidential Industrial Work

**Problem Statement:** SIH 2026 – PS 26117 (MRPL Smart Automation)

Organizations handle confidential technical documents, operational reports, maintenance records, and internal knowledge. Using external cloud-based AI services can introduce data privacy and confidentiality concerns.

SovereignAI addresses this challenge through a locally hosted AI workbench that processes documents and answers questions using local AI models.

## ✨ Key Features

### 1. Local AI Assistant
- Interact with locally hosted LLMs.
- Generate contextual responses.
- Maintain conversational history.
- Voice input and voice output support.
- Copy AI-generated responses.

### 2. Intelligent Document Processing
- Upload PDF, DOCX, PPTX, TXT, and image files.
- Extract text from documents.
- Perform OCR on supported images.
- Process and prepare documents for retrieval.
- Manage uploaded documents.

### 3. Retrieval-Augmented Generation (RAG)
- Document chunking and embedding generation.
- FAISS-based vector search.
- Retrieve relevant document information.
- Generate answers using retrieved context.
- Support document-based question answering.

### 4. Agentic AI Architecture
- LangGraph-based agent workflow.
- Request classification.
- Task-specific processing.
- Tool execution and routing.
- Structured response generation.

### 5. AI Content Generation
- Generate PowerPoint presentations from topics.
- Customize presentation length and style.
- Download generated presentations.

### 6. Model Management
- Integrate local models through Ollama.
- View available models.
- Select an active model.
- Configure task-based model routing.

### 7. Monitoring and Security
- System monitoring.
- Audit logging.
- Document validation.
- File security checks.
- Local data storage and management.

---

## 🏗️ System Architecture

```text
                 USER
                   |
                   v
          React Frontend
             (Vite)
                   |
                   v
           FastAPI Backend
                   |
                   v
          Agent Controller
             (LangGraph)
                   |
        +----------+----------+
        |          |          |
        v          v          v
   Document     Tool       AI Model
  Processing  Execution    Routing
        |          |          |
        v          v          v
       RAG      Calculator   Ollama
        |                     |
        v                     v
   FAISS Vector          Local LLMs
      Store
        |
        v
   SQLite Database
```

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| Agent Framework | LangGraph |
| LLM Runtime | Ollama |
| Language Models | Qwen 2.5 3B and compatible local models |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| Database | SQLite |
| Document Processing | Python document-processing libraries |
| Image Processing | Tesseract OCR, Pillow |
| API Documentation | FastAPI Swagger UI |

## 📂 Project Structure

```text
sovereignai-workbench/
│
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   ├── api/
│   │   ├── generators/
│   │   ├── models/
│   │   ├── perception/
│   │   ├── rag/
│   │   ├── sandbox/
│   │   ├── storage/
│   │   ├── tools/
│   │   ├── utils/
│   │   └── verification/
│   │
│   ├── requirements.txt
│   └── restore_backup.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python 3.11 or later (use a version compatible with the project dependencies).
- Node.js and npm.
- Git.
- Ollama.

### 1. Clone the Repository

```bash
git clone https://github.com/harshitha-coder18/sovereignai-workbench.git

cd sovereignai-workbench
```

### 2. Backend Setup

```powershell
cd backend

python -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 3. Configure Ollama

Install Ollama and download the default model:

```bash
ollama pull qwen2.5:3b
```

Verify installation:

```bash
ollama list
```

Make sure the Ollama service is running.

### 4. Start the Backend

From the `backend` directory:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Backend API:

```text
http://127.0.0.1:8001
```

Swagger documentation:

```text
http://127.0.0.1:8001/docs
```

### 5. Frontend Setup

Open another terminal:

```powershell
cd frontend

npm install

npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 🔒 Privacy and Security

SovereignAI is designed around local-first AI processing.

- Local LLM inference through Ollama.
- Local document processing.
- Local SQLite storage.
- Local vector indexing.
- Document validation and security checks.
- Audit logging.

**Privacy objective:** Keep confidential organizational information within the organization's controlled infrastructure.

Actual security depends on deployment configuration, network access controls, storage protection, and system administration.

## 🎯 Project Goals

- Reduce dependence on external cloud AI services.
- Enable secure document intelligence.
- Improve access to organizational knowledge.
- Automate repetitive information-processing tasks.
- Provide a foundation for private, enterprise-oriented agentic AI.

## 🔮 Future Enhancements

- Advanced multi-model routing.
- Docker-based sandbox isolation.
- Dedicated response verification module.
- Expanded multimodal processing.
- Enterprise authentication and role-based access control.
- Enhanced industrial workflow automation.

## 👩‍💻 Developer

**Harshitha**

Computer Science and Engineering

GitHub: [@harshitha-coder18](https://github.com/harshitha-coder18)

## 📌 Repository

[https://github.com/harshitha-coder18/sovereignai-workbench](https://github.com/harshitha-coder18/sovereignai-workbench)

---

**SovereignAI – Private AI. Local Intelligence. Zero Data Leakage.**
