from openai import OpenAI, Timeout

from .base import ProviderUnavailableError, ensure_width
from ..services import embedding_usage
from .base import (
    TokenUsage,
    embedding_tokens_from_openai,
    stream_openai_chat,
    usage_from_openai,
)

# SDK defaults are 600s + 2 retries: a hung upstream would pin a threadpool
# thread (and the request's DB connection) for ~10 minutes and triple provider
# load during incidents. Bound both, sized per call type: embeddings answer in
# seconds, but a long non-streaming generation legitimately needs minutes
# (Anthropic's own SDK sizes ~230s for an 8k-token budget). Streaming applies
# `read` per delta, so a healthy stream is never cut off mid-answer.
# The SDK's own Timeout: SDKs built on httpx2 reject an httpx.Timeout.
EMBED_TIMEOUT = Timeout(30.0, connect=5.0)
GENERATE_TIMEOUT = Timeout(300.0, connect=5.0)
MAX_RETRIES = 1


def _client(api_key: str | None, timeout: Timeout) -> OpenAI:
    if not api_key:
        raise ProviderUnavailableError(
            "No OpenAI API key configured. Add one in Settings → API keys "
            "or set a per-project key."
        )
    return OpenAI(api_key=api_key, timeout=timeout, max_retries=MAX_RETRIES)


class OpenAIEmbedder:
    # OpenAI accepts up to 2048 inputs per embeddings request; 100 keeps each
    # request fast and the blast radius of a failed call small.
    batch_size = 100

    def __init__(self, model: str, dimensions: int, api_key: str | None = None):
        self.model = model
        self.dimensions = dimensions
        self.client = _client(api_key, EMBED_TIMEOUT)
        # text-embedding-3-* are Matryoshka models: the API can return any
        # requested prefix size. Older models reject the parameter.
        self._sized = model.startswith("text-embedding-3")

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        params: dict = {"dimensions": self.dimensions} if self._sized else {}
        out: list[list[float]] = []
        for i in range(0, len(texts), self.batch_size):
            resp = self.client.embeddings.create(
                model=self.model, input=texts[i : i + self.batch_size], **params
            )
            embedding_usage.record(self.model, embedding_tokens_from_openai(resp))
            out.extend(item.embedding for item in resp.data)
        return ensure_width(out, self.dimensions, "OpenAI", self.model)

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]


class OpenAILLM:
    def __init__(self, model: str, api_key: str | None = None):
        self.model = model
        self.client = _client(api_key, GENERATE_TIMEOUT)

    def _params(self) -> dict:
        # GPT-5.x reasoning models reject `temperature` unless reasoning_effort
        # is "none" (gpt-5.5 defaults to "medium"). Pin effort to "none" for
        # fast, RAG-suited answers and skip temperature there; legacy 4o-era
        # models don't accept reasoning_effort, so they keep temperature=0.
        if self.model.startswith("gpt-5"):
            return {"reasoning_effort": "none"}
        return {"temperature": 0}

    def _messages(self, system_prompt: str, user_prompt: str) -> list[dict]:
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return self.generate_with_usage(system_prompt, user_prompt)[0]

    def generate_with_usage(
        self, system_prompt: str, user_prompt: str
    ) -> tuple[str, TokenUsage]:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=self._messages(system_prompt, user_prompt),
            **self._params(),
        )
        return (
            resp.choices[0].message.content or "",
            usage_from_openai(resp, self.model),
        )

    def generate_stream(self, system_prompt: str, user_prompt: str):
        """Yield answer text deltas as the model produces them, returning usage."""
        def create(**extra):
            return self.client.chat.completions.create(
                model=self.model,
                messages=self._messages(system_prompt, user_prompt),
                stream=True,
                **self._params(),
                **extra,
            )

        return (yield from stream_openai_chat(create, self.model))
