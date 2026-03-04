# Agents-Swarm Audit Application

This repository contains a simple demonstration of an agentic AI system built around a "swarm" of cooperating agents.  The sample use case is an **audit workflow** where the user uploads a set of PDF documents and the agents collaborate to analyze them.

## Folder structure

```
Agents-swarm/
├── agents/           # individual agent implementations
│   ├── audit_chat_agent.py
│   ├── doc_analyzer_agent.py
│   ├── txn_analyzer_agent.py
│   ├── compliance_agent.py
│   ├── report_agent.py
│   └── agent_swarm.py   # orchestrates the workflow
├── tools/            # helper utilities (e.g. PDF parsing)
├── memory/           # simple in-memory storage
├── prompts/          # static prompt templates for agents
├── models/           # placeholder LLM wrapper(s)
├── config/           # configuration and compliance rules
├── ui/               # Streamlit web interface
│   └── app.py
├── requirements.txt  # Python dependencies
└── README.md         # this document
```

## Running the demo

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Start the UI:
   ```bash
   streamlit run ui/app.py
   ```
3. In the browser you will see the three-pane interface:
   - **Left**: upload PDF files and start the audit
   - **Middle**: conversation/chat area and the generated report
   - **Right**: "Agent huddle" showing the status of each agent in the swarm

This is a minimalist proof‑of‑concept.  You can extend or replace the stubbed logic with real model calls, document parsers, and business rules.
