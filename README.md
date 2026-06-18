# Knovera - Enterprise Knowledge Discivery
## 🧠 Multimodal RAG System

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-16-black.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-teal.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

**A production-ready Multimodal Retrieval-Augmented Generation (RAG) system** that ingests text, PDFs, images, audio, and video — then lets you chat with your data using a ChatGPT-like interface.

[Quick Start](#-quick-start) · [Architecture](#-architecture) · [API Reference](#-api-reference) · [Documentation](#-documentation) · [Contributing](#-contributing)

</div>

---

## ✨ Overview

This system enables organizations to build a **multimodal knowledge base** from diverse content formats and query it through a natural language chat interface with real-time streaming responses and transparent source attribution.

### Key Capabilities

| Capability | Description |
|---|---|
| 📄 **Text & PDF Ingestion** | Automatic chunking with overlap for long documents |
| 🖼️ **Image Understanding** | Gemini Vision analyzes images and extracts rich descriptions |
| 🎵 **Audio Analysis** | Gemini transcribes and analyzes audio content natively |
| 🎬 **Video Intelligence** | Gemini analyzes video frames and audio for full understanding |
| 💬 **Streaming Chat** | Real-time token-by-token streaming via Server-Sent Events (SSE) |
| 🔍 **Semantic Search** | 768-dim cosine similarity search via Pinecone serverless |
| 📚 **Source Attribution** | Every answer cites the exact source chunks with relevance scores |
| 🌙 **Dark Mode UI** | ChatGPT-inspired dark theme with responsive design |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js 16)                        │
│  ┌─────────────┐    ┌──────────────────────────────────────────┐    │
│  │  /ingest    │    │                /chat                      │    │
│  │ Dashboard   │    │  ChatGPT-like Streaming Chat Interface    │    │
│  └──────┬──────┘    └──────────────────┬───────────────────────┘    │
└─────────┼────────────────────────────── ┼───────────────────────────┘
          │ POST /ingest/*                │ POST /query/stream (SSE)
          ▼                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        BACKEND (FastAPI)                             │
│  ┌─────────────────────┐    ┌──────────────────────────────────┐   │
│  │   Ingest Routers    │    │         Query Router              │   │
│  │  /text /pdf /image  │    │   /query  /query/stream           │   │
│  │  /audio /video      │    └──────────────┬───────────────────┘   │
│  └──────────┬──────────┘                   │                        │
│             │                              │                        │
│  ┌──────────▼──────────────────────────────▼───────────────────┐   │
│  │                    RAG Pipeline                              │   │
│  │  Processors → Embed → Upsert     Embed → Query → Generate   │   │
│  └────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────────┐
          ▼                  ▼                       ▼
┌──────────────┐   ┌──────────────────┐   ┌──────────────────┐
│  Euri API    │   │  Euri API        │   │    Pinecone       │
│  (Embedding) │   │  (LLM / GPT-4o)  │   │  Vector Store     │
│  gemini-     │   │  gpt-4o-mini     │   │  768-dim cosine   │
│  embedding-  │   │                  │   │  5 namespaces     │
│  2-preview   │   │                  │   │                   │
└──────────────┘   └──────────────────┘   └──────────────────┘
                             │
                   ┌──────────────────┐
                   │  Google Gemini   │
                   │  (Media Analysis)│
                   │  gemini-2.0-flash│
                   └──────────────────┘
```

### Technology Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Frontend Framework** | Next.js | 16.x | React-based SSR/SPA |
| **UI Language** | TypeScript | 5.x | Type-safe frontend code |
| **Styling** | Tailwind CSS | 4.x | Utility-first CSS |
| **Backend Framework** | FastAPI | 0.115+ | Async Python API |
| **Backend Language** | Python | 3.11+ | Type-annotated backend |
| **Embedding Model** | Gemini Embedding 2 Preview | — | 768-dim text/media embeddings |
| **LLM** | GPT-4o Mini | — | Response generation |
| **API Provider** | Euri API | — | Unified embedding + LLM gateway |
| **Media Analysis** | Google Gemini 2.0 Flash | — | Image/audio/video understanding |
| **Vector Database** | Pinecone Serverless | 6.x | Semantic similarity search |
| **Data Validation** | Pydantic | 2.x | Request/response schemas |

---

## 📁 Project Structure

```
ragwithgemniemb2pre/
├── README.md                       # This file
├── CLAUDE.md                       # AI assistant project instructions
├── .gitignore
│
├── docs/                           # 📚 Full documentation suite
│   ├── ARCHITECTURE.md             # System design & data flow
│   ├── API_REFERENCE.md            # Complete API documentation
│   ├── SETUP_GUIDE.md              # Installation & configuration
│   ├── DEVELOPER_GUIDE.md          # Code structure & contribution guide
│   ├── DEPLOYMENT_GUIDE.md         # Production deployment guide
│   └── TROUBLESHOOTING.md          # Common issues & solutions
│
├── backend/                        # 🐍 Python FastAPI backend
│   ├── .env                        # Secrets (git-ignored)
│   ├── requirements.txt            # Python dependencies
│   └── app/
│       ├── main.py                 # FastAPI app entry point
│       ├── config.py               # Configuration & env vars
│       ├── models/
│       │   └── schemas.py          # Pydantic models
│       ├── services/
│       │   ├── euri_client.py      # Euri/OpenAI API client
│       │   ├── embedding.py        # Embedding operations
│       │   ├── vectorstore.py      # Pinecone operations
│       │   ├── llm.py              # LLM generation & streaming
│       │   ├── gemini_media.py     # Google Gemini media analysis
│       │   └── rag_pipeline.py     # Core RAG orchestration
│       ├── processors/
│       │   ├── text_processor.py   # Text chunking
│       │   ├── pdf_processor.py    # PDF processing
│       │   ├── image_processor.py  # Image validation & prep
│       │   ├── audio_processor.py  # Audio validation & prep
│       │   ├── video_processor.py  # Video validation & prep
│       │   └── media_utils.py      # Shared media utilities
│       ├── routers/
│       │   ├── ingest.py           # Ingestion endpoints
│       │   └── query.py            # Query endpoints
│       └── tests/
│           └── __init__.py
│
└── frontend/                       # ⚛️ Next.js TypeScript frontend
    ├── .env.local                  # Frontend env vars (git-ignored)
    ├── package.json
    ├── tsconfig.json
    ├── next.config.ts
    ├── public/
    └── src/
        ├── app/
        │   ├── layout.tsx          # Root layout
        │   ├── page.tsx            # Redirects to /chat
        │   ├── chat/page.tsx       # Chat interface
        │   └── ingest/page.tsx     # Ingestion dashboard
        ├── components/
        │   ├── chat/               # Chat UI components
        │   ├── ingest/             # Ingestion UI components
        │   ├── layout/             # Header, Sidebar
        │   └── ui/                 # Shared primitives
        ├── hooks/
        │   ├── useChat.ts          # Chat state + streaming
        │   └── useIngest.ts        # Upload state management
        └── lib/
            ├── api.ts              # API client functions
            └── types.ts            # TypeScript interfaces
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- A [Pinecone](https://www.pinecone.io/) account (free tier works)
- An [Euri API](https://euron.one/) key
- A [Google AI Studio](https://aistudio.google.com/) API key (for media analysis)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ragwithgemniemb2pre
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys (see Configuration section)

# Start the server
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

### 4. Open the App

- **Chat Interface**: http://localhost:3000/chat
- **Ingest Dashboard**: http://localhost:3000/ingest
- **API Documentation**: http://localhost:8000/docs

---

## ⚙️ Configuration

### Backend Environment Variables (`backend/.env`)

```env
# Euri API — Unified provider for embeddings + LLM
EURI_API_KEY=your_euri_api_key_here
EURI_BASE_URL=https://api.euron.one/api/v1/euri
EURI_EMBEDDING_MODEL=gemini-embedding-2-preview
EURI_LLM_MODEL=gpt-4o-mini

# Pinecone Vector Database
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=rag-multimodal

# Google Gemini (for media content analysis)
GEMINI_API_KEY=your_gemini_api_key_here
```

### Frontend Environment Variables (`frontend/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 📖 Documentation

| Document | Description |
|---|---|
| [Architecture Guide](docs/ARCHITECTURE.md) | System design, data flows, component interactions |
| [API Reference](docs/API_REFERENCE.md) | All endpoints, request/response schemas, examples |
| [Setup Guide](docs/SETUP_GUIDE.md) | Detailed installation and configuration |
| [Developer Guide](docs/DEVELOPER_GUIDE.md) | Code walkthrough, patterns, adding new modalities |
| [Deployment Guide](docs/DEPLOYMENT_GUIDE.md) | Production deployment on cloud platforms |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Common issues and their solutions |

---

## 🔗 API Reference (Summary)

### Ingestion Endpoints

```
POST /ingest/text      # Ingest raw text (JSON)
POST /ingest/pdf       # Ingest PDF file (multipart)
POST /ingest/image     # Ingest image file (multipart)
POST /ingest/audio     # Ingest audio file (multipart)
POST /ingest/video     # Ingest video file (multipart)
```

### Query Endpoints

```
POST /query            # Query knowledge base (JSON response)
POST /query/stream     # Query with streaming (SSE response)
```

### Utility Endpoints

```
GET  /health           # Health check with service status
GET  /ingested         # List all ingested content by namespace
```

Full API documentation with examples: [docs/API_REFERENCE.md](docs/API_REFERENCE.md)

---

## 🎯 Supported Media Types

| Type | Extensions | Constraints |
|---|---|---|
| Text | `.txt`, plain text | Up to 8,192 tokens per chunk |
| PDF | `.pdf` | Up to 6 pages per batch |
| Image | `.png`, `.jpg`, `.jpeg` | Up to 6 images per request |
| Audio | `.mp3`, `.wav` | Direct embedding, no transcription needed |
| Video | `.mp4`, `.mov` | Up to 120 seconds per clip |

---

## 🧪 Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_rag_pipeline.py -v

# Run with coverage
pytest --cov=app tests/
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Follow the [Developer Guide](docs/DEVELOPER_GUIDE.md) for code standards
4. Write tests for new functionality
5. Submit a pull request

---

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **[Euri API](https://euron.one/)** — Unified API gateway for Gemini Embedding and GPT-4o
- **[Google Gemini](https://deepmind.google/technologies/gemini/)** — Multimodal content analysis
- **[Pinecone](https://www.pinecone.io/)** — Serverless vector database
- **[FastAPI](https://fastapi.tiangolo.com/)** — High-performance Python API framework
- **[Next.js](https://nextjs.org/)** — React framework for production
