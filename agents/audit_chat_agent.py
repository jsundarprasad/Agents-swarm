"""Audit chat agent collects user input such as PDF files and questions."""

from typing import List

from models.llm import get_llm
from prompts.audit_prompts import AUDIT_INTRO


class AuditChatAgent:
    def __init__(self):
        self.collected_files: List[str] = []
        self.llm = get_llm(temperature=0.2)

    def collect_input(self, files: List) -> str:
        """Receive file uploads or text from the user and record them.

        Invokes an LLM with a prompt template defined in prompts/audit_prompts.
        """
        self.collected_files = [f.name if hasattr(f, "name") else str(f) for f in files]
        prompt = f"{AUDIT_INTRO}\nFiles:\n" + "\n".join(self.collected_files)
        resp = self.llm.predict(prompt)
        return resp

    def ask_question(self, question: str) -> str:
        # forward the question to the LLM with a small prompt context
        prompt = f"The auditor was asked: {question}"
        return self.llm.predict(prompt)