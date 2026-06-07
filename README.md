<p align="center">
  <img src="https://img.shields.io/badge/LexGuard-V3-blue?style=for-the-badge&logo=shield&logoColor=white" alt="LexGuard V3"/>
  <br/>
  <em>AI-Powered Contract Risk Analyzer for Indian Law</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black"/>
  <img src="https://img.shields.io/badge/TypeScript-5-3178C6?style=flat-square&logo=typescript&logoColor=white"/>
  <img src="https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white"/>
  <img src="https://img.shields.io/badge/Mistral_7B-LLM-FF6B6B?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square"/>
  <img src="https://img.shields.io/badge/Hackathon-Project-orange?style=flat-square"/>
</p>

---

## 🏛️ The Problem

**India's Tier 2/3 cities lack access to affordable legal contract review.** Small business owners, shopkeepers, and first-time renters sign contracts they don't fully understand — often in English, often one-sided, and rarely reviewed by a lawyer. A single bad clause can cost lakhs in hidden liability.

- **80%+** of Indians cannot afford a corporate lawyer
- **3-5 years** average time for civil contract disputes in Indian courts
- **Rs. 20 stamp paper** agreements often miss critical clauses like jurisdiction, dispute resolution, and indemnity
- Scanned PDFs from notaries are common — most tools can't even read them

---

## ⚖️ The Solution

**LexGuard V3** is an AI-powered contract risk analyzer built specifically for **Indian contract law**. Upload any contract (PDF, DOCX, or paste text) and get:

- 🔍 **Clause-by-clause risk scoring** (0-100 scale) with plain English explanations
- 🚨 **Missing clause detection** — flags critical missing provisions like Jurisdiction, Dispute Resolution, Indemnity
- ✍️ **AI-generated redline suggestions** — revised clause text you can copy-paste
- 📊 **Compliance scoring** against Indian law (Indian Contract Act 1872, Arbitration & Conciliation Act 1996, RERA, IT Act, DPDPA)
- 🏗️ **OCR support** for scanned PDFs — reads stamp paper agreements, notary documents
- 🤖 **LLM-powered analysis** via Mistral 7B (rule-based fallback when offline)
- 💡 **Contradiction detection** — finds conflicting clauses (e.g., lock-in vs. easy termination)

---

## ✨ Key Features

### 📄 Multi-Format Document Support
- PDF (text-based + scanned with OCR via Tesseract)
- DOCX (Microsoft Word)
- Plain text paste mode
- Automatic contract type detection (Rent Agreement, Sale Deed, Partnership, NDA, Employment, etc.)

### 🧠 AI-Powered Risk Analysis
- Clause segmentation with regex-based boundary detection optimized for Indian legal formatting
- LLM-based clause analysis (Mistral 7B via OpenRouter API)
- Rule-based fallback with 40+ Indian-law-specific keyword patterns
- Risk scoring: CRITICAL / HIGH / MEDIUM / LOW with 0-100 numeric scores

### 🚨 Missing Clause Detection
Automatically detects missing standard clauses with severity levels:
| Missing Clause | Severity | Legal Basis |
|---|---|---|
| Jurisdiction | CRITICAL | CPC, Sec 15-20 |
| Dispute Resolution | HIGH | Arbitration & Conciliation Act 1996 |
| Indemnity | MEDIUM | Indian Contract Act 1872 |
| Force Majeure | MEDIUM | - |
| Severability | LOW | - |

### ✍️ Redline Suggestions
- AI-generated revised clause text for high-risk provisions
- Missing clause templates for Jurisdiction and Dispute Resolution
- Copy-paste ready suggestions

### 🇮🇳 Indian Law Focus
- **40+ clause classification categories** including Indian-specific types: Stamp Duty, RERA Compliance, Encumbrance, Easement, Specific Performance, Lock-in Period, Security Deposit, Eviction, etc.
- **Contract type detection** optimized for: Rent Agreement, Sale of Land/Property, Partnership Deed, NDA, Employment, Commercial Lease, SaaS, Vendor Agreement
- **Contradiction detection** for Indian-specific issues: Non-compete vs. Section 27 (Indian Contract Act), Lock-in vs. Termination, Multiple Jurisdictions

### 🎨 Modern UI/UX
- Dark theme with professional legal aesthetic
- Animated risk gauge and clause cards
- Tabbed interface: Overview, Risk Clauses, Compliance, Redlines
- Search and filter clauses by risk level
- Responsive design for desktop and tablet

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (React)                   │
│  ┌──────────┐  ┌───────────┐  ┌──────────────────┐ │
│  │  Upload   │  │  Results  │  │   Compliance &   │ │
│  │   Page    │→│   Page    │  │   Redlines Tab   │ │
│  └──────────┘  └───────────┘  └──────────────────┘ │
│        │              ▲                               │
│        ▼              │                               │
└────────┼──────────────┼──────────────────────────────┘
         │   REST API   │
