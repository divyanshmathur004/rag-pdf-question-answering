# RAG WORKSPACE – COMPLETE IMPLEMENTATION SPECIFICATION
**Version:** 2.1 Final  
**Date:** 2026-11-21  
**Purpose:** This is the single source of truth. Follow every instruction exactly. Do not invent features, do not change the design system, do not make assumptions, do not skip any section. Everything required to rebuild the UI is contained in this document.

---

## 0. ABSOLUTE RULES (READ FIRST)

1. This is a **Streamlit** application. Keep the existing backend (Inngest + Qdrant + Gemini embeddings) completely unchanged.
2. The visual design must follow the **Discourse AI Chatbot UI Kit** style: clean, modern, soft rounded corners, excellent hierarchy, refined spacing, professional dark theme.
3. Layout must be **Sidebar + Main Chat Area**. Do NOT create a 3-column layout.
4. Every answer must show source document names as pills.
5. All existing functionality (multi-PDF upload, ingestion via Inngest, query via Inngest, polling, grounded answers) must continue to work.
6. Use the exact CSS variables, class names, and structure defined below.
7. Do not add authentication, multi-user features, PDF viewers, streaming, or any feature not explicitly listed.
8. Prefer clarity and reliability over cleverness.

---

## 1. PROJECT CONTEXT & BACKEND (DO NOT CHANGE)

### Existing Files (keep logic intact)
- `main.py` → FastAPI + Inngest functions
- `data_loader.py` → PDF loading + chunking + embeddings
- `vector_db.py` → QdrantStorage
- `custom_types.py` → Pydantic models

### Key Backend Events
- Ingest: `rag/ingest_pdf`  
  Data: `{"pdf_path": str, "source_id": str}`
- Query: `rag/query_pdf_ai`  
  Data: `{"question": str, "top_k": int}`

### Response shape from query (exactly this)
```json
{
  "answer": "string",
  "sources": ["filename1.pdf", "filename2.pdf"],
  "num_contexts": 5
}
```

### Important Constants
- Embedding model: `gemini-embedding-001` (3072 dimensions)
- Upload directory: `uploads/`
- Default top_k: 5
- Max top_k: 20

---

## 2. DESIGN SYSTEM (EXACT TOKENS)

Use these CSS variables and nothing else for colors, radii, and shadows.

```css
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
```

### Typography Rules
- Primary text: `--text-primary`
- Secondary / descriptions: `--text-secondary`
- Muted / helper: `--text-muted`
- Accent labels: `--text-accent` or `--accent`
- Font weights: 400 (body), 600 (semi), 700 (strong)
- Letter-spacing on small uppercase labels: 0.08em – 0.12em

---

## 3. EXACT LAYOUT STRUCTURE

```
┌──────────────────────────────┬────────────────────────────────────────────────────┐
│                              │                                                    │
│  SIDEBAR                     │  MAIN AREA                                         │
│  Width: 300px (fixed feel)   │                                                    │
│                              │  • Optional thin header                            │
│  1. Brand                    │                                                    │
│  2. Knowledge Base heading   │  • Conversation Thread (scrollable)                │
│  3. Document List            │    - Empty state OR                                │
│  4. Upload Section           │    - Chat messages                                 │
│  5. Status Section           │                                                    │
│  6. About / Event ID         │  • Composer (sticky bottom)                        │
│                              │                                                    │
└──────────────────────────────┴────────────────────────────────────────────────────┘
```

### Streamlit Mapping
- Sidebar → `with st.sidebar:`
- Main area → everything outside sidebar
- Conversation → built with `st.chat_message` or custom HTML containers
- Composer → form at the bottom of the main area

---

## 4. SESSION STATE (MANDATORY SCHEMA)

Initialize exactly like this. Do not add extra keys unless required for temporary UI state.

```python
def init_session_state():
    defaults = {
        "active_docs": [],                    # list of dicts
        "chat_history": [],                   # list of message dicts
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
```

### Document object shape
```python
{
    "name": "Annual_Report_2023.pdf",
    "meta": "1240 KB",
    "status": "indexed"          # "indexed" | "pending" | "failed"
}
```

