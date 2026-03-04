"""Light wrapper around a language model for the demo.

Prefer the real OpenAI/Anthropic chat model when an API key is configured,
otherwise fall back to LangChain's fake LLM so the application works without
external credentials.
"""

import os
from typing import Any

from langchain.chat_models import init_chat_model
# fake LLM class lives in langchain_core.language_models.fake
from langchain_core.language_models.fake import FakeListLLM


class _LLMWrapper:
    """Small adapter providing a `predict` method over various LangChain LLMs."""

    def __init__(self, inner: Any):
        self._inner = inner

    def predict(self, prompt: str) -> str:
        # prefer explicit predict if available
        if hasattr(self._inner, "predict"):
            return self._inner.predict(prompt)
        # try simple call
        try:
            out = self._inner(prompt)
        except Exception:
            out = None
        if isinstance(out, str):
            return out
        if out is not None and hasattr(out, "generations"):
            # handle LLMResult
            gen = out.generations
            if gen and gen[0] and hasattr(gen[0][0], "text"):
                return gen[0][0].text
        # fallback to string conversion
        return str(out)


def get_llm(**kwargs: Any) -> _LLMWrapper:
    """Return a chat-capable LLM instance wrapped in our adapter.

    If an API key is configured we call LangChain's `init_chat_model` which
    will instantiate the appropriate provider; otherwise we fall back to a fake
    deterministic model.
    """
    if os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"):
        # request a chat-style model by string identifier
        #inner = init_chat_model(model="openai:gpt-4o", **kwargs)
        inner = init_chat_model(model="anthropic:claude-3-haiku-20240307", **kwargs)
    else:
        # no credentials, provide a fake stub
        inner = FakeListLLM(responses=["[fake response]"])
    return _LLMWrapper(inner)
