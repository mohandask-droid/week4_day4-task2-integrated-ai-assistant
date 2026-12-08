import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(
    "documents", metadata={"hnsw:space": "cosine"}
)


def list_documents() -> list[dict]:
    data = collection.get(include=["metadatas"])
    seen = {}
    for meta in data["metadatas"]:
        seen.setdefault(meta["doc_id"], meta["file_name"])
    return [{"id": i, "name": n} for i, n in seen.items()]


def next_id() -> str:
    return f"d{len(list_documents()) + 1}"


def add_document(doc_id: str, name: str, items: list[tuple[int, str]]) -> None:
    """items = [(page, chunk_text), ...]"""
    collection.add(
        ids=[f"{doc_id}-{i}" for i in range(len(items))],
        documents=[text for _, text in items],
        metadatas=[
            {"doc_id": doc_id, "file_name": name, "page": page, "chunk_index": i}
            for i, (page, _) in enumerate(items)
        ],
    )


def search(query: str, n: int = 4) -> list[dict]:
    res = collection.query(query_texts=[query], n_results=n)
    hits = []
    for text, meta, dist in zip(
        res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        hits.append(
            {"text": text, "file": meta["file_name"], "page": meta["page"], "distance": dist}
        )
    return hits