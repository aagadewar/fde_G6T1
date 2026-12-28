"""Thin wrapper around the Bedrock Converse API.

Increment 1.0: make the first Converse call (`uv run sdc-hello-bedrock`).
Increment 2.1: log tokens and cost per call (fill in PRICE_PER_1K for your model).
"""

from dataclasses import dataclass
from typing import Any

import boto3

from sdc.config import get_settings
from sdc.observability.logging import configure_logging, get_logger

log = get_logger(__name__)

# USD per 1K tokens (input, output). Fill in from the AWS Pricing page for your model.
PRICE_PER_1K: dict[str, tuple[float, float]] = {}


@dataclass
class LLMResponse:
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost_usd: float | None


class BedrockClient:
    def __init__(self, model_id: str | None = None, client: Any = None) -> None:
        settings = get_settings()
        self.model_id = model_id or settings.bedrock_model_id
        self.max_tokens = settings.bedrock_max_tokens
        self._client = client or boto3.client("bedrock-runtime", region_name=settings.aws_region)

    def converse(
        self, prompt: str, system: str | None = None, temperature: float = 0.0
    ) -> LLMResponse:
        kwargs: dict[str, Any] = {
            "modelId": self.model_id,
            "messages": [{"role": "user", "content": [{"text": prompt}]}],
            "inferenceConfig": {"maxTokens": self.max_tokens, "temperature": temperature},
        }
        if system:
            kwargs["system"] = [{"text": system}]

        resp = self._client.converse(**kwargs)
        text = "".join(c.get("text", "") for c in resp["output"]["message"]["content"])
        usage = resp.get("usage", {})
        in_tok, out_tok = usage.get("inputTokens", 0), usage.get("outputTokens", 0)
        price = PRICE_PER_1K.get(self.model_id)
        cost = (in_tok * price[0] + out_tok * price[1]) / 1000 if price else None
        result = LLMResponse(
            text=text,
            input_tokens=in_tok,
            output_tokens=out_tok,
            latency_ms=resp.get("metrics", {}).get("latencyMs", 0),
            cost_usd=cost,
        )
        log.info(
            "converse model=%s in=%d out=%d latency_ms=%d cost=%s",
            self.model_id,
            in_tok,
            out_tok,
            result.latency_ms,
            cost,
        )
        return result


def hello() -> None:
    """Smoke test: `uv run sdc-hello-bedrock`."""
    configure_logging()
    resp = BedrockClient().converse("In one sentence, what is a trade break in settlement?")
    print(resp.text)
