<div align="center">
  <h1>MedClaim Navigator AI</h1>
  <h3>Local Health Insurance Policy Intelligence Platform</h3>
  <p>
    An end-to-end, privacy-first AI system for auditing health insurance policy PDFs, comparing coverage terms side-by-side, and generating page-cited claim readiness checklists—powered by Python, Streamlit, LangChain, FAISS, PyMuPDF, and Ollama.
  </p>

 
</div>

---

##  Summary

Health insurance policy wordings are dense, legally technical documents where critical exclusions, room-rent sub-limits, waiting periods, and claim submission deadlines are buried across dozens of pages. Sending sensitive medical and policy documents to external cloud LLM APIs also introduces data-privacy risks.

**MedClaim Navigator AI** solves both challenges through a **100% local, zero-cloud-leakage RAG pipeline**:
* **Verifiable Clause-Level Grounding:** Every extracted rule, coverage limit, and claim requirement is cited directly back to its exact source document and page number (`[filename.pdf, p. X]`).
* **Multi-Policy Decision Support:** Enables policyholders to audit individual policies, benchmark multiple insurers side-by-side, and generate scenario-specific hospitalisation checklists before admission or claim submission.
* **Persistent Multi-User Workspace:** Combines local SQLite authentication (`bcrypt` password hashing) with per-user policy repositories and persistent FAISS vector indexing.

---

## Engineering Highlights & System Architecture

* **Local-First LLM & Embedding Stack:** Runs inference locally via **Ollama (`qwen3:4b`)** paired with **HuggingFace Sentence Transformers (`sentence-transformers/all-MiniLM-L6-v2`)**, ensuring sensitive health insurance PDFs never leave the host machine.
* **Page-Aware PDF Ingestion & Chunking (`src/pdf_processor.py`):** Extracts text with page-level metadata preservation using **PyMuPDF (`fitz`)** and splits documents via `RecursiveCharacterTextSplitter` (`CHUNK_SIZE=1000`, `CHUNK_OVERLAP=200`) so retrieved chunks retain exact page provenance.
* **Low-Latency FAISS Vector Retrieval (`src/vector_store.py`, `src/rag_engine.py`):** Indexes dense vector embeddings in **FAISS (`faiss-cpu`)** for sub-second semantic similarity retrieval (`TOP_K=5`) with structured diagnostic telemetry.
* **Evidence-Enforced Prompt Engineering (`src/prompts.py`, `src/policy_evidence.py`):** Constrains generation strictly to retrieved policy extracts, separates policy-mandated documents from general hospital/TPA guidance, and prevents hallucinated coverage claims.
* **Modular Multi-Page Application Architecture:** Cleanly decouples authentication (`auth/`), core RAG/comparison/analysis engines (`src/`), and Streamlit UI views (`views/`).

```text
┌────────────────────┐     ┌──────────────────────┐     ┌─────────────────────────┐
│  Policy PDFs       │────▶│  PyMuPDF Extractor   │────▶│  RecursiveTextSplitter  │
│  (data/policies/)  │     │  (Page Metadata)     │     │  (1000 chars / 200 ovl) │
└────────────────────┘     └──────────────────────┘     └────────────┬────────────┘
                                                                     │
┌────────────────────┐     ┌──────────────────────┐     ┌────────────▼────────────┐
│  Streamlit UI      │◀───▶│  RAG & Analysis      │◀───▶│  FAISS Vector Store     │
│  (views/ & app.py) │     │  Engines (src/)      │     │  (all-MiniLM-L6-v2)     │
└─────────┬──────────┘     └──────────┬───────────┘     └─────────────────────────┘
          │                           │
          ▼                           ▼
┌────────────────────┐     ┌──────────────────────┐
│  SQLite + bcrypt   │     │  Local Ollama LLM    │
│  (auth/database)   │     │  (qwen3:4b)          │
└────────────────────┘     └──────────────────────┘

```

---

## Core Functional Modules

