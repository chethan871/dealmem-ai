import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

from core.agent import run_dealmem_agent, detect_contradictions
from core.memory import store_memory, get_all_local_memories

st.set_page_config(
    page_title="DealMem AI | Autonomous Sales Agent",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 DealMem AI — Your Talking Sales Agent")
st.caption("Powered by Hindsight Persistent Memory & Groq • HackwithHyderabad 4.0")

DEAL_ID = "account_novapay"

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hey! I'm **DealMem AI**, your sales agent for **NovaPay Systems ($50,000 ARR)**.\n\n"
                "You can talk to me or type any task—like:\n"
                "- *\"Brief me before Call 4\"*\n"
                "- *\"Procurement asked for a 20% discount. How should I respond?\"*\n"
                "- *\"Log this call: Vikram said Legal wants a 25% cut and Q2 rollout\"*\n"
                "- *\"Draft a follow-up email to Rahul\"*"
            ),
        }
    ]

# Sidebar: Quick Task Buttons + Memory Status
with st.sidebar:
    st.subheader("⚡ Quick Agent Tasks")
    if st.button("📋 Brief me before Call 4", use_container_width=True):
        st.session_state.pending_prompt = "Give me a crisp pre-call briefing for NovaPay Systems based on all past calls."
    if st.button("🛡️ Handle 20% Discount Objection", use_container_width=True):
        st.session_state.pending_prompt = "Procurement just asked for a 20% discount and hinted at a Q1 budget freeze. How should I respond?"
    if st.button("🚨 Log Call & Detect Risk", use_container_width=True):
        st.session_state.pending_prompt = "Log this call: Vikram Mehta (Procurement) said Legal won't sign unless we cut the price by 25% and push deployment to Q2 next year."
    if st.button("✉️ Draft Follow-Up Email", use_container_width=True):
        st.session_state.pending_prompt = "Draft a short, firm follow-up email to Rahul Sharma proposing a 2-phase pilot to protect our Q3 timeline."

    st.divider()
    with st.expander("🗂️ Hindsight Memory Banks"):
        all_memories = get_all_local_memories()
        for bank_id, items in all_memories.items():
            st.markdown(f"**`{bank_id}`** ({len(items)} items)")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input (plus quick-button trigger)
user_prompt = st.chat_input("Ask DealMem AI or give it a task...")

if "pending_prompt" in st.session_state and st.session_state.pending_prompt:
    user_prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_prompt:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Agent decides which task to run based on intent
    with st.chat_message("assistant"):
        lower_p = user_prompt.lower()

        if any(word in lower_p for word in ["log this", "log call", "new call", "save this"]):
            with st.spinner("Analyzing for cross-call contradictions & saving to Hindsight..."):
                analysis = detect_contradictions(DEAL_ID, user_prompt)
                store_memory(DEAL_ID, f"Logged via Agent: {user_prompt}", metadata={"source": "chat_agent"})
                risk = analysis.get("risk_level", "MEDIUM")
                reply = (
                    f"**✅ Call logged to Hindsight (`{DEAL_ID}`)!**\n\n"
                    f"**Risk Level:** `{risk}`\n\n"
                    f"```json\n{analysis}\n```"
                )
        else:
            with st.spinner("Recalling Account & Playbook memories from Hindsight..."):
                result = run_dealmem_agent(DEAL_ID, user_prompt)
                reply = result["answer"]
                with st.expander("View Hindsight memories recalled"):
                    st.markdown("**Account Memory (`account_novapay`):**")
                    for m in result["account_memories_used"]:
                        st.write(f"- {m}")
                    st.markdown("**Playbook Memory (`playbook_global`):**")
                    for m in result["playbook_memories_used"]:
                        st.write(f"- {m}")

        st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})