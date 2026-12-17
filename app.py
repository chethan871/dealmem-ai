import streamlit as st
from core.agent import run_stateless_llm, run_dealmem_agent, detect_contradictions
from core.memory import store_memory, get_all_local_memories

st.set_page_config(
    page_title="DealMem AI | Hindsight Deal Intelligence",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 DealMem AI — Self-Learning Deal Intelligence Agent")
st.caption("Built for HackwithHyderabad 4.0 • Powered by Hindsight Memory & Groq")

DEAL_ID = "account_novapay"

tab1, tab2, tab3 = st.tabs([
    "⚡ Live Demo: Memory vs. No-Memory",
    "📝 Log New Call & Detect Risk",
    "🗂️ Hindsight Memory Explorer",
])

# ------------------------------------------------------------------
# TAB 1: Side-by-Side Comparison (The 60-Second Judge Demo)
# ------------------------------------------------------------------
with tab1:
    st.subheader("Active Deal: NovaPay Systems ($50,000 ARR)")
    st.markdown(
        "Compare a **standard stateless LLM** against **DealMem AI** powered by "
        "Hindsight's **Account Memory** + **Playbook Memory**."
    )

    default_question = (
        "The Procurement lead just asked for a 20% discount and hinted at a Q1 budget freeze. "
        "How should I respond before Call 4?"
    )
    user_question = st.text_area("Ask your sales assistant:", value=default_question, height=80)

    if st.button("Compare Responses", type="primary"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### ❌ Without Hindsight (Stateless LLM)")
            with st.spinner("Generating generic response..."):
                stateless_ans = run_stateless_llm(user_question)
            st.info(stateless_ans)

        with col2:
            st.markdown("### ✅ With DealMem AI (Hindsight Memory)")
            with st.spinner("Recalling Account & Playbook memories..."):
                result = run_dealmem_agent(DEAL_ID, user_question)
            st.success(result["answer"])

            with st.expander("View exact Hindsight memories recalled"):
                st.markdown("**Account Memory (`account_novapay`):**")
                for m in result["account_memories_used"]:
                    st.write(f"- {m}")
                st.markdown("**Playbook Memory (`playbook_global`):**")
                for m in result["playbook_memories_used"]:
                    st.write(f"- {m}")

# ------------------------------------------------------------------
# TAB 2: Log New Call & Contradiction Detection
# ------------------------------------------------------------------
with tab2:
    st.subheader("Log a New Call & Watch DealMem AI Learn")
    st.markdown(
        "Paste notes from a new call or email. DealMem AI compares them against "
        "previous Hindsight memories to flag cross-call contradictions, then saves the update."
    )

    stakeholder = st.text_input("Stakeholder Name & Role", value="Vikram Mehta (Procurement Lead)")
    new_notes = st.text_area(
        "New Call Notes",
        value="Vikram said Legal won't sign unless we cut the price by 25% and push deployment to Q2 next year.",
        height=100,
    )

    if st.button("Save to Hindsight & Analyze Risk", type="primary"):
        with st.spinner("Checking for cross-call contradictions..."):
            analysis = detect_contradictions(DEAL_ID, f"{stakeholder}: {new_notes}")
            store_status = store_memory(
                DEAL_ID,
                f"New Call Update ({stakeholder}): {new_notes}",
                metadata={"stakeholder": stakeholder},
            )

        risk = analysis.get("risk_level", "MEDIUM")
        if risk == "HIGH":
            st.error(f"🚨 Risk Level: {risk} — Contradiction Detected!")
        elif risk == "MEDIUM":
            st.warning(f"⚠️ Risk Level: {risk}")
        else:
            st.success(f"✅ Risk Level: {risk}")

        st.json(analysis)
        st.caption(f"Memory save status: `{store_status['status']}`")

# ------------------------------------------------------------------
# TAB 3: Memory Explorer (Transparency for Judges)
# ------------------------------------------------------------------
with tab3:
    st.subheader("Live Hindsight Memory Banks")
    st.markdown("Inspect everything currently stored in **Account Memory** and **Playbook Memory**.")

    all_memories = get_all_local_memories()
    if not all_memories:
        st.warning("No memories found yet. Run `python scripts/seed_hindsight.py` first.")
    else:
        for bank_id, items in all_memories.items():
            with st.expander(f"📦 Bank: `{bank_id}` ({len(items)} memories)", expanded=True):
                for idx, item in enumerate(items, 1):
                    st.markdown(f"**{idx}.** {item['content']}")