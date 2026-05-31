# Offline AI Chatbot — RAG Based Document Intelligence System

A fully offline, privacy-first AI chatbot that runs entirely on your local machine.
No internet. No API keys. No cost. Just pure AI power on your own hardware.

---

## About This Project

This project is a Retrieval-Augmented Generation (RAG) based chatbot built using open-source tools. It allows users to chat naturally with a locally running AI model, upload documents and ask questions about them, get answers in multiple languages, and export conversations as PDF reports.

Everything works 100% offline after initial setup. No data is sent to any server.

---

## Features

- Offline Chat — Talk to AI without any internet connection
- PDF Support — Upload and query any PDF document
- DOCX Support — Upload and query Microsoft Word documents
- TXT Support — Upload and query plain text files
- CSV Support — Upload and query CSV data files
- Excel Support — Upload and query Excel spreadsheets
- Multi-language — Replies in Tamil, Hindi, Telugu, Malayalam, English
- Auto Summary — Automatically summarizes uploaded documents
- Smart Suggestions — Suggests 3 relevant questions after upload
- Response Timer — Shows exactly how long AI took to respond
- Export as PDF — Save full chat history as a formatted PDF report
- Document Manager — View loaded file info and clear documents anytime
- Fast Process — Quick ingestion without summary for large files
- Full Process — Complete ingestion with summary and suggestions
- Privacy First — No data leaves your computer, ever

---

## Tech Stack

- Language: Python 3.9
- UI Framework: Streamlit
- LLM Engine: Ollama
- Chat Model: Llama 3.2 1B (runs locally)
- Embedding Model: nomic-embed-text (runs locally)
- PDF Parsing: PyMuPDF
- DOCX Parsing: python-docx
- Data Processing: pandas, openpyxl
- Vector Search: Cosine Similarity using NumPy
- Vector Storage: JSON file (local)
- PDF Export: ReportLab

---

## Project Structure

```
offline-chatbot/
│
├── app.py              # Main UI built with Streamlit
│                       # Handles file upload, chat display,
│                       # language selection, PDF export
│
├── ingest.py           # Document processor
│                       # Extracts text, chunks it, creates
│                       # embeddings, generates summary
│
├── chat.py             # RAG question answering engine
│                       # Embeds questions, finds relevant chunks,
│                       # builds prompts, calls local LLM
│
├── chunks.json         # Vector store (auto-created on file upload)
│
├── doc_meta.json       # Document metadata (auto-created)
│
├── chat_report_*.pdf   # Exported chat reports (auto-created)
│
└── venv/               # Python virtual environment
```

---

## How RAG Works

RAG stands for Retrieval-Augmented Generation.

Traditional chatbots answer only from their training data.
RAG chatbots first retrieve relevant information, then generate answers.

Step 1 — Ingestion (when you upload a file):
PDF or DOCX is read, text is extracted, split into 300-word chunks,
each chunk is converted to vector numbers using nomic-embed-text,
and all chunks with vectors are saved locally to chunks.json.

Step 2 — Retrieval (when you ask a question):
Your question is converted to a vector, then compared against
all stored chunk vectors using cosine similarity math,
and the top 10 most similar chunks are selected.

Step 3 — Generation (creating the answer):
The top 10 chunks plus your question are sent to llama3.2:1b,
the model reads the relevant content and generates an accurate
answer in your chosen language.

---

## Installation and Setup

### Requirements
- Windows 10 or 11
- Python 3.9 or higher
- 8 GB RAM minimum (16 GB recommended)
- 5 GB free disk space

### Step 1 — Install Ollama
Download from https://ollama.com and install it on your machine.

### Step 2 — Download AI Models
Open Command Prompt and run:

```
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

### Step 3 — Setup Project

```
mkdir offline-chatbot
cd offline-chatbot
python -m venv venv
venv\Scripts\activate
pip install streamlit langchain langchain-community pymupdf python-docx pillow ollama numpy reportlab pandas openpyxl
```

### Step 4 — Run the Chatbot

```
streamlit run app.py
```

Open your browser at http://localhost:8501

---

## How to Use

### For Normal Chat
1. Type your question in the chat box at the bottom
2. Press Enter and wait for the response
3. Change language from the sidebar dropdown if needed

### For Document Questions
1. Click Browse files in the sidebar
2. Upload your PDF, DOCX, TXT, CSV, or Excel file
3. Click Fast Process for quick results
4. Click Full Process for summary and suggested questions
5. Wait for the success message
6. Ask your questions in the chat box

### To Export Chat as PDF
1. Have a conversation with the AI
2. Click Export Chat as PDF in the sidebar
3. Find your PDF saved in the project folder

---

## Key Concepts Demonstrated

1. RAG Architecture — Industry-standard pattern used in enterprise AI products
2. Vector Embeddings — Converting text into mathematical representations
3. Cosine Similarity — Finding semantically similar content mathematically
4. Local LLM Deployment — Running large language models on personal hardware
5. Text Chunking — Splitting documents for efficient retrieval
6. Prompt Engineering — Crafting instructions for accurate AI responses
7. Multi-language NLP — Supporting Tamil, Hindi, Telugu, Malayalam, English
8. Full-stack AI Application — Backend AI logic combined with frontend UI

---

## Performance

- CPU only (Intel or AMD): 30 to 120 seconds per response
- NVIDIA GPU: 5 to 15 seconds per response
- Apple M1 or M2: 10 to 20 seconds per response

This project was built and tested on Intel Iris Xe Graphics using CPU only.

---

## Future Improvements

- Add NVIDIA GPU acceleration support
- Support image uploads using vision models
- Add voice input and output
- Add conversation memory across sessions
- Build a mobile-friendly interface
- Support more file formats like PowerPoint and JSON

---

## Author

Divya
Built as a portfolio project demonstrating local AI deployment.
Demonstrates knowledge of RAG architecture, LLMs, vector search,
multi-language NLP, and full-stack AI application development.

---

## Acknowledgements

- Ollama — Local LLM runtime engine
- Meta AI — Llama 3.2 model
- Nomic AI — nomic-embed-text embedding model
- Streamlit — Web UI framework
- LangChain — AI application framework

---

## License

This project is open source and available under the MIT License.
