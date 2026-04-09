from src.llm.base import LLMProvider, LLMResponse
from src.llm.providers import OllamaProvider, ClaudeProvider, OpenAIProvider, CustomProvider


def create_llm_provider(config: dict) -> LLMProvider:
    """Factory: create LLM provider from config dict (config.llm)."""
    provider = config.get("provider", "ollama")

    if provider == "ollama":
        return OllamaProvider(
            model=config.get("model", "qwen3:8b"),
            base_url=config.get("base_url", "http://localhost:11434"),
            context_limit=config.get("context_limit", 32000),
        )
    elif provider == "claude":
        return ClaudeProvider(
            api_key=config.get("api_key", ""),
            model=config.get("model", "claude-sonnet-4-20250514"),
            context_limit=config.get("context_limit", 200000),
        )
    elif provider == "openai":
        return OpenAIProvider(
            api_key=config.get("api_key", ""),
            model=config.get("model", "gpt-4o"),
            base_url=config.get("base_url"),
            context_limit=config.get("context_limit", 128000),
        )
    elif provider == "custom":
        return CustomProvider(
            base_url=config["base_url"],
            api_key=config.get("api_key", ""),
            model=config.get("model", "default"),
            context_limit=config.get("context_limit", 32000),
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


__all__ = [
    "LLMProvider", "LLMResponse",
    "OllamaProvider", "ClaudeProvider", "OpenAIProvider", "CustomProvider",
    "create_llm_provider",
]
