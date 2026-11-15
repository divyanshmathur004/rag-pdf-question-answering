# 📚 AI-Powered Multi-PDF Question Answering System (RAG)

An intelligent **Retrieval-Augmented Generation (RAG)** application that allows users to upload multiple PDF documents, retrieve relevant information, and ask natural-language questions about their contents.

Built using Python, Streamlit, Inngest, LlamaIndex, Qdrant, and Google Gemini, the system combines semantic search with LLM-based answer generation to provide context-aware responses grounded in uploaded documents.

---

## 🚀 Project Overview

Traditional document searching requires users to manually browse through lengthy PDFs to find relevant information.

This project simplifies that process by implementing a Retrieval-Augmented Generation pipeline that:

- Accepts multiple PDF documents through an interactive Streamlit interface.
- Extracts and processes document content.
- Splits documents into smaller, searchable text chunks.
- Generates vector embeddings for semantic representation.
- Stores embeddings in Qdrant for efficient similarity search.
- Retrieves the most relevant document chunks for a user query.
- Uses Google Gemini to generate context-aware answers.
- Displays the generated response along with its source documents.

The application is designed to reduce manual document searching and make information retrieval faster and more accessible.

## ✨ Key Features

- **Multi-PDF Upload:** Upload and process multiple PDF documents.
- **Document Processing:** Extract text and prepare documents for indexing.
- **Semantic Search:** Retrieve relevant information using vector similarity rather than relying only on keyword matching.
- **RAG-Based Answer Generation:** Generate answers using retrieved document context.
- **Source Attribution:** Display the PDF filenames used to generate an answer.
- **Configurable Retrieval:** Control the number of relevant chunks retrieved (Top-K).
- **Interactive Frontend:** Streamlit interface for uploading documents and asking questions.
- **Workflow Orchestration:** Inngest manages document ingestion and question-answering workflows.
- **Context-Grounded Responses:** Instruct the LLM to answer using the supplied document context and acknowledge when information is unavailable.

## 🏗️ System Architecture

The application consists of two primary pipelines:

### 1. PDF Ingestion Pipeline

Responsible for processing uploaded documents and preparing them for retrieval.

1. **PDF Upload:** Users upload PDF documents through Streamlit.
2. **Document Extraction:** LlamaIndex document readers extract text from the PDFs.
3. **Text Chunking:** Extracted content is divided into smaller, manageable chunks.
4. **Embedding Generation:** Text chunks are converted into vector embeddings.
5. **Vector Storage:** Embeddings and associated metadata are stored in Qdrant.

### 2. Question Answering Pipeline

Responsible for retrieving relevant information and generating responses.

1. **User Query:** The user submits a natural-language question.
2. **Query Embedding:** The question is converted into a vector representation.
3. **Similarity Search:** Qdrant searches for the most relevant document chunks.
4. **Context Preparation:** Retrieved chunks are assembled into the LLM prompt.
5. **Answer Generation:** Google Gemini generates an answer using the retrieved context.
6. **Response Display:** Streamlit displays the answer and associated source documents.

### Workflow Diagram

![RAG System Workflow](docs/workflow.png)

*The diagram illustrates the document ingestion pipeline, query processing pipeline, system components, and data flow.*

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive frontend |
| LlamaIndex | Document loading and processing |
| Qdrant | Vector database and similarity search |
| Inngest | Event-driven workflow orchestration |
| Google Gemini 3.8 Flash | LLM-based answer generation |
| Google Gemini Embeddings | Text and query vectorization |
| FastAPI | Backend API layer |
| uv | Python dependency and environment management |

*The embedding model and API/backend configuration should match the exact versions enabled in your project.*

## 🔄 Application Workflow

```text
             USER
               |
               v
       STREAMLIT FRONTEND
               |
       +-------+-------+
       |               |
       v               v
   PDF UPLOAD       USER QUERY
       |               |
       v               v
  INGEST WORKFLOW   QUERY WORKFLOW
       |               |
       v               v
  PDF EXTRACTION   QUERY EMBEDDING
       |               |
       v               v
  TEXT CHUNKING    QDRANT SEARCH
       |               |
       v               v
  EMBEDDING GEN.   TOP-K CONTEXT
       |               |
       v               v
  QDRANT STORAGE   GEMINI LLM
                       |
                       v
                 ANSWER + SOURCES
                       |
                       v
                 STREAMLIT UI
```

## 📂 Project Structure

The following is a representative structure. Adjust it to match the final files in your repository.

```text
rag-project/
│
├── streamlit_app.py       # Streamlit frontend
├── main.py                # Application / workflow entry point
├── data_loader.py         # Document loading utilities
├── vector_db.py           # Vector database operations
├── custom_types.py        # Custom data structures
│
├── docs/
│   └── workflow.png       # System workflow