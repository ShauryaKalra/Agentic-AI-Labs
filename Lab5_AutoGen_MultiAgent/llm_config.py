"""Model client setup. Works with any OpenAI compatible service: Groq (default), Gemini or Ollama.

Keys are read from Colab Secrets, an environment variable or a local .env file. Never from the code.
"""
from __future__ import annotations

import os
from pathlib import Path

from autogen_ext.models.openai import OpenAIChatCompletionClient

PROVIDERS = {
    "groq": {"key": "GROQ_API_KEY", "base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b"},
    "gemini": {"key": "GEMINI_API_KEY", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "model": "gemini-3.5-flash-lite"},
    "ollama": {"key": None, "base_url": "http://localhost:11434/v1", "model": "llama3.1:8b"},
}


class ConfigError(RuntimeError):
    """The model service is not set up correctly."""


def _read_key(name: str) -> str | None:
    try:  # Google Colab Secrets
        from google.colab import userdata  # type: ignore

        return userdata.get(name)
    except Exception:
        return os.environ.get(name)


def load_settings() -> dict:
    try:
        from dotenv import load_dotenv

        load_dotenv(Path(__file__).parent / ".env")
    except ImportError:
        pass
    provider = os.environ.get("LLM_PROVIDER", "groq").lower()
    if provider not in PROVIDERS:
        raise ConfigError(f"Unknown LLM_PROVIDER '{provider}'. Choose one of {list(PROVIDERS)}.")
    info = PROVIDERS[provider]
    key = _read_key(info["key"]) if info["key"] else "ollama"
    if not key or key == "your-key-here":
        raise ConfigError(f"No API key found. Set {info['key']} (see .env.example). It is never stored in the code.")
    return {
        "provider": provider,
        "model": os.environ.get("LLM_MODEL") or info["model"],
        "base_url": os.environ.get("LLM_BASE_URL") or info["base_url"],
        "api_key": key,
    }


def make_client(settings: dict | None = None) -> OpenAIChatCompletionClient:
    s = settings or load_settings()
    return OpenAIChatCompletionClient(
        model=s["model"],
        base_url=s["base_url"],
        api_key=s["api_key"],
        # AutoGen cannot look up non OpenAI models, so describe the capabilities we need.
        model_info={"vision": False, "function_calling": True, "json_output": False, "structured_output": False, "family": "unknown"},
        temperature=0.3,
        timeout=60,
        max_retries=5,  # waits and retries on free tier rate limits
        include_name_in_message=False,  # some compatible services reject the "name" field
        add_name_prefixes=True,  # so each agent still knows who said what
    )
