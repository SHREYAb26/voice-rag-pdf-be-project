# """
# Abstraction layer for LLM providers.
# Currently supports Groq (LLaMA3, Mixtral).
# Swap provider by changing the client implementation — the interface stays the same.
# """

# from abc import ABC, abstractmethod
# from typing import Generator, List, Dict
# import os, sys

# sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
# import config


# #Abstract base 

# class BaseLLMClient(ABC):
#     """Interface that every LLM provider adapter must implement."""

#     @abstractmethod
#     def complete(self, messages: List[Dict[str, str]], **kwargs) -> str:
#         # Return a full completion as a single string.

#         # Args:
#         #     messages: List of {role, content} dicts (OpenAI-compatible format).
#         #     **kwargs: Provider-specific overrides (temperature, max_tokens, etc.).

#         # Returns:
#         #     Model response as a plain string.

#     @abstractmethod
#     def stream(self, messages: List[Dict[str, str]], **kwargs) -> Generator[str, None, None]:
#         # Yield response tokens one at a time (streaming).

#         # Args:
#         #     messages: List of {role, content} dicts.
#         #     **kwargs: Provider-specific overrides.

#         # Yields:
#         #     String tokens as they arrive from the API.



# #Groq implementation

# class GroqClient(BaseLLMClient):
#     """
#     Groq API client using the official `groq` Python SDK.
#     Supported models (as of 2024):
#       - llama3-8b-8192
#       - llama3-70b-8192
#       - mixtral-8x7b-32768
#       - gemma-7b-it
#     """

#     def __init__(
#         self,
#         api_key: str = config.GROQ_API_KEY,
#         model: str = config.MODEL_NAME,
#         temperature: float = config.TEMPERATURE,
#         max_tokens: int = config.MAX_TOKENS,
#     ):
#         """
#         Initialise the Groq client.

#         Args:
#             api_key:     Groq API key.
#             model:       Model identifier string.
#             temperature: Sampling temperature (0 = deterministic).
#             max_tokens:  Maximum tokens in the response.

#         Raises:
#             ValueError: If api_key is empty.
#         """
#         if not api_key:
#             raise ValueError(
#                 "GROQ_API_KEY is not set. "
#                 "Export it with: export GROQ_API_KEY='your_key'"
#             )
#         from groq import Groq

#         self._client     = Groq(api_key=api_key)
#         self.model       = model
#         self.temperature = temperature
#         self.max_tokens  = max_tokens

#     def complete(self, messages: List[Dict[str, str]], **kwargs) -> str:
#         """
#         Send messages to Groq and return the full response.

#         Args:
#             messages: Conversation history as list of {role, content} dicts.
#             **kwargs: Overrides for temperature, max_tokens, model.

#         Returns:
#             Model's reply as a plain string.
#         """
#         response = self._client.chat.completions.create(
#             model=kwargs.get("model", self.model),
#             messages=messages,
#             temperature=kwargs.get("temperature", self.temperature),
#             max_tokens=kwargs.get("max_tokens", self.max_tokens),
#             stream=False,
#         )
#         return response.choices[0].message.content.strip()

#     def stream(self, messages: List[Dict[str, str]], **kwargs) -> Generator[str, None, None]:
#         """
#         Stream tokens from Groq's API.

#         Args:
#             messages: Conversation history.
#             **kwargs: Overrides for temperature, max_tokens, model.

#         Yields:
#             Individual token strings as they arrive.
#         """
#         response = self._client.chat.completions.create(
#             model=kwargs.get("model", self.model),
#             messages=messages,
#             temperature=kwargs.get("temperature", self.temperature),
#             max_tokens=kwargs.get("max_tokens", self.max_tokens),
#             stream=True,
#         )
#         for chunk in response:
#             token = chunk.choices[0].delta.content
#             if token is not None:
#                 yield token


# # ── Factory ────────────────────────────────────────────────────────────────────

# def get_llm_client(provider: str = "groq") -> BaseLLMClient:
#     """
#     Factory function to get an LLM client by provider name.

#     Args:
#         provider: One of "groq" (more providers can be added later).

