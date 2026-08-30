import json
import re
from typing import Dict, Any
try:
    from langchain_ollama import ChatOllama
except ImportError:
    from langchain_community.chat_models.ollama import ChatOllama

from app.config import settings


def get_llm(temperature: float = 0.1, json_mode: bool = True) -> ChatOllama:
    """Returns a ChatOllama instance configured with environment settings."""
    kwargs = {
        "model": settings.DEFAULT_MODEL,
        "base_url": settings.OLLAMA_BASE_URL,
        "temperature": temperature,
    }
    if json_mode:
        kwargs["format"] = "json"
        
    return ChatOllama(**kwargs)


def clean_and_parse_json(text: str) -> Dict[str, Any]:
    """Sanitizes raw model output strings and extracts a valid JSON object."""
    if not text:
        return {}
        
    # Strip markdown code fencing if present (e.g. ```json ... ```)
    cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    
    # Extract first JSON object block if there's conversational text around it
    match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
    if match:
        cleaned = match.group(1)
        
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"[WARN] Failed to parse JSON from LLM response: {e}\nRaw output:\n{text}")
        return {}
