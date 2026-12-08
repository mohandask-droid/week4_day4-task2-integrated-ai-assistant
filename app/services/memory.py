from collections import defaultdict, deque

# each session keeps only its last 5 messages
_sessions = defaultdict(lambda: deque(maxlen=5))


def get(session_id: str) -> list[dict]:
    return list(_sessions[session_id])


def add(session_id: str, role: str, content: str) -> None:
    _sessions[session_id].append({"role": role, "content": content})