#     Returns:
#         An initialised BaseLLMClient subclass.

#     Raises:
#         ValueError: If the provider is unsupported.
#     """
#     providers = {
#         "groq": GroqClient,
#     }
#     if provider not in providers:
#         raise ValueError(f"Unknown provider '{provider}'. Choose from: {list(providers)}")
#     return providers[provider]()

"""
generation/llm_client.py
------------------------
Abstraction layer for LLM providers.
Currently supports Groq (LLaMA3, Mixtral).
Swap provider by changing the client implementation — the interface stays the same.
"""

from abc import ABC, abstractmethod
from typing import Generator, List, Dict
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


# ── Abstract base ──────────────────────────────────────────────────────────────

class BaseLLMClient(ABC):
    """Interface that every LLM provider adapter must implement."""

    @abstractmethod
    def complete(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Return a full completion as a single string.

        Args:
            messages: List of {role, content} dicts (OpenAI-compatible format).
            **kwargs: Provider-specific overrides (temperature, max_tokens, etc.).

        Returns:
            Model response as a plain string.
        """

    @abstractmethod
    def stream(self, messages: List[Dict[str, str]], **kwargs) -> Generator[str, None, None]:
        """
        Yield response tokens one at a time (streaming).

        Args:
            messages: List of {role, content} dicts.
            **kwargs: Provider-specific overrides.

        Yields:
            String tokens as they arrive from the API.
        """


# ── Groq implementation ────────────────────────────────────────────────────────

class GroqClient(BaseLLMClient):
    """
    Groq API client using the official `groq` Python SDK.

    Supported models (as of 2024):
      - llama3-8b-8192
      - llama3-70b-8192
      - mixtral-8x7b-32768
      - gemma-7b-it
    """

    def __init__(
        self,
        api_key: str = config.GROQ_API_KEY,
        model: str = config.MODEL_NAME,
        temperature: float = config.TEMPERATURE,
        max_tokens: int = config.MAX_TOKENS,
    ):
        """
        Initialise the Groq client.

        Args:
            api_key:     Groq API key.
            model:       Model identifier string.
            temperature: Sampling temperature (0 = deterministic).
            max_tokens:  Maximum tokens in the response.

        Raises:
            ValueError: If api_key is empty.
        """
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not set. "
                "Export it with: export GROQ_API_KEY='your_key'"
            )
        from groq import Groq

        self._client     = Groq(api_key=api_key)
        self.model       = model
        self.temperature = temperature
        self.max_tokens  = max_tokens

    def complete(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Send messages to Groq and return the full response.

        Args:
            messages: Conversation history as list of {role, content} dicts.
            **kwargs: Overrides for temperature, max_tokens, model.

        Returns:
            Model's reply as a plain string.
        """
        response = self._client.chat.completions.create(
            model=kwargs.get("model", self.model),
            messages=messages,
            temperature=kwargs.get("temperature", self.temperature),
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            stream=False,
        )
        return response.choices[0].message.content.strip()

    def stream(self, messages: List[Dict[str, str]], **kwargs) -> Generator[str, None, None]:
        """
        Stream tokens from Groq's API.

        Args:
            messages: Conversation history.
            **kwargs: Overrides for temperature, max_tokens, model.

        Yields:
            Individual token strings as they arrive.
        """
        response = self._client.chat.completions.create(
            model=kwargs.get("model", self.model),
            messages=messages,
            temperature=kwargs.get("temperature", self.temperature),
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            stream=True,
        )
        for chunk in response:
            token = chunk.choices[0].delta.content
            if token is not None:
                yield token


# ── Factory ────────────────────────────────────────────────────────────────────

def get_llm_client(provider: str = "groq") -> BaseLLMClient:
    """
    Factory function to get an LLM client by provider name.

    Args:
        provider: One of "groq" (more providers can be added later).

    Returns:
        An initialised BaseLLMClient subclass.

    Raises:
        ValueError: If the provider is unsupported.
    """
    providers = {
        "groq": GroqClient,
    }
    if provider not in providers:
        raise ValueError(f"Unknown provider '{provider}'. Choose from: {list(providers)}")
    return providers[provider]()
