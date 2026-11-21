import asyncio
import html
import os
from pathlib import Path
import time
from typing import Any

from dotenv import load_dotenv
import inngest
import requests
import streamlit as st

load_dotenv()

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="RAG Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# 2. Design System CSS (Discourse AI Chatbot UI Kit tokens - Section 2)
# -----------------------------------------------------------------------------
THEME_CSS = """
<style>
:root {
  /* Backgrounds */
  --bg-app: #0f172a;
  --bg-sidebar: #0b1220;
  --bg-panel: #111827;
  --bg-panel-hover: #1e293b;
  --bg-message-user: rgba(56, 189, 248, 0.10);
  --bg-message-assistant: #1e293b;
  --bg-composer: #0f172a;
  --bg-empty: rgba(15, 23, 42, 0.65);
  --bg-upload: linear-gradient(145deg, rgba(52, 83, 142, 0.16), rgba(21, 27, 38, 0.9));

  /* Borders */
  --border: rgba(148, 163, 184, 0.14);
  --border-strong: rgba(148, 163, 184, 0.22);
  --border-accent: rgba(56, 189, 248, 0.35);
  --border-dashed: rgba(138, 180, 255, 0.42);

  /* Text */
  --text-primary: #f1f5f9;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --text-accent: #38bdf8;

  /* Accent */
  --accent: #38bdf8;
  --accent-strong: #0ea5e9;
  --accent-soft: rgba(56, 189, 248, 0.12);

  /* Status */
  --success: #34d399;
  --warning: #fbbf24;
  --error: #f87171;

  /* Radii */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-pill: 999px;

  /* Shadows */
  --shadow-sm: 0 4px 12px rgba(0, 0, 0, 0.15);
  --shadow-md: 0 12px 32px rgba(0, 0, 0, 0.22);
}

/* App Background & Base Layout */
.stApp {
  background-color: var(--bg-app);
  color: var(--text-primary);
}

[data-testid="stHeader"],
#MainMenu,
footer {
  visibility: hidden;
  height: 0;
}
[data-testid="stDecoration"] {
  display: none;
}
[data-testid="stToast"] {
  display: none !important;
}

[data-testid="stSidebar"] {
  background-color: var(--bg-sidebar);
  border-right: 1px solid var(--border);
  min-width: 300px;
  max-width: 320px;
}
[data-testid="stSidebar"] > div:first-child {
  padding: 1.25rem 1rem 1.5rem;
}

.block-container {
  max-width: 900px;
  padding: 1.25rem 2rem 1.5rem;
}

/* Brand */
.brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}
.brand-mark {
  display: grid;
  place-items: center;
  width: 2rem;
  height: 2rem;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
  color: #0f172a;
  font-size: 1.05rem;
  font-weight: 800;
  box-shadow: var(--shadow-sm);
}
.brand-name {
  color: var(--text-primary);
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: -0.01em;
  line-height: 1.2;
}
.brand-subtitle {
  color: var(--text-muted);
  font-size: 0.72rem;
  margin-top: 0.1rem;
}

/* Headings */
.side-heading {
  color: var(--text-muted);
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin: 1.1rem 0 0.45rem;
}

/* Document Row */
.doc-row {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  background: rgba(148, 163, 184, 0.05);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0.45rem 0.6rem;
  margin-bottom: 0.35rem;
  transition: background 0.15s ease;
}
.doc-row:hover {
  background: var(--bg-panel-hover);
}
.doc-name {
  color: var(--text-primary);
  font-size: 0.78rem;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 205px;
}
.doc-meta {
  color: var(--text-muted);
  font-size: 0.68rem;
  margin-top: 0.1rem;
}

/* Status Dot */
.status-dot {
  width: 0.48rem;
  height: 0.48rem;
  border-radius: var(--radius-pill);
  background: var(--success);
  flex-shrink: 0;
}
.status-dot.pending {
  background: var(--warning);
}
.status-dot.failed {
  background: var(--error);
}
.status-copy {
  color: var(--text-secondary);
  font-size: 0.78rem;
  line-height: 1.35;
}

/* Source Pills */
.source-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.65rem;
}
.source-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  background: var(--accent-soft);
  border: 1px solid var(--border-accent);
  border-radius: var(--radius-pill);
  color: var(--text-accent);
  font-size: 0.75rem;
  font-weight: 500;
  padding: 0.25rem 0.65rem;
}

/* Chat Messages */
[data-testid="stChatMessage"] {
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  margin-bottom: 0.85rem;
  padding: 0.95rem 1.15rem;
  box-shadow: var(--shadow-sm);
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
  background-color: var(--bg-message-user);
  border-color: var(--border-accent);
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
  background-color: var(--bg-message-assistant);
  border-color: var(--border-strong);
}
.message-meta {
  color: var(--text-muted);
  font-size: 0.72rem;
  margin-top: 0.55rem;
}

/* Thin Header */
.main-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 0.6rem;
  border-bottom: 1px solid var(--border);
  margin-bottom: 0.85rem;
}
.main-header-title {
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--text-secondary);
}
.main-header-badge {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  padding: 0.2rem 0.55rem;
  border-radius: var(--radius-pill);
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid var(--border-accent);
}

/* Empty State */
.empty-state-card {
  background: var(--bg-empty);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.8rem 1.8rem 1.4rem;
  text-align: center;
  margin: 0.25rem 0 0.85rem;
  box-shadow: var(--shadow-md);
}
.empty-eyebrow {
  color: var(--accent);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-bottom: 0.45rem;
}
.empty-title {
  color: var(--text-primary);
  font-size: 1.55rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  margin-bottom: 0.55rem;
  line-height: 1.25;
}
.empty-desc {
  color: var(--text-secondary);
  font-size: 0.88rem;
  line-height: 1.55;
  max-width: 520px;
  margin: 0 auto;
}
.suggested-section-label {
  color: var(--text-muted);
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin: 0.75rem 0 0.45rem;
}

/* Composer Form (Directly styled, no empty wrapper) */
.main form[data-testid="stForm"] {
  background: var(--bg-composer);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1rem 1.15rem 0.75rem;
  margin-top: 0.85rem;
  box-shadow: var(--shadow-md);
}

[data-testid="stSidebar"] form[data-testid="stForm"] {
  background: transparent;
  border: 0;
  padding: 0;
  margin: 0;
  box-shadow: none;
}

div[data-testid="stTextArea"] textarea {
  background-color: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  color: var(--text-primary) !important;
  font-size: 0.9rem !important;
  height: 75px !important;
}
div[data-testid="stTextArea"] textarea:focus {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 1px var(--accent) !important;
}

/* Sidebar File Uploader (Optimized for 300px sidebar) */
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
  width: 100% !important;
}
[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] {
  background: var(--bg-upload) !important;
  border: 1px dashed var(--border-dashed) !important;
  border-radius: var(--radius-md) !important;
  padding: 0.6rem 0.45rem !important;
  min-height: unset !important;
}
[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] > div {
  padding: 0 !important;
  gap: 0.35rem !important;
}
[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] button {
  font-size: 0.74rem !important;
  padding: 0.3rem 0.65rem !important;
  min-height: unset !important;
  height: auto !important;
  border-radius: var(--radius-pill) !important;
  white-space: nowrap !important;
}
[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] span {
  font-size: 0.72rem !important;
  line-height: 1.3 !important;
}
[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] small {
  font-size: 0.65rem !important;
  color: var(--text-muted) !important;
}

div[data-testid="stSlider"] label {
  color: var(--text-secondary) !important;
  font-size: 0.78rem !important;
  font-weight: 600 !important;
}

/* Buttons */
div[data-testid="stButton"] > button,
div[data-testid="stFormSubmitButton"] > button {
  border-radius: var(--radius-pill);
  font-weight: 600;
  font-size: 0.86rem;
  padding: 0.45rem 1.25rem;
  transition: all 0.2s ease;
  border: 1px solid var(--border);
}
div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
  background-color: var(--accent-strong);
  border-color: var(--accent-strong);
  color: #0f172a;
}
div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
  background-color: var(--accent);
  border-color: var(--accent);
  transform: translateY(-1px);
  box-shadow: 0 4px 14px rgba(56, 189, 248, 0.35);
}
div[data-testid="stButton"] > button:hover {
  border-color: var(--border-accent);
  color: var(--text-primary);
  transform: translateY(-1px);
}

/* Suggested Question Buttons (Clean multi-line wrap without truncation) */
div[data-testid="stButton"] > button {
  height: auto !important;
  min-height: 48px !important;
  white-space: normal !important;
  padding: 0.5rem 0.75rem !important;
}

div[data-testid="stButton"] > button div,
div[data-testid="stButton"] > button div[data-testid="stMarkdownContainer"],
div[data-testid="stButton"] > button p,
div[data-testid="stButton"] > button span {
  white-space: normal !important;
  word-break: normal !important;
  word-wrap: break-word !important;
  text-overflow: clip !important;
  overflow: visible !important;
  line-height: 1.35 !important;
  text-align: center !important;
  font-size: 0.82rem !important;
}

[data-testid="stColumn"] div[data-testid="stButton"] > button {
  background: rgba(30, 41, 59, 0.65) !important;
  border: 1px solid var(--border) !important;
  color: var(--text-secondary) !important;
  border-radius: var(--radius-md) !important;
  width: 100% !important;
}
[data-testid="stColumn"] div[data-testid="stButton"] > button:hover {
  border-color: var(--accent) !important;
  color: var(--text-primary) !important;
  background: var(--bg-panel-hover) !important;
  transform: translateY(-1px);
}

/* Expanders, Alerts, Status */
[data-testid="stExpander"] {
  background: transparent;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  margin-top: 0.65rem;
}
[data-testid="stAlert"] {
  border-radius: var(--radius-md);
}
[data-testid="stStatusWidget"] {
  background-color: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
</style>
"""

