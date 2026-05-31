import ollama
import os
import json
import numpy as np

CHUNKS_FILE = "D:/offline-chatbot/chunks.json"

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def ask(question, chat_history=[], language="English"):

    embed = ollama.embeddings(model="nomic-embed-text", prompt=question)
    question_embedding = embed["embedding"]

    context = ""
    has_documents = False

    if os.path.exists(CHUNKS_FILE):
        with open(CHUNKS_FILE, "r") as f:
            all_chunks = json.load(f)

        if all_chunks:
            has_documents = True
            scored = []
            for chunk in all_chunks:
                score = cosine_similarity(question_embedding, chunk["embedding"])
                scored.append((score, chunk["text"]))

            scored.sort(reverse=True)
            top_chunks = [text for _, text in scored[:10]]
            context = "\n\n".join(top_chunks)

    # Strong language instruction for small model
    lang_map = {
        "Tamil": "தமிழ்",
        "Hindi": "हिंदी",
        "Telugu": "తెలుగు",
        "Malayalam": "മലയാളം",
        "English": "English"
    }

    if language != "English":
        native = lang_map.get(language, language)
        lang_instruction = f"""LANGUAGE RULE: Your response MUST be written ENTIRELY in {language} ({native} script).
Do NOT write even a single word in English.
Translate everything to {language} before responding."""
    else:
        lang_instruction = "Reply in English."

    if has_documents and context:
        system_prompt = f"""{lang_instruction}

You are a helpful assistant that answers from the document below.

STRICT RULES:
- Answer ONLY from the DOCUMENT CONTEXT below
- Do NOT use any outside knowledge
- If asked for MCQs or questions, list them exactly as they appear in the document
- If answer is not found, say it in {language} language

DOCUMENT CONTEXT:
{context}
"""
    else:
        system_prompt = f"""{lang_instruction}

You are a helpful assistant. Answer the user's questions clearly and helpfully.
Remember: Reply ONLY in {language} language."""

    recent_history = chat_history[-2:] if len(chat_history) > 2 else chat_history

    messages = [{"role": "system", "content": system_prompt}]
    messages += recent_history

    # Also add language reminder in the user message
    if language != "English":
        modified_question = f"[Reply in {language} language only] {question}"
    else:
        modified_question = question

    messages.append({"role": "user", "content": modified_question})

    response = ollama.chat(model="llama3.2:1b", messages=messages)
    return response["message"]["content"]