| Module | Key Files | Capabilities |
| --- | --- | --- |
| **Policy Analyzer** | `src/policy_analyzer.py`<br>`views/policy_analysis.py` | Audits uploaded policy wording for sum insured, room-rent caps, co-payment clauses, pre-existing disease waiting periods, and permanent exclusions with exact page citations. |
| **Multi-Policy Comparison** | `src/comparison_engine.py`<br>`views/policy_comparison.py` | Evaluates two or more health insurance policies side-by-side across key financial and clinical coverage parameters to highlight trade-offs. |
| **AI Claim Assistant** | `src/claim_assistant.py`<br>`views/claim_assistant.py` | Generates structured, scenario-aware checklists (e.g., cashless vs. reimbursement hospitalisation) separating mandatory policy documents, submission deadlines, and TPA verification items. |
| **Conversational Policy Q&A** | `src/rag_engine.py`<br>`views/ai_assistant.py` | Interactive natural-language Q&A grounded strictly in the user's indexed policy corpus with diagnostic latency tracking. |
| **Policy Vault & Auth** | `auth/authentication.py`<br>`auth/database.py`<br>`views/my_policies.py` | Secure registration and login (`bcrypt` hashing + SQLite persistence), user profile management, and personal policy library management. |

---

## Repository Structure

```text
MedClaim-Navigator-AI/
├── assets/
│   └── styles.css              # Custom Streamlit UI styling
├── auth/
│   ├── authentication.py       # Session management and bcrypt credential verification
│   └── database.py             # SQLite schema initialization and user/policy persistence
├── src/
│   ├── claim_assistant.py      # Scenario-based claim checklist and deadline generator
│   ├── comparison_engine.py    # Cross-policy structured comparison pipeline
│   ├── pdf_processor.py        # PyMuPDF text extraction and metadata-preserving chunking
│   ├── policy_analyzer.py      # Automated clause and exclusion extraction engine
│   ├── policy_evidence.py      # Citation formatting and retrieved context verification
│   ├── prompts.py              # Domain-specific system prompts with strict grounding rules
│   ├── rag_engine.py           # LangChain + FAISS + Ollama retrieval-generation orchestrator
│   ├── utils.py                # Shared helper utilities
│   └── vector_store.py         # FAISS index creation, persistence, and similarity search
├── views/
│   ├── ai_assistant.py         # Interactive RAG chat interface
│   ├── claim_assistant.py      # Claim readiness workflow UI
│   ├── common.py               # Shared navigation and UI components
│   ├── dashboard.py            # User overview and quick-action metrics
│   ├── home.py                 # Authenticated workspace landing view
│   ├── landing.py              # Public product overview page
│   ├── login.py / signup.py    # Authentication views
│   ├── my_policies.py          # Policy PDF upload and document management
│   ├── policy_analysis.py      # Single-policy audit report view
│   ├── policy_comparison.py    # Multi-policy comparison matrix view
│   └── profile.py / settings.py# User account and runtime RAG parameter settings
├── app.py                      # Main Streamlit application entry point
├── config.py                   # Centralized environment and model configuration loader
├── requirements.txt            # Python package dependencies
├── .env.example                # Template for local environment variables
├── .gitignore                  # Excludes .env, venv/, local SQLite DB, PDFs, and FAISS binaries
└── LICENSE                     # MIT License

```

---

## Local Installation & Setup

### Prerequisites

* **Python 3.10+**
* **[Ollama](https://ollama.com/)** installed and running locally

### Step-by-Step Setup

1. **Pull the Local LLM Model via Ollama:**
```bash
ollama pull qwen3:4b

```


*(Ensure the Ollama service is active at `http://localhost:11434`.)*
2. **Clone the Repository:**
```bash
git clone https://github.com/archana-o-p/MedClaim-Navigator-AI.git
cd MedClaim-Navigator-AI

```


3. **Create & Activate a Virtual Environment:**
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate

```


4. **Install Dependencies:**
```bash
pip install -r requirements.txt

```


5. **Configure Environment Variables:**
Copy `.env.example` to `.env` and adjust parameters if needed:
```bash
cp .env.example .env

```


```env
OLLAMA_MODEL=qwen3:4b
OLLAMA_BASE_URL=http://localhost:11434
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K=5

```


6. **Launch the Application:**
```bash
streamlit run app.py

```


Open `http://localhost:8501` in your browser, create an account, upload one or more health insurance policy PDFs, and start analyzing.

---

## Future Roadmap

* **Hybrid Dense + Lexical Retrieval:** Combine FAISS dense vector search with BM25 keyword retrieval and Cross-Encoder reranking to improve exact-match accuracy on medical procedure codes and numeric sub-limits.
* **Automated Evaluation Suite:** Add RAGAS-based faithfulness, context precision, and answer relevance benchmarks across a golden dataset of Indian health insurance policy wordings.
* **Table-Aware PDF Parsing:** Integrate structured table extraction (`pdfplumber` / layout-aware chunking) for complex room-rent slabs and day-care procedure schedules.

---

## Author & License

**Archana O P**

GitHub: [@archana-o-p](https://github.com/archana-o-p)

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.
