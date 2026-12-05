# MedClaim Navigator AI

AI-Powered Health Insurance Policy Interpretation,
Comparison and Claim Assistance System.

## Overview

MedClaim Navigator AI is a locally running AI-powered
application that helps users understand health insurance
policy documents using Retrieval-Augmented Generation.

Users can upload multiple insurance policy PDFs, ask
questions, compare policies, analyze waiting periods,
identify exclusions and generate claim document checklists.

## Technology Stack

- Python
- Streamlit
- LangChain
- FAISS
- Sentence Transformers
- PyMuPDF
- Ollama
- Llama 3.1

## Features

1. Multiple PDF uploads.
2. PDF text extraction with page numbers.
3. Text chunking using LangChain.
4. Sentence Transformer embeddings.
5. FAISS vector database.
6. Retrieval-Augmented Generation.
7. Local Llama 3.1 integration.
8. Insurance policy question answering.
9. Multiple policy comparison.
10. Waiting period analysis.
11. Exclusion analysis.
12. Claim document checklist generation.
13. Source citations.
14. Retrieval relevance indicators.

## Installation

### 1. Clone or download the project

Open the project directory in VS Code.

### 2. Create virtual environment

Windows:

    python -m venv venv

Activate:

    venv\Scripts\activate

### 3. Install dependencies

    pip install -r requirements.txt

### 4. Install Ollama

Download Ollama:

https://ollama.com/download

### 5. Download Llama 3.1

Run:

    ollama pull llama3.1:8b

### 6. Start Ollama

    ollama serve

If Ollama is already running as a background service,
you do not need to start it again.

### 7. Run the application

    streamlit run app.py

The application will open in your browser.

## Usage

1. Upload one or more health insurance PDFs.
2. Save the uploaded documents.
3. Click Build / Rebuild FAISS Knowledge Base.
4. Wait for embedding generation.
5. Open Ask AI.
6. Ask insurance-related questions.
7. Explore policy comparison and analysis.
8. Generate claim document checklists.

## Project Architecture

PDF Processing
    |
    v
Text Extraction
    |
    v
Text Chunking
    |
    v
Sentence Transformer Embeddings
    |
    v
FAISS Vector Database
    |
    v
Relevant Document Retrieval
    |
    v
LangChain Prompt
    |
    v
Ollama Llama 3.1
    |
    v
Answer with Source Citations

## Privacy

The language model runs locally through Ollama.
Uploaded policy documents and the FAISS index are
stored locally.

The first-time embedding model download requires
internet connectivity.

## Limitations

- Scanned PDFs require OCR.
- Retrieval relevance indicators are heuristic.
- AI-generated answers must be verified.
- Policy wording may contain complex exceptions.
- Claim approval is determined by the insurer.

## Future Enhancements

- OCR support.
- Advanced policy comparison tables.
- User authentication.
- Policy recommendation engine.
- Claim eligibility analysis.
- Exportable PDF reports.
- Multilingual support.
- Advanced evaluation metrics.

## Disclaimer

This project is developed for academic and
educational purposes. It does not replace
professional insurance advice or the insurer's
official claim assessment.