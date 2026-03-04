"""Report agent consolidates and validates outputs from other agents."""

from typing import List

from models.llm import get_llm
from prompts.audit_prompts import REPORT_PROMPT


class ReportAgent:
    def __init__(self):
        self.llm = get_llm(temperature=0.2)

    def generate(self, audit: str, doc: str, txn: str, compliance: str) -> str:
        """Combine the results into a human-readable report and ask an LLM to polish it."""
        report = [
            "*** Audit Summary ***",
            audit,
            "",
            "*** Document Extraction Summary ***",
            doc,
            "",
            "*** Transaction Analysis ***",
            txn,
            "",
            "*** Compliance Check ***",
            compliance,
        ]
        text = "\n".join(report)
        prompt = f"{REPORT_PROMPT}\n\n{text[:2000]}"
        polished = self.llm.predict(prompt)
        return polished