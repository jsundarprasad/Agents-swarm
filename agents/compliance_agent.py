"""Compliance agent verifies extracted information against simple rules."""

from typing import List, Dict
from config.settings import COMPLIANCE_RULES

from models.llm import get_llm
from prompts.audit_prompts import COMPLIANCE_PROMPT


class ComplianceAgent:
    def __init__(self):
        self.violations: List[str] = []
        self.llm = get_llm(temperature=0.2)

    def check(self, data: List[str]) -> str:
        """Check each piece of data against rules defined in config, assisted by an LLM."""
        # first, run the simple rules as before
        self.violations = []
        for rule_name, rule_desc in COMPLIANCE_RULES.items():
            for piece in data:
                if rule_name.lower() not in piece.lower():
                    self.violations.append(
                        f"Rule '{rule_name}' not satisfied in data item: {piece[:50]}..."
                    )
        # also ask an LLM to validate against the prompt
        combined = "\n\n".join(data)
        prompt = f"{COMPLIANCE_PROMPT}\n\n{combined[:2000]}"
        llm_resp = self.llm.predict(prompt)
        if llm_resp:
            self.violations.append("LLM assessment:\n" + llm_resp)
        if not self.violations:
            return "All compliance rules passed."
        return "\n".join(self.violations)