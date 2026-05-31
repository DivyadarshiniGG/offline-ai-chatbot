import streamlit as st
from ingest import ingest_file, clear_documents, get_loaded_document
from chat import ask
import tempfile
import os
import time
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors

st.set_page_config(page_title="Offline AI Chatbot", page_icon="🤖", layout="wide")

st.title("🤖 Offline AI Chatbot")
st.caption("100% Offline — Chat freely or upload PDF/DOCX and ask questions!")

def export_chat_to_pdf(chat_history):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"D:/offline-chatbot/chat_report_{timestamp}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4,
        rightMargin=inch, leftMargin=inch,
        topMargin=inch, bottomMargin=inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Title'],
        fontSize=20, textColor=colors.HexColor('#1a1a2e'), spaceAfter=6)
    subtitle_style = ParagraphStyle('SubtitleStyle', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#888888'), spaceAfter=20)
    user_label_style = ParagraphStyle('UserLabel', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#ffffff'),
        backColor=colors.HexColor('#4f8ef7'),
        borderPadding=(4, 8, 4, 8), spaceAfter=4, fontName='Helvetica-Bold')
    user_style = ParagraphStyle('UserStyle', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#1a1a2e'),
        backColor=colors.HexColor('#e8f0fe'),
        borderPadding=(8, 10, 8, 10), spaceAfter=12, leading=16)
    ai_label_style = ParagraphStyle('AILabel', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#ffffff'),
        backColor=colors.HexColor('#34a853'),
        borderPadding=(4, 8, 4, 8), spaceAfter=4, fontName='Helvetica-Bold')
    ai_style = ParagraphStyle('AIStyle', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#1a1a2e'),
        backColor=colors.HexColor('#e6f4ea'),
        borderPadding=(8, 10, 8, 10), spaceAfter=16, leading=16)
    story = []
    story.append(Paragraph("🤖 Offline AI Chatbot", title_style))
    story.append(Paragraph(
        f"Chat Report — Generated on {datetime.now().strftime('%d %B %Y at %I:%M %p')}",
        subtitle_style))
    story.append(Spacer(1, 0.2 * inch))
    for msg in chat_history:
        if msg["role"] == "user":
            story.append(Paragraph("You", user_label_style))
            story.append(Paragraph(msg["content"].replace('\n', '<br/>'), user_style))
        else:
            story.append(Paragraph("AI Assistant", ai_label_style))
            story.append(Paragraph(msg["content"].replace('\n', '<br/>'), ai_style))
    doc.build(story)
    return filename

# Session state init
if "history" not in st.session_state:
    st.session_state.history = []
if "language" not in st.session_state:
    st.session_state.language = "English"

# Sidebar
with st.sidebar:
    st.header("📁 Upload Your Files")
    st.write("Supported: PDF, DOCX, TXT, CSV, Excel")

    uploaded_files = st.file_uploader(
        "Choose files", type=["pdf", "docx", "txt", "csv", "xlsx", "xls"],
        accept_multiple_files=True)

    if uploaded_files:
        col1, col2 = st.columns(2)
        with col1:
            process_fast = st.button("⚡ Fast Process", use_container_width=True)
        with col2:
            process_full = st.button("🔍 Full Process", use_container_width=True)

        if process_fast or process_full:
            for file in uploaded_files:
                with st.spinner(f"Processing {file.name}..."):
                    ext = file.name.split(".")[-1].lower()
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp:
                        tmp.write(file.read())
                        tmp_path = tmp.name
                    if process_fast:
                        from ingest import ingest_file_fast
                        result = ingest_file_fast(tmp_path)
                        os.unlink(tmp_path)
                        st.success(result)
                    else:
                        result, summary, suggestions = ingest_file(tmp_path)
                        os.unlink(tmp_path)
                        st.success(result)
                        if summary:
                            st.session_state.summary = summary
                        if suggestions:
                            st.session_state.suggestions = suggestions
    st.divider()

    # Loaded document info
    loaded = get_loaded_document()
    if loaded:
        st.markdown(f"**📂 Loaded:** {loaded['filename']}")
        st.markdown(f"**📦 Chunks:** {loaded['chunks']}")
        if st.button("🗑️ Clear Document", use_container_width=True):
            msg = clear_documents()
            st.success(msg)
            if "summary" in st.session_state:
                del st.session_state.summary
            if "suggestions" in st.session_state:
                del st.session_state.suggestions
            st.rerun()

    st.divider()

    # Language selector
    st.markdown("**🌐 Reply Language**")
    lang = st.selectbox("Choose language",
        ["English", "Tamil", "Hindi", "Telugu", "Malayalam"],
        index=["English", "Tamil", "Hindi", "Telugu", "Malayalam"].index(
            st.session_state.language))
    st.session_state.language = lang

    st.divider()

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    if st.button("📄 Export Chat as PDF", use_container_width=True):
        if st.session_state.history:
            with st.spinner("Generating PDF..."):
                pdf_path = export_chat_to_pdf(st.session_state.history)
                st.success("✅ PDF saved!")
                st.info("📂 Saved to: D:/offline-chatbot/")
        else:
            st.warning("No chat history to export!")

# Show document summary
if "summary" in st.session_state:
    with st.expander("📋 Document Summary", expanded=True):
        st.write(st.session_state.summary)

# Show suggested questions
if "suggestions" in st.session_state:
    with st.expander("💡 Suggested Questions", expanded=True):
        st.write(st.session_state.suggestions)

# Chat messages
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "time" in msg:
            st.caption(f"⏱️ {msg['time']}")

# Chat input
if question := st.chat_input("Ask me anything..."):
    with st.chat_message("user"):
        st.write(question)
    st.session_state.history.append({"role": "user", "content": question})

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            start = time.time()
            answer = ask(question, st.session_state.history[:-1],
                        st.session_state.language)
            elapsed = round(time.time() - start, 1)
            st.write(answer)
            st.caption(f"⏱️ Responded in {elapsed}s")
    st.session_state.history.append({
        "role": "assistant",
        "content": answer,
        "time": f"Responded in {elapsed}s"
    })