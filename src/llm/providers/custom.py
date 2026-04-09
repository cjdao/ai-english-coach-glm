import httpx

from src.llm.base import LLMProvider, LLMResponse


class CustomProvider(LLMProvider):
    """Any OpenAI-compatible API endpoint."""

    def __init__(self, base_url: str, api_key: str = "", model: str = "default",
                 context_limit: int = 32000):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self._context_limit = context_limit

    def chat(self, messages: list[dict], **kwargs) -> LLMResponse:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        resp = httpx.post(
            f"{self.base_url}/v1/chat/completions",
            headers=headers,
            json={
                "model": self.model,
                "messages": messages,
                "max_tokens": kwargs.get("max_tokens", 4096),
            },
            timeout=120.0,
        )
        resp.raise_for_status()
        data = resp.json()
        choice = data["choices"][0]
        usage = data.get("usage", {})
        return LLMResponse(
            content=choice["message"]["content"],
            model=self.model,
            tokens_used=usage.get("total_tokens", 0),
        )

    def generate(self, prompt: str, system: str = "", **kwargs) -> LLMResponse:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages, **kwargs)

    def get_context_limit(self) -> int:
        return self._context_limit