### Chat message shape
```python
# User
{
    "role": "user",
    "content": "What are the key findings?"
}

# Assistant
{
    "role": "assistant",
    "content": "The key findings are...",
    "sources": ["Annual_Report_2023.pdf"],
    "num_contexts": 5
}
```

---

## 5. SIDEBAR – DETAILED SPEC

### 5.1 Brand Block
```html
<div class="brand">
  <div class="brand-mark">✦</div>
  <div>
    <div class="brand-name">RAG Workspace</div>
    <div class="brand-subtitle">Grounded PDF answers</div>
  </div>
</div>
```

### 5.2 Knowledge Base Section
- Heading: `KNOWLEDGE BASE` (uppercase, small, letter-spaced, muted)
- For each document:
  ```html
  <div class="doc-row">
    <span class="status-dot"></span>          <!-- green by default -->
    <div>
      <div class="doc-name">filename.pdf</div>
      <div class="doc-meta">1240 KB · Indexed</div>
    </div>
  </div>
  ```
- Status dot classes:
  - default / indexed → green (`--success`)
  - pending → yellow (`--warning`) + class `pending`
  - failed → red (`--error`)
- Empty state: simple muted text “No documents indexed yet.”

### 5.3 Upload Section
- Clear call-to-action
- Use `st.file_uploader(accept_multiple_files=True, type=["pdf"])`
- Prefer putting it inside a form or clearly labeled section
- Button text: “Index documents” or “Upload & Index”

### 5.4 Status Section
- Heading: `STATUS`
- Single status row with colored dot + text
- Possible texts:
  - “Ready for a question”
  - “Query in progress · {status}”
  - “Last query completed”
  - “Error occurred”

### 5.5 About
- Use `st.expander("About this workspace")`
- Content:
  - Short description of the pipeline
  - Embedding model name
  - Generator model name

---

## 6. MAIN AREA – DETAILED SPEC

### 6.1 Empty State (when `len(chat_history) == 0`)

Show this content centered or left-aligned with good spacing:

- Small eyebrow or title: “Ask your PDFs”
- Short supporting text explaining that answers are grounded in uploaded documents
- Three suggested questions as pills/buttons:
  1. “What are the key findings?”
  2. “Summarize the main recommendations”
  3. “What risks or limitations are mentioned?”

**Behavior:** Clicking a suggested question sets `st.session_state.last_question` to that text (and ideally focuses the composer).

### 6.2 Conversation Thread

Render messages in order from `st.session_state.chat_history`.

**User message**
- Use `st.chat_message("user")` or custom container with class for user bubble
- Background: `--bg-message-user`
- Content: plain text of the question

**Assistant message**
- Use `st.chat_message("assistant")` or custom container
- Background: `--bg-message-assistant`
- Content:
  1. Answer text (preserve line breaks)
  2. Source pills (if any)
  3. Small meta line: `Based on {num_contexts} retrieved passages · Top-K {top_k}`

**Source Pill HTML**
```html
<span class="source-pill">Annual_Report_2023.pdf</span>
```

Multiple pills should wrap nicely with gap.

### 6.3 Composer (Bottom of Main Area)

Must contain:
1. Text area for the question (pre-filled with `last_question` when appropriate)
2. Slider for “Retrieved passages” (min=1, max=20, value=`last_top_k`)
3. Primary button: “Generate answer”

Use a `st.form` so Enter key works cleanly.

While a query is running:
- Disable the form or show clear loading state
- Show `st.status` or spinner with steps if possible

---

## 7. CORE USER FLOWS (EXACT BEHAVIOR)

### Flow 1: Upload Documents
1. User selects one or more PDFs
2. On submit:
   - Save each file to `uploads/` directory
   - Skip if same (name + size) was just ingested (`last_ingested_sig`)
   - Fire `rag/ingest_pdf` event for each new file
   - Add/update documents in `active_docs` with status `"pending"` or `"indexed"`
   - Show success message: “Triggered ingestion for X document(s).”
3. Documents appear immediately in the sidebar list

### Flow 2: Ask a Question
1. User types question (or clicks suggested question)
2. On submit:
   - Validate non-empty
   - Append user message to `chat_history`
   - Clear previous error / pending
   - Fire `rag/query_pdf_ai` event
   - Store `active_event_id`
   - Start polling
