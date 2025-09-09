# backend/app/services/llm.py
from typing import Optional
from app.config import OPENAI_API_KEY, SERPAPI_KEY
import requests

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

CHAT_MODEL = "gpt-4o-mini"  # change if you prefer

def web_search_snippet(q: str) -> str:
    if not SERPAPI_KEY:
        return ""
    try:
        r = requests.get("https://serpapi.com/search", params={"engine":"google","q":q,"api_key":SERPAPI_KEY, "num":3}, timeout=10)
        items = r.json().get("organic_results", [])[:3]
        return "\n".join([f"- {i.get('title', '')}: {i.get('snippet', '')}" for i in items])
    except Exception:
        return ""

def chat(prompt: str, context: str = "", with_search: bool = False) -> str:
    """
    Call OpenAI chat model. If key not present, return dev fallback.
    `context` will be prepended to the prompt.
    """
    final_prompt = ""
    if context:
        final_prompt += f"Context:\n{context}\n\n"
    final_prompt += f"{prompt}"

    if with_search:
        final_prompt += "\n\nWeb search results:\n" + web_search_snippet(prompt)

    if not OPENAI_API_KEY or OpenAI is None:
        return f"[DEV LLM] {final_prompt[:500]}"

    client = OpenAI(api_key=OPENAI_API_KEY)
    messages = [
        {"role":"system","content":"You are a helpful assistant that uses provided context if relevant."},
        {"role":"user","content": final_prompt}
    ]
    completion = client.chat.completions.create(model=CHAT_MODEL, messages=messages)
    return completion.choices[0].message.content.strip()
