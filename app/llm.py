import json
import re
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"


def query_llm(prompt: str, system: str) -> dict:
    """
    Send prompt to Ollama (qwen2.5:3b).
    Expects model to return strict JSON action.
    Returns parsed dict or error dict.
    """
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "options": {
            "temperature": 0.1,      # Low temp → deterministic JSON
            "top_p": 0.9,
            "num_predict": 512,
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        raw = response.json().get("response", "").strip()

        # Strip markdown fences if model wraps in ```json
        clean = re.sub(r"```json|```", "", raw).strip()

        parsed = json.loads(clean)
        return parsed

    except json.JSONDecodeError as e:
        print(f"[LLM] JSON parse fail: {e}\nRaw output: {raw}")
        return {"action": "finish", "result": f"LLM returned invalid JSON: {raw}"}

    except requests.RequestException as e:
        print(f"[LLM] Ollama connection error: {e}")
        return {"action": "finish", "result": f"Ollama unreachable: {e}"}