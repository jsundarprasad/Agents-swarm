"""Light wrapper around an LLM or simple rule engine.

This is a placeholder; in a real application you would plug in
OpenAI, LangChain, LangGraph, etc.
"""

from typing import Optional

class BaseModel:
    def __init__(self, name: str = "dummy"):
        self.name = name

    def predict(self, prompt: str, context: Optional[str] = None) -> str:
        # stub implementation
        if context:
            return f"[{self.name}] received prompt: {prompt} with context: {context}"
        return f"[{self.name}] received prompt: {prompt}"
