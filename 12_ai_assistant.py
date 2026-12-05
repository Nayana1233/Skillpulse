"""Page 12 – AI Market Assistant"""
import streamlit as st
import pandas as pd

st.markdown("## 🤖 AI Market Intelligence Assistant")
st.caption("Ask questions about the job market, skills, salaries and career paths.")

df = st.session_state.get("df", pd.DataFrame())

from src.ai_assistant import SkillPulseAssistant
import os

# ── Init assistant ────────────────────────────────────────
@st.cache_resource
def _get_assistant():
    return SkillPulseAssistant()

assistant = _get_assistant()
assistant.update_data(df)

# ── Status ────────────────────────────────────────────────
if os.getenv("WATSONX_API_KEY"):
    st.success("🤖 IBM watsonx.ai connected")
else:
    st.info("🧠 Using rule-based intelligence engine. Set WATSONX_API_KEY in .env to enable IBM watsonx.ai.")

if df.empty:
    st.warning("No dataset loaded. The assistant will have limited responses. Load data first.")

# ── Chat History ──────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# ── Suggested Questions ───────────────────────────────────
st.markdown("### 💡 Suggested Questions")
suggested = assistant.get_suggested_questions()

cols = st.columns(2)
for i, q in enumerate(suggested):
    with cols[i % 2]:
        if st.button(q, key=f"sq_{i}", use_container_width=True):
            st.session_state["chat_history"].append({"role": "user", "content": q})
            with st.spinner("Thinking..."):
                answer = assistant.answer(q)
            st.session_state["chat_history"].append({"role": "assistant", "content": answer})
            st.rerun()

# ── Chat Input ────────────────────────────────────────────
st.markdown("---")
st.markdown("### 💬 Ask a Question")

# Display chat history
chat_container = st.container()
with chat_container:
    for msg in st.session_state["chat_history"]:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class='chat-message chat-user'>
                <strong>🧑 You:</strong><br>{msg['content']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class='chat-message chat-assistant'>
                <strong>🤖 SkillPulse:</strong><br>{msg['content']}
            </div>
            """, unsafe_allow_html=True)

# Input
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input(
        "Your question",
        placeholder="e.g. Which skills are most in demand for data scientists?",
        key="chat_input"
    )
    send_btn = st.form_submit_button("Send 📤", use_container_width=True)

if send_btn and user_input.strip():
    st.session_state["chat_history"].append({"role": "user", "content": user_input})
    with st.spinner("Generating answer..."):
        answer = assistant.answer(user_input)
    st.session_state["chat_history"].append({"role": "assistant", "content": answer})
    st.rerun()

# ── Controls ──────────────────────────────────────────────
st.markdown("---")
c1, c2 = st.columns(2)
with c1:
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state["chat_history"] = []
        st.rerun()
with c2:
    if st.button("🔄 Refresh Assistant Data", use_container_width=True):
        assistant.update_data(st.session_state.get("df", pd.DataFrame()))
        st.success("Assistant data refreshed.")

# ── Disclaimer ────────────────────────────────────────────
st.markdown("---")
st.caption("""
⚠️ **Disclaimer:** This assistant provides insights based on the uploaded dataset only. 
Answers reflect patterns in the data and should not be treated as professional career advice.
No arbitrary SQL queries are executed. All responses are derived from pre-computed analytics.
""")

# ── Watsonx setup guide ───────────────────────────────────
if not os.getenv("WATSONX_API_KEY"):
    with st.expander("🔑 How to enable IBM watsonx.ai"):
        st.markdown("""
        1. Create an IBM Cloud account at [cloud.ibm.com](https://cloud.ibm.com)
        2. Set up a watsonx.ai project
        3. Get your API key and Project ID
        4. Add to your `.env` file:
        ```
        WATSONX_API_KEY=your_api_key_here
        WATSONX_PROJECT_ID=your_project_id_here
        WATSONX_URL=https://us-south.ml.cloud.ibm.com
        ```
        5. Install: `pip install ibm-watsonx-ai`
        6. Restart the application
        
        The assistant will then use IBM Granite model for more sophisticated responses.
        """)
