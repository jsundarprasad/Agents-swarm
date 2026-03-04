from typing import List, Any

from agents.audit_chat_agent import AuditChatAgent
from agents.doc_analyzer_agent import DocAnalyzerAgent
from agents.txn_analyzer_agent import TxnAnalyzerAgent
from agents.compliance_agent import ComplianceAgent
from agents.report_agent import ReportAgent

# the new graph builder
from agents.swarm_graph import build_swarm


class AgentSwarm:
    """Orchestrator that can either run the simple sequential pipeline or use
    a compiled langgraph-swarm graph depending on configuration.

    The graph is built once during initialization and invoked on each call to
    ``process``.  It also maintains the same status dictionary used by the UI
    so the front end can continue to display agent states.
    """

    def __init__(self):
        # keep the original class instances around for non-graph usage or
        # unit tests
        self.audit = AuditChatAgent()
        self.doc = DocAnalyzerAgent()
        self.txn = TxnAnalyzerAgent()
        self.comp = ComplianceAgent()
        self.report = ReportAgent()

        # build the langgraph swarm graph; we may choose not to actually
        # invoke it if the user lacks an LLM provider key, since the
        # configurable chat model will fail at runtime otherwise.
        self.app = None
        try:
            self.app = build_swarm()
        except Exception:
            # build errors are non‑fatal; we'll just operate sequentially
            self.app = None

        # Determine whether we should use the graph path.  By default we only
        # run it when we detect an OpenAI/Anthropic API key; otherwise we stay
        # on the simple pipeline so the demo works offline.
        import os

        self.use_graph = bool(
            os.getenv("OPENAI_API_KEY")
            or os.getenv("ANTHROPIC_API_KEY")
            or os.getenv("LANGCHAIN_API_KEY")
        )

        # statuses for UI display
        self.status = {
            "audit": "idle",
            "doc": "idle",
            "txn": "idle",
            "comp": "idle",
            "report": "idle",
        }

        # store detailed results from each agent
        self.agent_results = {}

    def process(self, files: List) -> str:
        """Execute the swarm on the given list of file-like objects.

        If a compiled langgraph app is available we invoke it; otherwise we
        perform the hand-coded sequential logic.  Either way we update the
        ``status`` dictionary so the UI's agent huddle reflects progress.
        """
        self.status.update({k: "running" for k in self.status})

        if self.app is not None and self.use_graph:
            # create an initial message containing the file names
            file_list = ", ".join(getattr(f, "name", str(f)) for f in files)
            inputs = {"messages": [{"role": "user", "content": f"Begin audit on: {file_list}"}],
                      "files": files}
            # note: config with thread_id ensures state is maintained across
            # repeated calls if you want
            result = self.app.invoke(inputs, {"configurable": {"thread_id": "1"}})
            # since the swarm ran, assume every agent finished
            self.status.update({k: "done" for k in self.status})
            # The compiled graph returns a dict containing messages; we'll just
            # return the last AI message as the report for now.
            messages = result.get("messages", [])
            if messages:
                return messages[-1].get("content", "")
            return "(no output)"

        # fallback sequential pipeline using the individual classes
        audit_res = self.audit.collect_input(files)
        self.status["audit"] = "done"
        self.agent_results["audit"] = audit_res
        
        doc_res = self.doc.analyze(files)
        self.status["doc"] = "done"
        self.agent_results["doc"] = doc_res
        
        txn_res = self.txn.analyze(files)
        self.status["txn"] = "done"
        self.agent_results["txn"] = txn_res
        
        comp_res = self.comp.check([doc_res, txn_res])
        self.status["comp"] = "done"
        self.agent_results["comp"] = comp_res
        
        report_res = self.report.generate(audit_res, doc_res, txn_res, comp_res)
        self.status["report"] = "done"
        self.agent_results["report"] = report_res
        
        return report_res

    def get_detailed_results(self) -> dict:
        """Return all agent results as a dictionary."""
        return self.agent_results.copy()
