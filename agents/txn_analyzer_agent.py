"""Transaction analyzer agent inspects documents for missing or key information."""

from typing import List

from models.llm import get_llm
from prompts.audit_prompts import TXN_ANALYSIS_PROMPT


class TxnAnalyzerAgent:
    def __init__(self):
        self.issues: List[str] = []
        self.llm = get_llm(temperature=0.2)

    def analyze(self, files: List) -> str:
        # collect all text from provided files
        blob = []
        for f in files:
            try:
                txt = f.read().decode("utf-8") if hasattr(f, "read") else str(f)
            except Exception:
                txt = ""
            blob.append(txt)
        content = "\n".join(blob)
        prompt = f"{TXN_ANALYSIS_PROMPT}\n\n{content[:2000]}"
        result = self.llm.predict(prompt)
        self.issues = [result]
        return result