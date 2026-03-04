from typing import List

from agents.audit_chat_agent import AuditChatAgent
from agents.doc_analyzer_agent import DocAnalyzerAgent
from agents.txn_analyzer_agent import TxnAnalyzerAgent
from agents.compliance_agent import ComplianceAgent
from agents.report_agent import ReportAgent


class AgentSwarm:
    """Orchestrator that runs all agents sequentially and records their status."""

    def __init__(self):
        self.audit = AuditChatAgent()
        self.doc = DocAnalyzerAgent()
        self.txn = TxnAnalyzerAgent()
        self.comp = ComplianceAgent()
        self.report = ReportAgent()
        # statuses for UI display
        self.status = {
            "audit": "idle",
            "doc": "idle",
            "txn": "idle",
            "comp": "idle",
            "report": "idle",
        }

    def process(self, files: List) -> str:
        self.status.update({k: "running" for k in self.status})
        audit_res = self.audit.collect_input(files)
        self.status["audit"] = "done"
        doc_res = self.doc.analyze(files)
        self.status["doc"] = "done"
        txn_res = self.txn.analyze(files)
        self.status["txn"] = "done"
        comp_res = self.comp.check([doc_res, txn_res])
        self.status["comp"] = "done"
        report_res = self.report.generate(audit_res, doc_res, txn_res, comp_res)
        self.status["report"] = "done"
        return report_res
