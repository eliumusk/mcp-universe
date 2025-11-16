"""
OpenAI-Compatible local LLM adapter (e.g., GPT-OSS-120B, GLM-4.6)

This implementation follows the same patterns used by existing models
(OpenAI, DeepSeek, OpenRouter):
- OpenAI Python SDK with a configurable base_url (your local server /v1)
- Supports function calling: when `tools` is provided, return full response
- Supports structured output via response_format={"type": "json_object"}
- Optional simple retry similar to OpenRouter
"""
# pylint: disable=broad-exception-caught
import os
import time
import logging
from dataclasses import dataclass
from typing import Dict, Union, Optional, Type, List

from dotenv import load_dotenv
from openai import OpenAI
from openai import RateLimitError, APIError, APITimeoutError
from pydantic import BaseModel as PydanticBaseModel
from pydantic_core import from_json

from mcpuniverse.common.config import BaseConfig
from mcpuniverse.common.context import Context
from .base import BaseLLM

load_dotenv()


@dataclass
class OpenAICompatConfig(BaseConfig):
    """
    Configuration for OpenAI-compatible local models.

    Defaults target GPT-OSS local endpoint. Override base_url/model_name
    for GLM-4.6 or other OpenAI-compatible deployments.
    """
    model_name: str = "gpt-oss-120b"
    # IMPORTANT: user confirmed base_url should include "/v1"
    base_url: str = os.getenv("OPENAI_COMPAT_BASE_URL", "http://123.129.219.111:3000/v1")
    api_key: str = os.getenv("OPENAI_COMPAT_API_KEY", "sk-ZjZAeNb2cuRaXCqaIbssZEhr9iFBxVIJjbNZPotnFiYQ4UVB")  # may be empty
    temperature: float = 1.0
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    max_completion_tokens: int = 100000
    seed: int = 12345
    # Optional reasoning hint; passed via extra_body for broad OpenAI-compat support
    reasoning: Optional[str] = None


class OpenAICompatModel(BaseLLM):
    """
    OpenAI-compatible local model adapter.

    Examples:
      - GPT-OSS-120B at http://127.0.0.1:8890/v1 with model_name "gpt-oss-120b"
      - GLM-4.6 at http://127.0.0.1:8889/v1 with model_name "glm-4.6"
    """
    config_class = OpenAICompatConfig
    # Provide intuitive aliases per user request
    alias = ["openai-compat", "gptoss-local", "glm46-local"]
    # API key is optional; don't require any env var
    env_vars: List[str] = []

    def __init__(self, config: Optional[Union[Dict, str]] = None):
        super().__init__()
        self.config = OpenAICompatModel.config_class.load(config)

    def _generate(
        self,
        messages: List[dict[str, str]],
        response_format: Type[PydanticBaseModel] | None = None,
        **kwargs,
    ):
        """
        Generate using OpenAI chat/completions endpoints on a local server.

        Behavior mirrors OpenAI/OpenRouter patterns in this repo:
        - If response_format is None: return text unless tools are provided (then return full object)
        - If response_format is provided: request JSON and parse into Pydantic model
        - Support a special 'raw' role for completions-style prompt (like OpenRouter)
        - Retry on rate/timeouts/api errors
        """
        max_retries = kwargs.get("max_retries", 5)
        base_delay = kwargs.get("base_delay", 10.0)
        model_name = self.config.model_name

        for attempt in range(max_retries + 1):
            try:
                client = OpenAI(
                    api_key=self.config.api_key or None,
                    base_url=self.config.base_url,
                )

                # Build call kwargs and inject optional reasoning hint via extra_body
                call_kwargs = dict(kwargs)
                if self.config.reasoning and "glm" not in model_name.lower():
                    call_kwargs.setdefault("extra_body", {})["reasoning"] = self.config.reasoning

                # Text-only / tool-calling branch
                if response_format is None:
                    # Support "raw" role => use completions API (parity with OpenRouter)
                    if messages and messages[0].get("role") == "raw":
                        k_no_tools = dict(call_kwargs)
                        k_no_tools.pop("tools", None)
                        chat = client.completions.create(
                            model=model_name,
                            prompt=messages[0]["content"],
                            temperature=self.config.temperature,
                            timeout=int(k_no_tools.get("timeout", 60)),
                            top_p=self.config.top_p,
                            frequency_penalty=self.config.frequency_penalty,
                            presence_penalty=self.config.presence_penalty,
                            seed=self.config.seed,
                            # do not forward tools to completions API
                            **k_no_tools,
                        )
                        return chat.choices[0].text

                    chat = client.chat.completions.create(
                        messages=messages,
                        model=model_name,
                        temperature=self.config.temperature,
                        timeout=int(call_kwargs.get("timeout", 60)),
                        top_p=self.config.top_p,
                        frequency_penalty=self.config.frequency_penalty,
                        presence_penalty=self.config.presence_penalty,
                        seed=self.config.seed,
                        **call_kwargs,
                    )
                    # If tools are provided, return full response for tool_call handling upstream
                    if "tools" in call_kwargs:
                        return chat
                    return chat.choices[0].message.content

                # Structured output branch: ask for JSON and parse
                k_no_tools = dict(call_kwargs)
                k_no_tools.pop("tools", None)
                chat = client.chat.completions.create(
                    messages=messages,
                    model=model_name,
                    temperature=self.config.temperature,
                    timeout=int(k_no_tools.get("timeout", 60)),
                    top_p=self.config.top_p,
                    frequency_penalty=self.config.frequency_penalty,
                    presence_penalty=self.config.presence_penalty,
                    seed=self.config.seed,
                    response_format={"type": "json_object"},
                    # tools combined with strict JSON often fails on some backends; omit for safety
                    **k_no_tools,
                )
                try:
                    return response_format.model_validate(from_json(chat.choices[0].message.content))
                except Exception:
                    self.logger.error("Failed to parse the output as %s. Raw: %s",
                                      getattr(response_format, "__name__", str(response_format)),
                                      str(chat.choices[0].message.content))
                    return None

            except (RateLimitError, APIError, APITimeoutError) as e:
                if attempt == max_retries:
                    logging.warning("All %d attempts failed. Last error: %s", max_retries + 1, e)
                    return None
                delay = base_delay * (2 ** attempt)
                logging.info(
                    "Attempt %d failed with error: %s. Retrying in %.1f seconds...",
                    attempt + 1, e, delay,
                )
                time.sleep(delay)
            except Exception as e:
                logging.error("Non-retryable error occurred: %s", e)
                return None

    def set_context(self, context: Context):
        """Set context (env vars). API key is optional; base_url may be overridden."""
        super().set_context(context)
        self.config.api_key = context.env.get("OPENAI_COMPAT_API_KEY", self.config.api_key)
        self.config.base_url = context.env.get("OPENAI_COMPAT_BASE_URL", self.config.base_url)

