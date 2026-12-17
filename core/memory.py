import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY", "")
HINDSIGHT_BASE_URL = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io").rstrip("/")
LOCAL_FALLBACK_FILE = "data/local_memory_store.json"


def _headers():
    return {
        "Authorization": f"Bearer {HINDSIGHT_API_KEY}",
        "Content-Type": "application/json",
    }


def _load_local():
    if os.path.exists(LOCAL_FALLBACK_FILE):
        with open(LOCAL_FALLBACK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_local(data):
    os.makedirs("data", exist_ok=True)
    with open(LOCAL_FALLBACK_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def store_memory(bank_id: str, content: str, metadata: dict = None) -> dict:
    """Stores a memory in Hindsight Cloud (with local backup for demo safety)."""
    metadata = metadata or {}

    local_data = _load_local()
    local_data.setdefault(bank_id, []).append({"content": content, "metadata": metadata})
    _save_local(local_data)

    if not HINDSIGHT_API_KEY or "your_hindsight_key" in HINDSIGHT_API_KEY:
        return {"status": "local_only", "bank_id": bank_id}

    try:
        url = f"{HINDSIGHT_BASE_URL}/v1/default/banks/{bank_id}/memories"
        payload = {"items": [{"content": content, "metadata": metadata}]}
        resp = requests.post(url, headers=_headers(), json=payload, timeout=10)
        if resp.status_code in (200, 201):
            return {"status": "hindsight_synced", "bank_id": bank_id}
    except Exception as e:
        print(f"[Hindsight Warning] Falling back to local store: {e}")

    return {"status": "local_fallback", "bank_id": bank_id}


def recall_memory(bank_id: str, query: str = "", top_k: int = 5) -> list:
    """Recalls relevant memories from Hindsight Cloud (or local mirror)."""
    if HINDSIGHT_API_KEY and "your_hindsight_key" not in HINDSIGHT_API_KEY:
        try:
            url = f"{HINDSIGHT_BASE_URL}/v1/default/banks/{bank_id}/memories/recall"
            payload = {"query": query or "deal history objections budget timeline", "top_k": top_k}
            resp = requests.post(url, headers=_headers(), json=payload, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                results = data.get("results", data.get("memories", []))
                if results:
                    return [r.get("text", r.get("content", str(r))) for r in results]
        except Exception as e:
            print(f"[Hindsight Recall Warning] Using local mirror: {e}")

    local_data = _load_local()
    items = local_data.get(bank_id, [])
    return [item["content"] for item in items[-top_k:]]


def get_all_local_memories() -> dict:
    """Used by the Memory Explorer tab to display stored memories cleanly."""
    return _load_local()