3. On success:
   - Append assistant message with answer, sources, num_contexts
   - Clear pending status
4. On failure / timeout:
   - Set `run_error` or `pending_status`
   - Keep the user message in history

### Flow 3: Pending Query
- If `pending_status` is set, show a clear message and a button “Check for completed answer”
- Clicking the button re-polls the same `active_event_id`

---

## 8. REQUIRED HELPER FUNCTIONS (KEEP / ADAPT FROM CURRENT CODE)

You must keep (or cleanly adapt) these existing capabilities:

- `get_inngest_client()`
- `save_uploaded_pdf(uploaded_file) -> Path`
- `send_rag_ingest_event(pdf_path)`
- `send_rag_query_event(question, top_k) -> event_id`
- `fetch_runs(event_id)`
- `poll_for_result(event_id, max_wait_s=90, poll_interval_s=1.5)`
- `discover_existing_uploads()` → populates `active_docs` on load
- `update_document_list(paths)`

Do not break the polling or event-sending logic.

---

## 9. CSS REQUIREMENTS (MANDATORY)

Inject a single large CSS block at the top of the app using `st.markdown(..., unsafe_allow_html=True)`.

Required styling targets:
- `.stApp` background
- `[data-testid="stSidebar"]`
- Brand, doc-row, status-dot, source-pill
- Chat messages (`[data-testid="stChatMessage"]`)
- Form, file uploader, buttons
- Empty state container
- Composer area

Buttons must be pill-shaped (`border-radius: 999px`).
Cards and messages use `--radius-md` or `--radius-lg`.
Source pills use accent soft background + border.

Hide Streamlit default header, menu, and footer.

---

## 10. ACCEPTANCE CRITERIA (MUST ALL PASS)

- [ ] App opens with sidebar + main chat layout
- [ ] Brand appears correctly at top of sidebar
- [ ] Existing PDFs in `uploads/` are discovered and listed
- [ ] User can upload multiple PDFs and they appear in the sidebar
- [ ] Ingestion events are fired correctly
- [ ] Empty state with 3 suggested questions is shown when no chat exists
- [ ] Clicking a suggested question fills the question box
- [ ] User can submit a question and receive a grounded answer
- [ ] Answer appears as an assistant message
- [ ] Source documents appear as clean pills under the answer
- [ ] Number of contexts is shown
- [ ] Pending / failed states are handled without crashing
- [ ] “Check for completed answer” works when needed
- [ ] Visual design matches the defined tokens and Discourse-inspired style
- [ ] No 3-column layout
- [ ] No new features beyond this document

---

## 11. FILE OUTPUT EXPECTATION

Create / overwrite the main Streamlit file (recommended name: `streamlit_app.py` or keep `new_streamlit_app.py`).

Structure the code cleanly:

1. Imports
2. Page config
3. CSS (THEME_CSS)
4. Helper functions (Inngest, file, polling)
5. `init_session_state()`
6. `render_sidebar()`
7. `render_empty_state()`
8. `render_chat_history()`
9. `render_composer()`
10. Main execution order:
    - init_session_state()
    - render_sidebar()
    - render empty state OR chat history
    - render_composer()
    - handle any pending status UI

---

## 12. WHAT YOU MUST NOT DO

- Do not change the backend files (`main.py`, `data_loader.py`, `vector_db.py`, `custom_types.py`)
- Do not introduce new databases or persistence beyond session state + `uploads/` folder
- Do not add light mode in the first version (dark only)
- Do not add document deletion, re-indexing controls, or PDF preview
- Do not use a 3-panel layout
- Do not invent new color variables
- Do not hardcode model names differently from the existing code
- Do not remove source attribution

---

## 13. FINAL NOTES FOR THE IMPLEMENTER

This specification is intentionally exhaustive so you have zero decisions left to make.

When in doubt:
1. Look at the current working `new_streamlit_app.py` for the Inngest / polling logic.
2. Follow the visual rules and layout in this document.
3. Prefer the simplest Streamlit-native solution that still looks polished (chat_message + custom CSS is ideal).

Deliver a single, clean, working Streamlit file that fully implements everything above.

---

**End of Specification**
```