┌────────┼──────────────┼──────────────────────────────┐
│        ▼              │        Backend (FastAPI)       │
│  ┌──────────┐  ┌──────┴─────┐  ┌──────────────────┐ │
│  │ Ingestion │  │  Analysis  │  │   LLM Client     │ │
│  │  Service  │  │  Router    │  │  (OpenRouter /   │ │
│  │(PDF/DOCX/ │  │            │  │   Mistral 7B)    │ │
│  │ OCR/TXT)  │  │            │  │                  │ │
│  └──────────┘  └────────────┘  └──────────────────┘ │
│        │              │                               │
│        ▼              ▼                               │
│  ┌──────────┐  ┌────────────┐  ┌──────────────────┐ │
│  │  Clause   │  │  Risk Score│  │   Vector Store   │ │
│  │Segmenter  │  │  & Redline │  │   (ChromaDB)     │ │
│  └──────────┘  └────────────┘  └──────────────────┘ │
└──────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, TypeScript, Tailwind CSS 4, Framer Motion, Vite |
| **Backend** | FastAPI, Python 3.11, Pydantic v2, Uvicorn |
| **AI/LLM** | Mistral 7B Instruct (via OpenRouter API) |
| **OCR** | Tesseract OCR + Poppler + pdf2image |
| **PDF Parsing** | PyMuPDF (fitz) |
| **Vector Store** | ChromaDB |
| **Embeddings** | Sentence Transformers (all-MiniLM-L6-v2) |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Tesseract OCR (for scanned PDFs)
- Poppler (for scanned PDFs)
- OpenRouter API key (free tier available)

### 1. Clone the Repository

```bash
git clone https://github.com/Shivansh-Saxena1/LexGuard.git
cd LexGuard
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Set Environment Variables

```bash
# Required: OpenRouter API key (get one at https://openrouter.ai/keys)
set OPENROUTER_API_KEY=sk-or-v1-your-key-here

# Optional: Ollama models path (if using local LLM)
set OLLAMA_MODELS=E:\Ollama_Models
```

### 4. Start the Backend

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

### 6. Open in Browser

Navigate to **http://localhost:3000** and upload a contract!

---

## 📁 Project Structure

```
LexGuard-V3/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── requirements.txt         # Python dependencies
│   ├── models/
│   │   └── schemas.py           # Pydantic models & enums
│   ├── routers/
│   │   └── analyze.py           # Analysis, comparison, export endpoints
│   └── services/
│       ├── ingestion.py         # PDF/DOCX extraction, OCR, clause segmentation
│       ├── llm_client.py        # LLM client (OpenRouter / Ollama)
│       ├── vector_store.py      # ChromaDB vector store
│       ├── redliner.py          # Redline suggestion generator
│       └── export_service.py    # Export to HTML/JSON
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # React app with context providers
│   │   ├── pages/
│   │   │   ├── UploadPage.jsx   # File upload & paste input
│   │   │   ├── AnalyzingPage.jsx # Analysis progress tracker
│   │   │   ├── ResultsPage.jsx  # Results display with tabs
│   │   │   └── ChatPage.jsx     # AI chat assistant
│   │   └── components/
│   │       ├── RiskBadge.jsx    # Risk level badges
│   │       ├── ClauseCard.jsx   # Clause analysis cards
│   │       ├── RedlineDiff.jsx  # Redline diff viewer
│   │       └── ScoreGauge.jsx   # Animated risk score gauge
│   ├── package.json
│   └── vite.config.js
└── .gitignore
```

---

## 🎯 Use Cases

### 🏠 Rent Agreement Review
Upload a rent agreement on Rs. 20 stamp paper. LexGuard detects missing jurisdiction clause, flags one-sided termination, and suggests balanced alternatives.

### 🏗️ Property Sale Deed Analysis
Analyze a sale deed for missing encumbrance certificate requirements, RERA compliance, and stamp duty verification.

### 🤝 Partnership Deed Review
Check partnership agreements for profit-sharing clarity, dissolution terms, and banking arrangement provisions.

### 📋 NDA / Employment Contract
Flag perpetual non-compete clauses (void under Section 27, Indian Contract Act), review confidentiality duration, and verify notice period fairness.

---

## 📊 Analysis Pipeline

1. **Document Ingestion** — PDF/DOCX text extraction with OCR fallback
2. **Clause Segmentation** — Regex-based boundary detection for Indian legal formatting
3. **Contract Type Detection** — Keyword scoring with confidence levels
4. **Risk Analysis** — LLM-powered + rule-based clause-by-clause scoring
5. **Missing Clause Detection** — Checks against standard contract templates
6. **Redline Generation** — AI-suggested revisions for risky clauses
7. **Compliance Scoring** — Indian law reference checks
8. **Contradiction Detection** — Cross-clause conflict identification

---

## 🧪 Tested Contract Types

| Type | OCR Support | Detection Accuracy |
|---|---|---|
| Rent Agreement (Hindi/English) | ✅ | High |
| Sale of Land/Property | ✅ | High |
| Partnership Deed | ✅ | Medium-High |
| NDA / Confidentiality | ✅ | High |
| Employment Agreement | ✅ | Medium-High |
| Commercial Lease | ✅ | Medium |

---

## ⚠️ Limitations & Disclaimer

- LexGuard is an **AI-powered tool** providing preliminary contract risk analysis
- It is **NOT a substitute for professional legal advice**
- Risk scores and redline suggestions may contain errors or omissions
- Always consult a qualified Indian legal professional before making decisions
- OCR accuracy depends on scan quality — blurry scans may produce errors
- LLM analysis quality depends on the model and may occasionally produce inconsistent results

---

## 🏆 Hackathon Team

Built with ❤️ for the hackathon, targeting real-world legal accessibility challenges in India.

---

## 📄 License

This project is licensed under the MIT License.
