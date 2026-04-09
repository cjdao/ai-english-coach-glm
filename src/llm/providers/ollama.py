import httpx

from src.llm.base import LLMProvider, LLMResponse


class OllamaProvider(LLMProvider):
    """Local LLM via Ollama (http://localhost:11434)."""

    def __init__(self, model: str = "qwen3:8b", base_url: str = "http://localhost:11434",
                 context_limit: int = 32000):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self._context_limit = context_limit

    def chat(self, messages: list[dict], **kwargs) -> LLMResponse:
        resp = httpx.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
            },
            timeout=120.0,
        )
        resp.raise_for_status()
        data = resp.json()
        return LLMResponse(
            content=data["message"]["content"],
            model=self.model,
            tokens_used=data.get("eval_count", 0) + data.get("prompt_eval_count", 0),
        )

    def generate(self, prompt: str, system: str = "", **kwargs) -> LLMResponse:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages, **kwargs)

    def get_context_limit(self) -> int:
        return self._context_limit
