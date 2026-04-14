# Financial RAG System

# 💡 FinSight: FastAPI Financial Document Management with Semantic Search

A **cutting-edge financial document management system** built with **FastAPI** and **RAG-based semantic search**.  
FinSight allows organizations to **store, manage, analyze, and retrieve financial documents** such as reports, invoices, and agreements with AI-powered semantic search capabilities.

---

## Overview

FinSight is a **Retrieval-Augmented Generation (RAG) system** with **Role-Based Access Control (RBAC)**.  
It allows users to upload documents, generate embeddings, and query them for insights using an AI-based semantic search.

---

## Features

- JWT-based authentication
- Role-Based Access Control (Admin, Analyst, Auditor, Client)
- Document Management: Upload, Search, Delete
- Vector Database: **Qdrant** for embeddings
- Semantic Search using vector embeddings
- LLM-based answer generation from document chunks
- Answer evaluation: relevance, conciseness, context-awareness

---

## Tech Stack

- **Backend:** FastAPI
- **Database:** SQLite (`frag.db`) for users & document metadata
- **Vector Database:** Qdrant (`qdrant_db/`) for semantic search
- **AI:** HuggingFace Transformers for embeddings & retrieval
- **LLM-based evaluation** for answer scoring

> Note: Delete `qdrant_db/` only if you want to reset embeddings. Embeddings persist across runs, so re-indexing is not required every time.

---

## Architecture

User → FastAPI → Auth (JWT)
↓
RBAC Check
↓
Document DB (SQLite)
↓
RAG Pipeline
→ Chunking
→ Embeddings
→ Qdrant
→ Retrieval
→ LLM Answer
↓
Response

---

## Roles & Permissions

| Role    | Upload | Index | Search | Context | Delete |
| ------- | ------ | ----- | ------ | ------- | ------ |
| Admin   | ✅     | ✅    | ✅     | ✅      | ✅     |
| Analyst | ✅     | ✅    | ✅     | ✅      | ❌     |
| Auditor | ❌     | ❌    | ✅     | ✅      | ❌     |
| Client  | ❌     | ❌    | ✅     | ❌      | ❌     |

---

## How to Run

1. Install dependencies:

```bash
pip install -r requirements.txt
Run the FastAPI server:
uvicorn main:app --reload

⚠️ On Windows: If frag.db is locked, terminate any running Python processes:

taskkill /f /im python.exe
Open Swagger UI: http://127.0.0.1:8000/docs
Notes
Delete qdrant_db/ only if you want fresh embeddings.
SQLite is used for simplicity; can be replaced with PostgreSQL for production.
Answer evaluation is generated via an LLM prompt scoring system.
```
