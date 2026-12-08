import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL") or None,
)
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")


def ask_llm(messages: list[dict]) -> str:
    last_error = None
    for attempt in range(4):
        try:
            resp = client.chat.completions.create(
                model=MODEL, messages=messages, temperature=0
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            last_error = e
            print(f"LLM attempt {attempt + 1} failed: {e}")
            time.sleep(5 * (attempt + 1))  # 5s, 10s, 15s, 20s
    raise last_error