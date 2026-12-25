"""Generic provider for OpenAI-compatible APIs.

xAI (Grok), Groq, Mistral, DeepSeek, Cohere and LM Studio all expose the
OpenAI chat-completions/embeddings wire format, so one implementation - the
OpenAI SDK pointed at each vendor's base URL - serves them all. Vendor
specifics (base URL, key requirements, batch size) are injected by the
registry.
"""
import httpx
from openai import OpenAI, Timeout

from ..config import settings
from .base import ProviderUnavailableError, ensure_width
from ..services import embedding_usage
from .base import (
    TokenUsage,
    embedding_tokens_from_openai,
    stream_openai_chat,
    usage_from_openai,
)


# Bound the SDK defaults (600s, 2 retries) so a hung vendor can't pin a
# threadpool thread for minutes. Embeddings answer in seconds; non-streaming
# generations legitimately need minutes; `read` applies per streamed delta.
# The SDK's own Timeout: SDKs built on httpx2 reject an httpx.Timeout.
EMBED_TIMEOUT = Timeout(30.0, connect=5.0)
GENERATE_TIMEOUT = Timeout(300.0, connect=5.0)
MAX_RETRIES = 1


def _client(
    api_key: str | None, base_url: str, provider_label: str, timeout: Timeout
) -> OpenAI:
    if not api_key:
        raise ProviderUnavailableError(
            f"No {provider_label} API key configured. Add one in Settings → "
            "API keys or set a per-project key."
        )
    return OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=timeout,
        max_retries=MAX_RETRIES,
    )


# Azure OpenAI needs a per-user resource endpoint alongside the key. Both are
# stored as ONE encrypted credential ("endpoint|key") so the whole key
# resolution chain (account keys, per-project overrides) works unchanged.
def join_azure_credential(endpoint: str, key: str) -> str:
    return f"{endpoint.rstrip('/')}|{key}"


def split_azure_credential(credential: str | None) -> tuple[str, str]:
    if not credential or "|" not in credential:
        raise ProviderUnavailableError(
            "Azure OpenAI needs a resource endpoint and a key. Re-add the "
            "Azure key in Settings → API keys (for a per-project override, "
            "paste 'https://<resource>.openai.azure.com|<key>')."
        )
    endpoint, _, key = credential.partition("|")
    return endpoint.rstrip("/"), key


def azure_base_url(endpoint: str) -> str:
    """Azure's OpenAI-v1-compatible surface lives under /openai/v1."""
    return f"{endpoint.rstrip('/')}/openai/v1"


def lmstudio_is_available() -> bool:
    """Probe the local LM Studio server (mirrors the Ollama probe)."""
    try:
        httpx.get(f"{settings.lmstudio_base_url}/models", timeout=2).raise_for_status()
        return True
    except httpx.HTTPError:
        return False


class CompatLLM:
    def __init__(
        self,
        model: str,
        api_key: str | None,
        base_url: str,
        provider_label: str,
    ):
        self.model = model
        self.client = _client(api_key, base_url, provider_label, GENERATE_TIMEOUT)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return self.generate_with_usage(system_prompt, user_prompt)[0]

    def generate_with_usage(
        self, system_prompt: str, user_prompt: str
    ) -> tuple[str, TokenUsage]:
        # No temperature: several of these vendors serve reasoning models that
        # reject sampling params, and each vendor's default is sane.
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return (
            resp.choices[0].message.content or "",
            usage_from_openai(resp, self.model),
        )

    def generate_stream(self, system_prompt: str, user_prompt: str):
        """Yield answer text deltas as the model produces them, returning usage.

        This class fronts Azure, Groq, Together, OpenRouter and friends, so the
        `stream_options` fallback in `stream_openai_chat` matters most here -
        support for it is uneven across compatible vendors.
        """
        def create(**extra):
            return self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                stream=True,
                **extra,
            )

        return (yield from stream_openai_chat(create, self.model))


class CompatEmbedder:
    def __init__(
        self,
        model: str,
        dimensions: int,
        api_key: str | None,
        base_url: str,
        provider_label: str,
        send_dimensions: bool = False,
        batch_size: int = 64,
    ):
        self.model = model
        self.dimensions = dimensions
        self.batch_size = batch_size
        self._label = provider_label
        # Only Matryoshka-capable models accept a dimensions param; sending it
        # to others is a 400 on most vendors.
        self._send_dimensions = send_dimensions
        self.client = _client(api_key, base_url, provider_label, EMBED_TIMEOUT)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        params: dict = {"dimensions": self.dimensions} if self._send_dimensions else {}
        out: list[list[float]] = []
        for i in range(0, len(texts), self.batch_size):
            resp = self.client.embeddings.create(
                model=self.model, input=texts[i : i + self.batch_size], **params
            )
            embedding_usage.record(self.model, embedding_tokens_from_openai(resp))
            out.extend(item.embedding for item in resp.data)
        # Sending `dimensions` is a REQUEST, not a guarantee - some vendors
        # accept the parameter and ignore it. Verify before the vectors reach an
        # untyped Vector column that will store any width without complaint.
        return ensure_width(out, self.dimensions, self._label, self.model)

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