st.markdown(THEME_CSS, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 3. Helper Functions (Section 8 Required Helpers)
# -----------------------------------------------------------------------------
@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(app_id="rag_app", is_production=False)


def save_uploaded_pdf(uploaded_file: Any) -> Path:
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(uploaded_file.name).name
    file_path = uploads_dir / safe_name
    file_path.write_bytes(uploaded_file.getbuffer())
    return file_path


async def send_rag_ingest_event(pdf_path: Path) -> None:
    await get_inngest_client().send(
        inngest.Event(
            name="rag/ingest_pdf",
            data={
                "pdf_path": str(pdf_path.resolve()),
                "source_id": pdf_path.name,
            },
        )
    )


async def send_rag_query_event(question: str, top_k: int) -> str:
    result = await get_inngest_client().send(
        inngest.Event(
            name="rag/query_pdf_ai",
            data={
                "question": question,
                "top_k": top_k,
            },
        )
    )
    return result[0]


def inngest_api_base() -> str:
    return os.getenv("INNGEST_API_BASE", "http://127.0.0.1:8288/v1")


def fetch_runs(event_id: str) -> list[dict[str, Any]]:
    response = requests.get(
        f"{inngest_api_base()}/events/{event_id}/runs",
        params={"includeOutput": "true"},
        timeout=15,
    )
    response.raise_for_status()
    return response.json().get("data", [])


def poll_for_result(
    event_id: str,
    max_wait_s: float = 90.0,
    poll_interval_s: float = 1.5,
) -> tuple[str, Any]:
    started_at = time.time()
    latest_status = "Queued / starting"

    while time.time() - started_at < max_wait_s:
        runs = fetch_runs(event_id)
        if runs:
            run = runs[0]
            latest_status = run.get("status") or "Unknown"
            if latest_status == "Completed" and run.get("output") is not None:
                return "completed", run["output"]
            if latest_status in ("Failed", "Cancelled"):
                return "failed", f"Inngest run {latest_status}: {run}"
        time.sleep(poll_interval_s)

    return "pending", latest_status


def discover_existing_uploads() -> list[dict[str, Any]]:
    uploads_dir = Path("uploads")
    if not uploads_dir.exists():
        return []

    documents = []
    for pdf in sorted(
        uploads_dir.glob("*.pdf"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    ):
        size_kb = max(1, round(pdf.stat().st_size / 1024))
        documents.append({
            "name": pdf.name,
            "meta": f"{size_kb} KB · Indexed",
            "status": "indexed",
        })
    return documents


def update_document_list(paths: list[Path]) -> None:
    new_documents = [
        {
            "name": path.name,
            "meta": f"{max(1, round(path.stat().st_size / 1024))} KB · Indexed",
            "status": "indexed",
        }
        for path in paths
    ]
    existing = {
        document["name"]: document
        for document in st.session_state.active_docs
        if document["name"] not in {path.name for path in paths}
    }
    st.session_state.active_docs = new_documents + list(existing.values())


# -----------------------------------------------------------------------------
# 4. Session State Initialization (Section 4 Exact Schema)
# -----------------------------------------------------------------------------
def init_session_state() -> None:
    defaults: dict[str, Any] = {
        "active_docs": discover_existing_uploads(),
        "chat_history": [],
        "last_question": "",
        "last_top_k": 5,
        "active_event_id": None,
        "pending_status": None,
        "run_error": None,
        "last_ingested_sig": None,
        "last_ingest_msg": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# -----------------------------------------------------------------------------
# 5. Sidebar Component (Section 5 Detailed Spec)
# -----------------------------------------------------------------------------
def render_sidebar() -> None:
    with st.sidebar:
        # 5.1 Brand Block
        st.markdown(
            """
            <div class="brand">
              <div class="brand-mark">✦</div>
              <div>
                <div class="brand-name">RAG Workspace</div>
                <div class="brand-subtitle">Grounded PDF answers</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 5.2 Knowledge Base Section
        st.markdown('<div class="side-heading">KNOWLEDGE BASE</div>', unsafe_allow_html=True)
        documents = st.session_state.active_docs
        if documents:
            for doc in documents:
                safe_name = html.escape(str(doc.get("name", "")))
                safe_meta = html.escape(str(doc.get("meta", "")))
                status_val = doc.get("status", "indexed")
                if status_val == "pending":
                    dot_class = "pending"
                elif status_val == "failed":
                    dot_class = "failed"
                else:
                    dot_class = ""

                st.markdown(
                    f"""
                    <div class="doc-row">
                      <span class="status-dot {dot_class}"></span>
                      <div>
                        <div class="doc-name" title="{safe_name}">{safe_name}</div>
                        <div class="doc-meta">{safe_meta}</div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="status-copy">No documents indexed yet.</div>',
                unsafe_allow_html=True,
            )

        # 5.3 Upload Section
        st.markdown('<div class="side-heading">UPLOAD DOCUMENTS</div>', unsafe_allow_html=True)
        with st.form("sidebar_upload_form", clear_on_submit=True):
            uploaded_files = st.file_uploader(
                "Choose PDF files",
                type=["pdf"],
                accept_multiple_files=True,
                label_visibility="collapsed",
            )
            upload_submitted = st.form_submit_button(
                "Index documents",
                type="primary",
                use_container_width=True,
            )

        if upload_submitted:
            if not uploaded_files:
                st.warning("Choose at least one PDF before indexing.")
            else:
                current_sigs = tuple((f.name, f.size) for f in uploaded_files)
                if current_sigs == st.session_state.last_ingested_sig:
                    st.session_state.last_ingest_msg = "Those documents were already submitted."
                else:
                    paths: list[Path] = []
                    with st.status("Indexing documents...", expanded=True) as status_box:
                        st.write("Saving source PDFs...")
                        for uploaded_file in uploaded_files:
                            path = save_uploaded_pdf(uploaded_file)
                            st.write(f"Triggering ingestion for `{path.name}`...")
                            asyncio.run(send_rag_ingest_event(path))
                            paths.append(path)

                        if paths:
                            update_document_list(paths)
                            st.session_state.last_ingested_sig = current_sigs
                            st.session_state.last_ingest_msg = (
                                f"Triggered ingestion for {len(paths)} document"
                                f"{'s' if len(paths) != 1 else ''}."
                            )
                            status_box.update(label="Ingestion started", state="complete", expanded=False)

        if st.session_state.last_ingest_msg:
            st.success(st.session_state.last_ingest_msg)

        # 5.4 Status Section
        st.markdown('<div class="side-heading">STATUS</div>', unsafe_allow_html=True)
        if st.session_state.run_error:
            status_class = "failed"
            status_text = "Error occurred"
        elif st.session_state.pending_status:
            status_class = "pending"
            status_text = f"Query in progress · {st.session_state.pending_status}"
        elif st.session_state.chat_history:
            status_class = ""
            status_text = "Last query completed"
        else:
            status_class = ""
            status_text = "Ready for a question"

        st.markdown(
            f"""
            <div class="doc-row">
              <span class="status-dot {status_class}"></span>
              <div class="status-copy">{html.escape(status_text)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 5.5 About Section
        with st.expander("About this workspace"):
            st.caption(
                "Upload PDFs, retrieve relevant chunks from Qdrant, and generate "
                "context-grounded answers strictly using retrieved context."
            )
            st.caption("Embedding: gemini-embedding-001 · 3072 dimensions")
            st.caption("Generator: gemini-3.5-flash-lite")

        if st.session_state.active_event_id:
            with st.expander("Latest event ID"):
                st.code(st.session_state.active_event_id, language="text")


# -----------------------------------------------------------------------------
# 6. Main Area Components (Section 6 Detailed Spec)
# -----------------------------------------------------------------------------
def render_header() -> None:
    st.markdown(
        """
        <div class="main-header">
          <div class="main-header-title">Document Intelligence</div>
          <div class="main-header-badge">✦ Qdrant + Gemini</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state() -> None:
    st.markdown(
        """
        <div class="empty-state-card">
          <div class="empty-eyebrow">Ask your PDFs</div>
          <div class="empty-title">Ask questions grounded in your documents</div>
          <div class="empty-desc">
            Answers are generated strictly from passages retrieved in your indexed PDFs.
            Pick a suggested inquiry below or compose your own question.
          </div>
          <div class="suggested-section-label">Suggested Questions</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3, gap="small")
    with col1:
        if st.button("What are the key findings?", key="btn_sq_1", use_container_width=True):
            st.session_state.last_question = "What are the key findings?"
            st.rerun()
    with col2:
        if st.button("Summarize the main recommendations", key="btn_sq_2", use_container_width=True):
            st.session_state.last_question = "Summarize the main recommendations"
            st.rerun()
    with col3:
        if st.button("What risks or limitations are mentioned?", key="btn_sq_3", use_container_width=True):
            st.session_state.last_question = "What risks or limitations are mentioned?"
            st.rerun()


def render_chat_history() -> None:
    for message in st.session_state.chat_history:
        role = message.get("role", "user")
        if role == "user":
            with st.chat_message("user"):
                st.write(message.get("content", ""))
        else:
            with st.chat_message("assistant"):
                st.markdown(message.get("content", ""))
                sources = message.get("sources") or []
                if sources:
                    unique_sources = list(dict.fromkeys(sources))
                    pills_html = "".join(
                        f'<span class="source-pill">{html.escape(str(src))}</span>'
                        for src in unique_sources
                    )
                    st.markdown(f'<div class="source-list">{pills_html}</div>', unsafe_allow_html=True)

                num_contexts = message.get("num_contexts")
                top_k = message.get("top_k", st.session_state.last_top_k)
                if num_contexts is not None:
                    passage_word = "passage" if num_contexts == 1 else "passages"
                    st.markdown(
                        f'<div class="message-meta">Based on {num_contexts} retrieved {passage_word} · Top-K {top_k}</div>',
                        unsafe_allow_html=True,
                    )


def render_composer() -> None:
    with st.form("composer_form", clear_on_submit=False):
        question_text = st.text_area(
            "Question",
            placeholder="Type your question here (e.g. What are the key findings?)...",
            height=75,
            key="last_question",
            label_visibility="collapsed",
        )
        col_slider, col_btn = st.columns([1.8, 1.2], gap="medium")
        with col_slider:
            top_k = st.slider(
                "Retrieved passages",
                min_value=1,
                max_value=20,
                value=int(st.session_state.last_top_k),
                help="Number of relevant chunks sent to the answer generator.",
            )
        with col_btn:
            st.markdown("<div style='height: 1.65rem'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button(
                "Generate answer",
                type="primary",
                use_container_width=True,
            )

    if submitted:
        cleaned_question = question_text.strip()
        if not cleaned_question:
            st.warning("Please enter a question before generating an answer.")
            return

        st.session_state.last_question = cleaned_question
        st.session_state.last_top_k = int(top_k)
        st.session_state.pending_status = None
        st.session_state.run_error = None

        # Flow 2: Append user message to chat_history
        st.session_state.chat_history.append({
            "role": "user",
            "content": cleaned_question,
        })

        # Flow 2: Fire query event & Poll
        with st.status("Building a grounded answer...", expanded=True) as status_box:
            try:
                st.write("Searching vector DB...")
                event_id = asyncio.run(send_rag_query_event(cleaned_question, int(top_k)))
                st.session_state.active_event_id = event_id
                st.write("Reranking relevant passages...")
                outcome, payload = poll_for_result(event_id)
                st.write("Generating final response with Gemini...")
            except requests.RequestException as exc:
                st.session_state.run_error = f"Could not reach local Inngest API: {exc}"
                outcome, payload = "error", None
                status_box.update(label="Query failed", state="error", expanded=True)
            except Exception as exc:
                st.session_state.run_error = f"Error during query execution: {exc}"
                outcome, payload = "error", None
                status_box.update(label="Query failed", state="error", expanded=True)
            else:
                status_box.update(
                    label="Answer ready" if outcome == "completed" else "Workflow still running",
                    state="complete" if outcome == "completed" else "running",
                    expanded=False,
                )

        if outcome == "completed" and isinstance(payload, dict):
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": payload.get("answer") or "No answer returned.",
                "sources": payload.get("sources") or [],
                "num_contexts": payload.get("num_contexts", 0),
                "top_k": int(top_k),
            })
            st.session_state.pending_status = None
            st.session_state.run_error = None
            st.session_state.last_question = ""
            st.rerun()
        elif outcome == "pending":
            st.session_state.pending_status = payload or "Running"
            st.rerun()
        elif outcome == "failed":
            st.session_state.run_error = str(payload)
            st.rerun()


def handle_pending_status_ui() -> None:
    if st.session_state.run_error:
        st.error(st.session_state.run_error)

    if st.session_state.pending_status and st.session_state.active_event_id:
        st.warning(
            f"Query in progress · Status: {st.session_state.pending_status}. "
            "You can check for the completed answer below without resubmitting."
        )
        if st.button("Check for completed answer", type="secondary", key="btn_check_pending"):
            with st.status("Checking workflow status...", expanded=True) as status_box:
                try:
                    st.write("Checking the retrieval workflow in Inngest...")
                    outcome, payload = poll_for_result(
                        st.session_state.active_event_id,
                        max_wait_s=30.0,
                        poll_interval_s=1.0,
                    )
                except requests.RequestException as exc:
                    st.session_state.run_error = f"Unable to query Inngest: {exc}"
                    outcome, payload = "error", None
                    status_box.update(label="Status check failed", state="error", expanded=True)
                else:
                    status_box.update(
                        label="Answer ready" if outcome == "completed" else "Still processing",
                        state="complete" if outcome == "completed" else "running",
                        expanded=False,
                    )

            if outcome == "completed" and isinstance(payload, dict):
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": payload.get("answer") or "No answer returned.",
                    "sources": payload.get("sources") or [],
                    "num_contexts": payload.get("num_contexts", 0),
                    "top_k": int(st.session_state.last_top_k),
                })
                st.session_state.pending_status = None
                st.session_state.run_error = None
                st.rerun()
            elif outcome == "pending":
                st.session_state.pending_status = payload
                st.rerun()
            elif outcome == "failed":
                st.session_state.pending_status = None
                st.session_state.run_error = str(payload)
                st.rerun()


# -----------------------------------------------------------------------------
# 7. Main Execution Order (Section 11 Spec)
# -----------------------------------------------------------------------------
def main() -> None:
    init_session_state()
    render_sidebar()
    render_header()

    if not st.session_state.chat_history:
        render_empty_state()
    else:
        render_chat_history()

    render_composer()
    handle_pending_status_ui()


if __name__ == "__main__":
    main()
