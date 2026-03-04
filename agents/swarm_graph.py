"""Builds a langgraph-swarm workflow representing the audit agents.

This module constructs a multi-agent graph using `langchain.agents.create_agent`
and `langgraph_swarm.create_swarm`.  Each agent's system prompt comes from the
shared prompts module.  Handoff tools allow the conversation to circulate
between agents automatically.
"""

from langchain.agents import create_agent
from langgraph_swarm import create_handoff_tool, create_swarm
from langgraph.checkpoint.memory import InMemorySaver

from prompts.audit_prompts import (
    AUDIT_INTRO,
    DOC_ANALYSIS_PROMPT,
    TXN_ANALYSIS_PROMPT,
    COMPLIANCE_PROMPT,
    REPORT_PROMPT,
)


# we also reuse extractor/txn functions as tools to show custom logic
from tools.pdf_utils import extract_text_from_pdf


def _pdf_text_tool(file_bytes: bytes) -> str:
    """A simple tool that returns the first 1k chars of a PDF's extracted text."""
    from io import BytesIO

    f = BytesIO(file_bytes)
    return extract_text_from_pdf(f)[:1000]


def build_swarm():
    """Construct and compile the multi-agent swarm graph.

    Returns a `CompiledStateGraph` whose `invoke` method may be called with
    an inputs dict containing a `messages` list and arbitrary context (e.g.,
    uploaded file bytes).
    
    Raises:
        ImportError: If required provider packages are not installed.
    """
    # each agent is just a graph that can call tools; we use very simple
    # system prompts and handoff tools to steer the flow.

    # Try to initialize a chat model. If provider packages aren't installed,
    # this will raise an error that gets caught in AgentSwarm.__init__
    from langchain.chat_models import init_chat_model

    # Provide a model that requires an API key, so graph only builds when
    # a real provider is available. Falls back to sequential pipeline otherwise.
    try:
        model_instance = init_chat_model(model="openai:gpt-4o")
    except ImportError as e:
        # If langchain-openai is not installed, raise to trigger fallback
        raise ImportError(
            "To use the LangGraph swarm, install: pip install langchain-openai"
        ) from e

    audit_agent = create_agent(
        model=model_instance,
        system_prompt=AUDIT_INTRO,
        tools=[
            create_handoff_tool(
                agent_name="DocAnalyzerAgent",
                description="Finish auditing and hand over to document analyzer",
            )
        ],
        name="AuditAgent",
    )

    doc_agent = create_agent(
        model=model_instance,
        system_prompt=DOC_ANALYSIS_PROMPT,
        tools=[
            _pdf_text_tool,
            create_handoff_tool(
                agent_name="TxnAnalyzerAgent",
                description="Send results to transaction analyzer",
            ),
        ],
        name="DocAnalyzerAgent",
    )

    txn_agent = create_agent(
        model=model_instance,
        system_prompt=TXN_ANALYSIS_PROMPT,
        tools=[
            create_handoff_tool(
                agent_name="ComplianceAgent",
                description="Relay findings to compliance checker",
            )
        ],
        name="TxnAnalyzerAgent",
    )

    compliance_agent = create_agent(
        model=model_instance,
        system_prompt=COMPLIANCE_PROMPT,
        tools=[
            create_handoff_tool(
                agent_name="ReportAgent",
                description="Forward to report generator",
            )
        ],
        name="ComplianceAgent",
    )

    report_agent = create_agent(
        model=model_instance,
        system_prompt=REPORT_PROMPT,
        tools=[],
        name="ReportAgent",
    )

    swarm_graph = create_swarm(
        [
            audit_agent,
            doc_agent,
            txn_agent,
            compliance_agent,
            report_agent,
        ],
        default_active_agent="AuditAgent",
    )

    checkpointer = InMemorySaver()
    compiled = swarm_graph.compile(checkpointer=checkpointer)
    return compiled
