import os
import json
from groq import Groq
from dotenv import load_dotenv
from core.memory import recall_memory
from core.prompts import (
    STATELESS_SYSTEM_PROMPT,
    DEALMEM_SYSTEM_PROMPT,
    CONTRADICTION_SYSTEM_PROMPT,
)

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
PRIMARY_MODEL = "openai/gpt-oss-120b"
FALLBACK_MODEL = "qwen/qwen3-32b"


def _get_client():
    if not GROQ_API_KEY or "your_groq_key" in GROQ_API_KEY:
        return None
    return Groq(api_key=GROQ_API_KEY)


def _call_groq(system_prompt: str, user_prompt: str, json_mode: bool = False) -> str:
    """Calls Groq with automatic fallback and safe error handling."""
    client = _get_client()
    if not client:
        return "ERROR: Missing GROQ_API_KEY in .env file. Please add your Groq API key."

    for model in (PRIMARY_MODEL, FALLBACK_MODEL):
        try:
            kwargs = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.3,
                "max_tokens": 900,
            }
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            response = client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except Exception as e:
            print(f"[Groq Warning] Model {model} failed: {e}")

    return "ERROR: Unable to reach Groq API right now. Please check your API key and internet connection."


def run_stateless_llm(user_question: str) -> str:
    """Runs a standard LLM with ZERO Hindsight memory (for side-by-side comparison)."""
    return _call_groq(STATELESS_SYSTEM_PROMPT, user_question)


def run_dealmem_agent(deal_id: str, user_question: str) -> dict:
    """Runs DealMem AI powered by both Account Memory and Playbook Memory from Hindsight."""
    account_memories = recall_memory(deal_id, query=user_question, top_k=6)
    playbook_memories = recall_memory("playbook_global", query=user_question, top_k=5)

    account_context = "\n".join([f"- {m}" for m in account_memories]) or "No account history found."
    playbook_context = "\n".join([f"- {m}" for m in playbook_memories]) or "No playbook memories found."

    user_prompt = f"""
### ACCOUNT MEMORY (from Hindsight: {deal_id})
{account_context}

### PLAYBOOK MEMORY (from Hindsight: playbook_global)
{playbook_context}

### SALES REP QUESTION
{user_question}
"""
    answer = _call_groq(DEALMEM_SYSTEM_PROMPT, user_prompt)
    return {
        "answer": answer,
        "account_memories_used": account_memories,
        "playbook_memories_used": playbook_memories,
    }


def detect_contradictions(deal_id: str, new_call_notes: str) -> dict:
    """Compares new call notes against previous Hindsight memories to flag deal risks."""
    account_memories = recall_memory(deal_id, query="budget timeline stakeholder security competitor", top_k=6)
    account_context = "\n".join([f"- {m}" for m in account_memories]) or "No prior calls."

    user_prompt = f"""
### PREVIOUS ACCOUNT MEMORY
{account_context}

### NEW CALL NOTES
{new_call_notes}
"""
    raw = _call_groq(CONTRADICTION_SYSTEM_PROMPT, user_prompt, json_mode=True)
    try:
        return json.loads(raw)
    except Exception:
        return {
            "risk_level": "MEDIUM",
            "contradiction_detected": False,
            "previous_statement": "Unable to parse structured comparison.",
            "new_statement": new_call_notes[:200],
            "explanation": raw,
            "recommended_action": "Review the new call notes manually against earlier calls.",
        }