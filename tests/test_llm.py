import pytest
from unittest.mock import patch, MagicMock

from src.llm.base import LLMProvider, LLMResponse
from src.llm import create_llm_provider


class TestLLMResponse:
    def test_response_creation(self):
        resp = LLMResponse(content="Hello!", model="test", tokens_used=10)
        assert resp.content == "Hello!"
        assert resp.model == "test"
        assert resp.tokens_used == 10


class TestOllamaProvider:
    def test_create_ollama_provider(self):
        config = {
            "provider": "ollama",
            "model": "qwen3:8b",
            "base_url": "http://localhost:11434",
            "context_limit": 32000,
        }
        provider = create_llm_provider(config)
        assert provider.model == "qwen3:8b"
        assert provider.get_context_limit() == 32000

    @patch("src.llm.providers.ollama.httpx.post")
    def test_chat(self, mock_post):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "message": {"content": "Hi there!"},
            "eval_count": 5,
            "prompt_eval_count": 10,
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        config = {"provider": "ollama", "model": "qwen3:8b"}
        provider = create_llm_provider(config)
        result = provider.chat([{"role": "user", "content": "Hello"}])

        assert isinstance(result, LLMResponse)
        assert result.content == "Hi there!"
        assert result.tokens_used == 15

    @patch("src.llm.providers.ollama.httpx.post")
    def test_generate_with_system(self, mock_post):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "message": {"content": "I am an English coach."},
            "eval_count": 8,
            "prompt_eval_count": 15,
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        config = {"provider": "ollama", "model": "qwen3:8b"}
        provider = create_llm_provider(config)
        result = provider.generate("Who are you?", system="You are an English teacher.")

        assert result.content == "I am an English coach."
        # Verify system message was included
        call_args = mock_post.call_args
        sent_messages = call_args[1]["json"]["messages"]
        assert sent_messages[0]["role"] == "system"
        assert sent_messages[0]["content"] == "You are an English teacher."


class TestCreateLLMProvider:
    def test_unknown_provider_raises(self):
        with pytest.raises(ValueError, match="Unknown LLM provider"):
            create_llm_provider({"provider": "nonexistent"})

    def test_create_custom_provider(self):
        config = {
            "provider": "custom",
            "base_url": "http://my-llm.example.com",
            "api_key": "test-key",
            "model": "my-model",
            "context_limit": 64000,
        }
        provider = create_llm_provider(config)
        assert provider.base_url == "http://my-llm.example.com"
        assert provider.model == "my-model"
        assert provider.get_context_limit() == 64000

    @patch("src.llm.providers.custom.httpx.post")
    def test_custom_chat_sends_api_key(self, mock_post):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "response"}}],
            "usage": {"total_tokens": 20},
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        config = {
            "provider": "custom",
            "base_url": "http://my-llm.example.com",
            "api_key": "secret",
            "model": "my-model",
        }
        provider = create_llm_provider(config)
        provider.chat([{"role": "user", "content": "test"}])

        call_args = mock_post.call_args
        assert call_args[1]["headers"]["Authorization"] == "Bearer secret"
