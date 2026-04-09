from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMResponse:
    content: str
    model: str
    tokens_used: int


class LLMProvider(ABC):
    """Abstract interface for all LLM providers."""

    @abstractmethod
    def chat(self, messages: list[dict], **kwargs) -> LLMResponse:
        """Multi-turn conversation.

        Args:
            messages: list of {"role": "user"/"assistant"/"system", "content": "..."}

        Returns:
            LLMResponse with content, model name, and token usage.
        """
        pass

    @abstractmethod
    def generate(self, prompt: str, system: str = "", **kwargs) -> LLMResponse:
        """Single-turn generation.

        Args:
            prompt: user prompt
            system: optional system prompt

        Returns:
            LLMResponse
        """
        pass

    @abstractmethod
    def get_context_limit(self) -> int:
        """Return the model's context window size in tokens."""
        pass
