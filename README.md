# Integrated AI Assistant (Part 1)

FastAPI backend with RAG over uploaded PDF and Word files.

## Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Create a .env file with LLM_API_KEY, LLM_BASE_URL and LLM_MODEL
uvicorn app.main:app --reload

## Endpoints
- POST /documents: upload a .pdf or .docx (415 for other types)
- GET /documents: list uploaded documents
- POST /chat: ask a question; returns the answer and sources (file, page)