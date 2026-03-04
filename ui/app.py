"""Streamlit-based UI for the audit swarm sample application."""

import os
import sys
import streamlit as st

# ensure parent directory is on path so we can import sibling packages
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.agent_swarm import AgentSwarm


# maintain global swarm instance in session state
if "swarm" not in st.session_state:
    st.session_state.swarm = AgentSwarm()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.set_page_config(layout="wide", page_title="Audit Swarm Demo")

# layout: three columns
col1, col2, col3 = st.columns([1, 2, 1])

with col1:
    st.header("File upload")
    uploaded_files = st.file_uploader("Select PDFs", type=["pdf"], accept_multiple_files=True)
    if st.button("Start audit"):
        if not uploaded_files:
            st.warning("Please upload at least one PDF file.")
        else:
            result = st.session_state.swarm.process(uploaded_files)
            # Get detailed results from each agent
            agent_results = st.session_state.swarm.get_detailed_results()
            
            # Add each agent's result to chat history
            st.session_state.chat_history.append(("system", "🚀 Audit started..."))
            
            agent_labels = {
                "audit": "📋 Audit Chat Agent",
                "doc": "📄 Document Analyzer",
                "txn": "💳 Transaction Analyzer",
                "comp": "✔️ Compliance Officer",
                "report": "📊 Report Generator",
            }
            
            for agent_key in ["audit", "doc", "txn", "comp", "report"]:
                if agent_key in agent_results:
                    label = agent_labels.get(agent_key, agent_key)
                    st.session_state.chat_history.append((agent_key, f"{label}\n\n{agent_results[agent_key]}"))

with col3:
    st.header("Agent Huddle")
    
    agent_names_display = {
        "audit": "Audit Chat",
        "doc": "Doc Analyzer",
        "txn": "Txn Analyzer",
        "comp": "Compliance",
        "report": "Report Gen",
    }
    
    # Display agent statuses
    for agent_key, agent_name in agent_names_display.items():
        status = st.session_state.swarm.status.get(agent_key, "idle")
        if status == "done":
            emoji = "✅"
            color = "green"
        elif status == "running":
            emoji = "⏳"
            color = "orange"
        else:
            emoji = "🕒"
            color = "gray"
        
        col_status, col_name = st.columns([0.3, 0.7])
        with col_status:
            st.markdown(f"<span style='color:{color}; font-size: 20px'>{emoji}</span>", unsafe_allow_html=True)
        with col_name:
            st.text(agent_name)
    
    # Show progress
    completed = sum(1 for s in st.session_state.swarm.status.values() if s == "done")
    total = len(st.session_state.swarm.status)
    if completed > 0:
        st.progress(completed / total)
    
    st.caption(f"Progress: {completed}/{total} agents")

with col2:
    st.header("Conversation")
    # render all messages sequentially
    for speaker, text in st.session_state.chat_history:
        if speaker == "system":
            st.markdown(f"**{text}**")
        elif speaker in ["audit", "doc", "txn", "comp", "report"]:
            # Show agent output in an expandable container
            with st.expander(text.split('\n')[0], expanded=False):
                st.markdown(text.split('\n\n', 1)[1] if '\n\n' in text else text)
        else:
            st.markdown(f"**{speaker}:** {text}")

    # Chat input
    user_input = st.text_input("You", key="user_input")
    if user_input:
        # for demo we just echo using audit agent
        res = st.session_state.swarm.audit.ask_question(user_input)
        st.session_state.chat_history.append(("user", user_input))
        st.session_state.chat_history.append(("audit_agent", res))
        st.session_state.user_input = ""  # reset
