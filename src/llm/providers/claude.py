import os

from src.llm.base import LLMProvider, LLMResponse


class ClaudeProvider(LLMProvider):
    """Anthropic Claude API."""

    def __init__(self, api_key: str = None, model: str = "claude-sonnet-4-20250514",
                 context_limit: int = 200000):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.model = model
        self._context_limit = context_limit

    def _get_client(self):
        import anthropic
        return anthropic.Anthropic(api_key=self.api_key)

    def chat(self, messages: list[dict], **kwargs) -> LLMResponse:
        client = self._get_client()
        system = ""
        clean_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system = msg["content"]
            else:
                clean_messages.append(msg)

        response = client.messages.create(
            model=self.model,
            max_tokens=kwargs.get("max_tokens", 4096),
            system=system,
            messages=clean_messages,
        )
        return LLMResponse(
            content=response.content[0].text,
            model=self.model,
            tokens_used=(response.usage.input_tokens + response.usage.output_tokens),
        )

    def generate(self, prompt: str, system: str = "", **kwargs) -> LLMResponse:
        messages = [{"role": "user", "content": prompt}]
        return self.chat(
            messages,
            system=system,
            **kwargs,
        )

    def get_context_limit(self) -> int:
        return self._context_limit
