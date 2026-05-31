import ollama
import os
import json
import fitz
from docx import Document
import pandas as pd

CHUNKS_FILE = "D:/offline-chatbot/chunks.json"
META_FILE = "D:/offline-chatbot/doc_meta.json"

def extract_pdf(filepath):
    doc = fitz.open(filepath)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extract_docx(filepath):
    doc = Document(filepath)
    return "\n".join([p.text for p in doc.paragraphs])

def extract_txt(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def extract_csv(filepath):
    df = pd.read_csv(filepath)
    return df.to_string(index=False)

def extract_excel(filepath):
    xl = pd.ExcelFile(filepath)
    all_text = ""
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        all_text += f"\nSheet: {sheet}\n"
        all_text += df.to_string(index=False)
        all_text += "\n"
    return all_text

def chunk_text(text, chunk_size=300, overlap=30):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def get_summary(text):
    short_text = " ".join(text.split()[:800])
    response = ollama.chat(
        model="llama3.2:1b",
        messages=[{
            "role": "user",
            "content": f"Summarize this document in 3-4 sentences:\n\n{short_text}"
        }]
    )
    return response["message"]["content"]

def get_suggested_questions(text):
    short_text = " ".join(text.split()[:600])
    response = ollama.chat(
        model="llama3.2:1b",
        messages=[{
            "role": "user",
            "content": f"Generate exactly 3 short useful questions a user might ask about this document. Return only the 3 questions numbered 1. 2. 3. nothing else:\n\n{short_text}"
        }]
    )
    return response["message"]["content"]

def ingest_file_fast(filepath):
    filename = os.path.basename(filepath)
    ext = filename.split(".")[-1].lower()

    if ext == "pdf":
        text = extract_pdf(filepath)
    elif ext == "docx":
        text = extract_docx(filepath)
    elif ext == "txt":
        text = extract_txt(filepath)
    elif ext == "csv":
        text = extract_csv(filepath)
    elif ext in ["xlsx", "xls"]:
        text = extract_excel(filepath)
    else:
        return "Unsupported file type"

    if not text.strip():
        return "⚠️ Could not extract text from this file!"

    chunks = chunk_text(text)
    all_chunks = []

    for chunk in chunks:
        embed_resp = ollama.embeddings(model="nomic-embed-text", prompt=chunk)
        all_chunks.append({
            "text": chunk,
            "embedding": embed_resp["embedding"],
            "source": filename
        })

    with open(CHUNKS_FILE, "w") as f:
        json.dump(all_chunks, f)

    meta = {
        "filename": filename,
        "chunks": len(chunks),
        "summary": "",
        "suggestions": ""
    }
    with open(META_FILE, "w") as f:
        json.dump(meta, f)

    return f"✅ Ingested {len(chunks)} chunks from {filename}"

def ingest_file(filepath):
    filename = os.path.basename(filepath)
    ext = filename.split(".")[-1].lower()

    if ext == "pdf":
        text = extract_pdf(filepath)
    elif ext == "docx":
        text = extract_docx(filepath)
    elif ext == "txt":
        text = extract_txt(filepath)
    elif ext == "csv":
        text = extract_csv(filepath)
    elif ext in ["xlsx", "xls"]:
        text = extract_excel(filepath)
    else:
        return "Unsupported file type", "", ""

    if not text.strip():
        return "⚠️ Could not extract text from this file!", "", ""

    chunks = chunk_text(text)
    all_chunks = []

    for chunk in chunks:
        embed_resp = ollama.embeddings(model="nomic-embed-text", prompt=chunk)
        all_chunks.append({
            "text": chunk,
            "embedding": embed_resp["embedding"],
            "source": filename
        })

    with open(CHUNKS_FILE, "w") as f:
        json.dump(all_chunks, f)

    summary = get_summary(text)
    suggestions = get_suggested_questions(text)

    meta = {
        "filename": filename,
        "chunks": len(chunks),
        "summary": summary,
        "suggestions": suggestions
    }
    with open(META_FILE, "w") as f:
        json.dump(meta, f)

    return f"✅ Ingested {len(chunks)} chunks from {filename}", summary, suggestions

def clear_documents():
    if os.path.exists(CHUNKS_FILE):
        os.remove(CHUNKS_FILE)
    if os.path.exists(META_FILE):
        os.remove(META_FILE)
    return "✅ All documents cleared!"

def get_loaded_document():
    if os.path.exists(META_FILE):
        with open(META_FILE, "r") as f:
            return json.load(f)
    return None