"""Agent that analyzes PDF documents and extracts key information."""

from typing import List
from tools.pdf_utils import extract_text_from_pdf

from models.llm import get_llm
from prompts.audit_prompts import DOC_ANALYSIS_PROMPT


class DocAnalyzerAgent:
    def __init__(self):
        self.results: List[str] = []
        self.llm = get_llm(temperature=0.2)

    def analyze(self, files: List) -> str:
        """Extracts text from PDFs, then asks an LLM to summarize key info."""
        summaries = []
        for f in files:
            try:
                text = extract_text_from_pdf(f)
                # ask the LLM to summarize the text
                prompt = f"{DOC_ANALYSIS_PROMPT}\n\n{text[:2000]}"
                summary = self.llm.predict(prompt)
                summaries.append(summary)
            except Exception as e:
                summaries.append(f"<error reading {getattr(f,'name',f)}: {e}>")
        self.results = summaries
        return "\n".join(summaries)