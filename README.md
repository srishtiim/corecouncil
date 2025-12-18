# Corporate AI Council

**A Multi-Agent RAG Decision System** using Local LLMs (NO Proprietary APIs).

## Overview

The Corporate AI Council is an offline-capable, privacy-focused system where autonomous AI agents (Marketing, Finance, Product, Legal) debate business decisions based on your internal documents.

## Features

- **Document Ingestion**: Upload PDF, DOCX, TXT files.
- **RAG Pipeline**: Semantic search using `FAISS` and `sentence-transformers`.
- **Multi-Agent Council**: 
    - **Marketing Head**: Focuses on growth and brand.
    - **Finance Head**: Focuses on ROI and risk.
    - **CEO**: Synthesizes all inputs into a final decision.
- **Local Intelligence**: Powered by `Mistral-7B` (or Llama 3) via `llama-cpp-python`.
- **Interactive UI**: React + Vite dashboard for visualizing the debate.

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js & npm
- 4GB+ RAM (for Local LLM)

### Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/USERNAME/corecouncil.git
    cd corecouncil
    ```

2.  **Download the Model**
    ```bash
    ./scripts/download_model.sh
    ```

3.  **Run the System (Backend + Frontend)**
    ```bash
    chmod +x run_dev.sh
    ./run_dev.sh
    ```

4.  **Access the Dashboard**
    Open [http://localhost:5173](http://localhost:5173)

## Architecture

- **Backend**: FastAPI
- **Frontend**: React (Vite) + TailwindCSS
- **Vector DB**: FAISS (Local CPU)
- **LLM Engine**: llama-cpp-python (GGUF Models)

## Usage

1.  **Upload Documents**: Go to the "Knowledge Base" section and upload relevant context (e.g., "Q3 Financial Report.pdf").
2.  **Convene Council**: Enter a strategic question (e.g., "Should we acquire Competitor X?").
3.  **Review**: Watch the agents generate opinions and the CEO make a final ruling.

## License

MIT
