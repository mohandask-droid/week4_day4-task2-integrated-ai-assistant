from fastapi import APIRouter, HTTPException

from app.schemas import ChatRequest, ChatResponse, Source
from app.services import store, memory
from app.services.llm import ask_llm

router = APIRouter(prefix="/chat", tags=["chat"])

IDK = "I don't know"
MAX_DISTANCE = 0.75  # lower distance = more relevant; tune if needed

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions using ONLY the provided context. "
    "If the context does not contain the answer, reply exactly: I don't know. "
    "Do not use outside knowledge. Keep answers short and clear."
)


def relevant_chunks(query: str) -> list[dict]:
    return [h for h in store.search(query, n=4) if h["distance"] <= MAX_DISTANCE]


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    history = memory.get(req.session_id)

    hits = relevant_chunks(req.message)

    # follow-up like "what about unused ones?" has no topic by itself,
    # so retry with the previous question added
    if not hits and history:
        last_user = next((m["content"] for m in reversed(history) if m["role"] == "user"), None)
        if last_user:
            hits = relevant_chunks(f"{last_user} {req.message}")

    if not hits:
        memory.add(req.session_id, "user", req.message)
        memory.add(req.session_id, "assistant", IDK)
        return ChatResponse(answer=IDK, sources=[], session_id=req.session_id)

    context = "\n\n".join(f"[{h['file']} | page {h['page']}]\n{h['text']}" for h in hits)
    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + history
        + [{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {req.message}"}]
    )

    try:
        answer = ask_llm(messages)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM call failed: {e}")

    memory.add(req.session_id, "user", req.message)
    memory.add(req.session_id, "assistant", answer)

    if answer.lower().startswith("i don't know"):
        return ChatResponse(answer=IDK, sources=[], session_id=req.session_id)

    seen, sources = set(), []
    for h in hits:
        key = (h["file"], h["page"])
        if key not in seen:
            seen.add(key)
            sources.append(Source(file=h["file"], page=h["page"]))

    return ChatResponse(answer=answer, sources=sources, session_id=req.session_id)